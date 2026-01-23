"""Tests for text_placement.benchmarks module."""

from __future__ import annotations

import time

from app.text_placement.benchmarks import (
    PipelineBenchmark,
    StageTimer,
    get_benchmark,
    get_rss_mb,
    get_vram_mb,
    reset_benchmark,
    timed_block,
)


class TestStageTimer:
    """Tests for StageTimer class."""

    def test_initial_state(self):
        """Test initial state of StageTimer."""
        timer = StageTimer(name="test")
        assert timer.name == "test"
        assert timer.total_ms == 0.0
        assert timer.call_count == 0
        assert timer.samples == []

    def test_add_sample(self):
        """Test adding samples."""
        timer = StageTimer(name="test")
        timer.add_sample(10.0)
        timer.add_sample(20.0)

        assert timer.total_ms == 30.0
        assert timer.call_count == 2
        assert timer.samples == [10.0, 20.0]

    def test_avg_ms(self):
        """Test average calculation."""
        timer = StageTimer(name="test")
        timer.add_sample(10.0)
        timer.add_sample(20.0)
        timer.add_sample(30.0)

        assert timer.avg_ms == 20.0

    def test_avg_ms_zero_calls(self):
        """Test average with no calls."""
        timer = StageTimer(name="test")
        assert timer.avg_ms == 0.0


class TestPipelineBenchmark:
    """Tests for PipelineBenchmark class."""

    def test_stage_timing(self):
        """Test stage timing context manager."""
        benchmark = PipelineBenchmark()

        with benchmark.stage("test_stage"):
            time.sleep(0.01)  # 10ms

        stats = benchmark.get_timing_stats()
        # Just check it recorded something
        assert benchmark._stages.get("test_stage") is not None

    def test_disabled_benchmark(self):
        """Test that disabled benchmark is a no-op."""
        benchmark = PipelineBenchmark(enabled=False)

        with benchmark.stage("test_stage"):
            time.sleep(0.001)

        # Should not record anything
        assert len(benchmark._stages) == 0

    def test_multiple_stages(self):
        """Test multiple stages."""
        benchmark = PipelineBenchmark()

        with benchmark.stage("stage1"):
            time.sleep(0.001)

        with benchmark.stage("stage2"):
            time.sleep(0.001)

        assert "stage1" in benchmark._stages
        assert "stage2" in benchmark._stages

    def test_time_function_decorator(self):
        """Test time_function decorator."""
        benchmark = PipelineBenchmark()

        @benchmark.time_function("decorated_stage")
        def my_function():
            time.sleep(0.001)
            return 42

        result = my_function()
        assert result == 42
        assert "decorated_stage" in benchmark._stages

    def test_record_run(self):
        """Test recording total run time."""
        benchmark = PipelineBenchmark()
        benchmark.record_run(100.0)
        benchmark.record_run(200.0)

        assert len(benchmark._run_samples) == 2
        assert benchmark._run_samples == [100.0, 200.0]

    def test_get_timing_stats(self):
        """Test getting timing stats."""
        benchmark = PipelineBenchmark()

        with benchmark.stage("decode_resize"):
            pass
        with benchmark.stage("saliency"):
            pass

        stats = benchmark.get_timing_stats()
        assert hasattr(stats, "decode_resize_ms")
        assert hasattr(stats, "saliency_ms")

    def test_get_memory_stats(self):
        """Test getting memory stats."""
        benchmark = PipelineBenchmark()
        stats = benchmark.get_memory_stats()

        assert stats.rss_mb >= 0  # Should have some memory
        # vram_mb might be None if no GPU

    def test_get_result(self):
        """Test getting complete benchmark result."""
        benchmark = PipelineBenchmark()

        with benchmark.stage("test"):
            pass
        benchmark.record_run(50.0)

        result = benchmark.get_result()
        assert result.timing is not None
        assert result.memory is not None
        assert result.latency_samples == [50.0]

    def test_p50_p95(self):
        """Test percentile calculations."""
        benchmark = PipelineBenchmark()

        # Add samples
        for i in range(100):
            benchmark.record_run(float(i))

        result = benchmark.get_result()
        # p50 should be around 50
        assert 45 <= result.p50_ms <= 55
        # p95 should be around 95
        assert 90 <= result.p95_ms <= 99

    def test_reset(self):
        """Test reset functionality."""
        benchmark = PipelineBenchmark()

        with benchmark.stage("test"):
            pass
        benchmark.record_run(100.0)

        benchmark.reset()

        assert len(benchmark._stages) == 0
        assert len(benchmark._run_samples) == 0


class TestTimedBlock:
    """Tests for timed_block context manager."""

    def test_basic_timing(self):
        """Test basic timing."""
        with timed_block("test") as t:
            time.sleep(0.01)

        assert t["elapsed_ms"] > 0

    def test_result_available_after(self):
        """Test that result is available after block."""
        with timed_block("test") as t:
            pass

        assert "elapsed_ms" in t
        assert isinstance(t["elapsed_ms"], float)


class TestGlobalBenchmark:
    """Tests for global benchmark functions."""

    def test_get_benchmark(self):
        """Test getting global benchmark."""
        benchmark = get_benchmark()
        assert benchmark is not None
        assert isinstance(benchmark, PipelineBenchmark)

    def test_get_benchmark_same_instance(self):
        """Test that get_benchmark returns same instance."""
        b1 = get_benchmark()
        b2 = get_benchmark()
        assert b1 is b2

    def test_reset_benchmark(self):
        """Test resetting global benchmark."""
        benchmark = get_benchmark()
        with benchmark.stage("test"):
            pass

        reset_benchmark()
        assert len(benchmark._stages) == 0


class TestMemoryFunctions:
    """Tests for memory utility functions."""

    def test_get_rss_mb(self):
        """Test getting RSS memory."""
        rss = get_rss_mb()
        # Should be a positive number or 0
        assert rss >= 0

    def test_get_vram_mb(self):
        """Test getting VRAM."""
        vram = get_vram_mb()
        # Can be None if no GPU
        assert vram is None or vram >= 0
