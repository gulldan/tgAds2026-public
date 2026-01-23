#!/usr/bin/env python3
"""Run the beer beach scenario through the API (frontend-style flow).

Run with:
  MODEL_CACHE_DIR=../models PYTHONPATH=. uv run python scripts/test_beer_beach_api.py
"""

from __future__ import annotations

import base64
import json
import os
import time
import urllib.error
import urllib.request
from io import BytesIO
from pathlib import Path

from PIL import Image


def resize_for_grid(image: Image.Image, size: tuple[int, int]) -> Image.Image:
    return image.resize(size, resample=Image.LANCZOS)


def build_grid(
    images: list[Image.Image],
    size: tuple[int, int],
    grid: tuple[int, int],
    *,
    background: tuple[int, int, int] = (20, 20, 20),
    padding: int = 12,
) -> Image.Image:
    cols, rows = grid
    cell_w, cell_h = size
    width = cols * cell_w + max(0, cols - 1) * padding
    height = rows * cell_h + max(0, rows - 1) * padding
    canvas = Image.new("RGB", (width, height), color=background)
    for index, image in enumerate(images):
        if index >= cols * rows:
            break
        x = (index % cols) * (cell_w + padding)
        y = (index // cols) * (cell_h + padding)
        canvas.paste(resize_for_grid(image, size), (x, y))
    return canvas


def main() -> None:
    root = Path(__file__).resolve().parents[1]
    output_dir = root / "test_results"
    output_dir.mkdir(exist_ok=True)

    api_base_url = os.environ.get("API_BASE_URL", "").strip().rstrip("/")
    use_remote = bool(api_base_url)
    output_prefix = "beer_beach_live" if use_remote else "beer_beach_api"

    def load_image_from_url(url: str) -> Image.Image:
        if url.startswith("file://"):
            path = Path(url.replace("file://", ""))
            return Image.open(path).convert("RGB")
        with urllib.request.urlopen(url) as response:
            payload = response.read()
        return Image.open(BytesIO(payload)).convert("RGB")

    client = None
    if use_remote:

        def http_post_json(path: str, payload: dict) -> dict:
            url = f"{api_base_url}{path}"
            body = json.dumps(payload).encode("utf-8")
            request = urllib.request.Request(
                url,
                data=body,
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            with urllib.request.urlopen(request) as response:
                content = response.read()
                return json.loads(content.decode("utf-8"))

        def http_get_json(path: str) -> dict:
            url = f"{api_base_url}{path}"
            with urllib.request.urlopen(url) as response:
                content = response.read()
                return json.loads(content.decode("utf-8"))

        start = time.time()
        while True:
            try:
                health = http_get_json("/api/health")
                if health.get("data", {}).get("status") == "healthy":
                    break
            except urllib.error.URLError:
                pass
            if time.time() - start > 60:
                raise SystemExit("Backend API is not healthy after 60s.")
            time.sleep(1)

        def post_json(path: str, payload: dict) -> dict:
            return http_post_json(path, payload)

        def finalize() -> None:
            try:
                http_post_json("/api/v1/models/unload", {})
            except urllib.error.URLError:
                return
    else:
        from dataclasses import dataclass

        import app.main as main_app
        from app import services
        from app.config import settings
        from app.object_store import StoredObject
        from app.storage import BannerCreate

        store_root = output_dir / "api_store"

        class LocalObjectStore:
            def __init__(self, root_dir: Path, prefix: str) -> None:
                self._root_dir = root_dir
                self._prefix = prefix.strip("/")
                self._root_dir.mkdir(parents=True, exist_ok=True)

            async def ensure_bucket(self) -> None:
                return

            def build_key(self, banner_id: str, extension: str) -> str:
                if self._prefix:
                    return f"{self._prefix}/{banner_id}.{extension}"
                return f"{banner_id}.{extension}"

            def public_url(self, key: str) -> str:
                path = self._root_dir / key
                return f"file://{path}"

            async def upload(self, key: str, payload: bytes, content_type: str) -> StoredObject:
                path = self._root_dir / key
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(payload)
                return StoredObject(key=key, url=self.public_url(key))

            async def delete(self, key: str) -> None:
                path = self._root_dir / key
                if path.exists():
                    path.unlink()

            async def download(self, key: str) -> bytes:
                path = self._root_dir / key
                return path.read_bytes()

        @dataclass
        class InMemoryBanner:
            id: str
            image_key: str
            image_url: str
            text: str
            style: str
            language: str
            prompt: str
            created_at: object
            parent_id: str | None = None
            root_id: str | None = None
            version_number: int = 1
            edit_prompt: str | None = None

        class InMemoryBannerStore:
            def __init__(self) -> None:
                self._records: dict[str, InMemoryBanner] = {}

            async def add_many(self, session: object, records: list[BannerCreate]) -> None:
                for record in records:
                    self._records[record.id] = InMemoryBanner(**record.__dict__)

            async def get(self, session: object, banner_id: str) -> InMemoryBanner | None:
                return self._records.get(banner_id)

            async def get_next_version_number(self, session: object, root_id: str) -> int:
                max_version = 1
                for record in self._records.values():
                    if record.id == root_id or record.root_id == root_id:
                        max_version = max(max_version, record.version_number)
                return max_version + 1

        class DummySession:
            async def __aenter__(self) -> DummySession:
                return self

            async def __aexit__(self, exc_type, exc, traceback) -> bool:
                return False

        class DummySessionFactory:
            def __call__(self) -> DummySession:
                return DummySession()

        async def noop_init_db() -> None:
            return

        services.object_store = LocalObjectStore(store_root, settings.s3_prefix)
        services.store = InMemoryBannerStore()
        services.async_session = DummySessionFactory()
        services.init_db = noop_init_db

        from fastapi.testclient import TestClient

        client = TestClient(main_app.app)

        def post_json(path: str, payload: dict) -> dict:
            response = client.post(path, json=payload)
            response.raise_for_status()
            return response.json()

        def finalize() -> None:
            services.model_orchestrator.unload_all()

    reference_path = root / "pivo.jpeg"
    if not reference_path.exists():
        raise SystemExit("Missing reference image: backend/pivo.jpeg")

    reference_b64 = base64.b64encode(reference_path.read_bytes()).decode("ascii")

    language = "en"

    scene_variants = [
        (
            "sunny",
            "vibrant",
            "A realistic beer bottle placed naturally on a sunny beach, "
            "sand texture, ocean waves, warm daylight, keep the bottle shape and proportions from the reference image.",
        ),
        (
            "sunset",
            "elegant",
            "A realistic beer bottle on a calm beach at sunset, golden hour light, "
            "soft long shadows, keep the bottle shape and proportions from the reference image.",
        ),
        (
            "tropical",
            "retro",
            "A realistic beer bottle on a tropical beach with palm leaves and turquoise water, "
            "bright daylight, keep the bottle shape and proportions from the reference image.",
        ),
    ]

    brand_edits = [
        (
            "brand_a",
            "Change the beer label to a different brand named 'Amber Wave Lager' with a red and gold color scheme, "
            "keep the bottle and beach scene unchanged.",
        ),
        (
            "brand_b",
            "Change the beer label to a different brand named 'Polar Coast Pils' with a blue and silver color scheme, "
            "keep the bottle and beach scene unchanged.",
        ),
    ]

    log_lines = [
        f"reference_path={reference_path}",
        f"language={language}",
        f"mode={'remote' if use_remote else 'in_process'}",
        f"api_base_url={api_base_url or 'testclient'}",
    ]

    generated_images: list[Image.Image] = []
    edited_by_brand: dict[str, list[Image.Image]] = {brand_id: [] for brand_id, _ in brand_edits}

    def run_requests() -> None:
        for scene_id, style, prompt_text in scene_variants:
            payload = {
                "prompt": prompt_text,
                "style": style,
                "language": language,
                "variants_count": 1,
                "reference_image_base64": reference_b64,
            }
            start = time.perf_counter()
            response = post_json("/api/v1/banners/generate", payload)
            elapsed_generate = time.perf_counter() - start

            data = response["data"]
            banner = data["banners"][0]
            generated_url = banner["image_url"]
            generated = load_image_from_url(generated_url)

            generated_name = output_dir / f"{output_prefix}_{scene_id}_generated.png"
            generated.save(generated_name, format="PNG", quality=90)

            log_lines.append(f"scene_{scene_id}_style={style}")
            log_lines.append(f"scene_{scene_id}_prompt={prompt_text}")
            log_lines.append(f"scene_{scene_id}_generated_path={generated_name}")
            log_lines.append(f"scene_{scene_id}_elapsed_generate_sec={elapsed_generate:.2f}")

            generated_images.append(generated)

            for brand_id, edit_prompt in brand_edits:
                edit_payload = {
                    "banner_id": banner["id"],
                    "prompt": edit_prompt,
                    "model": "qwen_edit",
                }
                start = time.perf_counter()
                edit_response = post_json("/api/v1/banners/edit", edit_payload)
                elapsed_edit = time.perf_counter() - start

                edit_data = edit_response["data"]
                edited_url = edit_data["image_url"]
                edited = load_image_from_url(edited_url)

                edited_name = output_dir / f"{output_prefix}_{scene_id}_edited_{brand_id}.png"
                edited.save(edited_name, format="PNG", quality=90)

                edited_by_brand[brand_id].append(edited)
                log_lines.append(f"scene_{scene_id}_edit_{brand_id}_prompt={edit_prompt}")
                log_lines.append(f"scene_{scene_id}_edit_{brand_id}_path={edited_name}")
                log_lines.append(f"scene_{scene_id}_edit_{brand_id}_elapsed_sec={elapsed_edit:.2f}")

    if client:
        with client:
            run_requests()
    else:
        run_requests()
    finalize()

    grid_size = (640, 360)
    grid_cols = 1 + len(brand_edits)
    grid_rows = len(scene_variants)
    collage_images: list[Image.Image] = []
    for index, generated in enumerate(generated_images):
        collage_images.append(generated)
        for brand_id, _ in brand_edits:
            collage_images.append(edited_by_brand[brand_id][index])

    collage = build_grid(collage_images, size=grid_size, grid=(grid_cols, grid_rows))
    collage_path = output_dir / f"{output_prefix}_collage.png"
    collage.save(collage_path, format="PNG", quality=90)
    log_lines.append(f"collage_path={collage_path}")

    log_path = output_dir / f"{output_prefix}_run.log"
    log_path.write_text("\n".join(log_lines) + "\n", encoding="utf-8")

    print("Saved outputs:")
    print(collage_path)
    print(log_path)


if __name__ == "__main__":
    main()
