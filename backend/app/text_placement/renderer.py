"""Text rendering using Skia with HarfBuzz shaping.

Provides high-quality Unicode text rendering with proper shaping
for Russian, English, Spanish and other languages.
"""

from __future__ import annotations

import hashlib
import logging
import random
from pathlib import Path
from typing import TYPE_CHECKING

import cv2
import numpy as np

from .types import Rect, TextAlignment, TextStyle, TextVerticalAlignment

if TYPE_CHECKING:
    from numpy.typing import NDArray

logger = logging.getLogger(__name__)

# Default font paths (common system locations)
DEFAULT_FONT_PATHS = [
    Path(__file__).parent.parent.parent / "fonts",  # Project fonts directory
    Path("/usr/share/fonts"),
    Path("/usr/local/share/fonts"),
    Path.home() / ".fonts",
    Path.home() / ".local/share/fonts",
    Path("/System/Library/Fonts"),  # macOS
    Path("/Library/Fonts"),  # macOS
]

# Modern advertising fonts for 2024-2026 design (with Cyrillic support)
# These are bold, impactful display fonts commonly used in advertising
ADVERTISING_FONTS = [
    # VERIFIED: Full character set (EN + RU + ES) and loads correctly
    # Classic sans-serif
    "Montserrat-Black",
    "Montserrat-ExtraBold",
    "Oswald-Bold",
    # Modern tech
    "Inter-Bold",
    "InterDisplay-Bold",
    # Google/Android style
    "Roboto-Bold",
    "Roboto-Black",
    # Adobe professional
    "SourceSans3-Bold",
    "SourceSans3-Black",
    # Mozilla/Firefox style
    "FiraSans-Bold",
    "FiraSans-ExtraBold",
]

# Fallback fonts if requested font is not found
FALLBACK_FONTS = [
    "Montserrat-Black",
    "Montserrat-ExtraBold",
    "BebasNeue-Bold",
    "Oswald-Bold",
    "SpaceGrotesk-Bold",
    "Inter-Bold",
    "InterDisplay-Bold",
    "Roboto",
    "DejaVu Sans",
]

# Font size limits
MIN_FONT_SIZE = 48  # Larger minimum for impact
MAX_FONT_SIZE = 280
TARGET_TEXT_WIDTH_RATIO = 0.95  # Text should fill ~95% of rect width
SHORT_TEXT_MAX_CHARS = 15

# Cache for font data
_font_cache: dict[str, bytes] = {}
# Cache for Skia typefaces loaded from files
_typeface_cache: dict[str, object] = {}
# Cache for available advertising fonts (those that actually exist on the system)
_available_advertising_fonts: list[str] | None = None


def get_random_advertising_font() -> str:
    """Get a random advertising font from available fonts.

    This function checks which advertising fonts are actually installed
    and returns a random one. Results are cached for performance.

    Returns:
        Font family name suitable for advertising text.
    """
    global _available_advertising_fonts

    if _available_advertising_fonts is None:
        # Build list of available fonts on first call
        _available_advertising_fonts = []
        for font_name in ADVERTISING_FONTS:
            if _find_font_file(font_name) is not None:
                _available_advertising_fonts.append(font_name)

        if not _available_advertising_fonts:
            # Fall back to system fonts if no advertising fonts found
            for fallback in FALLBACK_FONTS:
                if _find_font_file(fallback) is not None:
                    _available_advertising_fonts.append(fallback)
                    break

        logger.info("Found %d available advertising fonts", len(_available_advertising_fonts))

    if not _available_advertising_fonts:
        return "Montserrat-Black"  # Ultimate fallback

    return random.choice(_available_advertising_fonts)


def get_available_advertising_fonts() -> list[str]:
    """Get list of all available advertising fonts.

    Returns:
        List of font family names that are installed on the system.
    """
    # Trigger cache initialization
    get_random_advertising_font()
    return list(_available_advertising_fonts or [])


def _find_font_file(font_family: str) -> Path | None:
    """Find font file by family name.

    Args:
        font_family: Font family name (e.g., "Inter", "Roboto").

    Returns:
        Path to font file or None if not found.
    """
    # Normalize family name for file search (remove spaces and dashes)
    family_lower = font_family.lower().replace(" ", "").replace("-", "")

    for font_dir in DEFAULT_FONT_PATHS:
        if not font_dir.exists():
            continue

        # Search recursively for font files
        for ext in ["ttf", "otf"]:
            for font_path in font_dir.rglob(f"*.{ext}"):
                name_lower = font_path.stem.lower().replace(" ", "").replace("-", "")
                if family_lower in name_lower:
                    return font_path

    return None


def _load_font_data(font_family: str) -> bytes | None:
    """Load font file data with caching.

    Args:
        font_family: Font family name.

    Returns:
        Font file bytes or None if not found.
    """
    if font_family in _font_cache:
        return _font_cache[font_family]

    font_path = _find_font_file(font_family)
    if font_path is None:
        # Try fallback fonts
        for fallback in FALLBACK_FONTS:
            if fallback == font_family:
                continue
            font_path = _find_font_file(fallback)
            if font_path is not None:
                logger.info("Using fallback font %s for %s", fallback, font_family)
                break

    if font_path is None:
        return None

    font_data = font_path.read_bytes()
    _font_cache[font_family] = font_data
    return font_data


def _get_skia_typeface(font_family: str) -> object | None:
    """Get Skia Typeface loaded from font file with caching.

    Args:
        font_family: Font family name (e.g., "Nunito-Black").

    Returns:
        Skia Typeface object or None if font not found.
    """
    import skia

    if font_family in _typeface_cache:
        return _typeface_cache[font_family]

    font_path = _find_font_file(font_family)
    if font_path is None:
        logger.warning("Font file not found for: %s", font_family)
        return None

    try:
        typeface = skia.Typeface.MakeFromFile(str(font_path))
        if typeface is not None:
            _typeface_cache[font_family] = typeface
            logger.debug("Loaded typeface from file: %s -> %s", font_family, typeface.getFamilyName())
            return typeface
        logger.warning("Failed to load typeface from: %s", font_path)
        return None
    except Exception as e:
        logger.warning("Error loading typeface %s: %s", font_family, e)
        return None


def _get_skia_typeface_with_fallback(font_family: str) -> object:
    """Get Skia Typeface with fallback to default fonts.

    Args:
        font_family: Font family name.

    Returns:
        Skia Typeface object (never None, falls back to system default).
    """
    import skia

    # Try requested font
    typeface = _get_skia_typeface(font_family)
    if typeface is not None:
        return typeface

    # Try fallback fonts
    for fallback in FALLBACK_FONTS:
        if fallback == font_family:
            continue
        typeface = _get_skia_typeface(fallback)
        if typeface is not None:
            logger.info("Using fallback font %s instead of %s", fallback, font_family)
            return typeface

    # Ultimate fallback - system default
    logger.warning("All fonts failed, using system default for %s", font_family)
    return skia.Typeface()


def calculate_auto_font_size(
    text: str,
    rect: Rect,
    max_lines: int = 2,
    target_width_ratio: float = TARGET_TEXT_WIDTH_RATIO,
) -> int:
    """Calculate optimal font size for text to fit in rect.

    Uses aggressive sizing to fill available space for maximum impact.

    Args:
        text: Text to render.
        rect: Target rectangle.
        max_lines: Maximum number of lines.
        target_width_ratio: Target ratio of rect width to fill (0.0-1.0).

    Returns:
        Optimal font size in pixels.
    """
    if not text or rect.width <= 0 or rect.height <= 0:
        return MIN_FONT_SIZE

    # Calculate available dimensions - use more of the space
    available_width = rect.width * target_width_ratio
    available_height = rect.height * 0.85  # Use more vertical space

    # For bold display fonts, chars are wider
    avg_char_width_ratio = 0.65  # Bold fonts are wider

    # Split text into potential lines
    words = text.split()
    if not words:
        return MIN_FONT_SIZE

    total_chars = len(text)

    # Estimate how many lines we actually need
    # Short text (< 15 chars) typically fits in 1 line
    if total_chars <= SHORT_TEXT_MAX_CHARS:
        actual_lines = 1
        chars_per_line = total_chars
    else:
        actual_lines = min(max_lines, max(1, (total_chars + 19) // 20))
        chars_per_line = max(total_chars // actual_lines, len(max(words, key=len)))

    # Calculate font size based on width
    font_size_from_width = int(available_width / (chars_per_line * avg_char_width_ratio))

    # Calculate font size based on height - use actual lines needed
    line_height_ratio = 1.15  # Tighter for display fonts
    font_size_from_height = int(available_height / (actual_lines * line_height_ratio))

    # Take the smaller to ensure fit, but prefer larger sizes
    optimal_size = min(font_size_from_width, font_size_from_height)

    # Clamp to valid range
    return max(MIN_FONT_SIZE, min(MAX_FONT_SIZE, optimal_size))


def _compute_text_cache_key(
    text: str,
    font_family: str,
    font_size: int,
    max_width: int,
) -> str:
    """Compute cache key for shaped text."""
    key_data = f"{text}:{font_family}:{font_size}:{max_width}"
    return hashlib.md5(key_data.encode(), usedforsecurity=False).hexdigest()


_ELLIPSIS_MIN_LEN = 3


def _wrap_text(
    text: str,
    max_width: int,
    font_size: int,
    max_lines: int,
    *,
    ellipsis: bool,
) -> list[str]:
    """Simple word-based text wrapping.

    Args:
        text: Input text.
        max_width: Maximum width in pixels.
        font_size: Font size (used to estimate char width).
        max_lines: Maximum number of lines.
        ellipsis: Add ellipsis if truncated.

    Returns:
        List of wrapped lines.
    """
    # Estimate average character width (rough approximation)
    avg_char_width = font_size * 0.55
    max_chars_per_line = max(1, int(max_width / avg_char_width))

    words = text.split()
    lines: list[str] = []
    current_line: list[str] = []
    current_length = 0

    for word in words:
        word_length = len(word)

        if current_length + word_length + (1 if current_line else 0) <= max_chars_per_line:
            current_line.append(word)
            current_length += word_length + (1 if len(current_line) > 1 else 0)
        else:
            if current_line:
                lines.append(" ".join(current_line))
            current_line = [word]
            current_length = word_length

        # Check max lines
        if len(lines) >= max_lines:
            break

    # Add remaining line
    if current_line and len(lines) < max_lines:
        lines.append(" ".join(current_line))

    # Handle ellipsis
    if ellipsis and len(lines) == max_lines and len(words) > sum(len(line.split()) for line in lines):
        last_line = lines[-1]
        if len(last_line) > _ELLIPSIS_MIN_LEN:
            lines[-1] = last_line[:-_ELLIPSIS_MIN_LEN].rstrip() + "..."

    return lines if lines else [text[:max_chars_per_line]]


class SkiaTextRenderer:
    """Text renderer using Skia with HarfBuzz shaping.

    Implements the TextRenderer protocol for high-quality
    Unicode text rendering.
    """

    __slots__ = ("_cache", "_font_mgr", "_skia_available")

    def __init__(self) -> None:
        """Initialize Skia text renderer."""
        self._cache: dict[str, tuple[int, int, list[str]]] = {}
        self._font_mgr = None
        self._skia_available = False

        try:
            import skia

            self._font_mgr = skia.FontMgr()
            self._skia_available = True
            logger.info("Skia text renderer initialized")
        except ImportError:
            logger.warning("skia-python not available, using fallback renderer")

    def is_available(self) -> bool:
        """Check if Skia is available."""
        return self._skia_available

    def measure(
        self,
        text: str,
        style: TextStyle,
        max_width: int,
    ) -> tuple[int, int, list[str]]:
        """Measure text dimensions.

        Args:
            text: Text to measure.
            style: Text style configuration.
            max_width: Maximum width for wrapping.

        Returns:
            Tuple of (width, height, lines).
        """
        # Use default font size for measurement if auto-size is set
        font_size = style.font_size if style.font_size > 0 else 48

        cache_key = _compute_text_cache_key(text, style.font_family, font_size, max_width)

        if cache_key in self._cache:
            return self._cache[cache_key]

        lines = _wrap_text(text, max_width, font_size, style.max_lines, ellipsis=style.ellipsis)

        # Create style with resolved font size for measurement
        measure_style = TextStyle(
            font_family=style.font_family,
            font_size=font_size,
            font_weight=style.font_weight,
            color=style.color,
            stroke_color=style.stroke_color,
            stroke_width=style.stroke_width,
            shadow_offset=style.shadow_offset,
            shadow_blur=style.shadow_blur,
            shadow_color=style.shadow_color,
            line_height=style.line_height,
            letter_spacing=style.letter_spacing,
            alignment=style.alignment,
            vertical_alignment=style.vertical_alignment,
            max_lines=style.max_lines,
            ellipsis=style.ellipsis,
        )

        if self._skia_available:
            width, height = self._measure_skia(lines, measure_style)
        else:
            width, height = self._measure_fallback(lines, measure_style)

        result = (width, height, lines)
        self._cache[cache_key] = result
        return result

    def _measure_skia(self, lines: list[str], style: TextStyle) -> tuple[int, int]:
        """Measure text using Skia."""
        import skia

        typeface = _get_skia_typeface_with_fallback(style.font_family)
        font = skia.Font(typeface, style.font_size)

        max_width = 0
        for line in lines:
            blob = skia.TextBlob(line, font)
            bounds = blob.bounds()
            max_width = max(max_width, int(bounds.width()))

        line_height = int(style.font_size * style.line_height)
        total_height = line_height * len(lines)

        return max_width, total_height

    def _measure_fallback(self, lines: list[str], style: TextStyle) -> tuple[int, int]:
        """Measure text using simple estimation."""
        avg_char_width = style.font_size * 0.55
        max_width = int(max(len(line) for line in lines) * avg_char_width)
        line_height = int(style.font_size * style.line_height)
        total_height = line_height * len(lines)
        return max_width, total_height

    def render(
        self,
        text: str,
        rect: Rect,
        style: TextStyle,
        image: NDArray[np.uint8],
    ) -> NDArray[np.uint8]:
        """Render text onto image.

        Args:
            text: Text to render.
            rect: Rectangle bounds for text.
            style: Text style configuration.
            image: Input BGR image.

        Returns:
            Image with rendered text.
        """
        # Auto-size font if font_size is 0
        if style.font_size <= 0:
            auto_size = calculate_auto_font_size(text, rect, style.max_lines)
            # Create new style with auto-calculated font size
            style = TextStyle(
                font_family=style.font_family,
                font_size=auto_size,
                font_weight=style.font_weight,
                color=style.color,
                stroke_color=style.stroke_color,
                stroke_width=style.stroke_width,
                shadow_offset=style.shadow_offset,
                shadow_blur=style.shadow_blur,
                shadow_color=style.shadow_color,
                line_height=style.line_height,
                letter_spacing=style.letter_spacing,
                alignment=style.alignment,
                vertical_alignment=style.vertical_alignment,
                max_lines=style.max_lines,
                ellipsis=style.ellipsis,
            )
            logger.debug("Auto-sized font to %dpx for rect %s", auto_size, rect)

        if self._skia_available:
            return self._render_skia(text, rect, style, image)
        return self._render_fallback(text, rect, style, image)

    def _render_skia(
        self,
        text: str,
        rect: Rect,
        style: TextStyle,
        image: NDArray[np.uint8],
    ) -> NDArray[np.uint8]:
        """Render text using Skia."""
        import skia

        h, w = image.shape[:2]

        # Wrap text
        _, _, lines = self.measure(text, style, rect.width - 20)

        # Create Skia surface
        surface = skia.Surface(w, h)
        canvas = surface.getCanvas()

        # Convert BGR to RGBA for Skia input (Skia expects RGBA, returns BGRA)
        rgba = cv2.cvtColor(image, cv2.COLOR_BGR2RGBA)
        skia_image = skia.Image.fromarray(rgba)
        canvas.drawImage(skia_image, 0, 0)

        # Setup font and paint - load from file for proper font rendering
        typeface = _get_skia_typeface_with_fallback(style.font_family)
        font = skia.Font(typeface, style.font_size)

        # Text paint
        paint = skia.Paint()
        paint.setAntiAlias(True)
        paint.setColor(skia.Color(*style.color))

        # Calculate text position
        line_height = int(style.font_size * style.line_height)
        total_text_height = line_height * len(lines)

        # Vertical alignment
        if style.vertical_alignment == TextVerticalAlignment.TOP:
            y_start = rect.y + style.font_size
        elif style.vertical_alignment == TextVerticalAlignment.MIDDLE:
            y_start = rect.y + (rect.height - total_text_height) // 2 + style.font_size
        else:  # BOTTOM
            y_start = rect.y + rect.height - total_text_height + style.font_size

        # Render each line
        for i, line in enumerate(lines):
            blob = skia.TextBlob(line, font)
            bounds = blob.bounds()
            text_width = bounds.width()

            # Horizontal alignment
            if style.alignment == TextAlignment.LEFT:
                x = rect.x + 10  # Small padding
            elif style.alignment == TextAlignment.CENTER:
                x = rect.x + (rect.width - text_width) / 2
            else:  # RIGHT
                x = rect.x + rect.width - text_width - 10

            y = y_start + i * line_height

            # Draw shadow if configured
            if style.shadow_blur > 0 or style.shadow_offset != (0, 0):
                shadow_paint = skia.Paint()
                shadow_paint.setAntiAlias(True)
                shadow_paint.setColor(skia.Color(*style.shadow_color))
                if style.shadow_blur > 0:
                    shadow_paint.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, style.shadow_blur))
                canvas.drawTextBlob(
                    blob,
                    x + style.shadow_offset[0],
                    y + style.shadow_offset[1],
                    shadow_paint,
                )

            # Draw stroke if configured
            if style.stroke_color is not None and style.stroke_width > 0:
                stroke_paint = skia.Paint()
                stroke_paint.setAntiAlias(True)
                stroke_paint.setColor(skia.Color(*style.stroke_color))
                stroke_paint.setStyle(skia.Paint.kStroke_Style)
                stroke_paint.setStrokeWidth(style.stroke_width)
                canvas.drawTextBlob(blob, x, y, stroke_paint)

            # Draw text
            canvas.drawTextBlob(blob, x, y, paint)

        # Convert back to BGR (Skia returns BGRA)
        result_bgra = surface.makeImageSnapshot().toarray()
        return cv2.cvtColor(result_bgra, cv2.COLOR_BGRA2BGR)

    def _render_fallback(
        self,
        text: str,
        rect: Rect,
        style: TextStyle,
        image: NDArray[np.uint8],
    ) -> NDArray[np.uint8]:
        """Render text using OpenCV (fallback)."""
        result = image.copy()

        # Wrap text
        _, _, lines = self.measure(text, style, rect.width - 20)

        # Calculate positions
        line_height = int(style.font_size * style.line_height)
        total_text_height = line_height * len(lines)

        # Font scale for OpenCV
        font_scale = style.font_size / 30.0
        thickness = max(1, style.font_weight // 300)

        # Vertical alignment
        if style.vertical_alignment == TextVerticalAlignment.TOP:
            y_start = rect.y + int(style.font_size * 0.8)
        elif style.vertical_alignment == TextVerticalAlignment.MIDDLE:
            y_start = rect.y + (rect.height - total_text_height) // 2 + int(style.font_size * 0.8)
        else:  # BOTTOM
            y_start = rect.y + rect.height - total_text_height + int(style.font_size * 0.8)

        # Convert color from RGBA to BGR
        color_bgr = (style.color[2], style.color[1], style.color[0])

        # Render each line
        for i, line in enumerate(lines):
            # Get text size
            (text_width, _), _ = cv2.getTextSize(line, cv2.FONT_HERSHEY_SIMPLEX, font_scale, thickness)

            # Horizontal alignment
            if style.alignment == TextAlignment.LEFT:
                x = rect.x + 10
            elif style.alignment == TextAlignment.CENTER:
                x = rect.x + (rect.width - text_width) // 2
            else:  # RIGHT
                x = rect.x + rect.width - text_width - 10

            y = y_start + i * line_height

            # Draw shadow
            if style.shadow_offset != (0, 0):
                shadow_color = (style.shadow_color[2], style.shadow_color[1], style.shadow_color[0])
                cv2.putText(
                    result,
                    line,
                    (x + style.shadow_offset[0], y + style.shadow_offset[1]),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    font_scale,
                    shadow_color,
                    thickness + 1,
                    cv2.LINE_AA,
                )

            # Draw stroke
            if style.stroke_color is not None and style.stroke_width > 0:
                stroke_bgr = (style.stroke_color[2], style.stroke_color[1], style.stroke_color[0])
                cv2.putText(
                    result,
                    line,
                    (x, y),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    font_scale,
                    stroke_bgr,
                    thickness + int(style.stroke_width),
                    cv2.LINE_AA,
                )

            # Draw text
            cv2.putText(
                result,
                line,
                (x, y),
                cv2.FONT_HERSHEY_SIMPLEX,
                font_scale,
                color_bgr,
                thickness,
                cv2.LINE_AA,
            )

        return result


class PillowTextRenderer:
    """Text renderer using Pillow with TrueType fonts.

    Alternative renderer when Skia is not available.
    """

    __slots__ = ("_cache", "_font_cache")

    def __init__(self) -> None:
        """Initialize Pillow text renderer."""
        self._cache: dict[str, tuple[int, int, list[str]]] = {}
        self._font_cache: dict[tuple[str, int], object] = {}

    def _get_font(self, font_family: str, font_size: int) -> object:
        """Get or create Pillow font."""
        from PIL import ImageFont

        cache_key = (font_family, font_size)
        if cache_key in self._font_cache:
            return self._font_cache[cache_key]

        font_path = _find_font_file(font_family)
        if font_path is not None:
            font = ImageFont.truetype(str(font_path), font_size)
        else:
            # Try fallbacks
            for fallback in FALLBACK_FONTS:
                fallback_path = _find_font_file(fallback)
                if fallback_path is not None:
                    font = ImageFont.truetype(str(fallback_path), font_size)
                    break
            else:
                font = ImageFont.load_default()

        self._font_cache[cache_key] = font
        return font

    def measure(
        self,
        text: str,
        style: TextStyle,
        max_width: int,
    ) -> tuple[int, int, list[str]]:
        """Measure text dimensions."""
        from PIL import Image, ImageDraw

        # Use default font size for measurement if auto-size is set
        font_size = style.font_size if style.font_size > 0 else 48

        cache_key = _compute_text_cache_key(text, style.font_family, font_size, max_width)
        if cache_key in self._cache:
            return self._cache[cache_key]

        font = self._get_font(style.font_family, font_size)
        lines = _wrap_text(text, max_width, font_size, style.max_lines, ellipsis=style.ellipsis)

        # Create temporary image for measuring
        img = Image.new("RGB", (1, 1))
        draw = ImageDraw.Draw(img)

        max_line_width = 0
        for line in lines:
            bbox = draw.textbbox((0, 0), line, font=font)
            line_width = bbox[2] - bbox[0]
            max_line_width = max(max_line_width, line_width)

        line_height = int(font_size * style.line_height)
        total_height = line_height * len(lines)

        result = (max_line_width, total_height, lines)
        self._cache[cache_key] = result
        return result

    def render(
        self,
        text: str,
        rect: Rect,
        style: TextStyle,
        image: NDArray[np.uint8],
    ) -> NDArray[np.uint8]:
        """Render text onto image using Pillow."""
        from PIL import Image, ImageDraw

        # Auto-size font if font_size is 0
        if style.font_size <= 0:
            auto_size = calculate_auto_font_size(text, rect, style.max_lines)
            style = TextStyle(
                font_family=style.font_family,
                font_size=auto_size,
                font_weight=style.font_weight,
                color=style.color,
                stroke_color=style.stroke_color,
                stroke_width=style.stroke_width,
                shadow_offset=style.shadow_offset,
                shadow_blur=style.shadow_blur,
                shadow_color=style.shadow_color,
                line_height=style.line_height,
                letter_spacing=style.letter_spacing,
                alignment=style.alignment,
                vertical_alignment=style.vertical_alignment,
                max_lines=style.max_lines,
                ellipsis=style.ellipsis,
            )
            logger.debug("Auto-sized font to %dpx for rect %s", auto_size, rect)

        # Convert BGR to RGB
        rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        pil_image = Image.fromarray(rgb)
        draw = ImageDraw.Draw(pil_image)

        font = self._get_font(style.font_family, style.font_size)
        _, _, lines = self.measure(text, style, rect.width - 20)

        line_height = int(style.font_size * style.line_height)
        total_text_height = line_height * len(lines)

        # Vertical alignment
        if style.vertical_alignment == TextVerticalAlignment.TOP:
            y_start = rect.y + 5
        elif style.vertical_alignment == TextVerticalAlignment.MIDDLE:
            y_start = rect.y + (rect.height - total_text_height) // 2
        else:  # BOTTOM
            y_start = rect.y + rect.height - total_text_height - 5

        # Color (RGBA to RGB for Pillow)
        color = style.color[:3]

        for i, line in enumerate(lines):
            bbox = draw.textbbox((0, 0), line, font=font)
            text_width = bbox[2] - bbox[0]

            # Horizontal alignment
            if style.alignment == TextAlignment.LEFT:
                x = rect.x + 10
            elif style.alignment == TextAlignment.CENTER:
                x = rect.x + (rect.width - text_width) // 2
            else:  # RIGHT
                x = rect.x + rect.width - text_width - 10

            y = y_start + i * line_height

            # Draw shadow
            if style.shadow_offset != (0, 0):
                shadow_color = style.shadow_color[:3]
                draw.text(
                    (x + style.shadow_offset[0], y + style.shadow_offset[1]),
                    line,
                    font=font,
                    fill=shadow_color,
                )

            # Draw stroke
            if style.stroke_color is not None and style.stroke_width > 0:
                stroke_color = style.stroke_color[:3]
                stroke_width = int(style.stroke_width)
                draw.text((x, y), line, font=font, fill=stroke_color, stroke_width=stroke_width)

            # Draw text
            draw.text((x, y), line, font=font, fill=color)

        # Convert back to BGR
        return cv2.cvtColor(np.array(pil_image), cv2.COLOR_RGB2BGR)


def create_renderer() -> SkiaTextRenderer | PillowTextRenderer:
    """Create the best available text renderer.

    Returns:
        Text renderer instance (Skia or Pillow fallback).
    """
    skia_renderer = SkiaTextRenderer()
    if skia_renderer.is_available():
        return skia_renderer

    logger.info("Using Pillow text renderer as fallback")
    return PillowTextRenderer()
