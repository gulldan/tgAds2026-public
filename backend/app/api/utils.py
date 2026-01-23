"""Shared API helpers."""

from __future__ import annotations

import base64
from datetime import UTC, datetime
from io import BytesIO
from typing import Any

from PIL import Image

from app.schemas import ApiError, ApiErrorDetail, ApiResponse, SafeAreaRequest, TextStyleRequest
from app.text_placement import SafeArea, TextAlignment, TextStyle, TextVerticalAlignment


def now_iso() -> str:
    """Get current UTC timestamp in ISO format."""
    return datetime.now(UTC).isoformat()


def api_response(data: Any, message: str | None = None) -> dict:
    """Wrap data in standard API response envelope."""
    return ApiResponse(data=data, message=message, timestamp=now_iso()).model_dump(mode="json")


def api_error(code: str, message: str, details: dict | None = None) -> dict:
    """Create standard API error response."""
    return ApiError(
        error=ApiErrorDetail(code=code, message=message, details=details),
        timestamp=now_iso(),
    ).model_dump(mode="json")


def make_display_text(prompt: str, max_len: int = 140) -> str:
    """Truncate text to max length with ellipsis if needed."""
    text = prompt.strip()
    if len(text) <= max_len:
        return text
    return text[: max_len - 3].rstrip() + "..."


def convert_text_style(request_style: TextStyleRequest | None) -> TextStyle | None:
    """Convert API text style request to internal TextStyle."""
    if request_style is None:
        return None

    alignment_map = {
        "left": TextAlignment.LEFT,
        "center": TextAlignment.CENTER,
        "right": TextAlignment.RIGHT,
    }
    v_alignment_map = {
        "top": TextVerticalAlignment.TOP,
        "middle": TextVerticalAlignment.MIDDLE,
        "bottom": TextVerticalAlignment.BOTTOM,
    }

    return TextStyle(
        font_family=request_style.font_family,
        font_size=request_style.font_size,
        font_weight=request_style.font_weight,
        color=request_style.color,
        stroke_color=request_style.stroke_color,
        stroke_width=request_style.stroke_width,
        shadow_offset=request_style.shadow_offset,
        shadow_blur=request_style.shadow_blur,
        shadow_color=request_style.shadow_color,
        line_height=request_style.line_height,
        alignment=alignment_map.get(request_style.alignment, TextAlignment.LEFT),
        vertical_alignment=v_alignment_map.get(request_style.vertical_alignment, TextVerticalAlignment.TOP),
        max_lines=request_style.max_lines,
    )


def convert_safe_area(request_safe_area: SafeAreaRequest | None) -> SafeArea | None:
    """Convert API safe area request to internal SafeArea."""
    if request_safe_area is None:
        return None

    return SafeArea(
        left=request_safe_area.left,
        right=request_safe_area.right,
        top=request_safe_area.top,
        bottom=request_safe_area.bottom,
    )


def decode_reference_image(payload: str) -> Image.Image:
    """Decode a base64-encoded image payload into a PIL Image."""
    image_data = base64.b64decode(payload)
    return Image.open(BytesIO(image_data)).convert("RGB")
