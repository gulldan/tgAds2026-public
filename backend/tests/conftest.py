"""Pytest configuration and fixtures for tgAds backend tests."""

from __future__ import annotations

from collections.abc import Generator
from unittest.mock import patch

import numpy as np
import pytest
from PIL import Image

from app.text_placement.pipeline import PipelineConfig, TextPlacementPipeline
from app.text_placement.segmentation import FallbackSegmenter


@pytest.fixture(autouse=True)
def use_fallback_segmenter(request: pytest.FixtureRequest) -> Generator[None]:
    """Force most tests to use FallbackSegmenter instead of MobileSAM.

    This avoids network calls to download MobileSAM ONNX models.
    Tests in test_segmentation.py are excluded to allow real MobileSAM testing.
    """
    # Skip patching for MobileSAM-specific tests
    test_file = request.fspath.basename if request.fspath else ""
    if test_file == "test_segmentation.py":
        yield
        return

    fallback = FallbackSegmenter(dilate_kernel_size=24)
    with (
        patch(
            "app.text_placement.segmentation.create_segmenter",
            return_value=fallback,
        ),
        patch(
            "app.text_placement.pipeline.create_segmenter",
            return_value=fallback,
        ),
    ):
        yield


@pytest.fixture
def pipeline_config() -> PipelineConfig:
    """Create a pipeline config that uses FallbackSegmenter."""
    return PipelineConfig(use_mobilesam=False)


@pytest.fixture
def pipeline(pipeline_config: PipelineConfig) -> TextPlacementPipeline:
    """Create a text placement pipeline configured for testing."""
    return TextPlacementPipeline(pipeline_config)


@pytest.fixture
def sample_rgb_image() -> np.ndarray:
    """Create a sample RGB image for testing (BGR format for OpenCV)."""
    # Create a 640x360 image with some patterns
    height, width = 360, 640
    image = np.zeros((height, width, 3), dtype=np.uint8)

    # Add gradient background
    for y in range(height):
        image[y, :, 0] = int(50 + (y / height) * 100)  # Blue channel
        image[y, :, 1] = int(100 + (y / height) * 50)  # Green channel
        image[y, :, 2] = int(150 - (y / height) * 50)  # Red channel

    # Add a "salient" rectangle in the center (bright area)
    center_x, center_y = width // 2, height // 2
    rect_w, rect_h = 200, 150
    x1, y1 = center_x - rect_w // 2, center_y - rect_h // 2
    x2, y2 = center_x + rect_w // 2, center_y + rect_h // 2
    image[y1:y2, x1:x2] = [255, 200, 100]  # Bright area

    return image


@pytest.fixture
def sample_pil_image(sample_rgb_image: np.ndarray) -> Image.Image:
    """Create a sample PIL image for testing."""
    import cv2

    rgb = cv2.cvtColor(sample_rgb_image, cv2.COLOR_BGR2RGB)
    return Image.fromarray(rgb)


@pytest.fixture
def large_rgb_image() -> np.ndarray:
    """Create a larger test image (1920x1080)."""
    height, width = 1080, 1920
    image = np.zeros((height, width, 3), dtype=np.uint8)

    # Gradient
    for y in range(height):
        image[y, :, 0] = int(30 + (y / height) * 80)
        image[y, :, 1] = int(60 + (y / height) * 100)
        image[y, :, 2] = int(100 + (y / height) * 80)

    # Add some "objects"
    # Object 1: top-left
    image[100:300, 100:400] = [200, 150, 100]

    # Object 2: center
    cx, cy = width // 2, height // 2
    image[cy - 150 : cy + 150, cx - 200 : cx + 200] = [255, 200, 150]

    # Object 3: bottom-right
    image[height - 300 : height - 100, width - 400 : width - 100] = [180, 220, 180]

    return image


@pytest.fixture
def noisy_image() -> np.ndarray:
    """Create a noisy/busy image for busyness testing."""
    height, width = 480, 640
    # Random noise
    image = np.random.randint(0, 256, (height, width, 3), dtype=np.uint8)
    return image


@pytest.fixture
def uniform_image() -> np.ndarray:
    """Create a uniform image (low busyness)."""
    height, width = 480, 640
    image = np.full((height, width, 3), 128, dtype=np.uint8)
    return image
