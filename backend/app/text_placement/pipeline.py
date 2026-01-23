"""Unified text placement pipeline.

Combines all analysis and rendering components into a single
high-level API for text placement on banner images.
"""

from __future__ import annotations

import logging
import time
from dataclasses import dataclass, field
from typing import TYPE_CHECKING

import cv2
import numpy as np
from PIL import Image

from .benchmarks import PipelineBenchmark
from .busyness import OpenCVBusynessComputer
from .candidates import CandidateConfig, CandidateGenerator, ScoringConfig
from .renderer import (
    PillowTextRenderer,
    SkiaTextRenderer,
    create_renderer,
    get_random_advertising_font,
)
from .saliency import OpenCVSaliencyComputer
from .segmentation import FallbackSegmenter, MobileSAMSegmenter, create_segmenter
from .types import (
    AnalysisResult,
    BenchmarkResult,
    Rect,
    RectCandidate,
    SafeArea,
    TextStyle,
    TimingStats,
)

if TYPE_CHECKING:
    from pathlib import Path

    from numpy.typing import NDArray

logger = logging.getLogger(__name__)


@dataclass(slots=True)
class TextPlacementRequest:
    """Request for text placement on a banner image."""

    text: str
    language: str = "en"  # en, ru, es, etc.
    style: TextStyle | None = None
    safe_area: SafeArea | None = None
    # Analysis options
    use_segmentation: bool = True
    max_salient_regions: int = 3
    # Scoring weights (override defaults)
    overlap_weight: float | None = None
    saliency_weight: float | None = None
    busyness_weight: float | None = None


@dataclass(slots=True)
class TextPlacementResult:
    """Result of text placement operation."""

    image: NDArray[np.uint8]  # BGR image with rendered text
    rect: Rect  # Rectangle where text was placed
    text: str  # Original text
    lines: list[str]  # Text split into lines
    candidate: RectCandidate  # Selected candidate with scores
    all_candidates: list[RectCandidate]  # All scored candidates
    timing: TimingStats  # Performance timing
    success: bool = True
    error: str | None = None


@dataclass(slots=True)
class PipelineConfig:
    """Configuration for text placement pipeline."""

    # Analysis settings
    saliency_analysis_size: int = 384
    busyness_analysis_size: int = 384
    busyness_block_size: int = 16
    max_salient_regions: int = 3

    # Segmentation settings
    use_mobilesam: bool = True
    mobilesam_model_dir: Path | None = None  # None = use settings default
    dilate_kernel_size: int = 24

    # Candidate settings
    candidate_config: CandidateConfig = field(default_factory=CandidateConfig)
    scoring_config: ScoringConfig = field(default_factory=ScoringConfig)

    # Rendering settings
    default_text_style: TextStyle = field(default_factory=TextStyle)

    # Benchmarking
    enable_benchmark: bool = True


class TextPlacementPipeline:
    """Main text placement pipeline.

    Orchestrates image analysis, candidate generation, scoring,
    and text rendering for optimal text placement on banners.
    """

    __slots__ = (
        "_benchmark",
        "_busyness_computer",
        "_candidate_generator",
        "_config",
        "_initialized",
        "_renderer",
        "_saliency_computer",
        "_segmenter",
    )

    def __init__(self, config: PipelineConfig | None = None) -> None:
        """Initialize text placement pipeline.

        Args:
            config: Pipeline configuration.
        """
        self._config = config or PipelineConfig()
        self._saliency_computer: OpenCVSaliencyComputer | None = None
        self._busyness_computer: OpenCVBusynessComputer | None = None
        self._segmenter: MobileSAMSegmenter | FallbackSegmenter | None = None
        self._candidate_generator: CandidateGenerator | None = None
        self._renderer: SkiaTextRenderer | PillowTextRenderer | None = None
        self._benchmark = PipelineBenchmark(enabled=self._config.enable_benchmark)
        self._initialized = False

    def _ensure_initialized(self) -> None:
        """Lazy initialization of components."""
        if self._initialized:
            return

        # Initialize saliency computer
        self._saliency_computer = OpenCVSaliencyComputer(
            analysis_size=self._config.saliency_analysis_size,
        )

        # Initialize busyness computer
        self._busyness_computer = OpenCVBusynessComputer(
            analysis_size=self._config.busyness_analysis_size,
            block_size=self._config.busyness_block_size,
        )

        # Initialize segmenter
        self._segmenter = create_segmenter(
            prefer_mobilesam=self._config.use_mobilesam,
            model_dir=self._config.mobilesam_model_dir,
            dilate_kernel_size=self._config.dilate_kernel_size,
        )

        # Initialize candidate generator
        self._candidate_generator = CandidateGenerator(
            candidate_config=self._config.candidate_config,
            scoring_config=self._config.scoring_config,
        )

        # Initialize renderer
        self._renderer = create_renderer()

        self._initialized = True
        logger.info("TextPlacementPipeline initialized")

    def _pil_to_cv2(self, image: Image.Image) -> NDArray[np.uint8]:
        """Convert PIL Image to OpenCV BGR array."""
        if image.mode != "RGB":
            image = image.convert("RGB")
        rgb_array = np.array(image)
        return cv2.cvtColor(rgb_array, cv2.COLOR_RGB2BGR)

    def _cv2_to_pil(self, image: NDArray[np.uint8]) -> Image.Image:
        """Convert OpenCV BGR array to PIL Image."""
        rgb_array = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        return Image.fromarray(rgb_array)

    def analyze(
        self,
        image: NDArray[np.uint8],
        request: TextPlacementRequest,
    ) -> AnalysisResult:
        """Analyze image for text placement.

        Args:
            image: BGR image.
            request: Placement request with options.

        Returns:
            Analysis results containing all computed maps.
        """
        self._ensure_initialized()
        h, w = image.shape[:2]

        # Compute saliency
        with self._benchmark.stage("saliency"):
            saliency_map, salient_regions = self._saliency_computer.find_regions(
                image,
                max_regions=request.max_salient_regions,
                expand_for_sam=True,
            )

        # Compute object mask
        with self._benchmark.stage("segmentation"):
            if request.use_segmentation and salient_regions:
                object_mask = self._segmenter.segment(image, salient_regions)
            else:
                # Use thresholded saliency as fallback
                from .saliency import threshold_saliency

                object_mask = threshold_saliency(saliency_map, threshold=0.4)

        # Compute busyness
        with self._benchmark.stage("scoring"):
            busyness_map = self._busyness_computer.compute(image)

        # Safe area
        safe_area = (request.safe_area or SafeArea()).to_rect(w, h)

        return AnalysisResult(
            saliency_map=saliency_map,
            busyness_map=busyness_map,
            object_mask=object_mask,
            safe_area=safe_area,
            original_size=(w, h),
            analysis_size=(w, h),
        )

    def find_best_placement(
        self,
        analysis: AnalysisResult,
        text: str,
        style: TextStyle,
        top_k: int = 5,
    ) -> list[RectCandidate]:
        """Find best placement candidates for text.

        Args:
            analysis: Image analysis results.
            text: Text to place.
            style: Text style.
            top_k: Number of candidates to return.

        Returns:
            List of scored candidates.
        """
        self._ensure_initialized()

        # When using auto-sizing (font_size=0), use generic candidates
        # so the font can scale to fit larger areas
        if style.font_size <= 0:
            return self._candidate_generator.generate_and_score(analysis, top_k=top_k)

        # For fixed font size, measure text and generate sized candidates
        w, _h = analysis.original_size
        max_text_width = int(w * 0.6)  # Max 60% of image width

        text_width, text_height, _ = self._renderer.measure(text, style, max_text_width)

        # Generate candidates sized for text
        candidates = self._candidate_generator.generate_for_text_size(
            analysis,
            text_width,
            text_height,
            padding=20,
            top_k=top_k,
        )

        # If no sized candidates, fall back to generic candidates
        if not candidates:
            candidates = self._candidate_generator.generate_and_score(analysis, top_k=top_k)

        return candidates

    def render_text(
        self,
        image: NDArray[np.uint8],
        text: str,
        rect: Rect,
        style: TextStyle,
    ) -> NDArray[np.uint8]:
        """Render text onto image.

        Args:
            image: BGR image.
            text: Text to render.
            rect: Rectangle bounds.
            style: Text style.

        Returns:
            Image with rendered text.
        """
        self._ensure_initialized()

        with self._benchmark.stage("render"):
            return self._renderer.render(text, rect, style, image)

    def process(
        self,
        image: Image.Image | NDArray[np.uint8],
        request: TextPlacementRequest,
    ) -> TextPlacementResult:
        """Process image and place text.

        This is the main entry point for the pipeline.

        Args:
            image: Input image (PIL or BGR numpy array).
            request: Text placement request.

        Returns:
            TextPlacementResult with rendered image and metadata.
        """
        start_time = time.perf_counter()
        self._ensure_initialized()

        try:
            # Convert to BGR if needed
            with self._benchmark.stage("decode_resize"):
                cv_image = self._pil_to_cv2(image) if isinstance(image, Image.Image) else image.copy()

            # Get text style - use random advertising font if no explicit style provided
            if request.style is not None:
                style = request.style
            else:
                # Create style with random advertising font for variety
                random_font = get_random_advertising_font()
                style = TextStyle(
                    font_family=random_font,
                    font_size=self._config.default_text_style.font_size,
                    font_weight=self._config.default_text_style.font_weight,
                    color=self._config.default_text_style.color,
                    stroke_color=self._config.default_text_style.stroke_color,
                    stroke_width=self._config.default_text_style.stroke_width,
                    shadow_offset=self._config.default_text_style.shadow_offset,
                    shadow_blur=self._config.default_text_style.shadow_blur,
                    shadow_color=self._config.default_text_style.shadow_color,
                    line_height=self._config.default_text_style.line_height,
                    letter_spacing=self._config.default_text_style.letter_spacing,
                    alignment=self._config.default_text_style.alignment,
                    vertical_alignment=self._config.default_text_style.vertical_alignment,
                    max_lines=self._config.default_text_style.max_lines,
                    ellipsis=self._config.default_text_style.ellipsis,
                )
                logger.info("Using random advertising font: %s", random_font)

            # Override scoring weights if provided
            if any(w is not None for w in [request.overlap_weight, request.saliency_weight, request.busyness_weight]):
                scoring = ScoringConfig(
                    overlap_weight=request.overlap_weight or self._config.scoring_config.overlap_weight,
                    saliency_weight=request.saliency_weight or self._config.scoring_config.saliency_weight,
                    busyness_weight=request.busyness_weight or self._config.scoring_config.busyness_weight,
                )
                self._candidate_generator = CandidateGenerator(
                    candidate_config=self._config.candidate_config,
                    scoring_config=scoring,
                )

            # Analyze image
            analysis = self.analyze(cv_image, request)

            # Find best placement
            candidates = self.find_best_placement(analysis, request.text, style)

            if not candidates:
                return TextPlacementResult(
                    image=cv_image,
                    rect=Rect(0, 0, 0, 0),
                    text=request.text,
                    lines=[],
                    candidate=RectCandidate(Rect(0, 0, 0, 0), score=float("inf")),
                    all_candidates=[],
                    timing=self._benchmark.get_timing_stats(),
                    success=False,
                    error="No valid placement candidates found",
                )

            best_candidate = candidates[0]

            # Measure text for final lines
            _, _, lines = self._renderer.measure(request.text, style, best_candidate.rect.width - 20)

            # Render text
            result_image = self.render_text(cv_image, request.text, best_candidate.rect, style)

            # Record total time
            total_ms = (time.perf_counter() - start_time) * 1000
            self._benchmark.record_run(total_ms)

            return TextPlacementResult(
                image=result_image,
                rect=best_candidate.rect,
                text=request.text,
                lines=lines,
                candidate=best_candidate,
                all_candidates=candidates,
                timing=self._benchmark.get_timing_stats(),
                success=True,
            )

        except Exception as e:
            logger.exception("Text placement failed")
            # Return original image on failure
            cv_image = self._pil_to_cv2(image) if isinstance(image, Image.Image) else image.copy()

            return TextPlacementResult(
                image=cv_image,
                rect=Rect(0, 0, 0, 0),
                text=request.text,
                lines=[],
                candidate=RectCandidate(Rect(0, 0, 0, 0), score=float("inf")),
                all_candidates=[],
                timing=self._benchmark.get_timing_stats(),
                success=False,
                error=str(e),
            )

    def process_pil(
        self,
        image: Image.Image,
        request: TextPlacementRequest,
    ) -> tuple[Image.Image, TextPlacementResult]:
        """Process PIL image and return PIL result.

        Convenience method for PIL-based workflows.

        Args:
            image: Input PIL image.
            request: Text placement request.

        Returns:
            Tuple of (PIL Image with text, TextPlacementResult).
        """
        result = self.process(image, request)
        pil_result = self._cv2_to_pil(result.image)
        return pil_result, result

    def get_benchmark_result(self) -> BenchmarkResult:
        """Get current benchmark results."""
        return self._benchmark.get_result()

    def log_benchmark_summary(self) -> None:
        """Log benchmark summary."""
        self._benchmark.log_summary()

    def reset_benchmark(self) -> None:
        """Reset benchmark statistics."""
        self._benchmark.reset()


# Global pipeline instance for convenience
_global_pipeline: TextPlacementPipeline | None = None


def get_pipeline(config: PipelineConfig | None = None) -> TextPlacementPipeline:
    """Get or create global pipeline instance.

    Args:
        config: Configuration (only used for creation).

    Returns:
        TextPlacementPipeline instance.
    """
    global _global_pipeline
    if _global_pipeline is None:
        _global_pipeline = TextPlacementPipeline(config)
    return _global_pipeline


def place_text(
    image: Image.Image | NDArray[np.uint8],
    text: str,
    language: str = "en",
    style: TextStyle | None = None,
    random_font: bool = True,
) -> TextPlacementResult:
    """Quick function to place text on an image.

    Args:
        image: Input image.
        text: Text to place.
        language: Text language (en, ru, es).
        style: Optional text style. If None and random_font=True,
               a random advertising font will be used.
        random_font: If True and style is None, use random advertising font.

    Returns:
        TextPlacementResult with rendered image.
    """
    pipeline = get_pipeline()
    # If no style provided and random_font is True, pipeline will auto-select
    # If random_font is False, explicitly pass default style to avoid randomization
    if style is None and not random_font:
        style = TextStyle()  # Use default Montserrat-Black
    request = TextPlacementRequest(text=text, language=language, style=style)
    return pipeline.process(image, request)
