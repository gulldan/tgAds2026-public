"""Async helpers for running blocking work off the event loop."""

from __future__ import annotations

from collections.abc import Callable
from functools import partial

import anyio


async def run_blocking[**P, T](func: Callable[P, T], /, *args: P.args, **kwargs: P.kwargs) -> T:
    """Run a blocking function in a worker thread."""
    if kwargs:
        return await anyio.to_thread.run_sync(partial(func, *args, **kwargs))
    return await anyio.to_thread.run_sync(func, *args)
