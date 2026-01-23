"""FastAPI application for tgAds banner generation."""

from __future__ import annotations

import logging
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Request, Response, status
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from . import services
from .api.routes import banners_router, health_router, models_router, style_profiles_router, styles_router
from .api.utils import api_error
from .config import settings

try:
    from fastapi.responses import ORJSONResponse

    DEFAULT_RESPONSE_CLASS = ORJSONResponse
except Exception:  # pragma: no cover
    DEFAULT_RESPONSE_CLASS = JSONResponse

logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(message)s")
logger = logging.getLogger("backend")


@asynccontextmanager
async def lifespan(_app: FastAPI) -> AsyncIterator[None]:
    """Initialize services on startup."""
    await services.init_db()
    await services.object_store.ensure_bucket()
    if settings.preload_model:
        logger.info("Preloading Klein model on startup.")
        services.model_orchestrator.ensure_klein()
    yield


app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    default_response_class=DEFAULT_RESPONSE_CLASS,
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins(),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health_router)
app.include_router(styles_router)
app.include_router(banners_router)
app.include_router(style_profiles_router)
app.include_router(models_router)


@app.exception_handler(HTTPException)
async def http_exception_handler(_request: Request, exc: HTTPException) -> Response:
    """Handle HTTP exceptions with standard error format."""
    return DEFAULT_RESPONSE_CLASS(
        status_code=exc.status_code,
        content=api_error(str(exc.status_code), str(exc.detail)),
    )


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(_request: Request, exc: RequestValidationError) -> Response:
    """Handle request validation errors with detailed messages."""
    return DEFAULT_RESPONSE_CLASS(
        status_code=status.HTTP_400_BAD_REQUEST,
        content=api_error("validation_error", "Invalid request", {"errors": exc.errors()}),
    )
