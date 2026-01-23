"""Concurrency primitives for GPU-bound workloads."""

from __future__ import annotations

import asyncio
from collections.abc import Callable

from app.async_utils import run_blocking


class GpuTaskRunner:
    """Run GPU-bound work under a shared concurrency limit."""

    def __init__(self, max_concurrent: int = 1) -> None:
        """Create a GPU task runner with a shared concurrency limit."""
        if max_concurrent < 1:
            msg = "max_concurrent must be >= 1"
            raise ValueError(msg)
        self._semaphore = asyncio.Semaphore(max_concurrent)

    async def run[**P, T](self, func: Callable[P, T], /, *args: P.args, **kwargs: P.kwargs) -> T:
        """Execute a blocking GPU task without blocking the event loop."""
        async with self._semaphore:
            return await run_blocking(func, *args, **kwargs)
