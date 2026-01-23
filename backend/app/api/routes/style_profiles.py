"""Style profile endpoints."""

from __future__ import annotations

from datetime import UTC, datetime
from typing import TYPE_CHECKING

from fastapi import APIRouter, HTTPException, status

from app.api.constants import DEFAULT_STYLE_KEYS
from app.api.utils import api_response
from app.prompting import STYLE_PROFILES
from app.schemas import ApiResponse, StyleProfileCreate, StyleProfileListResponse, StyleProfileResponse
from app.services import async_session, style_store
from app.storage import StyleProfileCreate as StyleProfileDTO

if TYPE_CHECKING:
    from app.db import StyleProfile as DbStyleProfile
    from app.prompting import StyleProfile as PromptStyleProfile

router = APIRouter(prefix="/api/v1/style-profiles", tags=["style-profiles"])


def _profile_to_response(profile: DbStyleProfile, *, is_default: bool = False) -> StyleProfileResponse:
    """Convert DB or default profile to response schema."""
    return StyleProfileResponse(
        key=profile.key,
        name=profile.name,
        energy=profile.energy,
        art_direction=profile.art_direction,
        camera=profile.camera,
        lighting=profile.lighting,
        grade=profile.grade,
        texture=profile.texture,
        composition=profile.composition,
        graphics=profile.graphics,
        updated_at=getattr(profile, "updated_at", datetime.now(UTC)),
        is_default=is_default,
    )


def _default_profile_to_response(profile: PromptStyleProfile) -> StyleProfileResponse:
    """Convert prompting.py StyleProfile to response schema."""
    return StyleProfileResponse(
        key=profile.key,
        name=profile.name,
        energy=profile.energy,
        art_direction=profile.art_direction,
        camera=profile.camera,
        lighting=profile.lighting,
        grade=profile.grade,
        texture=profile.texture,
        composition=profile.composition,
        graphics=profile.graphics,
        updated_at=datetime.now(UTC),
        is_default=True,
    )


@router.get("", response_model=ApiResponse[StyleProfileListResponse])
async def list_style_profiles() -> dict:
    """List all style profiles (custom + defaults)."""
    async with async_session() as session:
        db_profiles = await style_store.list_all(session)

    db_keys = {profile.key for profile in db_profiles}
    profiles = [_profile_to_response(profile, is_default=profile.key in DEFAULT_STYLE_KEYS) for profile in db_profiles]

    for key, default in STYLE_PROFILES.items():
        if key not in db_keys:
            profiles.append(_default_profile_to_response(default))

    profiles.sort(key=lambda profile: profile.key)
    return api_response(StyleProfileListResponse(profiles=profiles, total=len(profiles)))


@router.get("/{profile_key}", response_model=ApiResponse[StyleProfileResponse])
async def get_style_profile(profile_key: str) -> dict:
    """Get a style profile by key."""
    async with async_session() as session:
        db_profile = await style_store.get(session, profile_key)

    if db_profile:
        return api_response(_profile_to_response(db_profile, is_default=profile_key in DEFAULT_STYLE_KEYS))

    if profile_key in STYLE_PROFILES:
        return api_response(_default_profile_to_response(STYLE_PROFILES[profile_key]))

    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Style profile not found")


@router.put("", response_model=ApiResponse[StyleProfileResponse])
async def upsert_style_profile(request: StyleProfileCreate) -> dict:
    """Create or update a style profile."""
    record = StyleProfileDTO(
        key=request.key,
        name=request.name,
        energy=request.energy,
        art_direction=request.art_direction,
        camera=request.camera,
        lighting=request.lighting,
        grade=request.grade,
        texture=request.texture,
        composition=request.composition,
        graphics=request.graphics,
        updated_at=datetime.now(UTC),
    )
    async with async_session() as session:
        profile = await style_store.upsert(session, record)
    return api_response(_profile_to_response(profile, is_default=request.key in DEFAULT_STYLE_KEYS))


@router.delete("/{profile_key}", response_model=ApiResponse[dict])
async def delete_style_profile(profile_key: str) -> dict:
    """Delete a custom style profile (reverts to default if exists)."""
    async with async_session() as session:
        deleted = await style_store.delete(session, profile_key)

    if not deleted:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Style profile not found")

    return api_response(
        {
            "deleted": True,
            "key": profile_key,
            "reverted_to_default": profile_key in DEFAULT_STYLE_KEYS,
        }
    )


@router.post("/{profile_key}/reset", response_model=ApiResponse[StyleProfileResponse])
async def reset_style_profile(profile_key: str) -> dict:
    """Reset a style profile to its default values."""
    if profile_key not in STYLE_PROFILES:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="No default profile exists for this key")

    async with async_session() as session:
        await style_store.delete(session, profile_key)

    return api_response(_default_profile_to_response(STYLE_PROFILES[profile_key]))
