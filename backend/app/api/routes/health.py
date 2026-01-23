"""Health check endpoints."""

from __future__ import annotations

from datetime import UTC, datetime

from fastapi import APIRouter

from app.api.utils import api_response
from app.config import settings
from app.schemas import ApiResponse, HealthCheckResponse

router = APIRouter(tags=["health"])


@router.get("/api/health", response_model=ApiResponse[HealthCheckResponse])
async def health_check() -> dict:
    """Check API health status."""
    payload = HealthCheckResponse(
        status="healthy",
        version=settings.app_version,
        timestamp=datetime.now(UTC),
    )
    return api_response(payload)
