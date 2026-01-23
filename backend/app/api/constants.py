"""Shared API constants."""

from __future__ import annotations

from app.prompting import STYLE_PROFILES
from app.schemas import ApiStyle

DEFAULT_STYLE_KEYS = frozenset(STYLE_PROFILES.keys())

STYLES: list[ApiStyle] = [
    ApiStyle(
        id="minimalist",
        name="minimalist",
        display_name="Minimalist",
        description="Clean, minimal layout with whitespace.",
    ),
    ApiStyle(
        id="bold",
        name="bold",
        display_name="Bold",
        description="High contrast and strong hierarchy.",
    ),
    ApiStyle(
        id="elegant",
        name="elegant",
        display_name="Elegant",
        description="Premium, refined and subtle style.",
    ),
    ApiStyle(
        id="modern",
        name="modern",
        display_name="Modern",
        description="Sleek, contemporary look with geometry.",
    ),
    ApiStyle(
        id="vibrant",
        name="vibrant",
        display_name="Vibrant",
        description="Colorful and energetic composition.",
    ),
    ApiStyle(
        id="corporate",
        name="corporate",
        display_name="Corporate",
        description="Trustworthy, professional grid.",
    ),
    ApiStyle(
        id="promo",
        name="promo",
        display_name="Promo",
        description="Attention-grabbing promo energy.",
    ),
    ApiStyle(
        id="retro",
        name="retro",
        display_name="Retro",
        description="Vintage feel with nostalgic palette.",
    ),
    ApiStyle(
        id="tech",
        name="tech",
        display_name="Tech",
        description="Futuristic, high-tech atmosphere.",
    ),
    ApiStyle(
        id="flat",
        name="flat",
        display_name="Flat",
        description="Flat design and simple shapes.",
    ),
]
