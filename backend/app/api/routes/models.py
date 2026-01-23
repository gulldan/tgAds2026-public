"""Model management endpoints."""

from __future__ import annotations

from fastapi import APIRouter, HTTPException, status

from app.api.utils import api_response
from app.schemas import ApiResponse
from app.services import model_orchestrator

router = APIRouter(prefix="/api/v1/models", tags=["models"])


@router.post("/unload", response_model=ApiResponse[dict])
async def unload_all_models() -> dict:
    """Unload all models and free GPU memory."""
    model_orchestrator.unload_all()
    return api_response({"unloaded": True})


@router.post("/switch/{model_name}", response_model=ApiResponse[dict])
async def switch_model(model_name: str) -> dict:
    """Switch to a specific model, unloading the current one.

    Args:
        model_name: 'klein' or 'qwen_edit'
    """
    if model_name == "klein":
        model_orchestrator.ensure_klein()
        return api_response({"active_model": "klein"})
    if model_name == "qwen_edit":
        model_orchestrator.ensure_qwen_edit()
        return api_response({"active_model": "qwen_edit"})
    raise HTTPException(
        status_code=status.HTTP_400_BAD_REQUEST,
        detail=f"Unknown model: {model_name}. Use 'klein' or 'qwen_edit'",
    )


@router.get("/active", response_model=ApiResponse[dict])
async def get_active_model() -> dict:
    """Get the currently active model."""
    active = model_orchestrator.get_active_model()
    return api_response({"active_model": active.value})
