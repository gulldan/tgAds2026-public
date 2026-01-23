"""Pydantic schemas for API request and response models.

Defines all data structures for the tgAds REST API.
"""

from __future__ import annotations

from datetime import datetime
from typing import Literal, TypeVar

from pydantic import BaseModel, Field

from .config import settings

Language = Literal["ru", "en", "es"]
BannerStyle = Literal[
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
]
TextAlignmentLiteral = Literal["left", "center", "right"]
TextVerticalAlignmentLiteral = Literal["top", "middle", "bottom"]

T = TypeVar("T")


class ApiResponse[T](BaseModel):
    """Generic API response wrapper with data payload."""

    data: T
    message: str | None = None
    timestamp: str


class ApiErrorDetail(BaseModel):
    """Detailed error information for API responses."""

    code: str
    message: str
    details: dict | None = None


class ApiError(BaseModel):
    """API error response structure."""

    error: ApiErrorDetail
    timestamp: str


class GenerateBannerRequest(BaseModel):
    """Request schema for banner generation."""

    prompt: str = Field(..., min_length=1, max_length=settings.max_prompt_length)
    style: BannerStyle | None = Field(default=None, description="Visual style. If None, user prompt is used as-is.")
    language: Language = Field(default="en")
    variants_count: int = Field(..., ge=1)
    width: int | None = Field(default=None, ge=1)
    height: int | None = Field(default=None, ge=1)
    reference_image_base64: str | None = Field(default=None, description="Optional base64-encoded reference image")


class GeneratedBanner(BaseModel):
    """Generated banner data returned from API."""

    id: str
    image_url: str
    text: str
    style: BannerStyle | None
    language: Language


class GenerateBannerResponse(BaseModel):
    """Response schema for banner generation endpoint."""

    banners: list[GeneratedBanner]
    total_generated: int = Field(..., ge=0)
    generation_time: float = Field(..., ge=0)


class ApiBanner(BaseModel):
    """Full banner data with creation metadata."""

    id: str
    image_url: str
    text: str
    style: BannerStyle | None
    language: Language
    prompt: str
    created_at: datetime
    # Versioning fields
    parent_id: str | None = None
    root_id: str | None = None
    version_number: int = 1
    edit_prompt: str | None = None
    total_versions: int = 1  # Total versions in the chain (for gallery display)


class ListBannersResponse(BaseModel):
    """Paginated list of banners response."""

    banners: list[ApiBanner]
    total: int = Field(..., ge=0)
    page: int = Field(..., ge=1)
    page_size: int = Field(..., ge=1)


class ApiStyle(BaseModel):
    """Visual style configuration for banner generation."""

    id: str
    name: BannerStyle
    display_name: str
    description: str
    preview_url: str | None = None


class HealthCheckResponse(BaseModel):
    """Health check endpoint response."""

    status: Literal["healthy", "degraded", "unhealthy"]
    version: str
    timestamp: datetime


# Text Placement Schemas


class TextStyleRequest(BaseModel):
    """Text style configuration for banner text."""

    font_family: str = Field(default="Inter", description="Font family name")
    font_size: int = Field(default=48, ge=12, le=200, description="Font size in pixels")
    font_weight: int = Field(default=700, ge=100, le=900, description="Font weight (400=normal, 700=bold)")
    color: tuple[int, int, int, int] = Field(
        default=(255, 255, 255, 255),
        description="Text color as RGBA tuple",
    )
    stroke_color: tuple[int, int, int, int] | None = Field(
        default=None,
        description="Optional stroke/outline color as RGBA",
    )
    stroke_width: float = Field(default=0.0, ge=0, description="Stroke width in pixels")
    shadow_offset: tuple[int, int] = Field(default=(2, 2), description="Shadow offset (x, y)")
    shadow_blur: float = Field(default=4.0, ge=0, description="Shadow blur radius")
    shadow_color: tuple[int, int, int, int] = Field(
        default=(0, 0, 0, 180),
        description="Shadow color as RGBA",
    )
    line_height: float = Field(default=1.2, ge=0.8, le=3.0, description="Line height multiplier")
    alignment: TextAlignmentLiteral = Field(default="left", description="Horizontal text alignment")
    vertical_alignment: TextVerticalAlignmentLiteral = Field(default="top", description="Vertical text alignment")
    max_lines: int = Field(default=3, ge=1, le=10, description="Maximum number of text lines")


class SafeAreaRequest(BaseModel):
    """Safe area margins for text placement."""

    left: float = Field(default=0.05, ge=0, le=0.4, description="Left margin as ratio of width")
    right: float = Field(default=0.05, ge=0, le=0.4, description="Right margin as ratio of width")
    top: float = Field(default=0.05, ge=0, le=0.4, description="Top margin as ratio of height")
    bottom: float = Field(default=0.05, ge=0, le=0.4, description="Bottom margin as ratio of height")


class GenerateBannerWithTextRequest(BaseModel):
    """Request for banner generation with text placement."""

    prompt: str = Field(..., min_length=1, max_length=settings.max_prompt_length, description="Image generation prompt")
    text: str = Field(..., min_length=1, max_length=200, description="Text to place on banner")
    style: BannerStyle | None = Field(default=None, description="Visual style. If None, user prompt is used as-is.")
    language: Language = Field(default="en", description="Language code (ru, en, es)")
    variants_count: int = Field(default=1, ge=1, description="Number of variants to generate")
    width: int | None = Field(default=None, ge=1, description="Output width in pixels")
    height: int | None = Field(default=None, ge=1, description="Output height in pixels")
    reference_image_base64: str | None = Field(
        default=None,
        description="Optional base64-encoded reference image",
    )
    text_style: TextStyleRequest | None = Field(default=None, description="Text styling options")
    safe_area: SafeAreaRequest | None = Field(default=None, description="Safe area margins")
    use_segmentation: bool = Field(default=True, description="Use object segmentation for better placement")


class RectResponse(BaseModel):
    """Rectangle coordinates."""

    x: int = Field(description="Left edge x-coordinate")
    y: int = Field(description="Top edge y-coordinate")
    width: int = Field(description="Rectangle width")
    height: int = Field(description="Rectangle height")


class TextPlacementScores(BaseModel):
    """Scoring details for text placement."""

    total_score: float = Field(description="Total placement score (lower is better)")
    overlap_penalty: float = Field(description="Penalty for overlapping objects")
    saliency_penalty: float = Field(description="Penalty for covering salient regions")
    busyness_penalty: float = Field(description="Penalty for busy/textured areas")
    edge_penalty: float = Field(description="Penalty for being close to edges")
    position_name: str = Field(description="Name of the placement position")


class TextPlacementInfo(BaseModel):
    """Information about text placement result."""

    rect: RectResponse = Field(description="Rectangle where text was placed")
    lines: list[str] = Field(description="Text split into rendered lines")
    scores: TextPlacementScores = Field(description="Placement scoring details")


class TimingInfo(BaseModel):
    """Performance timing information."""

    decode_resize_ms: float = Field(description="Image decode/resize time in ms")
    saliency_ms: float = Field(description="Saliency computation time in ms")
    segmentation_ms: float = Field(description="Object segmentation time in ms")
    scoring_ms: float = Field(description="Candidate scoring time in ms")
    render_ms: float = Field(description="Text rendering time in ms")
    total_ms: float = Field(description="Total pipeline time in ms")


class GeneratedBannerWithText(BaseModel):
    """Generated banner with text placement info."""

    id: str = Field(description="Unique banner ID")
    image_url: str = Field(description="URL to the generated image")
    text: str = Field(description="Original text placed on banner")
    style: BannerStyle | None = Field(description="Visual style used (None if custom prompt)")
    language: Language = Field(description="Language code")
    placement: TextPlacementInfo = Field(description="Text placement details")


class GenerateBannerWithTextResponse(BaseModel):
    """Response for banner generation with text."""

    banners: list[GeneratedBannerWithText] = Field(description="Generated banners with text")
    total_generated: int = Field(..., ge=0, description="Number of banners generated")
    generation_time: float = Field(..., ge=0, description="Total generation time in seconds")
    timing: TimingInfo | None = Field(default=None, description="Detailed timing breakdown")


# Style Profile Schemas


class StyleProfileBase(BaseModel):
    """Base fields for style profile."""

    name: str = Field(..., min_length=1, max_length=64, description="Display name")
    energy: str = Field(..., min_length=1, description="Energy/mood descriptor")
    art_direction: str = Field(..., min_length=1, description="Art direction description")
    camera: str = Field(..., min_length=1, description="Camera setup description")
    lighting: str = Field(..., min_length=1, description="Lighting description")
    grade: str = Field(..., min_length=1, description="Color grading description")
    texture: str = Field(..., min_length=1, description="Texture description")
    composition: str = Field(..., min_length=1, description="Composition rules")
    graphics: str = Field(..., min_length=1, description="Graphic language description")


class StyleProfileCreate(StyleProfileBase):
    """Request to create/update a style profile."""

    key: str = Field(..., min_length=1, max_length=32, pattern=r"^[a-z][a-z0-9_]*$", description="Unique key (lowercase)")


class StyleProfileResponse(StyleProfileBase):
    """Style profile response with metadata."""

    key: str = Field(description="Unique style key")
    updated_at: datetime = Field(description="Last update timestamp")
    is_default: bool = Field(default=False, description="Whether this is a built-in default style")


class StyleProfileListResponse(BaseModel):
    """List of style profiles."""

    profiles: list[StyleProfileResponse] = Field(description="All style profiles")
    total: int = Field(ge=0, description="Total number of profiles")


# Image Editing Schemas


class EditImageRequest(BaseModel):
    """Request for editing an image with a text prompt."""

    banner_id: str = Field(..., description="ID of the banner to edit")
    prompt: str = Field(..., min_length=1, max_length=500, description="Edit instruction prompt")
    model: str = Field(default="qwen_edit", description="Model to use: 'klein' or 'qwen_edit'")
    reference_image_base64: str | None = Field(
        default=None,
        description="Optional base64-encoded reference image",
    )


class EditImageResponse(BaseModel):
    """Response for image editing."""

    id: str = Field(description="New banner ID")
    image_url: str = Field(description="URL to the edited image")
    original_id: str = Field(description="Original banner ID")
    prompt: str = Field(description="Edit prompt used")
    model: str = Field(description="Model used for editing")
    edit_time: float = Field(..., ge=0, description="Edit time in seconds")
    # Versioning fields
    version_number: int = Field(description="Version number of the new banner")
    root_id: str = Field(description="ID of the root/original banner")
    parent_id: str = Field(description="ID of the parent banner")


class GenerateWithReferenceRequest(BaseModel):
    """Request for banner generation with a reference image."""

    prompt: str = Field(..., min_length=1, max_length=settings.max_prompt_length)
    style: BannerStyle | None = Field(default=None, description="Visual style. If None, user prompt is used as-is.")
    language: Language = Field(default="en")
    variants_count: int = Field(default=1, ge=1)
    width: int | None = Field(default=None, ge=1)
    height: int | None = Field(default=None, ge=1)
    reference_image_url: str | None = Field(default=None, description="URL of reference image for conditioning")


# Banner Versioning Schemas


class BannerVersion(BaseModel):
    """A single version in a banner's version history."""

    id: str = Field(description="Banner ID")
    image_url: str = Field(description="URL to the banner image")
    version_number: int = Field(description="Version number (1 for original)")
    edit_prompt: str | None = Field(default=None, description="Edit prompt used to create this version")
    parent_id: str | None = Field(default=None, description="ID of the parent banner")
    created_at: datetime = Field(description="When this version was created")
    is_current: bool = Field(default=False, description="Whether this is the currently viewed version")


class BannerVersionsResponse(BaseModel):
    """Response containing all versions of a banner."""

    root_id: str = Field(description="ID of the original/root banner")
    current_id: str = Field(description="ID of the currently viewed banner")
    total_versions: int = Field(ge=1, description="Total number of versions")
    versions: list[BannerVersion] = Field(description="List of all versions, newest first")
