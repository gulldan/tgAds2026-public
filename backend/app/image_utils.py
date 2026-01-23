"""Image processing utilities for banner generation.

Provides functions for image manipulation including format conversion,
cropping, resizing, and encoding.
"""

from __future__ import annotations

from io import BytesIO
from typing import TYPE_CHECKING

from PIL import Image

if TYPE_CHECKING:
    from pathlib import Path

ASPECT_EPSILON = 1e-4


def ensure_rgb(image: Image.Image) -> Image.Image:
    """Convert image to RGB mode if not already."""
    if image.mode != "RGB":
        return image.convert("RGB")
    return image


def center_crop_to_aspect(image: Image.Image, aspect_w: int, aspect_h: int) -> Image.Image:
    """Center-crop image to match target aspect ratio."""
    image = ensure_rgb(image)
    width, height = image.size
    target_aspect = aspect_w / aspect_h
    current_aspect = width / height

    if abs(current_aspect - target_aspect) < ASPECT_EPSILON:
        return image

    if current_aspect > target_aspect:
        new_width = int(height * target_aspect)
        left = (width - new_width) // 2
        return image.crop((left, 0, left + new_width, height))

    new_height = int(width / target_aspect)
    top = (height - new_height) // 2
    return image.crop((0, top, width, top + new_height))


def resize(image: Image.Image, width: int, height: int) -> Image.Image:
    """Resize image using high-quality LANCZOS resampling."""
    return image.resize((width, height), resample=Image.LANCZOS)


def postprocess_banner(image: Image.Image, out_width: int, out_height: int) -> Image.Image:
    """Crop and resize banner to final output dimensions."""
    image = center_crop_to_aspect(image, out_width, out_height)
    return resize(image, out_width, out_height)


def save_image(image: Image.Image, path: Path, image_format: str, jpeg_quality: int) -> None:
    """Save image to disk in specified format."""
    path.parent.mkdir(parents=True, exist_ok=True)
    image_format = image_format.lower().strip()
    if image_format in ("jpg", "jpeg"):
        image.save(path, format="JPEG", quality=int(jpeg_quality), optimize=True)
        return
    image.save(path, format="PNG", optimize=True)


def encode_image(image: Image.Image, image_format: str, jpeg_quality: int) -> bytes:
    """Encode image to bytes in specified format."""
    buffer = BytesIO()
    image_format = image_format.lower().strip()
    if image_format in ("jpg", "jpeg"):
        image.save(buffer, format="JPEG", quality=int(jpeg_quality), optimize=True)
    else:
        image.save(buffer, format="PNG", optimize=True)
    return buffer.getvalue()
