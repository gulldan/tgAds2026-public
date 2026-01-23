"""Shared service singletons for API routes."""

from __future__ import annotations

from .config import settings
from .db import async_session, init_db
from .gpu_tasks import GpuTaskRunner
from .model_orchestrator import model_orchestrator
from .object_store import ObjectStore
from .storage import BannerStore, StyleProfileStore
from .text_placement import TextPlacementPipeline

store = BannerStore()
style_store = StyleProfileStore()
object_store = ObjectStore()
text_placement_pipeline = TextPlacementPipeline()
gpu_runner = GpuTaskRunner(settings.max_concurrent_jobs)

__all__ = [
    "async_session",
    "gpu_runner",
    "init_db",
    "model_orchestrator",
    "object_store",
    "store",
    "style_store",
    "text_placement_pipeline",
]
