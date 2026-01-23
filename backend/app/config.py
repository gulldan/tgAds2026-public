"""Application configuration settings.

Manages all configuration via environment variables with sensible defaults.
"""

from __future__ import annotations

import os
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables.

    All settings have sensible defaults for local development.
    Override via environment variables in production.
    """

    model_config = SettingsConfigDict(env_prefix="", case_sensitive=False)

    app_name: str = "tgAds backend"
    app_version: str = "0.1.0"

    data_dir: Path = Path("data")
    database_url: str = "postgresql+asyncpg://tgads:tgads@postgres:5432/tgads"

    s3_endpoint_url: str = "http://rustfs:9000"
    s3_access_key_id: str = "rustfsadmin"
    s3_secret_access_key: str = Field(
        default_factory=lambda: os.environ.get("S3_SECRET_ACCESS_KEY") or os.environ.get("RUSTFS_SECRET_KEY") or "",
    )
    s3_bucket: str = "tgads-banners"
    s3_region: str = "us-east-1"
    s3_public_url: str = "http://localhost:9000"
    s3_use_ssl: bool = False
    s3_path_style: bool = True
    s3_prefix: str = "banners"
    s3_bucket_auto_create: bool = True
    s3_public_read: bool = True
    s3_object_acl: str = ""
    s3_init_retries: int = 10
    s3_init_delay_seconds: float = 1.5

    model_repo: str = "black-forest-labs/FLUX.2-klein-4B"
    model_cache_dir: Path = Path("models")
    mobilesam_model_dir: Path | None = None  # Defaults to model_cache_dir / "mobilesam"
    torch_dtype: str = "bf16"
    attention_backend: str = ""
    use_cpu_offload: bool = False

    # Qwen-Image-Edit settings (using pre-quantized 4-bit model)
    edit_model_repo: str = "ovedrive/qwen-image-edit-4bit"
    edit_num_inference_steps: int = 10
    edit_true_cfg_scale: float = 4.0

    num_inference_steps: int = 28
    guidance_scale: float = 4.0
    gen_width: int = 1024
    gen_height: int = 576
    default_width: int = 1920
    default_height: int = 1080
    max_variants: int = 6
    max_prompt_length: int = 1000
    max_concurrent_jobs: int = 1
    enable_batching: bool = False
    preload_model: bool = False

    image_format: str = "png"
    jpeg_quality: int = 90

    allow_origins: str = "*"

    def cors_origins(self) -> list[str]:
        """Parse CORS origins from comma-separated string."""
        if self.allow_origins.strip() == "*":
            return ["*"]
        return [origin.strip() for origin in self.allow_origins.split(",") if origin.strip()]


settings = Settings()
