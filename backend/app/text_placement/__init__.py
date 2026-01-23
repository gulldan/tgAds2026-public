"""Text placement system for banner generation.

This module provides intelligent text placement on generated banner images
by analyzing visual saliency, object segmentation, and image busyness.

Architecture:
    - benchmarks: Performance timing and memory tracking
    - saliency: OpenCV-based visual saliency detection
    - segmentation: MobileSAM-based object segmentation
    - busyness: Texture/noise analysis for readability
    - candidates: Rectangle candidate generation and scoring
    - renderer: Text rendering with Skia + HarfBuzz
    - pipeline: Unified processing pipeline

Example:
    >>> from app.text_placement import TextPlacementPipeline, TextPlacementRequest
    >>> from PIL import Image
    >>>
    >>> pipeline = TextPlacementPipeline()
    >>> image = Image.open("banner.png")
    >>> request = TextPlacementRequest(text="Special Offer!", language="en")
    >>> result = pipeline.process(image, request)
    >>> result.image  # BGR numpy array with text
    >>> result.rect  # Rectangle where text was placed
"""

from __future__ import annotations

from .benchmarks import PipelineBenchmark, get_benchmark, reset_benchmark
from .busyness import BusynessMethod, OpenCVBusynessComputer, compute_busyness
from .candidates import (
    CandidateConfig,
    CandidateGenerator,
    CandidatePosition,
    ScoringConfig,
    generate_candidates,
    score_candidate,
)
from .pipeline import (
    PipelineConfig,
    TextPlacementPipeline,
    TextPlacementRequest,
    TextPlacementResult,
    get_pipeline,
    place_text,
)
from .renderer import (
    ADVERTISING_FONTS,
    PillowTextRenderer,
    SkiaTextRenderer,
    create_renderer,
    get_available_advertising_fonts,
    get_random_advertising_font,
)
from .saliency import (
    OpenCVSaliencyComputer,
    SaliencyMethod,
    compute_saliency,
    expand_boxes_for_sam,
    find_salient_regions,
    threshold_saliency,
)
from .segmentation import FallbackSegmenter, MobileSAMSegmenter, create_segmenter
from .types import (
    AnalysisResult,
    BenchmarkResult,
    MemoryStats,
    Rect,
    RectCandidate,
    RectFloat,
    SafeArea,
    TextAlignment,
    TextStyle,
    TextVerticalAlignment,
    TimingStats,
)

__all__ = [
    # Fonts
    "ADVERTISING_FONTS",
    # Types
    "AnalysisResult",
    "BenchmarkResult",
    # Busyness
    "BusynessMethod",
    # Candidates
    "CandidateConfig",
    "CandidateGenerator",
    "CandidatePosition",
    # Segmentation
    "FallbackSegmenter",
    "MemoryStats",
    "MobileSAMSegmenter",
    "OpenCVBusynessComputer",
    # Saliency
    "OpenCVSaliencyComputer",
    # Renderer
    "PillowTextRenderer",
    # Benchmarks
    "PipelineBenchmark",
    # Pipeline
    "PipelineConfig",
    "Rect",
    "RectCandidate",
    "RectFloat",
    "SafeArea",
    "SaliencyMethod",
    "ScoringConfig",
    "SkiaTextRenderer",
    "TextAlignment",
    "TextPlacementPipeline",
    "TextPlacementRequest",
    "TextPlacementResult",
    "TextStyle",
    "TextVerticalAlignment",
    "TimingStats",
    "compute_busyness",
    "compute_saliency",
    "create_renderer",
    "create_segmenter",
    "expand_boxes_for_sam",
    "get_available_advertising_fonts",
    "get_random_advertising_font",
    "find_salient_regions",
    "generate_candidates",
    "get_benchmark",
    "get_pipeline",
    "place_text",
    "reset_benchmark",
    "score_candidate",
    "threshold_saliency",
]
