"""Integration tests for API endpoints."""

from __future__ import annotations

from datetime import UTC, datetime

import pytest

from app.schemas import (
    ApiBanner,
    GenerateBannerWithTextRequest,
    HealthCheckResponse,
    SafeAreaRequest,
    TextStyleRequest,
)


class TestDatetimeSchemas:
    """Tests for datetime handling in Pydantic schemas."""

    def test_api_banner_datetime_field(self) -> None:
        """Test that ApiBanner correctly handles datetime field."""
        now = datetime.now(UTC)
        banner = ApiBanner(
            id="test123",
            image_url="https://example.com/image.png",
            text="Test banner",
            style="minimalist",
            language="en",
            prompt="A test prompt",
            created_at=now,
        )
        assert banner.created_at == now
        assert isinstance(banner.created_at, datetime)

    def test_api_banner_serialization(self) -> None:
        """Test that ApiBanner serializes datetime to ISO format."""
        now = datetime.now(UTC)
        banner = ApiBanner(
            id="test456",
            image_url="https://example.com/image.png",
            text="Test banner",
            style="bold",
            language="ru",
            prompt="Test prompt",
            created_at=now,
        )
        data = banner.model_dump(mode="json")
        # Datetime should serialize to ISO string in JSON mode
        assert isinstance(data["created_at"], str)
        assert now.isoformat()[:19] in data["created_at"]  # Compare without microseconds

    def test_api_banner_from_iso_string(self) -> None:
        """Test that ApiBanner can parse datetime from ISO string."""
        iso_str = "2026-01-18T12:00:00+00:00"
        banner = ApiBanner(
            id="test789",
            image_url="https://example.com/image.png",
            text="Test",
            style="modern",
            language="en",
            prompt="Test",
            created_at=iso_str,  # type: ignore[arg-type]
        )
        assert isinstance(banner.created_at, datetime)
        assert banner.created_at.year == 2026
        assert banner.created_at.month == 1
        assert banner.created_at.day == 18

    def test_health_check_response_datetime(self) -> None:
        """Test that HealthCheckResponse correctly handles datetime."""
        now = datetime.now(UTC)
        response = HealthCheckResponse(
            status="healthy",
            version="0.1.0",
            timestamp=now,
        )
        assert response.timestamp == now
        assert isinstance(response.timestamp, datetime)

    def test_health_check_response_serialization(self) -> None:
        """Test that HealthCheckResponse serializes datetime correctly."""
        now = datetime.now(UTC)
        response = HealthCheckResponse(
            status="healthy",
            version="0.1.0",
            timestamp=now,
        )
        data = response.model_dump(mode="json")
        assert isinstance(data["timestamp"], str)


class TestSchemas:
    """Tests for API schemas."""

    def test_text_style_request_defaults(self):
        """Test TextStyleRequest default values."""
        style = TextStyleRequest()
        assert style.font_family == "Inter"
        assert style.font_size == 48
        assert style.font_weight == 700
        assert style.color == (255, 255, 255, 255)
        assert style.alignment == "left"
        assert style.vertical_alignment == "top"
        assert style.max_lines == 3

    def test_text_style_request_custom(self):
        """Test TextStyleRequest with custom values."""
        style = TextStyleRequest(
            font_family="Roboto",
            font_size=72,
            font_weight=400,
            color=(0, 0, 0, 255),
            alignment="center",
            vertical_alignment="middle",
            max_lines=5,
        )
        assert style.font_family == "Roboto"
        assert style.font_size == 72
        assert style.alignment == "center"

    def test_safe_area_request_defaults(self):
        """Test SafeAreaRequest default values."""
        safe = SafeAreaRequest()
        assert safe.left == 0.05
        assert safe.right == 0.05
        assert safe.top == 0.05
        assert safe.bottom == 0.05

    def test_safe_area_request_custom(self):
        """Test SafeAreaRequest with custom values."""
        safe = SafeAreaRequest(left=0.1, right=0.1, top=0.15, bottom=0.1)
        assert safe.left == 0.1
        assert safe.top == 0.15

    def test_generate_banner_with_text_request_minimal(self):
        """Test minimal GenerateBannerWithTextRequest."""
        request = GenerateBannerWithTextRequest(
            prompt="A beautiful landscape",
            text="Special Offer!",
            style="minimalist",
            language="en",
        )
        assert request.prompt == "A beautiful landscape"
        assert request.text == "Special Offer!"
        assert request.style == "minimalist"
        assert request.language == "en"
        assert request.variants_count == 1
        assert request.use_segmentation is True

    def test_generate_banner_with_text_request_full(self):
        """Test GenerateBannerWithTextRequest with all options."""
        text_style = TextStyleRequest(font_size=64, color=(255, 255, 0, 255))
        safe_area = SafeAreaRequest(left=0.1, right=0.1)

        request = GenerateBannerWithTextRequest(
            prompt="A city skyline at night",
            text="Распродажа!",
            style="bold",
            language="ru",
            variants_count=2,
            width=1920,
            height=1080,
            text_style=text_style,
            safe_area=safe_area,
            use_segmentation=False,
        )
        assert request.text == "Распродажа!"
        assert request.language == "ru"
        assert request.variants_count == 2
        assert request.width == 1920
        assert request.height == 1080
        assert request.text_style is not None
        assert request.text_style.font_size == 64
        assert request.safe_area is not None
        assert request.safe_area.left == 0.1
        assert request.use_segmentation is False

    def test_language_validation(self):
        """Test that language accepts valid values."""
        for lang in ["en", "ru", "es"]:
            request = GenerateBannerWithTextRequest(
                prompt="Test",
                text="Test",
                style="minimalist",
                language=lang,
            )
            assert request.language == lang

    def test_style_validation(self):
        """Test that style accepts valid values."""
        valid_styles = [
            "minimalist",
            "bold",
            "elegant",
            "modern",
            "vibrant",
            "corporate",
            "promo",
            "retro",
            "tech",
            "flat",
        ]
        for style in valid_styles:
            request = GenerateBannerWithTextRequest(
                prompt="Test",
                text="Test",
                style=style,
                language="en",
            )
            assert request.style == style

    def test_style_none_allowed(self):
        """Test that style=None is allowed (raw prompt mode)."""
        request = GenerateBannerWithTextRequest(
            prompt="A hyper-realistic photo of a futuristic city",
            text="Welcome",
            style=None,
            language="en",
        )
        assert request.style is None
        assert request.prompt == "A hyper-realistic photo of a futuristic city"

    def test_style_default_is_none(self):
        """Test that style defaults to None when not provided."""
        request = GenerateBannerWithTextRequest(
            prompt="Test prompt",
            text="Test text",
            language="en",
        )
        assert request.style is None

    def test_language_default_is_english(self):
        """Test that language defaults to 'en' when not provided."""
        request = GenerateBannerWithTextRequest(
            prompt="Test prompt",
            text="Test text",
        )
        assert request.language == "en"


class TestGenerateBannerRequest:
    """Tests for GenerateBannerRequest schema."""

    def test_minimal_request_with_style(self):
        """Test minimal request with style specified."""
        from app.schemas import GenerateBannerRequest

        request = GenerateBannerRequest(
            prompt="A coffee shop",
            style="minimalist",
            variants_count=1,
        )
        assert request.prompt == "A coffee shop"
        assert request.style == "minimalist"
        assert request.language == "en"  # default

    def test_minimal_request_without_style(self):
        """Test minimal request without style (raw prompt mode)."""
        from app.schemas import GenerateBannerRequest

        request = GenerateBannerRequest(
            prompt="A hyper-realistic photo with cinematic lighting",
            variants_count=2,
        )
        assert request.style is None
        assert request.language == "en"
        assert request.variants_count == 2

    def test_style_explicitly_none(self):
        """Test that style can be explicitly set to None."""
        from app.schemas import GenerateBannerRequest

        request = GenerateBannerRequest(
            prompt="Custom prompt with full control",
            style=None,
            language="ru",
            variants_count=1,
        )
        assert request.style is None
        assert request.language == "ru"


class TestGeneratedBannerSchemas:
    """Tests for generated banner response schemas."""

    def test_generated_banner_with_style(self):
        """Test GeneratedBanner with a style."""
        from app.schemas import GeneratedBanner

        banner = GeneratedBanner(
            id="abc123",
            image_url="https://example.com/image.png",
            text="Test",
            style="bold",
            language="en",
        )
        assert banner.style == "bold"

    def test_generated_banner_without_style(self):
        """Test GeneratedBanner with style=None."""
        from app.schemas import GeneratedBanner

        banner = GeneratedBanner(
            id="abc123",
            image_url="https://example.com/image.png",
            text="Test",
            style=None,
            language="en",
        )
        assert banner.style is None

    def test_api_banner_with_style_none(self):
        """Test ApiBanner with style=None."""
        now = datetime.now(UTC)
        banner = ApiBanner(
            id="test123",
            image_url="https://example.com/image.png",
            text="Test banner",
            style=None,
            language="en",
            prompt="A custom prompt",
            created_at=now,
        )
        assert banner.style is None
        assert banner.prompt == "A custom prompt"


@pytest.mark.integration
class TestTextPlacementIntegration:
    """Integration tests for text placement pipeline."""

    def test_full_pipeline_english(self, sample_rgb_image):
        """Test full pipeline with English text."""
        from app.text_placement import TextPlacementPipeline, TextPlacementRequest

        pipeline = TextPlacementPipeline()
        request = TextPlacementRequest(
            text="Special Offer - 50% Off!",
            language="en",
        )

        result = pipeline.process(sample_rgb_image, request)

        assert result.success is True
        assert result.rect.width > 0
        assert result.rect.height > 0
        assert len(result.lines) > 0
        assert result.candidate.score >= 0

    def test_full_pipeline_russian(self, sample_rgb_image):
        """Test full pipeline with Russian text."""
        from app.text_placement import TextPlacementPipeline, TextPlacementRequest

        pipeline = TextPlacementPipeline()
        request = TextPlacementRequest(
            text="Специальное предложение!",
            language="ru",
        )

        result = pipeline.process(sample_rgb_image, request)

        assert result.success is True
        assert "Специальное" in result.text

    def test_full_pipeline_spanish(self, sample_rgb_image):
        """Test full pipeline with Spanish text."""
        from app.text_placement import TextPlacementPipeline, TextPlacementRequest

        pipeline = TextPlacementPipeline()
        request = TextPlacementRequest(
            text="¡Oferta especial!",
            language="es",
        )

        result = pipeline.process(sample_rgb_image, request)

        assert result.success is True
        assert "Oferta" in result.text

    def test_pipeline_with_large_image(self, large_rgb_image):
        """Test pipeline with 1920x1080 image."""
        from app.text_placement import TextPlacementPipeline, TextPlacementRequest

        pipeline = TextPlacementPipeline()
        request = TextPlacementRequest(text="HD Banner Text")

        result = pipeline.process(large_rgb_image, request)

        assert result.success is True
        assert result.image.shape == large_rgb_image.shape

    def test_pipeline_avoids_center_object(self, large_rgb_image):
        """Test that pipeline avoids placing text on center object."""
        from app.text_placement import TextPlacementPipeline, TextPlacementRequest

        pipeline = TextPlacementPipeline()
        request = TextPlacementRequest(text="Test")

        result = pipeline.process(large_rgb_image, request)

        # The large_rgb_image has an object at center (960, 540) with size 400x300
        # Text placement should avoid this area
        center_x = 1920 // 2
        center_y = 1080 // 2
        rect_center_x, rect_center_y = result.rect.center

        # Text should not be placed directly at center
        # (allowing some tolerance since it might be near center on one axis)
        distance_from_center = ((rect_center_x - center_x) ** 2 + (rect_center_y - center_y) ** 2) ** 0.5

        # With proper object avoidance, text should be at least somewhat away from center
        # or have low overlap penalty
        assert result.candidate.overlap_penalty < 0.8 or distance_from_center > 100

    def test_benchmark_timing(self, sample_rgb_image):
        """Test that benchmark captures timing."""
        from app.text_placement import PipelineConfig, TextPlacementPipeline, TextPlacementRequest

        config = PipelineConfig(enable_benchmark=True)
        pipeline = TextPlacementPipeline(config)
        request = TextPlacementRequest(text="Benchmark Test")

        pipeline.process(sample_rgb_image, request)

        result = pipeline.get_benchmark_result()
        assert result.timing.total_ms > 0

    def test_multiple_runs_consistency(self, sample_rgb_image):
        """Test that multiple runs produce consistent results."""
        from app.text_placement import TextPlacementPipeline, TextPlacementRequest

        pipeline = TextPlacementPipeline()
        request = TextPlacementRequest(text="Consistency Test")

        results = [pipeline.process(sample_rgb_image, request) for _ in range(3)]

        # All runs should succeed
        assert all(r.success for r in results)

        # Position names should be the same (deterministic)
        positions = [r.candidate.position_name for r in results]
        assert len(set(positions)) == 1  # All same position
