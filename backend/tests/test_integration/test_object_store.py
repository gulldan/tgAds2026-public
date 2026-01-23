"""Tests for object store functionality."""

from __future__ import annotations

import base64
from unittest.mock import MagicMock, patch

import anyio
import pytest

from app.object_store import ObjectStore


class TestObjectStoreDownload:
    """Tests for ObjectStore.download method."""

    @pytest.fixture
    def mock_s3_client(self):
        """Create a mock S3 client."""
        mock_client = MagicMock()
        return mock_client

    @pytest.fixture
    def object_store(self, mock_s3_client):
        """Create an ObjectStore with mocked S3 client."""
        with patch("app.object_store.boto3.client", return_value=mock_s3_client):
            store = ObjectStore()
            store._client = mock_s3_client
            return store

    def test_download_returns_bytes(self, object_store, mock_s3_client):
        """Test that download returns bytes from S3."""
        expected_content = b"test image content"
        mock_body = MagicMock()
        mock_body.read.return_value = expected_content
        mock_s3_client.get_object.return_value = {"Body": mock_body}

        async def run_test():
            return await object_store.download("banners/test123.png")

        result = anyio.run(run_test)

        assert result == expected_content
        mock_s3_client.get_object.assert_called_once()

    def test_download_calls_with_correct_params(self, object_store, mock_s3_client):
        """Test that download calls S3 with correct bucket and key."""
        mock_body = MagicMock()
        mock_body.read.return_value = b"content"
        mock_s3_client.get_object.return_value = {"Body": mock_body}

        async def run_test():
            await object_store.download("banners/abc123.jpg")

        anyio.run(run_test)

        call_args = mock_s3_client.get_object.call_args
        assert call_args.kwargs["Key"] == "banners/abc123.jpg"


class TestGenerateBannerRequestWithReference:
    """Tests for GenerateBannerRequest with reference image."""

    def test_request_accepts_reference_image_base64(self):
        """Test that GenerateBannerRequest accepts reference_image_base64."""
        from app.schemas import GenerateBannerRequest

        # Create a simple 1x1 red pixel PNG base64
        test_base64 = "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8DwHwAFBQIAX8jx0gAAAABJRU5ErkJggg=="

        request = GenerateBannerRequest(
            prompt="A beautiful landscape",
            style="minimalist",
            language="en",
            variants_count=1,
            reference_image_base64=test_base64,
        )

        assert request.reference_image_base64 == test_base64

    def test_request_reference_image_is_optional(self):
        """Test that reference_image_base64 is optional."""
        from app.schemas import GenerateBannerRequest

        request = GenerateBannerRequest(
            prompt="A beautiful landscape",
            style="minimalist",
            language="en",
            variants_count=1,
        )

        assert request.reference_image_base64 is None

    def test_request_reference_image_null_explicitly(self):
        """Test that reference_image_base64 can be explicitly null."""
        from app.schemas import GenerateBannerRequest

        request = GenerateBannerRequest(
            prompt="A beautiful landscape",
            style="minimalist",
            language="en",
            variants_count=1,
            reference_image_base64=None,
        )

        assert request.reference_image_base64 is None


class TestReferenceImageDecoding:
    """Tests for reference image base64 decoding."""

    def test_valid_base64_image_decodes_correctly(self):
        """Test that a valid base64 image decodes to PIL Image."""
        import io

        from PIL import Image

        # Create a simple test image and encode it
        img = Image.new("RGB", (10, 10), color="red")
        buffer = io.BytesIO()
        img.save(buffer, format="PNG")
        image_bytes = buffer.getvalue()
        test_base64 = base64.b64encode(image_bytes).decode("utf-8")

        # Decode and verify
        decoded_bytes = base64.b64decode(test_base64)
        decoded_image = Image.open(io.BytesIO(decoded_bytes)).convert("RGB")

        assert decoded_image.size == (10, 10)
        # Check that a pixel is red
        pixel = decoded_image.getpixel((5, 5))
        assert pixel == (255, 0, 0)

    def test_invalid_base64_raises_error(self):
        """Test that invalid base64 raises an error."""
        with pytest.raises(Exception):
            base64.b64decode("not-valid-base64!!!")


class TestEditImageRequest:
    """Tests for EditImageRequest schema."""

    def test_edit_request_model_defaults_to_qwen_edit(self):
        """Test that EditImageRequest model defaults to qwen_edit."""
        from app.schemas import EditImageRequest

        request = EditImageRequest(
            banner_id="test123",
            prompt="Change the background color",
        )

        assert request.model == "qwen_edit"

    def test_edit_request_accepts_klein_model(self):
        """Test that EditImageRequest accepts klein model."""
        from app.schemas import EditImageRequest

        request = EditImageRequest(
            banner_id="test123",
            prompt="Change the background color",
            model="klein",
        )

        assert request.model == "klein"

    def test_edit_request_accepts_qwen_edit_model(self):
        """Test that EditImageRequest accepts qwen_edit model."""
        from app.schemas import EditImageRequest

        request = EditImageRequest(
            banner_id="test123",
            prompt="Change the background color",
            model="qwen_edit",
        )

        assert request.model == "qwen_edit"
