#!/usr/bin/env python3
"""Generate reference-based outputs for generate, generate-with-text, and edit.

Run with:
  MODEL_CACHE_DIR=../models PYTHONPATH=. uv run python scripts/test_reference_variants.py
"""

from __future__ import annotations

import base64
import time
from io import BytesIO
from pathlib import Path

import numpy as np
from PIL import Image

from app.config import settings
from app.image_utils import postprocess_banner, save_image
from app.model_orchestrator import model_orchestrator
from app.prompting import build_prompt
from app.text_placement.pipeline import PipelineConfig, TextPlacementPipeline, TextPlacementRequest


def overlay_image(
    base: Image.Image,
    overlay: Image.Image,
    *,
    scale: float = 0.25,
    margin: float = 0.04,
    opacity: float = 0.95,
) -> Image.Image:
    base_rgba = base.convert("RGBA")
    overlay_rgba = overlay.convert("RGBA")
    target_width = max(1, int(base_rgba.width * scale))
    scale_factor = target_width / overlay_rgba.width
    target_height = max(1, int(overlay_rgba.height * scale_factor))
    overlay_resized = overlay_rgba.resize((target_width, target_height), resample=Image.LANCZOS)
    if opacity < 1.0:
        alpha = overlay_resized.split()[-1]
        alpha = alpha.point(lambda value: int(value * opacity))
        overlay_resized.putalpha(alpha)

    margin_x = int(base_rgba.width * margin)
    margin_y = int(base_rgba.height * margin)
    x = base_rgba.width - overlay_resized.width - margin_x
    y = base_rgba.height - overlay_resized.height - margin_y
    x = max(0, x)
    y = max(0, y)
    base_rgba.alpha_composite(overlay_resized, (x, y))
    return base_rgba.convert("RGB")


def create_brand_variant(image: Image.Image) -> Image.Image:
    rgb = image.convert("RGB")
    hsv = rgb.convert("HSV")
    arr = np.array(hsv, dtype=np.uint8)
    arr[..., 0] = (arr[..., 0].astype(int) + 45) % 255
    return Image.fromarray(arr, mode="HSV").convert("RGB")


def load_reference_image(path: Path) -> Image.Image:
    payload = path.read_bytes()
    data_url = f"data:image/{path.suffix.lstrip('.').lower()};base64,{base64.b64encode(payload).decode('ascii')}"
    base64_payload = data_url.split(",", 1)[1]
    return Image.open(BytesIO(base64.b64decode(base64_payload))).convert("RGB")


def resize_for_grid(image: Image.Image, size: tuple[int, int]) -> Image.Image:
    return image.resize(size, resample=Image.LANCZOS)


def build_grid(images: list[Image.Image], size: tuple[int, int], grid: tuple[int, int]) -> Image.Image:
    cols, rows = grid
    cell_w, cell_h = size
    canvas = Image.new("RGB", (cols * cell_w, rows * cell_h), color=(20, 20, 20))
    for index, image in enumerate(images):
        if index >= cols * rows:
            break
        x = (index % cols) * cell_w
        y = (index // cols) * cell_h
        canvas.paste(resize_for_grid(image, size), (x, y))
    return canvas


def mse(a: Image.Image, b: Image.Image) -> float:
    target_size = (256, 144)
    arr_a = np.asarray(a.resize(target_size), dtype=np.float32)
    arr_b = np.asarray(b.resize(target_size), dtype=np.float32)
    return float(np.mean((arr_a - arr_b) ** 2))


def avg_rgb(image: Image.Image) -> tuple[float, float, float]:
    arr = np.asarray(image, dtype=np.float32)
    return tuple(np.mean(arr.reshape(-1, 3), axis=0).tolist())


def main() -> None:
    root = Path(__file__).resolve().parents[1]
    output_dir = root / "test_results"
    output_dir.mkdir(exist_ok=True)

    reference_candidates = [
        root / "test_output_original.png",
        root / "test_output.png",
        root / "test_output_with_text.png",
        root / "test.png",
    ]
    reference_path = next((path for path in reference_candidates if path.exists()), None)
    if not reference_path:
        raise SystemExit("No reference image found in backend root.")

    reference_image = load_reference_image(reference_path)
    save_image(reference_image, output_dir / "reference_input.png", "png", 90)

    brand_primary_path = root / "pivo.jpeg"
    if not brand_primary_path.exists():
        raise SystemExit("Missing brand image: backend/pivo.jpeg")
    brand_primary = Image.open(brand_primary_path).convert("RGB")
    brand_secondary = create_brand_variant(brand_primary)
    save_image(brand_primary, output_dir / "brand_primary.png", "png", 90)
    save_image(brand_secondary, output_dir / "brand_secondary.png", "png", 90)

    style = "modern"
    language = "en"
    prompt_text = "Minimalist tech banner, match layout and palette from the reference image."
    prompt_text_edit = "Add warm highlights, keep the main layout from the reference image."
    prompt = build_prompt(prompt_text, style, language)

    out_width = settings.default_width
    out_height = settings.default_height

    log_lines: list[str] = []
    log_lines.append(f"reference_path={reference_path}")
    log_lines.append(f"reference_size={reference_image.size}")
    log_lines.append(f"output_size={out_width}x{out_height}")
    log_lines.append(f"style={style}")
    log_lines.append(f"language={language}")
    log_lines.append(f"prompt_text={prompt_text}")
    log_lines.append(f"prompt_text_edit={prompt_text_edit}")
    log_lines.append(f"brand_primary_path={brand_primary_path}")
    log_lines.append("brand_secondary_path=generated_variant")

    start = time.time()
    generated = model_orchestrator.generate_with_klein(
        prompt,
        variants=1,
        reference_image=reference_image,
    )[0]
    generated = postprocess_banner(generated, out_width, out_height)
    elapsed_generate = time.time() - start
    generated_path = output_dir / "generated_with_ref.png"
    save_image(generated, generated_path, "png", 90)

    pipeline = TextPlacementPipeline(PipelineConfig(use_mobilesam=True, enable_benchmark=False))
    start = time.time()
    text_image, placement = pipeline.process_pil(
        generated,
        TextPlacementRequest(text="Reference test", language=language, use_segmentation=True),
    )
    elapsed_text = time.time() - start
    text_path = output_dir / "generated_with_ref_text.png"
    save_image(text_image, text_path, "png", 90)

    start = time.time()
    edited = model_orchestrator.edit_with_qwen(reference_image, prompt_text_edit)
    elapsed_edit = time.time() - start
    edited_path = output_dir / "edited_with_ref.png"
    save_image(edited, edited_path, "png", 90)

    brand_primary_generated = overlay_image(generated, brand_primary)
    brand_primary_edited = overlay_image(edited, brand_primary)
    brand_secondary_generated = overlay_image(generated, brand_secondary)
    brand_secondary_edited = overlay_image(edited, brand_secondary)

    brand_primary_generated_path = output_dir / "generated_with_ref_brand_primary.png"
    brand_primary_edited_path = output_dir / "edited_with_ref_brand_primary.png"
    brand_secondary_generated_path = output_dir / "generated_with_ref_brand_secondary.png"
    brand_secondary_edited_path = output_dir / "edited_with_ref_brand_secondary.png"

    save_image(brand_primary_generated, brand_primary_generated_path, "png", 90)
    save_image(brand_primary_edited, brand_primary_edited_path, "png", 90)
    save_image(brand_secondary_generated, brand_secondary_generated_path, "png", 90)
    save_image(brand_secondary_edited, brand_secondary_edited_path, "png", 90)

    grid = build_grid(
        [reference_image, generated, text_image, edited],
        size=(640, 360),
        grid=(2, 2),
    )
    grid_path = output_dir / "comparison_grid.png"
    save_image(grid, grid_path, "png", 90)

    grid_brand_primary = build_grid(
        [reference_image, brand_primary_generated, text_image, brand_primary_edited],
        size=(640, 360),
        grid=(2, 2),
    )
    grid_brand_secondary = build_grid(
        [reference_image, brand_secondary_generated, text_image, brand_secondary_edited],
        size=(640, 360),
        grid=(2, 2),
    )
    grid_brand_primary_path = output_dir / "comparison_grid_brand_primary.png"
    grid_brand_secondary_path = output_dir / "comparison_grid_brand_secondary.png"
    save_image(grid_brand_primary, grid_brand_primary_path, "png", 90)
    save_image(grid_brand_secondary, grid_brand_secondary_path, "png", 90)

    log_lines.append(f"generated_path={generated_path}")
    log_lines.append(f"generated_with_text_path={text_path}")
    log_lines.append(f"edited_path={edited_path}")
    log_lines.append(f"comparison_grid_path={grid_path}")
    log_lines.append(f"generated_brand_primary_path={brand_primary_generated_path}")
    log_lines.append(f"edited_brand_primary_path={brand_primary_edited_path}")
    log_lines.append(f"generated_brand_secondary_path={brand_secondary_generated_path}")
    log_lines.append(f"edited_brand_secondary_path={brand_secondary_edited_path}")
    log_lines.append(f"comparison_grid_brand_primary_path={grid_brand_primary_path}")
    log_lines.append(f"comparison_grid_brand_secondary_path={grid_brand_secondary_path}")
    log_lines.append(f"elapsed_generate_sec={elapsed_generate:.2f}")
    log_lines.append(f"elapsed_text_overlay_sec={elapsed_text:.2f}")
    log_lines.append(f"elapsed_edit_sec={elapsed_edit:.2f}")
    log_lines.append(f"text_overlay_success={placement.success}")
    if placement.error:
        log_lines.append(f"text_overlay_error={placement.error}")

    log_lines.append(f"avg_rgb_reference={avg_rgb(reference_image)}")
    log_lines.append(f"avg_rgb_generated={avg_rgb(generated)}")
    log_lines.append(f"avg_rgb_text={avg_rgb(text_image)}")
    log_lines.append(f"avg_rgb_edited={avg_rgb(edited)}")
    log_lines.append(f"mse_reference_vs_generated={mse(reference_image, generated):.2f}")
    log_lines.append(f"mse_reference_vs_text={mse(reference_image, text_image):.2f}")
    log_lines.append(f"mse_reference_vs_edited={mse(reference_image, edited):.2f}")

    log_path = output_dir / "run.log"
    log_path.write_text("\n".join(log_lines) + "\n", encoding="utf-8")

    model_orchestrator.unload_all()

    print("Saved outputs:")
    print(generated_path)
    print(text_path)
    print(edited_path)
    print(grid_path)
    print(brand_primary_generated_path)
    print(brand_primary_edited_path)
    print(brand_secondary_generated_path)
    print(brand_secondary_edited_path)
    print(grid_brand_primary_path)
    print(grid_brand_secondary_path)
    print(log_path)


if __name__ == "__main__":
    main()
