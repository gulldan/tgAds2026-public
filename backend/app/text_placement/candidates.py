"""Candidate rectangle generation and scoring for text placement.

Generates candidate positions for text and scores them based on
overlap with objects, saliency, busyness, and edge penalties.
"""

from __future__ import annotations

import logging
from dataclasses import dataclass, field
from enum import Enum
from typing import TYPE_CHECKING

import numpy as np

from .types import AnalysisResult, Rect, RectCandidate, SafeArea

if TYPE_CHECKING:
    from numpy.typing import NDArray

logger = logging.getLogger(__name__)

# Minimum size for viable candidates
_MIN_CANDIDATE_SIZE = 10
_MIN_SIZE_RATIO = 0.9


class CandidatePosition(str, Enum):
    """Predefined candidate positions."""

    TOP_LEFT = "top_left"
    TOP_CENTER = "top_center"
    TOP_RIGHT = "top_right"
    MIDDLE_LEFT = "middle_left"
    MIDDLE_CENTER = "middle_center"
    MIDDLE_RIGHT = "middle_right"
    BOTTOM_LEFT = "bottom_left"
    BOTTOM_CENTER = "bottom_center"
    BOTTOM_RIGHT = "bottom_right"
    LEFT_THIRD = "left_third"
    RIGHT_THIRD = "right_third"
    TOP_STRIP = "top_strip"
    BOTTOM_STRIP = "bottom_strip"


@dataclass(slots=True)
class ScoringConfig:
    """Configuration for candidate scoring weights.

    Lower total score = better placement.
    """

    overlap_weight: float = 3.0  # Penalty for overlapping objects
    saliency_weight: float = 1.5  # Penalty for covering salient regions
    busyness_weight: float = 1.0  # Penalty for busy/textured areas
    edge_weight: float = 0.5  # Penalty for being close to edges

    # Normalization thresholds
    overlap_threshold: float = 0.1  # Max acceptable overlap ratio
    saliency_threshold: float = 0.3  # Max acceptable saliency
    busyness_threshold: float = 0.4  # Max acceptable busyness


@dataclass(slots=True)
class CandidateConfig:
    """Configuration for candidate generation."""

    min_width_ratio: float = 0.35  # Min width as ratio of image width (larger for impact)
    max_width_ratio: float = 0.7  # Max width as ratio of image width
    min_height_ratio: float = 0.12  # Min height as ratio of image height
    max_height_ratio: float = 0.35  # Max height as ratio of image height
    safe_area: SafeArea = field(default_factory=SafeArea)


def _compute_mean_in_rect(
    array: NDArray[np.float32],
    rect: Rect,
) -> float:
    """Compute mean value within a rectangle.

    Args:
        array: 2D array (e.g., saliency or busyness map).
        rect: Rectangle to sample.

    Returns:
        Mean value in the rectangle region.
    """
    h, w = array.shape[:2]

    # Clamp rect to array bounds
    x1 = max(0, min(rect.x, w - 1))
    y1 = max(0, min(rect.y, h - 1))
    x2 = max(x1 + 1, min(rect.x2, w))
    y2 = max(y1 + 1, min(rect.y2, h))

    region = array[y1:y2, x1:x2]
    if region.size == 0:
        return 0.0

    return float(np.mean(region))


def _compute_overlap_ratio(
    mask: NDArray[np.uint8],
    rect: Rect,
) -> float:
    """Compute ratio of mask pixels within rectangle.

    Args:
        mask: Binary mask (0 or 255).
        rect: Rectangle to check.

    Returns:
        Ratio of non-zero pixels (0-1).
    """
    h, w = mask.shape[:2]

    x1 = max(0, min(rect.x, w - 1))
    y1 = max(0, min(rect.y, h - 1))
    x2 = max(x1 + 1, min(rect.x2, w))
    y2 = max(y1 + 1, min(rect.y2, h))

    region = mask[y1:y2, x1:x2]
    if region.size == 0:
        return 0.0

    return float(np.count_nonzero(region)) / region.size


def _compute_edge_penalty(
    rect: Rect,
    safe_area: Rect,
    image_width: int,
    image_height: int,
) -> float:
    """Compute penalty for being close to edges or outside safe area.

    Args:
        rect: Candidate rectangle.
        safe_area: Safe area rectangle.
        image_width: Image width.
        image_height: Image height.

    Returns:
        Edge penalty (0-1, higher = worse).
    """
    penalties = []

    # Check if rect is within safe area
    if rect.x < safe_area.x:
        penalties.append((safe_area.x - rect.x) / max(1, safe_area.x))
    if rect.y < safe_area.y:
        penalties.append((safe_area.y - rect.y) / max(1, safe_area.y))
    if rect.x2 > safe_area.x2:
        penalties.append((rect.x2 - safe_area.x2) / max(1, image_width - safe_area.x2))
    if rect.y2 > safe_area.y2:
        penalties.append((rect.y2 - safe_area.y2) / max(1, image_height - safe_area.y2))

    # Proximity to absolute edges
    edge_margin = min(image_width, image_height) * 0.03  # 3% margin
    if rect.x < edge_margin:
        penalties.append(1.0 - rect.x / edge_margin)
    if rect.y < edge_margin:
        penalties.append(1.0 - rect.y / edge_margin)
    if rect.x2 > image_width - edge_margin:
        penalties.append((rect.x2 - (image_width - edge_margin)) / edge_margin)
    if rect.y2 > image_height - edge_margin:
        penalties.append((rect.y2 - (image_height - edge_margin)) / edge_margin)

    if not penalties:
        return 0.0

    return min(1.0, max(penalties))


def _generate_corner_candidates(
    safe_area: Rect,
    width: int,
    height: int,
) -> list[tuple[Rect, str]]:
    """Generate candidates at corners of safe area."""
    candidates = []

    # Top-left
    candidates.append(
        (
            Rect(safe_area.x, safe_area.y, width, height),
            CandidatePosition.TOP_LEFT.value,
        )
    )

    # Top-right
    candidates.append(
        (
            Rect(safe_area.x2 - width, safe_area.y, width, height),
            CandidatePosition.TOP_RIGHT.value,
        )
    )

    # Bottom-left
    candidates.append(
        (
            Rect(safe_area.x, safe_area.y2 - height, width, height),
            CandidatePosition.BOTTOM_LEFT.value,
        )
    )

    # Bottom-right
    candidates.append(
        (
            Rect(safe_area.x2 - width, safe_area.y2 - height, width, height),
            CandidatePosition.BOTTOM_RIGHT.value,
        )
    )

    return candidates


def _generate_center_candidates(
    safe_area: Rect,
    width: int,
    height: int,
) -> list[tuple[Rect, str]]:
    """Generate candidates at center positions."""
    candidates = []
    cx, cy = safe_area.center

    # Top-center
    candidates.append(
        (
            Rect(cx - width // 2, safe_area.y, width, height),
            CandidatePosition.TOP_CENTER.value,
        )
    )

    # Middle-center
    candidates.append(
        (
            Rect(cx - width // 2, cy - height // 2, width, height),
            CandidatePosition.MIDDLE_CENTER.value,
        )
    )

    # Bottom-center
    candidates.append(
        (
            Rect(cx - width // 2, safe_area.y2 - height, width, height),
            CandidatePosition.BOTTOM_CENTER.value,
        )
    )

    return candidates


def _generate_side_candidates(
    safe_area: Rect,
    width: int,
    height: int,
) -> list[tuple[Rect, str]]:
    """Generate candidates on sides."""
    candidates = []
    _, cy = safe_area.center

    # Middle-left
    candidates.append(
        (
            Rect(safe_area.x, cy - height // 2, width, height),
            CandidatePosition.MIDDLE_LEFT.value,
        )
    )

    # Middle-right
    candidates.append(
        (
            Rect(safe_area.x2 - width, cy - height // 2, width, height),
            CandidatePosition.MIDDLE_RIGHT.value,
        )
    )

    return candidates


def _generate_third_candidates(
    safe_area: Rect,
) -> list[tuple[Rect, str]]:
    """Generate candidates covering left/right thirds."""
    candidates = []

    third_width = safe_area.width // 3
    height = int(safe_area.height * 0.3)  # 30% of safe area height
    _, cy = safe_area.center

    # Left third
    candidates.append(
        (
            Rect(safe_area.x, cy - height // 2, third_width, height),
            CandidatePosition.LEFT_THIRD.value,
        )
    )

    # Right third
    candidates.append(
        (
            Rect(safe_area.x2 - third_width, cy - height // 2, third_width, height),
            CandidatePosition.RIGHT_THIRD.value,
        )
    )

    return candidates


def _generate_strip_candidates(
    safe_area: Rect,
) -> list[tuple[Rect, str]]:
    """Generate horizontal strip candidates (top/bottom)."""
    candidates = []

    strip_width = int(safe_area.width * 0.8)  # 80% of safe area width
    strip_height = int(safe_area.height * 0.15)  # 15% of safe area height
    cx, _ = safe_area.center

    # Top strip
    candidates.append(
        (
            Rect(cx - strip_width // 2, safe_area.y, strip_width, strip_height),
            CandidatePosition.TOP_STRIP.value,
        )
    )

    # Bottom strip
    candidates.append(
        (
            Rect(cx - strip_width // 2, safe_area.y2 - strip_height, strip_width, strip_height),
            CandidatePosition.BOTTOM_STRIP.value,
        )
    )

    return candidates


def generate_candidates(
    image_width: int,
    image_height: int,
    config: CandidateConfig | None = None,
) -> list[tuple[Rect, str]]:
    """Generate candidate rectangles for text placement.

    Args:
        image_width: Image width in pixels.
        image_height: Image height in pixels.
        config: Candidate generation configuration.

    Returns:
        List of (rectangle, position_name) tuples.
    """
    if config is None:
        config = CandidateConfig()

    safe_area = config.safe_area.to_rect(image_width, image_height)

    # Calculate candidate dimensions
    width = int(image_width * (config.min_width_ratio + config.max_width_ratio) / 2)
    height = int(image_height * (config.min_height_ratio + config.max_height_ratio) / 2)

    # Clamp to safe area
    width = min(width, safe_area.width)
    height = min(height, safe_area.height)

    candidates: list[tuple[Rect, str]] = []

    # Generate all candidate types
    candidates.extend(_generate_corner_candidates(safe_area, width, height))
    candidates.extend(_generate_center_candidates(safe_area, width, height))
    candidates.extend(_generate_side_candidates(safe_area, width, height))
    candidates.extend(_generate_third_candidates(safe_area))
    candidates.extend(_generate_strip_candidates(safe_area))

    # Validate and clamp all candidates
    valid_candidates = []
    for rect, name in candidates:
        clamped = rect.clamp(image_width, image_height)
        if clamped.width > _MIN_CANDIDATE_SIZE and clamped.height > _MIN_CANDIDATE_SIZE:
            valid_candidates.append((clamped, name))

    return valid_candidates


def score_candidate(
    rect: Rect,
    analysis: AnalysisResult,
    config: ScoringConfig | None = None,
) -> RectCandidate:
    """Score a candidate rectangle.

    Args:
        rect: Candidate rectangle.
        analysis: Analysis results containing maps.
        config: Scoring configuration.

    Returns:
        RectCandidate with computed scores.
    """
    if config is None:
        config = ScoringConfig()

    w, h = analysis.original_size

    # Compute individual penalties
    overlap_penalty = _compute_overlap_ratio(analysis.object_mask, rect)
    saliency_penalty = _compute_mean_in_rect(analysis.saliency_map, rect)
    busyness_penalty = _compute_mean_in_rect(analysis.busyness_map, rect)
    edge_penalty = _compute_edge_penalty(rect, analysis.safe_area, w, h)

    # Compute weighted total score
    total_score = (
        config.overlap_weight * overlap_penalty
        + config.saliency_weight * saliency_penalty
        + config.busyness_weight * busyness_penalty
        + config.edge_weight * edge_penalty
    )

    return RectCandidate(
        rect=rect,
        score=total_score,
        overlap_penalty=overlap_penalty,
        saliency_penalty=saliency_penalty,
        busyness_penalty=busyness_penalty,
        edge_penalty=edge_penalty,
    )


class CandidateGenerator:
    """Generates and scores candidate rectangles for text placement.

    Implements configurable candidate generation with multi-factor scoring.
    """

    __slots__ = ("_candidate_config", "_scoring_config")

    def __init__(
        self,
        candidate_config: CandidateConfig | None = None,
        scoring_config: ScoringConfig | None = None,
    ) -> None:
        """Initialize candidate generator.

        Args:
            candidate_config: Configuration for candidate generation.
            scoring_config: Configuration for scoring weights.
        """
        self._candidate_config = candidate_config or CandidateConfig()
        self._scoring_config = scoring_config or ScoringConfig()

    def generate_and_score(
        self,
        analysis: AnalysisResult,
        top_k: int = 5,
    ) -> list[RectCandidate]:
        """Generate candidates and score them.

        Args:
            analysis: Analysis results.
            top_k: Number of top candidates to return.

        Returns:
            List of scored candidates, sorted by score (best first).
        """
        w, h = analysis.original_size

        # Generate raw candidates
        raw_candidates = generate_candidates(w, h, self._candidate_config)

        # Score each candidate
        scored = []
        for rect, position_name in raw_candidates:
            candidate = score_candidate(rect, analysis, self._scoring_config)
            candidate.position_name = position_name
            scored.append(candidate)

        # Sort by score (lower is better)
        scored.sort(key=lambda c: c.score)

        return scored[:top_k]

    def get_best_candidate(
        self,
        analysis: AnalysisResult,
    ) -> RectCandidate | None:
        """Get the single best candidate.

        Args:
            analysis: Analysis results.

        Returns:
            Best candidate or None if no valid candidates.
        """
        candidates = self.generate_and_score(analysis, top_k=1)
        return candidates[0] if candidates else None

    def generate_for_text_size(
        self,
        analysis: AnalysisResult,
        text_width: int,
        text_height: int,
        padding: int = 20,
        top_k: int = 5,
    ) -> list[RectCandidate]:
        """Generate candidates sized for specific text dimensions.

        Args:
            analysis: Analysis results.
            text_width: Required text width.
            text_height: Required text height.
            padding: Padding around text.
            top_k: Number of candidates to return.

        Returns:
            Scored candidates optimized for text size.
        """
        w, h = analysis.original_size
        safe_area = self._candidate_config.safe_area.to_rect(w, h)

        # Required rect size
        req_width = text_width + 2 * padding
        req_height = text_height + 2 * padding

        # Generate candidates with specific size
        candidates: list[tuple[Rect, str]] = []

        # Try all standard positions
        positions = [
            (safe_area.x, safe_area.y, CandidatePosition.TOP_LEFT.value),
            (safe_area.x + (safe_area.width - req_width) // 2, safe_area.y, CandidatePosition.TOP_CENTER.value),
            (safe_area.x2 - req_width, safe_area.y, CandidatePosition.TOP_RIGHT.value),
            (safe_area.x, safe_area.y + (safe_area.height - req_height) // 2, CandidatePosition.MIDDLE_LEFT.value),
            (
                safe_area.x + (safe_area.width - req_width) // 2,
                safe_area.y + (safe_area.height - req_height) // 2,
                CandidatePosition.MIDDLE_CENTER.value,
            ),
            (
                safe_area.x2 - req_width,
                safe_area.y + (safe_area.height - req_height) // 2,
                CandidatePosition.MIDDLE_RIGHT.value,
            ),
            (safe_area.x, safe_area.y2 - req_height, CandidatePosition.BOTTOM_LEFT.value),
            (
                safe_area.x + (safe_area.width - req_width) // 2,
                safe_area.y2 - req_height,
                CandidatePosition.BOTTOM_CENTER.value,
            ),
            (safe_area.x2 - req_width, safe_area.y2 - req_height, CandidatePosition.BOTTOM_RIGHT.value),
        ]

        for x, y, name in positions:
            rect = Rect(x, y, req_width, req_height)
            clamped = rect.clamp(w, h)
            if clamped.width >= req_width * _MIN_SIZE_RATIO and clamped.height >= req_height * _MIN_SIZE_RATIO:
                candidates.append((clamped, name))

        # Score candidates
        scored = []
        for rect, position_name in candidates:
            candidate = score_candidate(rect, analysis, self._scoring_config)
            candidate.position_name = position_name
            scored.append(candidate)

        scored.sort(key=lambda c: c.score)
        return scored[:top_k]
