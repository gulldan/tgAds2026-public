"""Core types and protocols for text placement system.

This module defines the fundamental data structures used throughout
the text placement pipeline, following SOLID principles for extensibility.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Protocol

import numpy as np
from numpy.typing import NDArray


class TextAlignment(str, Enum):
    """Text alignment options."""

    LEFT = "left"
    CENTER = "center"
    RIGHT = "right"


class TextVerticalAlignment(str, Enum):
    """Vertical text alignment options."""

    TOP = "top"
    MIDDLE = "middle"
    BOTTOM = "bottom"


@dataclass(frozen=True, slots=True)
class Rect:
    """Immutable rectangle with integer coordinates.

    Coordinates are in pixel space, origin at top-left.
    """

    x: int
    y: int
    width: int
    height: int

    @property
    def x2(self) -> int:
        """Right edge x-coordinate."""
        return self.x + self.width

    @property
    def y2(self) -> int:
        """Bottom edge y-coordinate."""
        return self.y + self.height

    @property
    def area(self) -> int:
        """Rectangle area in pixels."""
        return self.width * self.height

    @property
    def center(self) -> tuple[int, int]:
        """Center point (cx, cy)."""
        return self.x + self.width // 2, self.y + self.height // 2

    def intersection(self, other: Rect) -> Rect | None:
        """Compute intersection with another rectangle."""
        x1 = max(self.x, other.x)
        y1 = max(self.y, other.y)
        x2 = min(self.x2, other.x2)
        y2 = min(self.y2, other.y2)
        if x2 > x1 and y2 > y1:
            return Rect(x1, y1, x2 - x1, y2 - y1)
        return None

    def expand(self, margin: int) -> Rect:
        """Expand rectangle by margin on all sides."""
        return Rect(
            x=max(0, self.x - margin),
            y=max(0, self.y - margin),
            width=self.width + 2 * margin,
            height=self.height + 2 * margin,
        )

    def scale(self, scale_x: float, scale_y: float) -> Rect:
        """Scale rectangle coordinates by factors."""
        return Rect(
            x=int(self.x * scale_x),
            y=int(self.y * scale_y),
            width=int(self.width * scale_x),
            height=int(self.height * scale_y),
        )

    def to_slice(self) -> tuple[slice, slice]:
        """Convert to numpy array slices (y, x order)."""
        return slice(self.y, self.y2), slice(self.x, self.x2)

    def clamp(self, max_width: int, max_height: int) -> Rect:
        """Clamp rectangle to image bounds."""
        x = max(0, min(self.x, max_width - 1))
        y = max(0, min(self.y, max_height - 1))
        w = min(self.width, max_width - x)
        h = min(self.height, max_height - y)
        return Rect(x, y, max(1, w), max(1, h))


@dataclass(frozen=True, slots=True)
class RectFloat:
    """Rectangle with floating-point coordinates (normalized 0-1 or subpixel)."""

    x: float
    y: float
    width: float
    height: float

    def to_rect(self, img_width: int, img_height: int) -> Rect:
        """Convert normalized coordinates to pixel Rect."""
        return Rect(
            x=int(self.x * img_width),
            y=int(self.y * img_height),
            width=int(self.width * img_width),
            height=int(self.height * img_height),
        )


@dataclass(slots=True)
class SafeArea:
    """Safe area margins for text placement.

    Defines the region within which text should be placed,
    accounting for potential cropping or UI overlays.
    """

    left: float = 0.05  # 5% margin from left
    right: float = 0.05  # 5% margin from right
    top: float = 0.05  # 5% margin from top
    bottom: float = 0.05  # 5% margin from bottom

    def to_rect(self, img_width: int, img_height: int) -> Rect:
        """Convert to pixel rectangle representing safe area."""
        x = round(img_width * self.left)
        y = round(img_height * self.top)
        w = round(img_width * (1.0 - self.left - self.right))
        h = round(img_height * (1.0 - self.top - self.bottom))
        return Rect(x, y, w, h)


@dataclass(slots=True)
class TextStyle:
    """Text rendering style configuration."""

    font_family: str = "Montserrat-Black"  # Bold modern display font
    font_size: int = 0  # 0 = auto-size based on rect
    font_weight: int = 900  # 400=normal, 700=bold, 900=black
    color: tuple[int, int, int, int] = (255, 255, 255, 255)  # RGBA
    stroke_color: tuple[int, int, int, int] | None = (0, 0, 0, 220)  # Strong dark outline
    stroke_width: float = 4.0  # Thicker stroke for impact
    shadow_offset: tuple[int, int] = (4, 4)  # More pronounced shadow
    shadow_blur: float = 10.0  # Softer, larger shadow
    shadow_color: tuple[int, int, int, int] = (0, 0, 0, 200)
    line_height: float = 1.1  # Tighter for display fonts
    letter_spacing: float = 0.0  # Additional spacing between characters
    alignment: TextAlignment = TextAlignment.LEFT
    vertical_alignment: TextVerticalAlignment = TextVerticalAlignment.MIDDLE
    max_lines: int = 2  # Shorter text blocks look more modern
    ellipsis: bool = True


@dataclass(slots=True)
class AnalysisResult:
    """Results from image analysis pipeline.

    Contains all computed maps and metadata needed for text placement.
    """

    saliency_map: NDArray[np.float32]  # 0-1 normalized saliency
    busyness_map: NDArray[np.float32]  # 0-1 normalized busyness
    object_mask: NDArray[np.uint8]  # Binary mask of main objects
    safe_area: Rect  # Pixel-space safe area
    original_size: tuple[int, int]  # (width, height)
    analysis_size: tuple[int, int]  # Size used for analysis

    def scale_to_original(self) -> AnalysisResult:
        """Scale all maps to original image size."""
        import cv2

        ow, oh = self.original_size
        if (ow, oh) == self.analysis_size:
            return self

        saliency = cv2.resize(self.saliency_map, (ow, oh), interpolation=cv2.INTER_LINEAR)
        busyness = cv2.resize(self.busyness_map, (ow, oh), interpolation=cv2.INTER_LINEAR)
        object_mask = cv2.resize(self.object_mask, (ow, oh), interpolation=cv2.INTER_NEAREST)

        return AnalysisResult(
            saliency_map=saliency,
            busyness_map=busyness,
            object_mask=object_mask,
            safe_area=self.safe_area,
            original_size=self.original_size,
            analysis_size=self.original_size,
        )


@dataclass(slots=True)
class RectCandidate:
    """A candidate rectangle for text placement with computed score."""

    rect: Rect
    score: float  # Lower is better
    overlap_penalty: float = 0.0
    saliency_penalty: float = 0.0
    busyness_penalty: float = 0.0
    edge_penalty: float = 0.0
    position_name: str = ""


@dataclass(slots=True)
class PlacedText:
    """Result of text placement and rendering."""

    rect: Rect
    text: str
    style: TextStyle
    lines: list[str]  # Text split into lines
    rendered_height: int  # Actual rendered height


# Protocols for extensibility (Strategy pattern)


class SaliencyComputer(Protocol):
    """Protocol for saliency computation strategies."""

    def compute(self, image: NDArray[np.uint8]) -> NDArray[np.float32]:
        """Compute saliency map from BGR image."""
        ...


class ObjectSegmenter(Protocol):
    """Protocol for object segmentation strategies."""

    def segment(
        self,
        image: NDArray[np.uint8],
        boxes: list[Rect],
    ) -> NDArray[np.uint8]:
        """Segment objects given bounding box prompts."""
        ...


class BusynessComputer(Protocol):
    """Protocol for busyness/texture analysis strategies."""

    def compute(self, image: NDArray[np.uint8]) -> NDArray[np.float32]:
        """Compute busyness map from BGR image."""
        ...


class TextRenderer(Protocol):
    """Protocol for text rendering strategies."""

    def render(
        self,
        text: str,
        rect: Rect,
        style: TextStyle,
        image: NDArray[np.uint8],
    ) -> NDArray[np.uint8]:
        """Render text onto image within rect bounds."""
        ...

    def measure(
        self,
        text: str,
        style: TextStyle,
        max_width: int,
    ) -> tuple[int, int, list[str]]:
        """Measure text dimensions. Returns (width, height, lines)."""
        ...


@dataclass(slots=True)
class TimingStats:
    """Timing statistics for pipeline stages."""

    decode_resize_ms: float = 0.0
    saliency_ms: float = 0.0
    segmentation_ms: float = 0.0
    scoring_ms: float = 0.0
    render_ms: float = 0.0
    total_ms: float = 0.0

    def to_dict(self) -> dict[str, float]:
        """Convert to dictionary for logging/JSON."""
        return {
            "decode_resize_ms": self.decode_resize_ms,
            "saliency_ms": self.saliency_ms,
            "segmentation_ms": self.segmentation_ms,
            "scoring_ms": self.scoring_ms,
            "render_ms": self.render_ms,
            "total_ms": self.total_ms,
        }


@dataclass(slots=True)
class MemoryStats:
    """Memory usage statistics."""

    rss_mb: float = 0.0
    vram_mb: float | None = None  # None if no GPU

    def to_dict(self) -> dict[str, float | None]:
        """Convert to dictionary for logging/JSON."""
        return {
            "rss_mb": self.rss_mb,
            "vram_mb": self.vram_mb,
        }


@dataclass(slots=True)
class BenchmarkResult:
    """Complete benchmark results for a pipeline run."""

    timing: TimingStats = field(default_factory=TimingStats)
    memory: MemoryStats = field(default_factory=MemoryStats)
    latency_samples: list[float] = field(default_factory=list)

    @property
    def p50_ms(self) -> float:
        """50th percentile latency."""
        if not self.latency_samples:
            return 0.0
        sorted_samples = sorted(self.latency_samples)
        idx = len(sorted_samples) // 2
        return sorted_samples[idx]

    @property
    def p95_ms(self) -> float:
        """95th percentile latency."""
        if not self.latency_samples:
            return 0.0
        sorted_samples = sorted(self.latency_samples)
        idx = int(len(sorted_samples) * 0.95)
        return sorted_samples[min(idx, len(sorted_samples) - 1)]

    def to_dict(self) -> dict:
        """Convert to dictionary for logging/JSON."""
        return {
            "timing": self.timing.to_dict(),
            "memory": self.memory.to_dict(),
            "p50_ms": self.p50_ms,
            "p95_ms": self.p95_ms,
        }
