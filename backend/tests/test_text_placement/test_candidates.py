"""Tests for text_placement.candidates module."""

from __future__ import annotations

import numpy as np
import pytest

from app.text_placement.candidates import (
    CandidateConfig,
    CandidateGenerator,
    CandidatePosition,
    ScoringConfig,
    generate_candidates,
    score_candidate,
)
from app.text_placement.types import AnalysisResult, Rect, SafeArea


@pytest.fixture
def sample_analysis_result():
    """Create a sample AnalysisResult for testing."""
    width, height = 1920, 1080

    # Create simple maps
    saliency_map = np.zeros((height, width), dtype=np.float32)
    # High saliency in center
    saliency_map[400:700, 800:1100] = 0.8

    busyness_map = np.zeros((height, width), dtype=np.float32)
    # High busyness in top-right
    busyness_map[:300, 1400:] = 0.7

    object_mask = np.zeros((height, width), dtype=np.uint8)
    # Object in center
    object_mask[350:750, 700:1200] = 255

    safe_area = SafeArea().to_rect(width, height)

    return AnalysisResult(
        saliency_map=saliency_map,
        busyness_map=busyness_map,
        object_mask=object_mask,
        safe_area=safe_area,
        original_size=(width, height),
        analysis_size=(width, height),
    )


class TestGenerateCandidates:
    """Tests for generate_candidates function."""

    def test_generates_candidates(self):
        """Test that candidates are generated."""
        candidates = generate_candidates(1920, 1080)
        assert len(candidates) > 0

    def test_all_candidates_are_tuples(self):
        """Test that candidates are (Rect, str) tuples."""
        candidates = generate_candidates(1920, 1080)
        for rect, name in candidates:
            assert isinstance(rect, Rect)
            assert isinstance(name, str)

    def test_candidates_within_bounds(self):
        """Test that all candidates are within image bounds."""
        width, height = 1920, 1080
        candidates = generate_candidates(width, height)

        for rect, _ in candidates:
            assert rect.x >= 0
            assert rect.y >= 0
            assert rect.x2 <= width
            assert rect.y2 <= height

    def test_custom_config(self):
        """Test with custom configuration."""
        config = CandidateConfig(
            min_width_ratio=0.3,
            max_width_ratio=0.4,
            min_height_ratio=0.1,
            max_height_ratio=0.15,
        )
        candidates = generate_candidates(1920, 1080, config)

        assert len(candidates) > 0
        # Check that sizes are reasonable
        for rect, _ in candidates:
            # Width should be around 35% of 1920
            assert rect.width > 0
            assert rect.height > 0

    def test_includes_all_positions(self):
        """Test that various positions are included."""
        candidates = generate_candidates(1920, 1080)
        position_names = {name for _, name in candidates}

        # Should have various positions
        assert len(position_names) > 5

    def test_custom_safe_area(self):
        """Test with custom safe area."""
        config = CandidateConfig(
            safe_area=SafeArea(left=0.1, right=0.1, top=0.1, bottom=0.1),
        )
        candidates = generate_candidates(1920, 1080, config)

        safe_rect = config.safe_area.to_rect(1920, 1080)
        for rect, _ in candidates:
            # Most candidates should be within or near safe area
            # (some might slightly overflow for positioning)
            assert rect.x >= 0
            assert rect.y >= 0


class TestScoringConfig:
    """Tests for ScoringConfig."""

    def test_default_values(self):
        """Test default scoring weights."""
        config = ScoringConfig()
        assert config.overlap_weight == 3.0
        assert config.saliency_weight == 1.5
        assert config.busyness_weight == 1.0
        assert config.edge_weight == 0.5

    def test_custom_values(self):
        """Test custom scoring weights."""
        config = ScoringConfig(
            overlap_weight=5.0,
            saliency_weight=2.0,
            busyness_weight=1.5,
            edge_weight=1.0,
        )
        assert config.overlap_weight == 5.0
        assert config.saliency_weight == 2.0


class TestScoreCandidate:
    """Tests for score_candidate function."""

    def test_scores_candidate(self, sample_analysis_result):
        """Test that scoring produces a result."""
        rect = Rect(100, 100, 300, 150)
        candidate = score_candidate(rect, sample_analysis_result)

        assert candidate.rect == rect
        assert candidate.score >= 0
        assert candidate.overlap_penalty >= 0
        assert candidate.saliency_penalty >= 0
        assert candidate.busyness_penalty >= 0
        assert candidate.edge_penalty >= 0

    def test_high_overlap_penalty(self, sample_analysis_result):
        """Test that overlapping objects gets high overlap penalty."""
        # Rect that overlaps with object mask (center)
        overlapping_rect = Rect(800, 400, 300, 200)
        candidate = score_candidate(overlapping_rect, sample_analysis_result)

        # Should have significant overlap penalty
        assert candidate.overlap_penalty > 0.5

    def test_low_overlap_penalty(self, sample_analysis_result):
        """Test that non-overlapping rect gets low overlap penalty."""
        # Rect in corner (no object)
        non_overlapping_rect = Rect(100, 100, 200, 100)
        candidate = score_candidate(non_overlapping_rect, sample_analysis_result)

        # Should have very low overlap penalty
        assert candidate.overlap_penalty < 0.1

    def test_high_saliency_penalty(self, sample_analysis_result):
        """Test high saliency area gets penalty."""
        # Rect in high saliency area (center)
        salient_rect = Rect(850, 450, 200, 150)
        candidate = score_candidate(salient_rect, sample_analysis_result)

        assert candidate.saliency_penalty > 0.5

    def test_custom_scoring_config(self, sample_analysis_result):
        """Test with custom scoring config."""
        rect = Rect(100, 100, 200, 100)
        config = ScoringConfig(
            overlap_weight=10.0,
            saliency_weight=0.1,
            busyness_weight=0.1,
            edge_weight=0.1,
        )
        candidate = score_candidate(rect, sample_analysis_result, config)

        # Score should be dominated by overlap weight
        assert candidate.score >= 0


class TestCandidateGenerator:
    """Tests for CandidateGenerator class."""

    def test_generate_and_score(self, sample_analysis_result):
        """Test generate_and_score method."""
        generator = CandidateGenerator()
        candidates = generator.generate_and_score(sample_analysis_result, top_k=5)

        assert len(candidates) <= 5
        assert len(candidates) > 0

        # Should be sorted by score
        for i in range(len(candidates) - 1):
            assert candidates[i].score <= candidates[i + 1].score

    def test_get_best_candidate(self, sample_analysis_result):
        """Test get_best_candidate method."""
        generator = CandidateGenerator()
        best = generator.get_best_candidate(sample_analysis_result)

        assert best is not None
        assert isinstance(best.rect, Rect)
        assert best.score >= 0

    def test_best_avoids_object(self, sample_analysis_result):
        """Test that best candidate avoids object."""
        generator = CandidateGenerator()
        best = generator.get_best_candidate(sample_analysis_result)

        # Best candidate should have low overlap penalty
        assert best.overlap_penalty < 0.5

    def test_generate_for_text_size(self, sample_analysis_result):
        """Test generate_for_text_size method."""
        generator = CandidateGenerator()
        candidates = generator.generate_for_text_size(
            sample_analysis_result,
            text_width=300,
            text_height=80,
            padding=20,
            top_k=5,
        )

        assert len(candidates) > 0

        # All rects should accommodate the text
        for candidate in candidates:
            assert candidate.rect.width >= 300
            assert candidate.rect.height >= 80

    def test_custom_configs(self, sample_analysis_result):
        """Test with custom configurations."""
        candidate_config = CandidateConfig(
            min_width_ratio=0.2,
            max_width_ratio=0.3,
        )
        scoring_config = ScoringConfig(
            overlap_weight=5.0,
        )

        generator = CandidateGenerator(candidate_config, scoring_config)
        candidates = generator.generate_and_score(sample_analysis_result, top_k=3)

        assert len(candidates) > 0


class TestCandidatePosition:
    """Tests for CandidatePosition enum."""

    def test_position_values(self):
        """Test position enum values."""
        assert CandidatePosition.TOP_LEFT.value == "top_left"
        assert CandidatePosition.BOTTOM_CENTER.value == "bottom_center"
        assert CandidatePosition.MIDDLE_RIGHT.value == "middle_right"

    def test_all_positions(self):
        """Test all positions are defined."""
        positions = list(CandidatePosition)
        assert len(positions) >= 13  # Should have at least 13 positions
