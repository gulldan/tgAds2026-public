from __future__ import annotations

import base64
from contextlib import asynccontextmanager
from io import BytesIO
from pathlib import Path
from types import SimpleNamespace

import pytest
from PIL import Image

import app.api.routes.banners as banners_routes
import app.services as services
from app.schemas import EditImageRequest, GenerateBannerRequest, GenerateBannerWithTextRequest


def _reference_from_repo_image(filename: str) -> tuple[Image.Image, str]:
    root = Path(__file__).resolve().parents[1]
    path = root / filename
    if not path.exists():
        msg = f"Reference image not found: {path}"
        raise FileNotFoundError(msg)
    payload = path.read_bytes()
    image = Image.open(BytesIO(payload)).convert("RGB")
    data_url = f"data:image/{path.suffix.lstrip('.').lower()};base64,{base64.b64encode(payload).decode('ascii')}"
    return image, data_url.split(",", 1)[1]


@pytest.mark.anyio
async def test_generate_passes_reference_image(monkeypatch: pytest.MonkeyPatch) -> None:
    source_image, image_base64 = _reference_from_repo_image("test_output_with_text.png")
    captured: dict[str, Image.Image | None] = {"reference_image": None}

    def fake_generate_with_klein(prompt: str, variants: int, reference_image: Image.Image | None = None):
        captured["reference_image"] = reference_image
        return [Image.new("RGB", (64, 64), color="red")]

    async def fake_upload(key: str, payload: bytes, content_type: str):
        return SimpleNamespace(key=key, url=f"https://example.com/{key}")

    async def fake_add_many(_session, _records):
        return None

    @asynccontextmanager
    async def fake_session():
        yield object()

    monkeypatch.setattr(services.model_orchestrator, "generate_with_klein", fake_generate_with_klein)
    monkeypatch.setattr(services.object_store, "upload", fake_upload)
    monkeypatch.setattr(services.object_store, "build_key", lambda banner_id, ext: f"{banner_id}.{ext}")
    monkeypatch.setattr(services.store, "add_many", fake_add_many)
    monkeypatch.setattr(services, "async_session", fake_session)

    request = GenerateBannerRequest(
        prompt="Test prompt",
        style="minimalist",
        language="ru",
        variants_count=1,
        reference_image_base64=image_base64,
    )

    await banners_routes.generate_banners(request)

    reference_image = captured["reference_image"]
    assert reference_image is not None
    assert reference_image.size == source_image.size
    assert reference_image.mode == "RGB"


@pytest.mark.anyio
async def test_generate_with_text_passes_reference_image(monkeypatch: pytest.MonkeyPatch) -> None:
    source_image, image_base64 = _reference_from_repo_image("test_output_with_text.png")
    captured: dict[str, Image.Image | None] = {"reference_image": None}

    def fake_generate_with_klein(prompt: str, variants: int, reference_image: Image.Image | None = None):
        captured["reference_image"] = reference_image
        return [Image.new("RGB", (64, 64), color="red")]

    def fake_process(_image, request):
        return SimpleNamespace(
            success=False,
            rect=SimpleNamespace(x=0, y=0, width=10, height=10),
            lines=["Test"],
            candidate=SimpleNamespace(
                score=0.0,
                overlap_penalty=0.0,
                saliency_penalty=0.0,
                busyness_penalty=0.0,
                edge_penalty=0.0,
                position_name="top_left",
            ),
            timing=None,
            image=None,
            error=None,
            text=request.text,
        )

    async def fake_upload(key: str, payload: bytes, content_type: str):
        return SimpleNamespace(key=key, url=f"https://example.com/{key}")

    async def fake_add_many(_session, _records):
        return None

    @asynccontextmanager
    async def fake_session():
        yield object()

    monkeypatch.setattr(services.model_orchestrator, "generate_with_klein", fake_generate_with_klein)
    monkeypatch.setattr(services, "text_placement_pipeline", SimpleNamespace(process=fake_process))
    monkeypatch.setattr(services.object_store, "upload", fake_upload)
    monkeypatch.setattr(services.object_store, "build_key", lambda banner_id, ext: f"{banner_id}.{ext}")
    monkeypatch.setattr(services.store, "add_many", fake_add_many)
    monkeypatch.setattr(services, "async_session", fake_session)

    request = GenerateBannerWithTextRequest(
        prompt="Test prompt",
        text="Text",
        style="minimalist",
        language="ru",
        variants_count=1,
        reference_image_base64=image_base64,
    )

    await banners_routes.generate_banners_with_text(request)

    reference_image = captured["reference_image"]
    assert reference_image is not None
    assert reference_image.size == source_image.size
    assert reference_image.mode == "RGB"


@pytest.mark.anyio
async def test_edit_uses_reference_image_without_download(monkeypatch: pytest.MonkeyPatch) -> None:
    source_image, image_base64 = _reference_from_repo_image("test_output_with_text.png")
    captured: dict[str, Image.Image | None] = {"input_image": None}

    original = SimpleNamespace(
        id="orig-id",
        image_key="orig.png",
        style="minimalist",
        language="ru",
        prompt="Prompt",
        root_id=None,
    )

    async def fake_get(_session, _banner_id: str):
        return original

    async def fake_get_next_version_number(_session, _root_id: str):
        return 2

    async def fake_add_many(_session, _records):
        return None

    async def fake_upload(key: str, payload: bytes, content_type: str):
        return SimpleNamespace(key=key, url=f"https://example.com/{key}")

    async def fake_download(_key: str):
        raise AssertionError("download should not be called when reference image is provided")

    def fake_edit_with_qwen(image: Image.Image, _prompt: str):
        captured["input_image"] = image
        return Image.new("RGB", image.size, color="purple")

    @asynccontextmanager
    async def fake_session():
        yield object()

    monkeypatch.setattr(services.store, "get", fake_get)
    monkeypatch.setattr(services.store, "get_next_version_number", fake_get_next_version_number)
    monkeypatch.setattr(services.store, "add_many", fake_add_many)
    monkeypatch.setattr(services.object_store, "upload", fake_upload)
    monkeypatch.setattr(services.object_store, "download", fake_download)
    monkeypatch.setattr(services.object_store, "build_key", lambda banner_id, ext: f"{banner_id}.{ext}")
    monkeypatch.setattr(services.model_orchestrator, "edit_with_qwen", fake_edit_with_qwen)
    monkeypatch.setattr(services, "async_session", fake_session)

    request = EditImageRequest(
        banner_id="orig-id",
        prompt="Add sunset",
        model="qwen_edit",
        reference_image_base64=image_base64,
    )

    await banners_routes.edit_banner(request)

    input_image = captured["input_image"]
    assert input_image is not None
    assert input_image.size == source_image.size
    assert input_image.mode == "RGB"
