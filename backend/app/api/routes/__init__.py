"""API route modules."""

from __future__ import annotations

from .banners import router as banners_router
from .health import router as health_router
from .models import router as models_router
from .style_profiles import router as style_profiles_router
from .styles import router as styles_router

__all__ = [
    "banners_router",
    "health_router",
    "models_router",
    "style_profiles_router",
    "styles_router",
]
