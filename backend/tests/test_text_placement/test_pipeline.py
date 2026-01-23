"""Tests for text_placement.pipeline module."""

from __future__ import annotations

import numpy as np
from PIL import Image

from app.text_placement.pipeline import (
    PipelineConfig,
    TextPlacementPipeline,
    TextPlacementRequest,
    TextPlacementResult,
    get_pipeline,
    place_text,
)
from app.text_placement.types import Rect, SafeArea, TextAlignment, TextStyle


class TestTextPlacementRequest:
    """Tests for TextPlacementRequest."""

    def test_default_values(self):
        """Test default request values."""
        request = TextPlacementRequest(text="Test")
        assert request.text == "Test"
        assert request.language == "en"
        assert request.style is None
        assert request.safe_area is None
        assert request.use_segmentation is True

    def test_custom_values(self):
        """Test custom request values."""
        style = TextStyle(font_size=72)
        safe_area = SafeArea(left=0.1)
        request = TextPlacementRequest(
            text="Custom",
            language="ru",
            style=style,
            safe_area=safe_area,
            use_segmentation=False,
        )
        assert request.text == "Custom"
        assert request.language == "ru"
        assert request.style is style
        assert request.safe_area is safe_area
        assert request.use_segmentation is False


class TestTextPlacementResult:
    """Tests for TextPlacementResult."""

    def test_success_result(self, sample_rgb_image):
        """Test successful result structure."""
        from app.text_placement.types import RectCandidate, TimingStats

        result = TextPlacementResult(
            image=sample_rgb_image,
            rect=Rect(100, 100, 300, 80),
            text="Test",
            lines=["Test"],
            candidate=RectCandidate(Rect(100, 100, 300, 80), score=0.5),
            all_candidates=[],
            timing=TimingStats(),
            success=True,
        )
        assert result.success is True
        assert result.error is None
        assert result.text == "Test"

    def test_failure_result(self, sample_rgb_image):
        """Test failure result structure."""
        from app.text_placement.types import RectCandidate, TimingStats

        result = TextPlacementResult(
            image=sample_rgb_image,
            rect=Rect(0, 0, 0, 0),
            text="Test",
            lines=[],
            candidate=RectCandidate(Rect(0, 0, 0, 0), score=float("inf")),
            all_candidates=[],
            timing=TimingStats(),
            success=False,
            error="Test error",
        )
        assert result.success is False
        assert result.error == "Test error"


class TestPipelineConfig:
    """Tests for PipelineConfig."""

    def test_default_values(self):
        """Test default config values."""
        config = PipelineConfig()
        assert config.saliency_analysis_size == 384
        assert config.busyness_analysis_size == 384
        assert config.max_salient_regions == 3
        assert config.use_mobilesam is True
        assert config.enable_benchmark is True

    def test_custom_values(self):
        """Test custom config values."""
        config = PipelineConfig(
            saliency_analysis_size=512,
            use_mobilesam=False,
            enable_benchmark=False,
        )
        assert config.saliency_analysis_size == 512
        assert config.use_mobilesam is False
        assert config.enable_benchmark is False


class TestTextPlacementPipeline:
    """Tests for TextPlacementPipeline class."""

    def test_initialization(self):
        """Test pipeline initialization."""
        pipeline = TextPlacementPipeline()
        assert pipeline._initialized is False

    def test_lazy_initialization(self, sample_rgb_image):
        """Test that components are lazily initialized."""
        pipeline = TextPlacementPipeline()
        assert pipeline._saliency_computer is None

        # Process should trigger initialization
        request = TextPlacementRequest(text="Test")
        result = pipeline.process(sample_rgb_image, request)

        assert pipeline._initialized is True
        assert pipeline._saliency_computer is not None

    def test_process_bgr_image(self, sample_rgb_image):
        """Test processing BGR numpy array."""
        pipeline = TextPlacementPipeline()
        request = TextPlacementRequest(text="Hello World")
        result = pipeline.process(sample_rgb_image, request)

        assert isinstance(result, TextPlacementResult)
        assert result.image.shape == sample_rgb_image.shape
        assert result.text == "Hello World"

    def test_process_pil_image(self, sample_pil_image):
        """Test processing PIL image."""
        pipeline = TextPlacementPipeline()
        request = TextPlacementRequest(text="Hello World")
        result = pipeline.process(sample_pil_image, request)

        assert isinstance(result, TextPlacementResult)
        assert result.text == "Hello World"

    def test_process_pil_method(self, sample_pil_image):
        """Test process_pil method."""
        pipeline = TextPlacementPipeline()
        request = TextPlacementRequest(text="Test")
        pil_result, result = pipeline.process_pil(sample_pil_image, request)

        assert isinstance(pil_result, Image.Image)
        assert isinstance(result, TextPlacementResult)

    def test_analyze(self, sample_rgb_image):
        """Test analyze method."""
        pipeline = TextPlacementPipeline()
        request = TextPlacementRequest(text="Test")
        analysis = pipeline.analyze(sample_rgb_image, request)

        assert analysis.saliency_map.shape == sample_rgb_image.shape[:2]
        assert analysis.busyness_map.shape == sample_rgb_image.shape[:2]
        assert analysis.object_mask.shape == sample_rgb_image.shape[:2]

    def test_find_best_placement(self, sample_rgb_image):
        """Test find_best_placement method."""
        pipeline = TextPlacementPipeline()
        request = TextPlacementRequest(text="Test")
        analysis = pipeline.analyze(sample_rgb_image, request)

        style = TextStyle()
        candidates = pipeline.find_best_placement(analysis, "Test", style, top_k=3)

        assert len(candidates) <= 3
        assert len(candidates) > 0
        # Should be sorted
        for i in range(len(candidates) - 1):
            assert candidates[i].score <= candidates[i + 1].score

    def test_render_text(self, sample_rgb_image):
        """Test render_text method."""
        pipeline = TextPlacementPipeline()
        pipeline._ensure_initialized()

        rect = Rect(50, 50, 200, 80)
        style = TextStyle()
        result = pipeline.render_text(sample_rgb_image, "Test", rect, style)

        assert result.shape == sample_rgb_image.shape
        # Image should be modified
        assert not np.array_equal(result, sample_rgb_image)

    def test_custom_text_style(self, sample_rgb_image):
        """Test with custom text style."""
        pipeline = TextPlacementPipeline()
        style = TextStyle(
            font_size=72,
            color=(255, 0, 0, 255),
            alignment=TextAlignment.CENTER,
        )
        request = TextPlacementRequest(text="Custom Style", style=style)
        result = pipeline.process(sample_rgb_image, request)

        assert result.success is True

    def test_custom_safe_area(self, sample_rgb_image):
        """Test with custom safe area."""
        pipeline = TextPlacementPipeline()
        safe_area = SafeArea(left=0.1, right=0.1, top=0.1, bottom=0.1)
        request = TextPlacementRequest(text="Safe Area", safe_area=safe_area)
        result = pipeline.process(sample_rgb_image, request)

        assert result.success is True
        # Rect should be within safe area (mostly)
        h, w = sample_rgb_image.shape[:2]
        safe_rect = safe_area.to_rect(w, h)
        # Check center is within safe area
        cx, cy = result.rect.center
        if result.rect.width > 0:
            assert cx >= safe_rect.x * 0.9
            assert cy >= safe_rect.y * 0.9

    def test_without_segmentation(self, sample_rgb_image):
        """Test processing without segmentation."""
        pipeline = TextPlacementPipeline()
        request = TextPlacementRequest(text="No Seg", use_segmentation=False)
        result = pipeline.process(sample_rgb_image, request)

        assert result.success is True

    def test_different_languages(self, sample_rgb_image):
        """Test with different languages."""
        pipeline = TextPlacementPipeline()

        for lang, text in [("en", "Hello"), ("ru", "Привет"), ("es", "Hola")]:
            request = TextPlacementRequest(text=text, language=lang)
            result = pipeline.process(sample_rgb_image, request)
            assert result.text == text

    def test_benchmark_result(self, sample_rgb_image):
        """Test benchmark results."""
        config = PipelineConfig(enable_benchmark=True)
        pipeline = TextPlacementPipeline(config)
        request = TextPlacementRequest(text="Test")

        pipeline.process(sample_rgb_image, request)

        benchmark = pipeline.get_benchmark_result()
        assert benchmark.timing is not None

    def test_reset_benchmark(self, sample_rgb_image):
        """Test resetting benchmark."""
        pipeline = TextPlacementPipeline()
        request = TextPlacementRequest(text="Test")

        pipeline.process(sample_rgb_image, request)
        pipeline.reset_benchmark()

        benchmark = pipeline.get_benchmark_result()
        assert benchmark.timing.total_ms == 0.0


class TestGlobalPipeline:
    """Tests for global pipeline functions."""

    def test_get_pipeline(self):
        """Test getting global pipeline."""
        pipeline = get_pipeline()
        assert isinstance(pipeline, TextPlacementPipeline)

    def test_place_text_function(self, sample_rgb_image):
        """Test place_text convenience function."""
        result = place_text(sample_rgb_image, "Quick Test")
        assert isinstance(result, TextPlacementResult)
        assert result.text == "Quick Test"

    def test_place_text_with_style(self, sample_rgb_image):
        """Test place_text with custom style."""
        style = TextStyle(font_size=64)
        result = place_text(sample_rgb_image, "Styled", style=style)
        assert result.success is True
