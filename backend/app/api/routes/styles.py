"""Style list endpoints."""

from __future__ import annotations

from fastapi import APIRouter, HTTPException, status

from app.api.constants import STYLES
from app.api.utils import api_response
from app.schemas import ApiResponse, ApiStyle

router = APIRouter(prefix="/api/v1/styles", tags=["styles"])


@router.get("", response_model=ApiResponse[list[ApiStyle]])
async def list_styles() -> dict:
    """List all available banner styles."""
    return api_response(STYLES)


@router.get("/{style_id}", response_model=ApiResponse[ApiStyle])
async def get_style(style_id: str) -> dict:
    """Get a specific style by ID."""
    for style in STYLES:
        if style.id == style_id:
            return api_response(style)
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Style not found")
