"""Image busyness/texture analysis.

Computes a busyness map identifying areas with high texture detail
or noise where text would be difficult to read.
"""

from __future__ import annotations

import logging
from enum import Enum
from typing import TYPE_CHECKING

import cv2
import numpy as np

if TYPE_CHECKING:
    from numpy.typing import NDArray

logger = logging.getLogger(__name__)

# Default analysis size (long side)
DEFAULT_ANALYSIS_SIZE = 384

# Constants for numerical comparisons
_EPSILON = 1e-6
_RGB_CHANNELS = 3


class BusynessMethod(str, Enum):
    """Available busyness computation methods."""

    LAPLACIAN = "laplacian"
    SOBEL = "sobel"
    COMBINED = "combined"


def _resize_for_analysis(
    image: NDArray[np.uint8],
    max_size: int = DEFAULT_ANALYSIS_SIZE,
) -> tuple[NDArray[np.uint8], float]:
    """Downscale image for efficient analysis."""
    h, w = image.shape[:2]
    longest = max(h, w)

    if longest <= max_size:
        return image, 1.0

    scale = max_size / longest
    new_w = int(w * scale)
    new_h = int(h * scale)

    resized = cv2.resize(image, (new_w, new_h), interpolation=cv2.INTER_AREA)
    return resized, 1.0 / scale


def _compute_laplacian_busyness(gray: NDArray[np.uint8]) -> NDArray[np.float32]:
    """Compute busyness using Laplacian operator.

    Laplacian highlights edges and high-frequency content.
    """
    # Apply Gaussian blur first to reduce noise
    blurred = cv2.GaussianBlur(gray, (3, 3), 0)

    # Compute Laplacian
    laplacian = cv2.Laplacian(blurred, cv2.CV_64F)

    # Take absolute value and convert to float32
    return np.abs(laplacian).astype(np.float32)


def _compute_sobel_busyness(gray: NDArray[np.uint8]) -> NDArray[np.float32]:
    """Compute busyness using Sobel magnitude.

    Sobel detects edges in both x and y directions.
    """
    # Apply Gaussian blur first
    blurred = cv2.GaussianBlur(gray, (3, 3), 0)

    # Compute Sobel in both directions
    sobel_x = cv2.Sobel(blurred, cv2.CV_64F, 1, 0, ksize=3)
    sobel_y = cv2.Sobel(blurred, cv2.CV_64F, 0, 1, ksize=3)

    # Compute magnitude
    return np.sqrt(sobel_x**2 + sobel_y**2).astype(np.float32)


def _normalize_busyness(busyness: NDArray[np.float32]) -> NDArray[np.float32]:
    """Normalize busyness map to 0-1 range."""
    min_val = busyness.min()
    max_val = busyness.max()

    if max_val - min_val < _EPSILON:
        return np.zeros_like(busyness)

    normalized = (busyness - min_val) / (max_val - min_val)
    return normalized.astype(np.float32)


def _apply_block_averaging(
    busyness: NDArray[np.float32],
    block_size: int = 16,
) -> NDArray[np.float32]:
    """Apply block averaging to smooth busyness map.

    This provides a more stable measure of local texture complexity.
    """
    h, w = busyness.shape
    result = busyness.copy()

    # Use box filter for efficient averaging
    kernel_size = min(block_size, min(h, w) // 4)
    if kernel_size > 1:
        result = cv2.blur(result, (kernel_size, kernel_size))

    return result.astype(np.float32)


def compute_busyness(
    image: NDArray[np.uint8],
    method: BusynessMethod = BusynessMethod.COMBINED,
    analysis_size: int = DEFAULT_ANALYSIS_SIZE,
    block_size: int = 16,
) -> NDArray[np.float32]:
    """Compute normalized busyness map from image.

    Args:
        image: Input BGR image.
        method: Busyness computation method.
        analysis_size: Size for downscaling during analysis.
        block_size: Block size for local averaging.

    Returns:
        Busyness map normalized to 0-1, same size as input.
        Higher values indicate busier/noisier regions.
    """
    h, w = image.shape[:2]

    # Downscale for efficiency
    small_image, scale = _resize_for_analysis(image, analysis_size)

    # Convert to grayscale
    is_color = len(small_image.shape) == _RGB_CHANNELS
    gray = cv2.cvtColor(small_image, cv2.COLOR_BGR2GRAY) if is_color else small_image

    # Compute busyness based on method
    if method == BusynessMethod.LAPLACIAN:
        busyness = _compute_laplacian_busyness(gray)
    elif method == BusynessMethod.SOBEL:
        busyness = _compute_sobel_busyness(gray)
    elif method == BusynessMethod.COMBINED:
        laplacian = _compute_laplacian_busyness(gray)
        sobel = _compute_sobel_busyness(gray)

        # Normalize each before combining
        laplacian_norm = _normalize_busyness(laplacian)
        sobel_norm = _normalize_busyness(sobel)

        # Weighted combination
        busyness = 0.5 * laplacian_norm + 0.5 * sobel_norm
    else:
        busyness = _compute_laplacian_busyness(gray)

    # Normalize
    busyness = _normalize_busyness(busyness)

    # Apply block averaging for stability
    busyness = _apply_block_averaging(busyness, block_size)

    # Re-normalize after averaging
    busyness = _normalize_busyness(busyness)

    # Resize to original dimensions if needed
    if scale > 1.0:
        busyness = cv2.resize(busyness, (w, h), interpolation=cv2.INTER_LINEAR)

    return busyness.astype(np.float32)


def compute_local_contrast(
    image: NDArray[np.uint8],
    window_size: int = 32,
) -> NDArray[np.float32]:
    """Compute local contrast map.

    This can be useful for determining text readability.

    Args:
        image: Input BGR image.
        window_size: Size of local window for contrast computation.

    Returns:
        Local contrast map normalized to 0-1.
    """
    # Convert to grayscale
    is_color = len(image.shape) == _RGB_CHANNELS
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY).astype(np.float32) if is_color else image.astype(np.float32)

    # Compute local mean using box filter
    local_mean = cv2.blur(gray, (window_size, window_size))

    # Compute local variance
    local_var = cv2.blur(gray**2, (window_size, window_size)) - local_mean**2
    local_std = np.sqrt(np.maximum(local_var, 0))

    # Normalize
    max_std = local_std.max()
    contrast = local_std / max_std if max_std > _EPSILON else np.zeros_like(local_std)

    return contrast.astype(np.float32)


def compute_luminance_uniformity(
    image: NDArray[np.uint8],
    window_size: int = 32,
) -> NDArray[np.float32]:
    """Compute luminance uniformity map.

    Uniform regions are better for text placement.

    Args:
        image: Input BGR image.
        window_size: Size of local window.

    Returns:
        Uniformity map (0-1, higher = more uniform).
    """
    # Compute local contrast
    contrast = compute_local_contrast(image, window_size)

    # Invert: low contrast = high uniformity
    uniformity = 1.0 - contrast

    return uniformity.astype(np.float32)


class OpenCVBusynessComputer:
    """OpenCV-based busyness computer implementing BusynessComputer protocol."""

    __slots__ = ("_analysis_size", "_block_size", "_method")

    def __init__(
        self,
        method: BusynessMethod = BusynessMethod.COMBINED,
        analysis_size: int = DEFAULT_ANALYSIS_SIZE,
        block_size: int = 16,
    ) -> None:
        """Initialize busyness computer.

        Args:
            method: Computation method.
            analysis_size: Size for downscaling.
            block_size: Block size for averaging.
        """
        self._method = method
        self._analysis_size = analysis_size
        self._block_size = block_size

    def compute(self, image: NDArray[np.uint8]) -> NDArray[np.float32]:
        """Compute busyness map from BGR image.

        Args:
            image: Input BGR image.

        Returns:
            Busyness map normalized to 0-1.
        """
        return compute_busyness(
            image,
            method=self._method,
            analysis_size=self._analysis_size,
            block_size=self._block_size,
        )
