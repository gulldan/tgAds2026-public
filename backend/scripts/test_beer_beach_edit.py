#!/usr/bin/env python3
"""Generate beach scenes with the beer reference, then edit brands with Qwen.

Run with:
  MODEL_CACHE_DIR=../models PYTHONPATH=. uv run python scripts/test_beer_beach_edit.py
"""

from __future__ import annotations

import time
from pathlib import Path

from PIL import Image

from app.config import settings
from app.image_utils import postprocess_banner, save_image
from app.model_orchestrator import model_orchestrator
from app.prompting import build_prompt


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

    reference_path = root / "pivo.jpeg"
    if not reference_path.exists():
        raise SystemExit("Missing reference image: backend/pivo.jpeg")

    reference_image = Image.open(reference_path).convert("RGB")
    save_image(reference_image, output_dir / "beer_reference.png", "png", 90)

    language = "en"
    out_width = settings.default_width
    out_height = settings.default_height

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
        f"reference_size={reference_image.size}",
        f"language={language}",
        f"output_size={out_width}x{out_height}",
    ]

    generated_images: list[Image.Image] = []
    edited_by_brand: dict[str, list[Image.Image]] = {brand_id: [] for brand_id, _ in brand_edits}

    for scene_id, style, prompt_text in scene_variants:
        prompt = build_prompt(prompt_text, style, language)
        start = time.time()
        generated = model_orchestrator.generate_with_klein(
            prompt,
            variants=1,
            reference_image=reference_image,
        )[0]
        generated = postprocess_banner(generated, out_width, out_height)
        elapsed_generate = time.time() - start
        generated_path = output_dir / f"beer_beach_{scene_id}_generated.png"
        save_image(generated, generated_path, "png", 90)

        log_lines.append(f"scene_{scene_id}_style={style}")
        log_lines.append(f"scene_{scene_id}_prompt={prompt_text}")
        log_lines.append(f"scene_{scene_id}_generated_path={generated_path}")
        log_lines.append(f"scene_{scene_id}_elapsed_generate_sec={elapsed_generate:.2f}")

        generated_images.append(generated)

        for brand_id, prompt_edit_text in brand_edits:
            start = time.time()
            edited = model_orchestrator.edit_with_qwen(generated, prompt_edit_text)
            elapsed_edit = time.time() - start
            edited_path = output_dir / f"beer_beach_{scene_id}_edited_{brand_id}.png"
            save_image(edited, edited_path, "png", 90)

            edited_by_brand[brand_id].append(edited)
            log_lines.append(f"scene_{scene_id}_edit_{brand_id}_prompt={prompt_edit_text}")
            log_lines.append(f"scene_{scene_id}_edit_{brand_id}_path={edited_path}")
            log_lines.append(f"scene_{scene_id}_edit_{brand_id}_elapsed_sec={elapsed_edit:.2f}")

    grid_size = (640, 360)
    grid_cols = 1 + len(brand_edits)
    grid_rows = len(scene_variants)
    collage_images: list[Image.Image] = []
    for index, generated in enumerate(generated_images):
        collage_images.append(generated)
        for brand_id, _ in brand_edits:
            collage_images.append(edited_by_brand[brand_id][index])

    collage = build_grid(collage_images, size=grid_size, grid=(grid_cols, grid_rows))
    collage_path = output_dir / "beer_beach_collage.png"
    save_image(collage, collage_path, "png", 90)
    log_lines.append(f"collage_path={collage_path}")

    log_path = output_dir / "beer_beach_variants.log"
    log_path.write_text("\n".join(log_lines) + "\n", encoding="utf-8")

    model_orchestrator.unload_all()

    print("Saved outputs:")
    print(collage_path)
    print(log_path)


if __name__ == "__main__":
    main()
