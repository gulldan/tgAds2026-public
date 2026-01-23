"""Visual saliency detection using OpenCV.

Implements saliency computation to identify visually important regions
in banner images. Uses StaticSaliencyFineGrained as primary method
with SpectralResidual as fallback.
"""

from __future__ import annotations

import logging
from enum import Enum
from typing import TYPE_CHECKING

import cv2
import numpy as np

from .types import Rect

if TYPE_CHECKING:
    from numpy.typing import NDArray

logger = logging.getLogger(__name__)

# Default size for saliency computation (long side)
DEFAULT_ANALYSIS_SIZE = 384
MAX_ANALYSIS_SIZE = 512

# Numerical tolerance for comparisons
_EPSILON = 1e-6


class SaliencyMethod(str, Enum):
    """Available saliency computation methods."""

    FINE_GRAINED = "fine_grained"
    SPECTRAL_RESIDUAL = "spectral_residual"
    COMBINED = "combined"


def resize_for_analysis(
    image: NDArray[np.uint8],
    max_size: int = DEFAULT_ANALYSIS_SIZE,
) -> tuple[NDArray[np.uint8], float]:
    """Downscale image for efficient analysis.

    Args:
        image: Input BGR image.
        max_size: Maximum size for the longest side.

    Returns:
        Tuple of (resized_image, scale_factor).
        scale_factor is original_size / new_size.
    """
    h, w = image.shape[:2]
    longest = max(h, w)

    if longest <= max_size:
        return image, 1.0

    scale = max_size / longest
    new_w = int(w * scale)
    new_h = int(h * scale)

    resized = cv2.resize(image, (new_w, new_h), interpolation=cv2.INTER_AREA)
    return resized, 1.0 / scale


def _compute_fine_grained(image: NDArray[np.uint8]) -> NDArray[np.float32] | None:
    """Compute saliency using StaticSaliencyFineGrained.

    This method provides detailed saliency maps but may be slower.
    """
    try:
        saliency = cv2.saliency.StaticSaliencyFineGrained_create()
        success, saliency_map = saliency.computeSaliency(image)
        if success and saliency_map is not None:
            return saliency_map.astype(np.float32)
    except Exception:
        logger.warning("StaticSaliencyFineGrained failed", exc_info=True)
    return None


def _compute_spectral_residual(image: NDArray[np.uint8]) -> NDArray[np.float32] | None:
    """Compute saliency using SpectralResidual method.

    This is faster but less detailed than FineGrained.
    Good for fallback or as additional channel.
    """
    try:
        saliency = cv2.saliency.StaticSaliencySpectralResidual_create()
        success, saliency_map = saliency.computeSaliency(image)
        if success and saliency_map is not None:
            return saliency_map.astype(np.float32)
    except Exception:
        logger.warning("StaticSaliencySpectralResidual failed", exc_info=True)
    return None


def _normalize_saliency(saliency_map: NDArray[np.float32]) -> NDArray[np.float32]:
    """Normalize saliency map to 0-1 range."""
    min_val = saliency_map.min()
    max_val = saliency_map.max()

    if max_val - min_val < _EPSILON:
        return np.zeros_like(saliency_map)

    normalized = (saliency_map - min_val) / (max_val - min_val)
    return normalized.astype(np.float32)


def _apply_light_blur(saliency_map: NDArray[np.float32], ksize: int = 5) -> NDArray[np.float32]:
    """Apply light Gaussian blur to smooth saliency map."""
    if ksize % 2 == 0:
        ksize += 1
    blurred = cv2.GaussianBlur(saliency_map, (ksize, ksize), 0)
    return blurred.astype(np.float32)


def compute_saliency(
    image: NDArray[np.uint8],
    method: SaliencyMethod = SaliencyMethod.FINE_GRAINED,
    analysis_size: int = DEFAULT_ANALYSIS_SIZE,
    blur_ksize: int = 5,
) -> NDArray[np.float32]:
    """Compute normalized saliency map from image.

    Args:
        image: Input BGR image (any size).
        method: Saliency computation method to use.
        analysis_size: Size to downscale image for analysis.
        blur_ksize: Kernel size for post-processing blur.

    Returns:
        Saliency map normalized to 0-1, same size as input image.
        Higher values indicate more visually salient regions.
    """
    h, w = image.shape[:2]

    # Downscale for efficiency
    small_image, scale = resize_for_analysis(image, analysis_size)

    # Compute saliency based on method
    saliency_map: NDArray[np.float32] | None = None

    if method == SaliencyMethod.FINE_GRAINED:
        saliency_map = _compute_fine_grained(small_image)
        if saliency_map is None:
            # Fallback to spectral residual
            logger.info("Falling back to SpectralResidual saliency")
            saliency_map = _compute_spectral_residual(small_image)

    elif method == SaliencyMethod.SPECTRAL_RESIDUAL:
        saliency_map = _compute_spectral_residual(small_image)
        if saliency_map is None:
            # Fallback to fine grained
            logger.info("Falling back to FineGrained saliency")
            saliency_map = _compute_fine_grained(small_image)

    elif method == SaliencyMethod.COMBINED:
        # Combine both methods
        fine = _compute_fine_grained(small_image)
        spectral = _compute_spectral_residual(small_image)

        if fine is not None and spectral is not None:
            # Weighted combination
            fine_norm = _normalize_saliency(fine)
            spectral_norm = _normalize_saliency(spectral)
            saliency_map = (0.7 * fine_norm + 0.3 * spectral_norm).astype(np.float32)
        elif fine is not None:
            saliency_map = fine
        elif spectral is not None:
            saliency_map = spectral

    # Handle complete failure
    if saliency_map is None:
        logger.warning("All saliency methods failed, returning zero map")
        return np.zeros((h, w), dtype=np.float32)

    # Normalize to 0-1
    saliency_map = _normalize_saliency(saliency_map)

    # Apply light blur for smoother results
    saliency_map = _apply_light_blur(saliency_map, blur_ksize)

    # Rescale back to original size if needed
    if scale > 1.0:
        saliency_map = cv2.resize(saliency_map, (w, h), interpolation=cv2.INTER_LINEAR)

    return saliency_map.astype(np.float32)


def threshold_saliency(
    saliency_map: NDArray[np.float32],
    threshold: float | None = None,
    *,
    use_otsu: bool = True,
) -> NDArray[np.uint8]:
    """Create binary mask from saliency map.

    Args:
        saliency_map: Normalized saliency map (0-1).
        threshold: Fixed threshold (0-1). If None and use_otsu=True, uses Otsu.
        use_otsu: Use Otsu's method for automatic threshold.

    Returns:
        Binary mask (0 or 255).
    """
    # Convert to 8-bit for thresholding
    saliency_8bit = (saliency_map * 255).astype(np.uint8)

    if threshold is not None:
        thresh_val = int(threshold * 255)
        _, binary = cv2.threshold(saliency_8bit, thresh_val, 255, cv2.THRESH_BINARY)
    elif use_otsu:
        _, binary = cv2.threshold(saliency_8bit, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    else:
        # Default threshold at 0.5
        _, binary = cv2.threshold(saliency_8bit, 127, 255, cv2.THRESH_BINARY)

    return binary


def find_salient_regions(
    saliency_map: NDArray[np.float32],
    threshold: float | None = None,
    min_area_ratio: float = 0.01,
    max_regions: int = 3,
) -> list[Rect]:
    """Find connected regions of high saliency.

    Args:
        saliency_map: Normalized saliency map (0-1).
        threshold: Threshold for binarization. None for Otsu.
        min_area_ratio: Minimum region area as ratio of image area.
        max_regions: Maximum number of regions to return.

    Returns:
        List of bounding boxes for salient regions, sorted by area (largest first).
    """
    h, w = saliency_map.shape[:2]
    total_area = h * w
    min_area = int(total_area * min_area_ratio)

    # Binarize
    binary = threshold_saliency(saliency_map, threshold)

    # Find connected components
    num_labels, _labels, stats, _ = cv2.connectedComponentsWithStats(binary, connectivity=8)

    regions: list[tuple[int, Rect]] = []

    # Skip label 0 (background)
    for label_idx in range(1, num_labels):
        area = stats[label_idx, cv2.CC_STAT_AREA]
        if area < min_area:
            continue

        x = stats[label_idx, cv2.CC_STAT_LEFT]
        y = stats[label_idx, cv2.CC_STAT_TOP]
        width = stats[label_idx, cv2.CC_STAT_WIDTH]
        height = stats[label_idx, cv2.CC_STAT_HEIGHT]

        regions.append((area, Rect(x, y, width, height)))

    # Sort by area (largest first)
    regions.sort(key=lambda r: r[0], reverse=True)

    # Return top K
    return [r[1] for r in regions[:max_regions]]


def expand_boxes_for_sam(
    boxes: list[Rect],
    image_width: int,
    image_height: int,
    expand_ratio: float = 0.15,
) -> list[Rect]:
    """Expand bounding boxes for MobileSAM prompts.

    Args:
        boxes: Input bounding boxes.
        image_width: Image width for clamping.
        image_height: Image height for clamping.
        expand_ratio: Ratio to expand boxes (0.15 = 15% on each side).

    Returns:
        Expanded and clamped bounding boxes.
    """
    expanded: list[Rect] = []

    for box in boxes:
        # Calculate expansion
        expand_w = int(box.width * expand_ratio)
        expand_h = int(box.height * expand_ratio)

        # Expand
        new_x = max(0, box.x - expand_w)
        new_y = max(0, box.y - expand_h)
        new_w = min(box.width + 2 * expand_w, image_width - new_x)
        new_h = min(box.height + 2 * expand_h, image_height - new_y)

        expanded.append(Rect(new_x, new_y, new_w, new_h))

    return expanded


class OpenCVSaliencyComputer:
    """OpenCV-based saliency computer implementing SaliencyComputer protocol.

    Provides caching and configurable parameters.
    """

    __slots__ = ("_analysis_size", "_blur_ksize", "_cache_enabled", "_method")

    def __init__(
        self,
        method: SaliencyMethod = SaliencyMethod.FINE_GRAINED,
        analysis_size: int = DEFAULT_ANALYSIS_SIZE,
        blur_ksize: int = 5,
    ) -> None:
        """Initialize saliency computer.

        Args:
            method: Saliency computation method.
            analysis_size: Size for downscaling during analysis.
            blur_ksize: Blur kernel size for post-processing.
        """
        self._method = method
        self._analysis_size = min(analysis_size, MAX_ANALYSIS_SIZE)
        self._blur_ksize = blur_ksize
        self._cache_enabled = False

    def compute(self, image: NDArray[np.uint8]) -> NDArray[np.float32]:
        """Compute saliency map from BGR image.

        Args:
            image: Input BGR image.

        Returns:
            Saliency map normalized to 0-1, same size as input.
        """
        return compute_saliency(
            image,
            method=self._method,
            analysis_size=self._analysis_size,
            blur_ksize=self._blur_ksize,
        )

    def find_regions(
        self,
        image: NDArray[np.uint8],
        max_regions: int = 3,
        *,
        expand_for_sam: bool = True,
    ) -> tuple[NDArray[np.float32], list[Rect]]:
        """Compute saliency and find salient regions.

        Args:
            image: Input BGR image.
            max_regions: Maximum regions to return.
            expand_for_sam: Expand boxes for SAM prompts.

        Returns:
            Tuple of (saliency_map, bounding_boxes).
        """
        h, w = image.shape[:2]

        saliency_map = self.compute(image)
        regions = find_salient_regions(saliency_map, max_regions=max_regions)

        if expand_for_sam and regions:
            regions = expand_boxes_for_sam(regions, w, h)

        return saliency_map, regions
