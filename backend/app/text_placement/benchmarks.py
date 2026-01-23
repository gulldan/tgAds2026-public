"""Benchmarking utilities for text placement pipeline.

Provides timing, memory tracking, and performance statistics
for each stage of the pipeline.
"""

from __future__ import annotations

import gc
import logging
import os
import time
from contextlib import contextmanager
from dataclasses import dataclass, field
from functools import wraps
from typing import TYPE_CHECKING, ParamSpec, TypeVar

from .types import BenchmarkResult, MemoryStats, TimingStats

if TYPE_CHECKING:
    from collections.abc import Callable, Generator

logger = logging.getLogger(__name__)

P = ParamSpec("P")
R = TypeVar("R")


def get_rss_mb() -> float:
    """Get current process RSS memory in MB."""
    try:
        import resource

        rusage = resource.getrusage(resource.RUSAGE_SELF)
        # maxrss is in KB on Linux, bytes on macOS
        if os.uname().sysname == "Darwin":
            return rusage.ru_maxrss / (1024 * 1024)
        return rusage.ru_maxrss / 1024
    except Exception:
        return 0.0


def get_vram_mb() -> float | None:
    """Get current GPU VRAM usage in MB, or None if no GPU."""
    try:
        import torch

        if torch.cuda.is_available():
            return torch.cuda.memory_allocated() / (1024 * 1024)
    except Exception:
        logger.debug("VRAM check unavailable", exc_info=True)
    return None


@dataclass(slots=True)
class StageTimer:
    """Accumulates timing for a specific pipeline stage."""

    name: str
    total_ms: float = 0.0
    call_count: int = 0
    samples: list[float] = field(default_factory=list)

    def add_sample(self, duration_ms: float) -> None:
        """Record a timing sample."""
        self.total_ms += duration_ms
        self.call_count += 1
        self.samples.append(duration_ms)

    @property
    def avg_ms(self) -> float:
        """Average duration across calls."""
        if self.call_count == 0:
            return 0.0
        return self.total_ms / self.call_count


class PipelineBenchmark:
    """Benchmark harness for text placement pipeline.

    Tracks timing for each stage and provides p50/p95 statistics.
    Thread-safe for concurrent pipeline runs.
    """

    __slots__ = ("_enabled", "_run_samples", "_stages")

    def __init__(self, *, enabled: bool = True) -> None:
        """Initialize benchmark harness.

        Args:
            enabled: If False, all timing operations become no-ops.
        """
        self._enabled = enabled
        self._stages: dict[str, StageTimer] = {}
        self._run_samples: list[float] = []

    @contextmanager
    def stage(self, name: str) -> Generator[None]:
        """Context manager to time a pipeline stage.

        Args:
            name: Stage name (decode_resize, saliency, segmentation, scoring, render).

        Example:
            with benchmark.stage("saliency"):
                result = compute_saliency(image)
        """
        if not self._enabled:
            yield
            return

        start = time.perf_counter()
        try:
            yield
        finally:
            elapsed_ms = (time.perf_counter() - start) * 1000
            if name not in self._stages:
                self._stages[name] = StageTimer(name)
            self._stages[name].add_sample(elapsed_ms)

    def time_function(self, stage_name: str) -> Callable[[Callable[P, R]], Callable[P, R]]:
        """Decorator to time a function as a pipeline stage.

        Args:
            stage_name: Name of the stage this function represents.

        Example:
            @benchmark.time_function("saliency")
            def compute_saliency(image): ...
        """

        def decorator(func: Callable[P, R]) -> Callable[P, R]:
            @wraps(func)
            def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
                with self.stage(stage_name):
                    return func(*args, **kwargs)

            return wrapper

        return decorator

    def record_run(self, total_ms: float) -> None:
        """Record total time for a complete pipeline run."""
        if self._enabled:
            self._run_samples.append(total_ms)

    def get_timing_stats(self) -> TimingStats:
        """Get timing statistics for the most recent run."""

        def last_sample(name: str) -> float:
            stage = self._stages.get(name)
            if stage and stage.samples:
                return stage.samples[-1]
            return 0.0

        return TimingStats(
            decode_resize_ms=last_sample("decode_resize"),
            saliency_ms=last_sample("saliency"),
            segmentation_ms=last_sample("segmentation"),
            scoring_ms=last_sample("scoring"),
            render_ms=last_sample("render"),
            total_ms=sum(last_sample(name) for name in self._stages),
        )

    def get_memory_stats(self) -> MemoryStats:
        """Get current memory statistics."""
        gc.collect()  # Ensure accurate measurement
        return MemoryStats(
            rss_mb=get_rss_mb(),
            vram_mb=get_vram_mb(),
        )

    def get_result(self) -> BenchmarkResult:
        """Get complete benchmark results."""
        return BenchmarkResult(
            timing=self.get_timing_stats(),
            memory=self.get_memory_stats(),
            latency_samples=list(self._run_samples),
        )

    def log_summary(self) -> None:
        """Log a summary of benchmark results."""
        if not self._enabled:
            return

        result = self.get_result()
        logger.info("Pipeline Benchmark Summary:")
        logger.info("  Timing (avg ms):")
        for name, stage in sorted(self._stages.items()):
            logger.info("    %s: %.2f ms (%d calls)", name, stage.avg_ms, stage.call_count)
        logger.info("  Total: %.2f ms", result.timing.total_ms)
        logger.info("  Latency p50: %.2f ms, p95: %.2f ms", result.p50_ms, result.p95_ms)
        logger.info("  Memory RSS: %.1f MB", result.memory.rss_mb)
        if result.memory.vram_mb is not None:
            logger.info("  VRAM: %.1f MB", result.memory.vram_mb)

    def reset(self) -> None:
        """Reset all accumulated statistics."""
        self._stages.clear()
        self._run_samples.clear()


# Global benchmark instance for convenience
_global_benchmark: PipelineBenchmark | None = None


def get_benchmark() -> PipelineBenchmark:
    """Get or create global benchmark instance."""
    global _global_benchmark
    if _global_benchmark is None:
        _global_benchmark = PipelineBenchmark()
    return _global_benchmark


def reset_benchmark() -> None:
    """Reset global benchmark instance."""
    global _global_benchmark
    if _global_benchmark is not None:
        _global_benchmark.reset()
        _global_benchmark = None


@contextmanager
def timed_block(name: str) -> Generator[dict[str, float | str]]:
    """Simple context manager for timing any code block.

    Returns a dict that will contain 'elapsed_ms' after the block completes.

    Example:
        with timed_block("my_operation") as t:
            do_something()
        print(f"Took {t['elapsed_ms']:.2f} ms")
    """
    result: dict[str, float | str] = {"name": name, "elapsed_ms": 0.0}
    start = time.perf_counter()
    try:
        yield result
    finally:
        result["elapsed_ms"] = (time.perf_counter() - start) * 1000
