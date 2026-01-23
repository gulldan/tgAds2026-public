"""Banner generation, listing, editing, and deletion endpoints."""

from __future__ import annotations

import logging
import time
import uuid
from datetime import UTC, datetime
from typing import Annotated, Any

from fastapi import APIRouter, HTTPException, Query, status
from PIL import Image

from app import services
from app.api.utils import api_response, convert_safe_area, convert_text_style, decode_reference_image, make_display_text
from app.async_utils import run_blocking
from app.config import settings
from app.image_utils import encode_image, postprocess_banner
from app.prompting import build_prompt
from app.schemas import (
    ApiBanner,
    ApiResponse,
    BannerVersion,
    BannerVersionsResponse,
    EditImageRequest,
    EditImageResponse,
    GenerateBannerRequest,
    GenerateBannerResponse,
    GenerateBannerWithTextRequest,
    GenerateBannerWithTextResponse,
    GeneratedBanner,
    GeneratedBannerWithText,
    ListBannersResponse,
    RectResponse,
    TextPlacementInfo,
    TextPlacementScores,
    TimingInfo,
)
from app.storage import BannerCreate
from app.text_placement import TextPlacementRequest

router = APIRouter(prefix="/api/v1/banners", tags=["banners"])
logger = logging.getLogger("backend")


def _decode_reference_image(payload: str | None) -> Image.Image | None:
    """Decode optional base64 payload into a PIL Image."""
    if not payload:
        return None
    return decode_reference_image(payload)


def _render_text_overlay(
    image: Image.Image,
    placement_request: TextPlacementRequest,
    out_width: int,
    out_height: int,
) -> tuple[Image.Image, Any]:
    """Run text placement pipeline and return the rendered image and placement result."""
    processed = postprocess_banner(image, out_width, out_height)
    placement_result = services.text_placement_pipeline.process(processed, placement_request)

    if placement_result.success:
        import cv2
        from PIL import Image as PILImage

        rgb_image = cv2.cvtColor(placement_result.image, cv2.COLOR_BGR2RGB)
        final_image = PILImage.fromarray(rgb_image)
    else:
        logger.warning("Text placement failed: %s", placement_result.error)
        final_image = processed

    return final_image, placement_result


@router.post("/generate", response_model=ApiResponse[GenerateBannerResponse])
async def generate_banners(request: GenerateBannerRequest) -> dict:
    """Generate banner images without text placement."""
    if request.variants_count > settings.max_variants:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"variants_count exceeds max ({settings.max_variants})",
        )

    out_width = request.width or settings.default_width
    out_height = request.height or settings.default_height
    prompt = build_prompt(request.prompt, request.style, request.language)

    try:
        reference_image = await run_blocking(_decode_reference_image, request.reference_image_base64)
    except Exception as exc:
        logger.warning("Failed to decode reference image: %s", exc)
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid reference image data",
        ) from exc

    start = time.perf_counter()
    try:
        images = await services.gpu_runner.run(
            services.model_orchestrator.generate_with_klein,
            prompt,
            request.variants_count,
            reference_image=reference_image,
        )
    except RuntimeError as exc:
        logger.exception("Generation failed")
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail=str(exc)) from exc

    banners: list[GeneratedBanner] = []
    records: list[BannerCreate] = []

    file_ext = "jpg" if settings.image_format.lower() in ("jpg", "jpeg") else "png"
    content_type = "image/jpeg" if file_ext == "jpg" else "image/png"

    for image in images:
        banner_id = uuid.uuid4().hex

        processed = await run_blocking(postprocess_banner, image, out_width, out_height)
        payload = await run_blocking(encode_image, processed, settings.image_format, settings.jpeg_quality)
        key = services.object_store.build_key(banner_id, file_ext)
        try:
            stored = await services.object_store.upload(key, payload, content_type)
        except Exception as exc:
            logger.exception("Object storage upload failed")
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="Object storage unavailable",
            ) from exc
        text = make_display_text(request.prompt)

        record = BannerCreate(
            id=banner_id,
            image_key=stored.key,
            image_url=stored.url,
            text=text,
            style=request.style,
            language=request.language,
            prompt=request.prompt,
            created_at=datetime.now(UTC),
        )
        records.append(record)

        banners.append(
            GeneratedBanner(
                id=banner_id,
                image_url=stored.url,
                text=text,
                style=request.style,
                language=request.language,
            )
        )

    if records:
        async with services.async_session() as session:
            await services.store.add_many(session, records)

    duration = time.perf_counter() - start
    response = GenerateBannerResponse(
        banners=banners,
        total_generated=len(banners),
        generation_time=duration,
    )
    return api_response(response)


@router.post("/generate-with-text", response_model=ApiResponse[GenerateBannerWithTextResponse])
async def generate_banners_with_text(request: GenerateBannerWithTextRequest) -> dict:
    """Generate banners with intelligent text placement."""
    import base64
    from io import BytesIO

    if request.variants_count > settings.max_variants:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"variants_count exceeds max ({settings.max_variants})",
        )

    out_width = request.width or settings.default_width
    out_height = request.height or settings.default_height
    prompt = build_prompt(request.prompt, request.style, request.language)

    reference_image = None
    if request.reference_image_base64:
        try:
            image_data = base64.b64decode(request.reference_image_base64)
            reference_image = Image.open(BytesIO(image_data)).convert("RGB")
        except Exception as exc:
            logger.warning("Failed to decode reference image: %s", exc)
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid reference image data",
            ) from exc

    start = time.perf_counter()
    try:
        images = await services.gpu_runner.run(
            services.model_orchestrator.generate_with_klein,
            prompt,
            request.variants_count,
            reference_image=reference_image,
        )
    except RuntimeError as exc:
        logger.exception("Generation failed")
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail=str(exc)) from exc

    banners: list[GeneratedBannerWithText] = []
    records: list[BannerCreate] = []
    last_timing = None

    file_ext = "jpg" if settings.image_format.lower() in ("jpg", "jpeg") else "png"
    content_type = "image/jpeg" if file_ext == "jpg" else "image/png"

    text_style = convert_text_style(request.text_style)
    safe_area = convert_safe_area(request.safe_area)

    for image in images:
        banner_id = uuid.uuid4().hex

        placement_request = TextPlacementRequest(
            text=request.text,
            language=request.language,
            style=text_style,
            safe_area=safe_area,
            use_segmentation=request.use_segmentation,
        )

        final_image, placement_result = await run_blocking(
            _render_text_overlay,
            image,
            placement_request,
            out_width,
            out_height,
        )
        last_timing = placement_result.timing

        payload = await run_blocking(encode_image, final_image, settings.image_format, settings.jpeg_quality)
        key = services.object_store.build_key(banner_id, file_ext)

        try:
            stored = await services.object_store.upload(key, payload, content_type)
        except Exception as exc:
            logger.exception("Object storage upload failed")
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="Object storage unavailable",
            ) from exc

        placement_info = TextPlacementInfo(
            rect=RectResponse(
                x=placement_result.rect.x,
                y=placement_result.rect.y,
                width=placement_result.rect.width,
                height=placement_result.rect.height,
            ),
            lines=placement_result.lines,
            scores=TextPlacementScores(
                total_score=placement_result.candidate.score,
                overlap_penalty=placement_result.candidate.overlap_penalty,
                saliency_penalty=placement_result.candidate.saliency_penalty,
                busyness_penalty=placement_result.candidate.busyness_penalty,
                edge_penalty=placement_result.candidate.edge_penalty,
                position_name=placement_result.candidate.position_name,
            ),
        )

        record = BannerCreate(
            id=banner_id,
            image_key=stored.key,
            image_url=stored.url,
            text=request.text,
            style=request.style,
            language=request.language,
            prompt=request.prompt,
            created_at=datetime.now(UTC),
        )
        records.append(record)

        banners.append(
            GeneratedBannerWithText(
                id=banner_id,
                image_url=stored.url,
                text=request.text,
                style=request.style,
                language=request.language,
                placement=placement_info,
            )
        )

    if records:
        async with services.async_session() as session:
            await services.store.add_many(session, records)

    duration = time.perf_counter() - start

    timing_info = None
    if last_timing:
        timing_info = TimingInfo(
            decode_resize_ms=last_timing.decode_resize_ms,
            saliency_ms=last_timing.saliency_ms,
            segmentation_ms=last_timing.segmentation_ms,
            scoring_ms=last_timing.scoring_ms,
            render_ms=last_timing.render_ms,
            total_ms=last_timing.total_ms,
        )

    response = GenerateBannerWithTextResponse(
        banners=banners,
        total_generated=len(banners),
        generation_time=duration,
        timing=timing_info,
    )
    return api_response(response)


@router.get("", response_model=ApiResponse[ListBannersResponse])
async def list_banners(
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 20,
    style: str | None = None,
    language: str | None = None,
) -> dict:
    """List original banners with pagination and optional filters."""
    async with services.async_session() as session:
        records, total = await services.store.list(session, page, page_size, style, language, only_originals=True)
        banner_ids = [record.id for record in records]
        version_counts = await services.store.get_version_counts(session, banner_ids)

    banners = [
        ApiBanner(
            id=record.id,
            image_url=record.image_url,
            text=record.text,
            style=record.style,
            language=record.language,
            prompt=record.prompt,
            created_at=record.created_at,
            parent_id=record.parent_id,
            root_id=record.root_id,
            version_number=record.version_number,
            edit_prompt=record.edit_prompt,
            total_versions=version_counts.get(record.id, 1),
        )
        for record in records
    ]
    payload = ListBannersResponse(banners=banners, total=total, page=page, page_size=page_size)
    return api_response(payload)


@router.get("/{banner_id}", response_model=ApiResponse[ApiBanner])
async def get_banner(banner_id: str) -> dict:
    """Get a specific banner by ID."""
    async with services.async_session() as session:
        record = await services.store.get(session, banner_id)
        if not record:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Banner not found")
        root_id = record.root_id if record.root_id else record.id
        version_counts = await services.store.get_version_counts(session, [root_id])
        total_versions = version_counts.get(root_id, 1)

    banner = ApiBanner(
        id=record.id,
        image_url=record.image_url,
        text=record.text,
        style=record.style,
        language=record.language,
        prompt=record.prompt,
        created_at=record.created_at,
        parent_id=record.parent_id,
        root_id=record.root_id,
        version_number=record.version_number,
        edit_prompt=record.edit_prompt,
        total_versions=total_versions,
    )
    return api_response(banner)


@router.delete("/{banner_id}", response_model=ApiResponse[dict])
async def delete_banner(
    banner_id: str,
    scope: Annotated[str, Query()] = "auto",
) -> dict:
    """Delete a banner by ID and remove images from storage."""

    def collect_descendants(children_map: dict[str, list[str]], start_id: str) -> list[str]:
        stack = [start_id]
        collected: list[str] = []
        seen = {start_id}
        while stack:
            current = stack.pop()
            for child_id in children_map.get(current, []):
                if child_id in seen:
                    continue
                seen.add(child_id)
                collected.append(child_id)
                stack.append(child_id)
        return collected

    normalized_scope = scope.strip().lower()
    if normalized_scope not in {"auto", "single", "descendants", "chain"}:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid scope. Use auto, single, descendants, or chain.",
        )

    async with services.async_session() as session:
        record = await services.store.get(session, banner_id)
        if not record:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Banner not found")

        versions = await services.store.get_version_chain(session, banner_id)
        if not versions:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Banner not found")

        is_root = record.root_id is None
        if normalized_scope == "auto":
            normalized_scope = "chain" if is_root else "single"

        if is_root and normalized_scope in {"single", "descendants"}:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Cannot delete root banner without scope=chain.",
            )

        versions_by_id = {version.id: version for version in versions}
        children_by_parent: dict[str, list[str]] = {}
        for version in versions:
            if version.parent_id:
                children_by_parent.setdefault(version.parent_id, []).append(version.id)

        reparented_ids: list[str] = []
        if normalized_scope == "single":
            for child_id in children_by_parent.get(record.id, []):
                child = versions_by_id[child_id]
                child.parent_id = record.parent_id
                reparented_ids.append(child_id)

        if normalized_scope == "single":
            delete_ids = [record.id]
        elif normalized_scope == "descendants":
            descendants = collect_descendants(children_by_parent, record.id)
            delete_ids = [record.id, *descendants]
        else:
            delete_ids = [version.id for version in versions]

        deleted_records = [versions_by_id[banner] for banner in delete_ids if banner in versions_by_id]
        for banner in deleted_records:
            await session.delete(banner)

        await session.commit()

    storage_failed: list[dict[str, str]] = []
    for banner in deleted_records:
        try:
            await services.object_store.delete(banner.image_key)
        except Exception:
            logger.warning("Failed to delete image object: %s", banner.image_key)
            storage_failed.append({"id": banner.id, "image_key": banner.image_key})

    return api_response(
        {
            "deleted": True,
            "id": banner_id,
            "scope": normalized_scope,
            "deleted_count": len(deleted_records),
            "deleted_ids": [banner.id for banner in deleted_records],
            "reparented_ids": reparented_ids,
            "storage_failed": storage_failed,
        }
    )


@router.get("/{banner_id}/versions", response_model=ApiResponse[BannerVersionsResponse])
async def get_banner_versions(banner_id: str) -> dict:
    """Get all versions in a banner's version chain."""
    async with services.async_session() as session:
        versions = await services.store.get_version_chain(session, banner_id)

    if not versions:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Banner not found")

    root_banner = next((version for version in versions if version.root_id is None), versions[-1])
    root_id = root_banner.id

    version_list = [
        BannerVersion(
            id=version.id,
            image_url=version.image_url,
            version_number=version.version_number,
            edit_prompt=version.edit_prompt,
            parent_id=version.parent_id,
            created_at=version.created_at,
            is_current=(version.id == banner_id),
        )
        for version in versions
    ]

    response = BannerVersionsResponse(
        root_id=root_id,
        current_id=banner_id,
        total_versions=len(versions),
        versions=version_list,
    )
    return api_response(response)


@router.post("/edit", response_model=ApiResponse[EditImageResponse])
async def edit_banner(request: EditImageRequest) -> dict:
    """Edit a banner image using AI with a text prompt."""
    import base64
    from io import BytesIO

    if request.model not in ("klein", "qwen_edit"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Unknown model: {request.model}. Use 'klein' or 'qwen_edit'",
        )

    async with services.async_session() as session:
        original = await services.store.get(session, request.banner_id)

    if not original:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Banner not found")

    start = time.perf_counter()

    if request.reference_image_base64:
        try:
            image_data = base64.b64decode(request.reference_image_base64)
            input_image = Image.open(BytesIO(image_data)).convert("RGB")
        except Exception as exc:
            logger.warning("Failed to decode reference image: %s", exc)
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid reference image data",
            ) from exc
    else:
        try:
            image_bytes = await services.object_store.download(original.image_key)
        except Exception as exc:
            logger.exception("Failed to download original image from storage")
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="Failed to download original image",
            ) from exc

        input_image = Image.open(BytesIO(image_bytes)).convert("RGB")

    try:
        if request.model == "qwen_edit":
            edited_image = await services.gpu_runner.run(services.model_orchestrator.edit_with_qwen, input_image, request.prompt)
        else:
            full_prompt = build_prompt(request.prompt, original.style, original.language)
            images = await services.gpu_runner.run(
                services.model_orchestrator.generate_with_klein,
                full_prompt,
                variants=1,
                reference_image=input_image,
            )
            edited_image = images[0]
    except RuntimeError as exc:
        logger.exception("Image edit failed")
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail=str(exc)) from exc

    banner_id = uuid.uuid4().hex
    payload = await run_blocking(encode_image, edited_image, "png", 90)
    key = services.object_store.build_key(banner_id, "png")

    try:
        stored = await services.object_store.upload(key, payload, "image/png")
    except Exception as exc:
        logger.exception("Object storage upload failed")
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Object storage unavailable",
        ) from exc

    root_id = original.root_id if original.root_id else original.id

    async with services.async_session() as session:
        version_number = await services.store.get_next_version_number(session, root_id)

    record = BannerCreate(
        id=banner_id,
        image_key=stored.key,
        image_url=stored.url,
        text=f"Edited: {request.prompt[:100]}",
        style=original.style,
        language=original.language,
        prompt=original.prompt,
        created_at=datetime.now(UTC),
        parent_id=request.banner_id,
        root_id=root_id,
        version_number=version_number,
        edit_prompt=request.prompt,
    )

    async with services.async_session() as session:
        await services.store.add_many(session, [record])

    duration = time.perf_counter() - start

    response_data = EditImageResponse(
        id=banner_id,
        image_url=stored.url,
        original_id=request.banner_id,
        prompt=request.prompt,
        model=request.model,
        edit_time=duration,
        version_number=version_number,
        root_id=root_id,
        parent_id=request.banner_id,
    )
    return api_response(response_data)
