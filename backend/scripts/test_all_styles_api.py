#!/usr/bin/env python3
"""Run all styles through generate, generate-with-text, and edit cases via API.

Run with:
  API_BASE_URL=http://localhost:8000 MODEL_CACHE_DIR=../models PYTHONPATH=. uv run python scripts/test_all_styles_api.py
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

from PIL import Image, ImageDraw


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


def load_image_from_url(url: str) -> Image.Image:
    with urllib.request.urlopen(url) as response:
        payload = response.read()
    return Image.open(BytesIO(payload)).convert("RGB")


def encode_reference_image(image: Image.Image, *, fmt: str = "PNG") -> str:
    buffer = BytesIO()
    image.save(buffer, format=fmt)
    return base64.b64encode(buffer.getvalue()).decode("ascii")


def encode_reference_file(path: Path) -> str:
    return base64.b64encode(path.read_bytes()).decode("ascii")


def build_generation_reference(path: Path) -> Image.Image:
    width, height = 1024, 576
    base = Image.new("RGB", (width, height), color=(240, 240, 240))
    draw = ImageDraw.Draw(base)
    for y in range(height):
        tone = 210 + int(40 * (y / max(1, height - 1)))
        draw.line([(0, y), (width, y)], fill=(tone, tone + 5, tone + 10))

    overlay = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    for i, color in enumerate([(255, 94, 87, 90), (88, 204, 255, 80), (255, 205, 86, 80)]):
        offset = 120 + i * 260
        shape = Image.new("RGBA", (320, 200), color)
        overlay.paste(shape, (offset, 80 + i * 120))

    base = Image.alpha_composite(base.convert("RGBA"), overlay).convert("RGB")
    base.save(path, format="PNG", quality=90)
    return base


def main() -> None:
    root = Path(__file__).resolve().parents[1]
    output_dir = root / "test_results" / "styles"
    output_dir.mkdir(parents=True, exist_ok=True)

    api_base_url = os.environ.get("API_BASE_URL", "http://localhost:8000").strip().rstrip("/")
    language = "en"

    def http_get_json(path: str) -> dict:
        url = f"{api_base_url}{path}"
        with urllib.request.urlopen(url) as response:
            content = response.read()
            return json.loads(content.decode("utf-8"))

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

    styles_payload = http_get_json("/api/v1/styles")
    styles = [style["id"] for style in styles_payload.get("data", [])]
    if not styles:
        raise SystemExit("No styles returned from API.")

    generation_reference_path = output_dir / "generation_reference.png"
    if not generation_reference_path.exists():
        generation_reference = build_generation_reference(generation_reference_path)
    else:
        generation_reference = Image.open(generation_reference_path).convert("RGB")
    generation_reference_base64 = encode_reference_image(generation_reference, fmt="PNG")

    edit_reference_path = root / "pivo.jpeg"
    if not edit_reference_path.exists():
        raise SystemExit("Missing edit reference image: backend/pivo.jpeg")
    edit_reference_base64 = encode_reference_file(edit_reference_path)

    cases = {
        "minimalist": {
            "object": "matte steel insulated tumbler with a handle",
            "prompt": (
                "A matte steel insulated tumbler with a handle on a bright marble kitchen counter, "
                "soft morning daylight, clean negative space. Make the tumbler feel physically grounded "
                "with correct shadow and subtle reflections."
            ),
            "text": "Hydrate Quietly",
            "edit": (
                "Replace the tumbler with a clear glass water bottle that has a lime slice inside; "
                "keep lighting, background, and framing unchanged."
            ),
            "edit_ref": (
                "Change the beer label to a minimalist white label with black sans-serif text and a subtle "
                "silver foil detail; keep the bottle shape unchanged."
            ),
        },
        "bold": {
            "object": "chunky foam clogs with oversized charms",
            "prompt": (
                "Chunky foam clogs with oversized charms placed on a skatepark ramp, dramatic angle, "
                "high contrast lighting, energetic street vibe. Make the clogs look naturally planted "
                "with believable shadows and scuffs."
            ),
            "text": "Main Character Energy",
            "edit": (
                "Replace the clogs with flame-patterned chunky sneakers; keep the skatepark scene and camera angle the same."
            ),
            "edit_ref": (
                "Change the beer label to a loud graffiti-style design with neon splashes and a bold "
                "tagline; keep the bottle intact."
            ),
        },
        "elegant": {
            "object": "polished smart ring on a velvet jewelry box",
            "prompt": (
                "A polished smart ring resting on a deep velvet jewelry box, soft spotlight, premium "
                "reflections, elegant minimal styling. Keep the ring in sharp focus with gentle falloff."
            ),
            "text": "Quiet Luxury",
            "edit": (
                "Replace the smart ring with a slim gold bracelet watch and add warm golden highlights; "
                "keep the velvet box and lighting unchanged."
            ),
            "edit_ref": (
                "Change the beer label to a refined matte black label with gold serif lettering and a thin embossed border."
            ),
        },
        "modern": {
            "object": "foldable smartphone half-open",
            "prompt": (
                "A foldable smartphone half-open, floating above a dusk city skyline, subtle holographic "
                "glow, sleek modern mood. The phone should feel integrated into the scene with matching "
                "light direction."
            ),
            "text": "Unfold Tomorrow",
            "edit": (
                "Replace the phone with a transparent earbud case that emits a soft holographic glow; "
                "keep the skyline and lighting consistent."
            ),
            "edit_ref": (
                "Change the beer label to a sleek monochrome gradient with minimal icons; add a soft "
                "holographic accent on the logo."
            ),
        },
        "vibrant": {
            "object": "bubble tea cup filled with rainbow boba",
            "prompt": (
                "A bubble tea cup filled with rainbow boba on a neon street market table, lively colors, "
                "festive lighting, playful reflections. Make the cup feel hand-placed and grounded."
            ),
            "text": "Vibe Check",
            "edit": (
                "Replace the bubble tea with a matcha latte in a clear glass with swirling cream; keep "
                "the neon street market background."
            ),
            "edit_ref": (
                "Change the beer label to a vibrant gradient with playful icons and a bold emoji; keep the bottle unchanged."
            ),
        },
        "corporate": {
            "object": "sleek laptop showing an AI analytics dashboard",
            "prompt": (
                "A sleek laptop showing an AI analytics dashboard on a glass desk with a city skyline, "
                "cool professional lighting, crisp reflections. The laptop should be the hero object."
            ),
            "text": "Insights in Motion",
            "edit": (
                "Replace the laptop with a tablet displaying KPI rings and an upward graph; keep the desk, "
                "lighting, and skyline unchanged."
            ),
            "edit_ref": ("Change the beer label to a clean corporate blue palette with a structured grid and a simple KPI icon."),
        },
        "promo": {
            "object": "limited edition energy drink can with glitch art",
            "prompt": (
                "A limited edition energy drink can with glitch art standing under stadium spotlights, "
                "dynamic promo atmosphere, misty highlights. Make the can feel chilled with subtle condensation."
            ),
            "text": "Limited Drop",
            "edit": (
                "Replace the can with a sports drink bottle featuring an electric blue label and visible "
                "sweat droplets; keep the stadium lighting the same."
            ),
            "edit_ref": (
                "Change the beer label to a high-energy promo design with electric blue lightning and a limited drop badge."
            ),
        },
        "retro": {
            "object": "tamagotchi-style keychain on a denim jacket",
            "prompt": (
                "A tamagotchi-style keychain clipped to a denim jacket on a retro diner table, neon reflections, "
                "nostalgic warmth. The keychain should look authentic and tactile."
            ),
            "text": "90s Reloaded",
            "edit": (
                "Replace the keychain with a handheld game console showing a pixel screen; keep the diner "
                "table and neon reflections."
            ),
            "edit_ref": (
                "Change the beer label to a vaporwave palette with retro grid lines and a pixel icon; keep the bottle shape."
            ),
        },
        "tech": {
            "object": "mini drone with a glowing neon ring",
            "prompt": (
                "A mini drone with a glowing neon ring hovering in a clean futuristic lab, crisp highlights, "
                "cool tech atmosphere. Make the drone feel physically present with matching reflections."
            ),
            "text": "Autonomous",
            "edit": (
                "Replace the drone with a robotic camera orb featuring a luminous lens; keep the lab scene "
                "and lighting unchanged."
            ),
            "edit_ref": (
                "Change the beer label to a cyberpunk circuit pattern with a luminous cyan logo; keep the "
                "glass and lighting consistent."
            ),
        },
        "flat": {
            "object": "sticker sheet with meme icons and emojis",
            "prompt": (
                "A sticker sheet filled with meme icons and emojis on a pastel desk flat lay, clean shapes, "
                "simple shadows, playful vibe. Keep the composition tidy and graphic."
            ),
            "text": "Stick With It",
            "edit": (
                "Replace the sticker sheet with a stack of colorful postcards and a single bold icon sticker; "
                "keep the pastel desk background."
            ),
            "edit_ref": ("Change the beer label to a flat, playful icon set with bright primary colors and a bold meme slogan."),
        },
    }
    default_case = {
        "object": "premium product hero",
        "prompt": "A premium product hero shot on a neutral studio background, clean lighting and calm mood.",
        "text": "Signature",
        "edit": "Change the product to a different premium object with a new color scheme.",
        "edit_ref": "Change the label to a new color palette and add a bold headline.",
    }

    log_lines = [
        f"api_base_url={api_base_url}",
        f"language={language}",
        f"styles_count={len(styles)}",
    ]

    collage_images: list[Image.Image] = []
    edit_collage_images: list[Image.Image] = []
    for index, style in enumerate(styles):
        case = cases.get(style, default_case)
        prompt = case["prompt"]
        text = case["text"]
        edit_prompt = case["edit"]
        use_segmentation = index % 2 == 0

        log_lines.append(f"style_{style}_object={case['object']}")
        log_lines.append(f"style_{style}_prompt={prompt}")
        log_lines.append(f"style_{style}_text={text}")
        log_lines.append(f"style_{style}_edit_prompt={edit_prompt}")
        log_lines.append(f"style_{style}_use_segmentation={use_segmentation}")

        prompt_with_reference = f"{prompt} Use the reference image as a color and lighting guide."
        log_lines.append(f"style_{style}_prompt_with_reference={prompt_with_reference}")
        log_lines.append(f"style_{style}_edit_ref_prompt={case['edit_ref']}")

        gen_payload = {
            "prompt": prompt,
            "style": style,
            "language": language,
            "variants_count": 1,
        }
        start = time.perf_counter()
        gen_response = http_post_json("/api/v1/banners/generate", gen_payload)
        elapsed_generate = time.perf_counter() - start
        gen_banner = gen_response["data"]["banners"][0]
        gen_image = load_image_from_url(gen_banner["image_url"])
        gen_path = output_dir / f"{style}_generate.png"
        gen_image.save(gen_path, format="PNG", quality=90)
        log_lines.append(f"style_{style}_generate_path={gen_path}")
        log_lines.append(f"style_{style}_elapsed_generate_sec={elapsed_generate:.2f}")

        text_payload = {
            "prompt": prompt,
            "text": text,
            "style": style,
            "language": language,
            "variants_count": 1,
            "use_segmentation": use_segmentation,
        }
        start = time.perf_counter()
        text_response = http_post_json("/api/v1/banners/generate-with-text", text_payload)
        elapsed_text = time.perf_counter() - start
        text_banner = text_response["data"]["banners"][0]
        text_image = load_image_from_url(text_banner["image_url"])
        text_path = output_dir / f"{style}_generate_with_text.png"
        text_image.save(text_path, format="PNG", quality=90)
        log_lines.append(f"style_{style}_generate_with_text_path={text_path}")
        log_lines.append(f"style_{style}_elapsed_generate_with_text_sec={elapsed_text:.2f}")

        text_ref_payload = {
            "prompt": prompt_with_reference,
            "text": text,
            "style": style,
            "language": language,
            "variants_count": 1,
            "use_segmentation": use_segmentation,
            "reference_image_base64": generation_reference_base64,
        }
        start = time.perf_counter()
        text_ref_response = http_post_json("/api/v1/banners/generate-with-text", text_ref_payload)
        elapsed_text_ref = time.perf_counter() - start
        text_ref_banner = text_ref_response["data"]["banners"][0]
        text_ref_image = load_image_from_url(text_ref_banner["image_url"])
        text_ref_path = output_dir / f"{style}_generate_with_text_ref.png"
        text_ref_image.save(text_ref_path, format="PNG", quality=90)
        log_lines.append(f"style_{style}_generate_with_text_ref_path={text_ref_path}")
        log_lines.append(f"style_{style}_elapsed_generate_with_text_ref_sec={elapsed_text_ref:.2f}")

        edit_payload_qwen = {
            "banner_id": gen_banner["id"],
            "prompt": edit_prompt,
            "model": "qwen_edit",
        }
        start = time.perf_counter()
        edit_response_qwen = http_post_json("/api/v1/banners/edit", edit_payload_qwen)
        elapsed_edit_qwen = time.perf_counter() - start
        edit_image_qwen = load_image_from_url(edit_response_qwen["data"]["image_url"])
        edit_path_qwen = output_dir / f"{style}_edit_qwen.png"
        edit_image_qwen.save(edit_path_qwen, format="PNG", quality=90)
        log_lines.append(f"style_{style}_edit_qwen_path={edit_path_qwen}")
        log_lines.append(f"style_{style}_elapsed_edit_qwen_sec={elapsed_edit_qwen:.2f}")

        edit_payload_klein = {
            "banner_id": gen_banner["id"],
            "prompt": edit_prompt,
            "model": "klein",
        }
        start = time.perf_counter()
        edit_response_klein = http_post_json("/api/v1/banners/edit", edit_payload_klein)
        elapsed_edit_klein = time.perf_counter() - start
        edit_image_klein = load_image_from_url(edit_response_klein["data"]["image_url"])
        edit_path_klein = output_dir / f"{style}_edit_klein.png"
        edit_image_klein.save(edit_path_klein, format="PNG", quality=90)
        log_lines.append(f"style_{style}_edit_klein_path={edit_path_klein}")
        log_lines.append(f"style_{style}_elapsed_edit_klein_sec={elapsed_edit_klein:.2f}")

        edit_ref_prompt = case["edit_ref"]
        edit_payload_qwen_ref = {
            "banner_id": gen_banner["id"],
            "prompt": edit_ref_prompt,
            "model": "qwen_edit",
            "reference_image_base64": edit_reference_base64,
        }
        start = time.perf_counter()
        edit_response_qwen_ref = http_post_json("/api/v1/banners/edit", edit_payload_qwen_ref)
        elapsed_edit_qwen_ref = time.perf_counter() - start
        edit_image_qwen_ref = load_image_from_url(edit_response_qwen_ref["data"]["image_url"])
        edit_path_qwen_ref = output_dir / f"{style}_edit_qwen_ref.png"
        edit_image_qwen_ref.save(edit_path_qwen_ref, format="PNG", quality=90)
        log_lines.append(f"style_{style}_edit_qwen_ref_path={edit_path_qwen_ref}")
        log_lines.append(f"style_{style}_elapsed_edit_qwen_ref_sec={elapsed_edit_qwen_ref:.2f}")

        edit_payload_klein_ref = {
            "banner_id": gen_banner["id"],
            "prompt": edit_ref_prompt,
            "model": "klein",
            "reference_image_base64": edit_reference_base64,
        }
        start = time.perf_counter()
        edit_response_klein_ref = http_post_json("/api/v1/banners/edit", edit_payload_klein_ref)
        elapsed_edit_klein_ref = time.perf_counter() - start
        edit_image_klein_ref = load_image_from_url(edit_response_klein_ref["data"]["image_url"])
        edit_path_klein_ref = output_dir / f"{style}_edit_klein_ref.png"
        edit_image_klein_ref.save(edit_path_klein_ref, format="PNG", quality=90)
        log_lines.append(f"style_{style}_edit_klein_ref_path={edit_path_klein_ref}")
        log_lines.append(f"style_{style}_elapsed_edit_klein_ref_sec={elapsed_edit_klein_ref:.2f}")

        collage_images.extend([gen_image, text_image, text_ref_image])
        edit_collage_images.extend(
            [
                edit_image_qwen,
                edit_image_klein,
                edit_image_qwen_ref,
                edit_image_klein_ref,
            ]
        )

    collage = build_grid(collage_images, size=(480, 270), grid=(3, len(styles)))
    collage_path = output_dir / "styles_collage_generate.png"
    collage.save(collage_path, format="PNG", quality=90)
    log_lines.append(f"collage_generate_path={collage_path}")

    edit_collage = build_grid(edit_collage_images, size=(480, 270), grid=(4, len(styles)))
    edit_collage_path = output_dir / "styles_collage_edit.png"
    edit_collage.save(edit_collage_path, format="PNG", quality=90)
    log_lines.append(f"collage_edit_path={edit_collage_path}")

    log_lines.insert(2, f"generation_reference_path={generation_reference_path}")
    log_lines.insert(3, f"edit_reference_path={edit_reference_path}")
    log_path = output_dir / "styles_run.log"
    log_path.write_text("\n".join(log_lines) + "\n", encoding="utf-8")

    try:
        http_post_json("/api/v1/models/unload", {})
    except urllib.error.URLError:
        pass

    print("Saved outputs:")
    print(collage_path)
    print(log_path)


if __name__ == "__main__":
    main()
