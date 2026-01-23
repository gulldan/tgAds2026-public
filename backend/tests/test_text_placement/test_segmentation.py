"""Tests for MobileSAM segmentation module."""

from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING
from unittest.mock import MagicMock, patch

import cv2
import numpy as np
import pytest

from app.text_placement.segmentation import (
    FallbackSegmenter,
    MobileSAMSegmenter,
    _download_model,
    _get_default_model_dir,
    _preprocess_for_sam,
    _validate_trusted_host,
)
from app.text_placement.types import Rect

if TYPE_CHECKING:
    from numpy.typing import NDArray


def _create_test_image(width: int = 640, height: int = 360) -> NDArray[np.uint8]:
    """Create a test image with a distinct object."""
    image = np.zeros((height, width, 3), dtype=np.uint8)
    image[:] = (30, 30, 30)  # Dark background
    # Add a white rectangle as 'object'
    cv2.rectangle(image, (150, 80), (350, 230), (200, 200, 200), -1)
    return image


def _mobilesam_models_available() -> bool:
    """Check if MobileSAM models are downloaded."""
    model_dir = _get_default_model_dir()
    encoder_path = model_dir / "mobile_sam_image_encoder.onnx"
    decoder_path = model_dir / "sam_mask_decoder_single.onnx"
    return encoder_path.exists() and decoder_path.exists()


# Skip all MobileSAM tests if models not available
mobilesam_available = pytest.mark.skipif(
    not _mobilesam_models_available(),
    reason="MobileSAM models not downloaded",
)


class TestTrustedHostValidation:
    """Tests for trusted host validation."""

    def test_huggingface_trusted(self) -> None:
        """Test that huggingface.co is trusted."""
        _validate_trusted_host("huggingface.co")  # Should not raise

    def test_cdn_hosts_trusted(self) -> None:
        """Test that Hugging Face CDN hosts are trusted."""
        trusted_hosts = [
            "cdn-lfs.hf.co",
            "cdn-lfs.huggingface.co",
            "cdn-lfs-us-1.hf.co",
            "cdn-lfs-eu-1.hf.co",
        ]
        for host in trusted_hosts:
            _validate_trusted_host(host)  # Should not raise

    def test_untrusted_host_raises(self) -> None:
        """Test that untrusted hosts raise ValueError."""
        with pytest.raises(ValueError, match="Untrusted model host"):
            _validate_trusted_host("malicious.com")

    def test_none_host_raises(self) -> None:
        """Test that None host raises ValueError."""
        with pytest.raises(ValueError, match="Untrusted model host"):
            _validate_trusted_host(None)


class TestDownloadModel:
    """Tests for model download functionality."""

    def test_skip_if_exists(self, tmp_path: Path) -> None:
        """Test that download is skipped if file already exists."""
        model_path = tmp_path / "model.onnx"
        model_path.write_bytes(b"existing model content")

        # Should not make any HTTP calls
        _download_model("https://huggingface.co/test/model.onnx", model_path)
        assert model_path.read_bytes() == b"existing model content"

    def test_creates_parent_directories(self, tmp_path: Path) -> None:
        """Test that parent directories are created."""
        model_path = tmp_path / "nested" / "dir" / "model.onnx"

        mock_response = MagicMock()
        mock_response.status = 200
        mock_response.read.return_value = b"model content"
        mock_response.getheader.return_value = None

        with patch("http.client.HTTPSConnection") as mock_conn_class:
            mock_conn = MagicMock()
            mock_conn.getresponse.return_value = mock_response
            mock_conn_class.return_value = mock_conn

            _download_model("https://huggingface.co/test/model.onnx", model_path)

        assert model_path.parent.exists()
        assert model_path.read_bytes() == b"model content"

    def test_follows_redirect(self, tmp_path: Path) -> None:
        """Test that redirects are followed."""
        model_path = tmp_path / "model.onnx"

        # First response: 302 redirect
        redirect_response = MagicMock()
        redirect_response.status = 302
        redirect_response.getheader.return_value = "https://cdn-lfs.hf.co/actual/model.onnx"

        # Second response: 200 OK
        final_response = MagicMock()
        final_response.status = 200
        final_response.read.return_value = b"model content"
        final_response.getheader.return_value = None

        with patch("http.client.HTTPSConnection") as mock_conn_class:
            mock_conn1 = MagicMock()
            mock_conn1.getresponse.return_value = redirect_response

            mock_conn2 = MagicMock()
            mock_conn2.getresponse.return_value = final_response

            mock_conn_class.side_effect = [mock_conn1, mock_conn2]

            _download_model("https://huggingface.co/test/model.onnx", model_path)

        assert model_path.read_bytes() == b"model content"
        assert mock_conn_class.call_count == 2

    def test_follows_multiple_redirects(self, tmp_path: Path) -> None:
        """Test that multiple redirects are followed."""
        model_path = tmp_path / "model.onnx"

        # First redirect
        redirect1 = MagicMock()
        redirect1.status = 301
        redirect1.getheader.return_value = "https://cdn-lfs.hf.co/step1"

        # Second redirect
        redirect2 = MagicMock()
        redirect2.status = 302
        redirect2.getheader.return_value = "https://cdn-lfs-us-1.hf.co/final"

        # Final response
        final_response = MagicMock()
        final_response.status = 200
        final_response.read.return_value = b"final content"

        with patch("http.client.HTTPSConnection") as mock_conn_class:
            conns = []
            for resp in [redirect1, redirect2, final_response]:
                conn = MagicMock()
                conn.getresponse.return_value = resp
                conns.append(conn)
            mock_conn_class.side_effect = conns

            _download_model("https://huggingface.co/test/model.onnx", model_path)

        assert model_path.read_bytes() == b"final content"
        assert mock_conn_class.call_count == 3

    def test_redirect_to_untrusted_host_raises(self, tmp_path: Path) -> None:
        """Test that redirect to untrusted host raises error."""
        model_path = tmp_path / "model.onnx"

        redirect_response = MagicMock()
        redirect_response.status = 302
        redirect_response.getheader.return_value = "https://malicious.com/evil.onnx"

        with patch("http.client.HTTPSConnection") as mock_conn_class:
            mock_conn = MagicMock()
            mock_conn.getresponse.return_value = redirect_response
            mock_conn_class.return_value = mock_conn

            with pytest.raises(ValueError, match="Untrusted model host"):
                _download_model("https://huggingface.co/test/model.onnx", model_path)

    def test_max_redirects_exceeded(self, tmp_path: Path) -> None:
        """Test that too many redirects raises error."""
        model_path = tmp_path / "model.onnx"

        # Create 6 redirect responses (max is 5)
        with patch("http.client.HTTPSConnection") as mock_conn_class:
            conns = []
            for i in range(6):
                redirect_response = MagicMock()
                redirect_response.status = 302
                redirect_response.getheader.return_value = f"https://cdn-lfs.hf.co/redirect{i}"
                conn = MagicMock()
                conn.getresponse.return_value = redirect_response
                conns.append(conn)
            mock_conn_class.side_effect = conns

            with pytest.raises(OSError, match="Too many redirects"):
                _download_model("https://huggingface.co/test/model.onnx", model_path)

    def test_redirect_without_location_raises(self, tmp_path: Path) -> None:
        """Test that redirect without Location header raises error."""
        model_path = tmp_path / "model.onnx"

        redirect_response = MagicMock()
        redirect_response.status = 302
        redirect_response.getheader.return_value = None  # No Location header

        with patch("http.client.HTTPSConnection") as mock_conn_class:
            mock_conn = MagicMock()
            mock_conn.getresponse.return_value = redirect_response
            mock_conn_class.return_value = mock_conn

            with pytest.raises(OSError, match="without Location header"):
                _download_model("https://huggingface.co/test/model.onnx", model_path)

    def test_http_error_raises(self, tmp_path: Path) -> None:
        """Test that HTTP errors raise OSError."""
        model_path = tmp_path / "model.onnx"

        error_response = MagicMock()
        error_response.status = 404

        with patch("http.client.HTTPSConnection") as mock_conn_class:
            mock_conn = MagicMock()
            mock_conn.getresponse.return_value = error_response
            mock_conn_class.return_value = mock_conn

            with pytest.raises(OSError, match="Download failed with status 404"):
                _download_model("https://huggingface.co/test/model.onnx", model_path)

    def test_handles_query_string_in_url(self, tmp_path: Path) -> None:
        """Test that query strings in URLs are preserved."""
        model_path = tmp_path / "model.onnx"

        mock_response = MagicMock()
        mock_response.status = 200
        mock_response.read.return_value = b"model content"

        with patch("http.client.HTTPSConnection") as mock_conn_class:
            mock_conn = MagicMock()
            mock_conn.getresponse.return_value = mock_response
            mock_conn_class.return_value = mock_conn

            _download_model(
                "https://huggingface.co/test/model.onnx?token=abc123",
                model_path,
            )

            # Verify the request included the query string
            mock_conn.request.assert_called_once()
            call_args = mock_conn.request.call_args[0]
            assert "?token=abc123" in call_args[1]

    def test_handles_relative_redirect(self, tmp_path: Path) -> None:
        """Test that relative redirects are handled correctly."""
        model_path = tmp_path / "model.onnx"

        # Redirect with relative path
        redirect_response = MagicMock()
        redirect_response.status = 302
        redirect_response.getheader.return_value = "/another/path/model.onnx"

        final_response = MagicMock()
        final_response.status = 200
        final_response.read.return_value = b"model content"

        with patch("http.client.HTTPSConnection") as mock_conn_class:
            mock_conn1 = MagicMock()
            mock_conn1.getresponse.return_value = redirect_response

            mock_conn2 = MagicMock()
            mock_conn2.getresponse.return_value = final_response

            mock_conn_class.side_effect = [mock_conn1, mock_conn2]

            _download_model("https://huggingface.co/test/model.onnx", model_path)

        # Second connection should still be to huggingface.co
        calls = mock_conn_class.call_args_list
        assert calls[0][0][0] == "huggingface.co"
        assert calls[1][0][0] == "huggingface.co"


class TestPreprocessForSAM:
    """Tests for SAM preprocessing function."""

    def test_output_shape(self) -> None:
        """Test that preprocessing produces correct output shape."""
        image = _create_test_image(640, 360)
        preprocessed, orig_size, scale = _preprocess_for_sam(image)

        # Acly/MobileSAM expects [H, W, 3] format
        assert preprocessed.shape == (1024, 1024, 3)
        assert preprocessed.dtype == np.float32

    def test_original_size_preserved(self) -> None:
        """Test that original size is correctly returned."""
        image = _create_test_image(800, 600)
        _, orig_size, _ = _preprocess_for_sam(image)

        assert orig_size == (800, 600)

    def test_scale_calculation(self) -> None:
        """Test that scale is correctly calculated."""
        # Landscape image
        image = _create_test_image(640, 360)
        _, _, scale = _preprocess_for_sam(image)
        assert scale == pytest.approx(1024 / 640, rel=1e-4)

        # Portrait image
        image = _create_test_image(360, 640)
        _, _, scale = _preprocess_for_sam(image)
        assert scale == pytest.approx(1024 / 640, rel=1e-4)

    def test_normalization(self) -> None:
        """Test that values are normalized to [0, 1]."""
        image = _create_test_image()
        preprocessed, _, _ = _preprocess_for_sam(image)

        assert preprocessed.min() >= 0.0
        assert preprocessed.max() <= 1.0


class TestFallbackSegmenter:
    """Tests for FallbackSegmenter."""

    def test_segment_with_boxes(self) -> None:
        """Test segmentation with box prompts."""
        segmenter = FallbackSegmenter(dilate_kernel_size=0)
        image = _create_test_image()
        boxes = [Rect(x=150, y=80, width=200, height=150)]

        mask = segmenter.segment(image, boxes)

        assert mask.shape == (360, 640)
        assert mask.dtype == np.uint8
        # Box region should be in mask
        assert np.sum(mask[80:230, 150:350]) > 0

    def test_segment_no_boxes(self) -> None:
        """Test segmentation with no boxes returns saliency-based mask."""
        segmenter = FallbackSegmenter(dilate_kernel_size=0)
        image = _create_test_image()

        mask = segmenter.segment(image, [])

        assert mask.shape == (360, 640)
        # Should have some mask from saliency
        assert mask.dtype == np.uint8

    def test_dilation(self) -> None:
        """Test that dilation increases mask size."""
        image = _create_test_image()
        boxes = [Rect(x=150, y=80, width=200, height=150)]

        segmenter_no_dilate = FallbackSegmenter(dilate_kernel_size=0)
        segmenter_dilate = FallbackSegmenter(dilate_kernel_size=24)

        mask_no_dilate = segmenter_no_dilate.segment(image, boxes)
        mask_dilate = segmenter_dilate.segment(image, boxes)

        # Dilated mask should be larger
        assert np.sum(mask_dilate > 0) >= np.sum(mask_no_dilate > 0)


@mobilesam_available
class TestMobileSAMSegmenter:
    """Tests for MobileSAMSegmenter (requires downloaded models)."""

    def test_is_available(self) -> None:
        """Test that MobileSAM reports as available."""
        segmenter = MobileSAMSegmenter()
        assert segmenter.is_available() is True

    def test_load(self) -> None:
        """Test model loading."""
        segmenter = MobileSAMSegmenter()
        segmenter.load()
        assert segmenter._loaded is True

    def test_encode(self) -> None:
        """Test image encoding."""
        segmenter = MobileSAMSegmenter()
        image = _create_test_image()

        embedding, orig_size, scale = segmenter.encode(image)

        assert embedding.shape == (1, 256, 64, 64)
        assert orig_size == (640, 360)
        assert scale == pytest.approx(1024 / 640, rel=1e-4)

    def test_segment_with_box(self) -> None:
        """Test segmentation with a single box."""
        segmenter = MobileSAMSegmenter(dilate_kernel_size=0)
        image = _create_test_image()
        boxes = [Rect(x=150, y=80, width=200, height=150)]

        mask = segmenter.segment(image, boxes)

        assert mask.shape == (360, 640)
        assert mask.dtype == np.uint8
        assert set(np.unique(mask)).issubset({0, 255})
        # Should have some mask coverage
        assert np.sum(mask > 0) > 0

    def test_segment_multiple_boxes(self) -> None:
        """Test segmentation with multiple boxes."""
        segmenter = MobileSAMSegmenter(dilate_kernel_size=0)
        image = _create_test_image()
        boxes = [
            Rect(x=50, y=50, width=100, height=100),
            Rect(x=400, y=200, width=150, height=100),
        ]

        mask = segmenter.segment(image, boxes)

        assert mask.shape == (360, 640)
        assert np.sum(mask > 0) > 0

    def test_segment_no_boxes(self) -> None:
        """Test segmentation with no boxes returns empty mask."""
        segmenter = MobileSAMSegmenter()
        image = _create_test_image()

        mask = segmenter.segment(image, [])

        assert mask.shape == (360, 640)
        assert np.sum(mask) == 0

    def test_dilation(self) -> None:
        """Test that dilation increases mask size."""
        image = _create_test_image()
        boxes = [Rect(x=150, y=80, width=200, height=150)]

        segmenter_no_dilate = MobileSAMSegmenter(dilate_kernel_size=0)
        segmenter_dilate = MobileSAMSegmenter(dilate_kernel_size=24)

        mask_no_dilate = segmenter_no_dilate.segment(image, boxes)
        mask_dilate = segmenter_dilate.segment(image, boxes)

        # Dilated mask should be larger or equal
        assert np.sum(mask_dilate > 0) >= np.sum(mask_no_dilate > 0)

    def test_object_coverage(self) -> None:
        """Test that segmentation covers the object area."""
        segmenter = MobileSAMSegmenter(dilate_kernel_size=0)
        image = _create_test_image()
        # Box exactly around the white rectangle
        boxes = [Rect(x=150, y=80, width=200, height=150)]

        mask = segmenter.segment(image, boxes)

        # Check object region has reasonable coverage
        object_region = mask[80:230, 150:350]
        object_coverage = np.sum(object_region > 0) / object_region.size
        assert object_coverage > 0.2  # At least 20% coverage

        # Check background has minimal coverage
        background_region = mask[0:50, 0:100]
        background_coverage = np.sum(background_region > 0) / background_region.size
        assert background_coverage < 0.1  # Less than 10% in background


@mobilesam_available
class TestMobileSAMIntegration:
    """Integration tests for MobileSAM with the full pipeline."""

    def test_full_pipeline(self) -> None:
        """Test MobileSAM in the full text placement pipeline."""
        from app.text_placement.pipeline import TextPlacementPipeline, TextPlacementRequest

        pipeline = TextPlacementPipeline()
        image = _create_test_image()

        request = TextPlacementRequest(
            text="Test text",
            language="en",
            use_segmentation=True,
        )

        result = pipeline.process(image, request)

        assert result.success
        assert result.image is not None
        assert result.timing is not None
        assert result.timing.segmentation_ms > 0
