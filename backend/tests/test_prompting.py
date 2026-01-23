"""Tests for prompt building functionality."""

from __future__ import annotations

import pytest

from app.prompting import (
    BANNER_BASE,
    CLEAN_FRAME_RULES,
    STYLE_PROFILES,
    TYPOGRAPHY_FREE_RULES,
    build_prompt,
)


class TestBuildPrompt:
    """Tests for build_prompt function."""

    def test_build_prompt_with_style(self) -> None:
        """Test that build_prompt works with a valid style."""
        prompt = build_prompt("A coffee shop interior", "minimalist", "en")

        assert "A coffee shop interior" in prompt
        assert "Zen Air" in prompt  # minimalist maps to zen_air
        assert BANNER_BASE in prompt
        assert TYPOGRAPHY_FREE_RULES in prompt
        assert CLEAN_FRAME_RULES in prompt

    def test_build_prompt_without_style(self) -> None:
        """Test that build_prompt works with style=None (raw mode)."""
        user_prompt = "A hyper-realistic photo of a futuristic city with neon lights"
        prompt = build_prompt(user_prompt, None, "en")

        # User prompt should be at the beginning
        assert prompt.startswith(user_prompt)

        # Should include basic constraints
        assert BANNER_BASE in prompt
        assert TYPOGRAPHY_FREE_RULES in prompt
        assert CLEAN_FRAME_RULES in prompt

        # Should NOT include any style profile content
        for profile in STYLE_PROFILES.values():
            assert profile.name not in prompt
            assert profile.art_direction not in prompt

    def test_build_prompt_without_style_no_subject_prefix(self) -> None:
        """Test that raw mode doesn't add 'User brief' prefix."""
        user_prompt = "A beautiful sunset over the ocean"
        prompt = build_prompt(user_prompt, None, "en")

        # Should NOT have "User brief" prefix in raw mode
        assert "User brief" not in prompt

    def test_build_prompt_with_style_has_subject_prefix(self) -> None:
        """Test that styled mode adds 'User brief' prefix."""
        user_prompt = "A beautiful sunset over the ocean"
        prompt = build_prompt(user_prompt, "bold", "en")

        # Should have "User brief" prefix in styled mode
        assert "User brief (subject + requirements):" in prompt

    def test_build_prompt_without_style_preserves_user_formatting(self) -> None:
        """Test that raw mode preserves user's prompt formatting intent."""
        user_prompt = "Cinematic shot, 35mm lens, shallow depth of field, golden hour lighting"
        prompt = build_prompt(user_prompt, None, "en")

        # User's technical specifications should be preserved
        assert "Cinematic shot" in prompt
        assert "35mm lens" in prompt
        assert "shallow depth of field" in prompt

    def test_build_prompt_without_style_russian(self) -> None:
        """Test raw mode with Russian language."""
        user_prompt = "Фотореалистичное изображение кофейни в минималистичном стиле"
        prompt = build_prompt(user_prompt, None, "ru")

        assert user_prompt in prompt
        assert BANNER_BASE in prompt
        assert "Do not render any text" in prompt

    def test_build_prompt_without_style_typography_free_default(self) -> None:
        """Test that typography-free rules are included by default in raw mode."""
        prompt = build_prompt("Test prompt", None, "en")
        assert TYPOGRAPHY_FREE_RULES in prompt

    def test_build_prompt_without_style_typography_free_disabled(self) -> None:
        """Test that typography-free rules can be disabled in raw mode."""
        prompt = build_prompt("Test prompt", None, "en", typography_free=False)
        assert TYPOGRAPHY_FREE_RULES not in prompt

    def test_build_prompt_sanitization_in_raw_mode(self) -> None:
        """Test that user prompt is sanitized in raw mode by default."""
        # Quoted text should be removed
        prompt = build_prompt('Coffee shop "Best Coffee Ever"', None, "en")
        assert "Best Coffee Ever" not in prompt
        assert "Coffee shop" in prompt

    def test_build_prompt_no_sanitization_in_raw_mode(self) -> None:
        """Test that sanitization can be disabled in raw mode."""
        prompt = build_prompt('Coffee shop "Best Coffee Ever"', None, "en", sanitize_user_prompt=False)
        assert "Best Coffee Ever" in prompt

    @pytest.mark.parametrize(
        "style",
        [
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
        ],
    )
    def test_build_prompt_all_styles(self, style: str) -> None:
        """Test that all valid styles work."""
        prompt = build_prompt("Test subject", style, "en")
        assert "Test subject" in prompt
        assert BANNER_BASE in prompt

    def test_build_prompt_style_none_vs_styled_difference(self) -> None:
        """Test that None style produces significantly different output than styled."""
        user_prompt = "A modern office space"

        raw_prompt = build_prompt(user_prompt, None, "en")
        styled_prompt = build_prompt(user_prompt, "modern", "en")

        # Raw should be shorter (no style profile details)
        assert len(raw_prompt) < len(styled_prompt)

        # Styled should have profile elements
        assert "Camera:" in styled_prompt
        assert "Lighting:" in styled_prompt
        assert "Color grade:" in styled_prompt

        # Raw should NOT have these
        assert "Camera:" not in raw_prompt
        assert "Lighting:" not in raw_prompt
        assert "Color grade:" not in raw_prompt
