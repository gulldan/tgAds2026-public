"""Tests for text_placement.busyness module."""

from __future__ import annotations

import numpy as np

from app.text_placement.busyness import (
    BusynessMethod,
    OpenCVBusynessComputer,
    compute_busyness,
    compute_local_contrast,
    compute_luminance_uniformity,
)


class TestComputeBusyness:
    """Tests for compute_busyness function."""

    def test_output_shape(self, sample_rgb_image):
        """Test that output has same shape as input."""
        busyness = compute_busyness(sample_rgb_image)

        h, w = sample_rgb_image.shape[:2]
        assert busyness.shape == (h, w)

    def test_output_range(self, sample_rgb_image):
        """Test that output is normalized to 0-1."""
        busyness = compute_busyness(sample_rgb_image)

        assert busyness.min() >= 0.0
        assert busyness.max() <= 1.0

    def test_output_dtype(self, sample_rgb_image):
        """Test that output is float32."""
        busyness = compute_busyness(sample_rgb_image)
        assert busyness.dtype == np.float32

    def test_different_methods(self, sample_rgb_image):
        """Test different busyness methods produce results."""
        for method in BusynessMethod:
            busyness = compute_busyness(sample_rgb_image, method=method)
            assert busyness.shape == sample_rgb_image.shape[:2]
            assert busyness.dtype == np.float32

    def test_noisy_image_higher_busyness(self, noisy_image, uniform_image):
        """Test that noisy image has higher busyness than uniform."""
        noisy_busyness = compute_busyness(noisy_image)
        uniform_busyness = compute_busyness(uniform_image)

        # Noisy image should have higher average busyness
        assert noisy_busyness.mean() > uniform_busyness.mean()

    def test_uniform_image_low_busyness(self, uniform_image):
        """Test that uniform image has low busyness."""
        busyness = compute_busyness(uniform_image)

        # Most of uniform image should have very low busyness
        assert busyness.mean() < 0.1


class TestComputeLocalContrast:
    """Tests for compute_local_contrast function."""

    def test_output_shape(self, sample_rgb_image):
        """Test output shape."""
        contrast = compute_local_contrast(sample_rgb_image)
        h, w = sample_rgb_image.shape[:2]
        assert contrast.shape == (h, w)

    def test_output_range(self, sample_rgb_image):
        """Test output is normalized."""
        contrast = compute_local_contrast(sample_rgb_image)
        assert contrast.min() >= 0.0
        assert contrast.max() <= 1.0

    def test_uniform_low_contrast(self, uniform_image):
        """Test that uniform image has low contrast."""
        contrast = compute_local_contrast(uniform_image)
        assert contrast.mean() < 0.1

    def test_noisy_high_contrast(self, noisy_image):
        """Test that noisy image has high contrast."""
        contrast = compute_local_contrast(noisy_image)
        # Noisy image should have some contrast
        assert contrast.mean() > 0


class TestComputeLuminanceUniformity:
    """Tests for compute_luminance_uniformity function."""

    def test_output_shape(self, sample_rgb_image):
        """Test output shape."""
        uniformity = compute_luminance_uniformity(sample_rgb_image)
        h, w = sample_rgb_image.shape[:2]
        assert uniformity.shape == (h, w)

    def test_output_range(self, sample_rgb_image):
        """Test output is normalized."""
        uniformity = compute_luminance_uniformity(sample_rgb_image)
        assert uniformity.min() >= 0.0
        assert uniformity.max() <= 1.0

    def test_uniform_high_uniformity(self, uniform_image):
        """Test that uniform image has high uniformity."""
        uniformity = compute_luminance_uniformity(uniform_image)
        # Uniform image should have high uniformity
        assert uniformity.mean() > 0.9

    def test_inverse_of_contrast(self, sample_rgb_image):
        """Test that uniformity is inverse of contrast."""
        contrast = compute_local_contrast(sample_rgb_image)
        uniformity = compute_luminance_uniformity(sample_rgb_image)

        # They should sum to approximately 1
        total = contrast + uniformity
        assert np.allclose(total, 1.0, atol=0.01)


class TestOpenCVBusynessComputer:
    """Tests for OpenCVBusynessComputer class."""

    def test_compute(self, sample_rgb_image):
        """Test compute method."""
        computer = OpenCVBusynessComputer()
        busyness = computer.compute(sample_rgb_image)

        assert busyness.shape == sample_rgb_image.shape[:2]
        assert busyness.dtype == np.float32
        assert busyness.min() >= 0.0
        assert busyness.max() <= 1.0

    def test_different_methods(self, sample_rgb_image):
        """Test with different methods."""
        for method in BusynessMethod:
            computer = OpenCVBusynessComputer(method=method)
            busyness = computer.compute(sample_rgb_image)
            assert busyness.shape == sample_rgb_image.shape[:2]

    def test_different_analysis_sizes(self, sample_rgb_image):
        """Test with different analysis sizes."""
        for size in [256, 384, 512]:
            computer = OpenCVBusynessComputer(analysis_size=size)
            busyness = computer.compute(sample_rgb_image)
            # Output should always match input size
            assert busyness.shape == sample_rgb_image.shape[:2]

    def test_different_block_sizes(self, sample_rgb_image):
        """Test with different block sizes."""
        for block_size in [8, 16, 32]:
            computer = OpenCVBusynessComputer(block_size=block_size)
            busyness = computer.compute(sample_rgb_image)
            assert busyness.shape == sample_rgb_image.shape[:2]
