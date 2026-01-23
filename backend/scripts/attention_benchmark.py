#!/usr/bin/env python3
"""Benchmark script to compare different attention backends for FLUX Klein 4B.

Run locally without docker:
    cd /mnt/data/tgAds/backend
    python scripts/attention_benchmark.py
"""

from __future__ import annotations

import gc
import logging
import os
import statistics
import sys
import time
from dataclasses import dataclass, field
from pathlib import Path

import torch
from PIL import Image, ImageDraw, ImageFont

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    stream=sys.stdout,
)
log = logging.getLogger("attention_bench")

try:
    from diffusers import Flux2KleinPipeline
except ImportError:
    log.error("diffusers with Flux2KleinPipeline not available")
    sys.exit(1)


@dataclass
class BenchResult:
    """Result of a single benchmark run."""

    backend: str
    load_time_s: float = 0.0
    warmup_times_s: list[float] = field(default_factory=list)
    gen_times_s: list[float] = field(default_factory=list)
    avg_gen_time_s: float = 0.0
    std_gen_time_s: float = 0.0
    image_path: str = ""
    success: bool = False
    error: str | None = None


def get_torch_dtype(name: str) -> torch.dtype:
    """Convert string dtype to torch dtype."""
    n = name.lower().strip()
    if n in ("bf16", "bfloat16"):
        return torch.bfloat16
    if n in ("fp16", "float16"):
        return torch.float16
    return torch.float32


def add_text_to_image(img: Image.Image, text: str) -> Image.Image:
    """Add text label to image."""
    img = img.convert("RGBA")
    overlay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)

    try:
        font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 36)
    except Exception:
        try:
            font = ImageFont.truetype("/usr/share/fonts/dejavu/DejaVuSans-Bold.ttf", 36)
        except Exception:
            font = ImageFont.load_default()

    bbox = draw.textbbox((20, 20), text, font=font)
    padding = 10
    draw.rectangle([bbox[0] - padding, bbox[1] - padding, bbox[2] + padding, bbox[3] + padding], fill=(0, 0, 0, 180))
    draw.text((20, 20), text, font=font, fill=(255, 255, 255, 255))

    result = Image.alpha_composite(img, overlay)
    return result.convert("RGB")


def cleanup_gpu():
    """Clean up GPU memory."""
    gc.collect()
    if torch.cuda.is_available():
        torch.cuda.empty_cache()
        torch.cuda.synchronize()


def run_benchmark(
    backend: str,
    output_dir: Path,
    model_repo: str,
    prompt: str,
    seed: int,
    num_warmup: int = 3,
    num_runs: int = 5,
    num_inference_steps: int = 28,
    gen_width: int = 1024,
    gen_height: int = 576,
) -> BenchResult:
    """Run benchmark for a single attention backend with proper warmup."""
    log.info("=" * 70)
    log.info(f"Testing backend: {backend or 'default (native SDPA)'}")
    log.info(f"Warmup runs: {num_warmup}, Benchmark runs: {num_runs}")
    log.info("=" * 70)

    cleanup_gpu()

    dtype = get_torch_dtype(os.environ.get("TORCH_DTYPE", "bf16"))
    hf_token = os.environ.get("HF_TOKEN") or os.environ.get("HUGGINGFACE_TOKEN")
    cache_dir = os.environ.get("MODEL_CACHE_DIR") or os.environ.get("HF_HOME") or "./models"

    image_path = output_dir / f"test_{backend or 'default'}.png"
    result = BenchResult(backend=backend or "default")

    try:
        # Configure torch
        torch.set_grad_enabled(False)
        if torch.cuda.is_available():
            torch.backends.cuda.matmul.allow_tf32 = True
            torch.set_float32_matmul_precision("high")
            torch.backends.cudnn.benchmark = True

        # Load pipeline
        log.info(f"Loading model: {model_repo}")
        load_start = time.perf_counter()

        pipe = Flux2KleinPipeline.from_pretrained(
            model_repo,
            torch_dtype=dtype,
            token=hf_token,
            cache_dir=cache_dir,
        )

        # Set attention backend if specified
        if backend:
            try:
                pipe.transformer.set_attention_backend(backend)
                log.info(f"Set attention backend: {backend}")
            except Exception as e:
                log.error(f"Could not set attention backend '{backend}': {e}")
                result.error = str(e)
                return result

        # Move to GPU with CPU offload
        if torch.cuda.is_available():
            use_offload = os.environ.get("USE_CPU_OFFLOAD", "true").lower() == "true"
            if use_offload:
                pipe.enable_model_cpu_offload()
                log.info("Enabled CPU offload")
            else:
                pipe.to("cuda")
                log.info("Moved to CUDA")

        result.load_time_s = time.perf_counter() - load_start
        log.info(f"Model loaded in {result.load_time_s:.2f}s")

        device = "cuda" if torch.cuda.is_available() else "cpu"

        # Warmup runs (same size as benchmark to properly warm up CUDA kernels)
        log.info(f"Running {num_warmup} warmup iterations...")
        for i in range(num_warmup):
            gen = torch.Generator(device=device).manual_seed(seed + i)
            warmup_start = time.perf_counter()

            with torch.inference_mode():
                _ = pipe(
                    prompt=prompt,
                    generator=gen,
                    num_inference_steps=num_inference_steps,
                    width=gen_width,
                    height=gen_height,
                )

            if torch.cuda.is_available():
                torch.cuda.synchronize()

            warmup_time = time.perf_counter() - warmup_start
            result.warmup_times_s.append(warmup_time)
            log.info(f"  Warmup {i + 1}/{num_warmup}: {warmup_time:.2f}s")

        # Benchmark runs
        log.info(f"Running {num_runs} benchmark iterations...")
        final_image = None

        for i in range(num_runs):
            gen = torch.Generator(device=device).manual_seed(seed)  # Same seed for consistency

            if torch.cuda.is_available():
                torch.cuda.synchronize()

            gen_start = time.perf_counter()

            with torch.inference_mode():
                output = pipe(
                    prompt=prompt,
                    generator=gen,
                    num_inference_steps=num_inference_steps,
                    width=gen_width,
                    height=gen_height,
                )

            if torch.cuda.is_available():
                torch.cuda.synchronize()

            gen_time = time.perf_counter() - gen_start
            result.gen_times_s.append(gen_time)
            log.info(f"  Run {i + 1}/{num_runs}: {gen_time:.2f}s")

            if final_image is None:
                final_image = output.images[0]

        # Calculate statistics
        result.avg_gen_time_s = statistics.mean(result.gen_times_s)
        result.std_gen_time_s = statistics.stdev(result.gen_times_s) if len(result.gen_times_s) > 1 else 0.0

        # Save image with label
        if final_image:
            label = f"test + {backend or 'default'}"
            final_image = add_text_to_image(final_image, label)
            final_image.save(image_path)
            result.image_path = str(image_path)
            log.info(f"Saved: {image_path}")

        log.info(f"Average generation time: {result.avg_gen_time_s:.2f}s ± {result.std_gen_time_s:.2f}s")

        result.success = True

        # Cleanup
        del pipe
        cleanup_gpu()

        return result

    except Exception as e:
        log.error(f"Error with backend '{backend}': {e}")
        import traceback

        traceback.print_exc()
        result.error = str(e)
        return result


def main():
    """Run attention backend benchmark."""
    output_dir = Path("/tmp/attention_bench")
    output_dir.mkdir(parents=True, exist_ok=True)

    model_repo = os.environ.get("MODEL_REPO", "black-forest-labs/FLUX.2-klein-4B")
    prompt = "A beautiful sunset over mountains, vibrant orange and purple sky, professional photography"
    seed = 42

    # Configuration
    num_warmup = 3  # Warmup runs to stabilize CUDA kernels
    num_runs = 5  # Benchmark runs for statistics
    num_inference_steps = int(os.environ.get("NUM_INFERENCE_STEPS", "28"))
    gen_width = int(os.environ.get("GEN_WIDTH", "1024"))
    gen_height = int(os.environ.get("GEN_HEIGHT", "576"))

    # Backends to test:
    # - "" (empty) = default PyTorch SDPA (auto-selects best kernel)
    # - "_native_flash" = PyTorch native FlashAttention kernel only
    # - "sage" = SageAttention (INT8 quantized)
    backends = ["", "_native_flash", "sage"]

    log.info("=" * 70)
    log.info("ATTENTION BACKEND BENCHMARK")
    log.info("=" * 70)
    log.info(f"Model: {model_repo}")
    log.info(f"Inference steps: {num_inference_steps}")
    log.info(f"Resolution: {gen_width}x{gen_height}")
    log.info(f"Warmup runs: {num_warmup}")
    log.info(f"Benchmark runs: {num_runs}")
    log.info(f"Backends: {backends}")
    log.info("=" * 70)

    results: list[BenchResult] = []

    for backend in backends:
        result = run_benchmark(
            backend=backend,
            output_dir=output_dir,
            model_repo=model_repo,
            prompt=prompt,
            seed=seed,
            num_warmup=num_warmup,
            num_runs=num_runs,
            num_inference_steps=num_inference_steps,
            gen_width=gen_width,
            gen_height=gen_height,
        )
        results.append(result)

        # Give GPU time to cool down between tests
        cleanup_gpu()
        time.sleep(2)

    # Print summary
    print("\n" + "=" * 70)
    print("BENCHMARK RESULTS")
    print("=" * 70)

    print(f"\n{'Backend':<20} {'Load (s)':<12} {'Avg Gen (s)':<14} {'Std (s)':<10} {'Status'}")
    print("-" * 80)

    for r in results:
        status = "OK" if r.success else f"FAIL: {r.error}"
        if r.success:
            print(f"{r.backend:<20} {r.load_time_s:<12.2f} {r.avg_gen_time_s:<14.2f} {r.std_gen_time_s:<10.2f} {status}")
        else:
            print(f"{r.backend:<20} {'-':<12} {'-':<14} {'-':<10} {status}")

    # Detailed timing
    print("\nDetailed run times:")
    for r in results:
        if r.success:
            warmup_str = ", ".join(f"{t:.2f}s" for t in r.warmup_times_s)
            runs_str = ", ".join(f"{t:.2f}s" for t in r.gen_times_s)
            print(f"\n{r.backend}:")
            print(f"  Warmup: [{warmup_str}]")
            print(f"  Runs:   [{runs_str}]")

    # Find fastest
    successful = [r for r in results if r.success]
    if len(successful) >= 2:
        fastest = min(successful, key=lambda x: x.avg_gen_time_s)
        baseline = next((r for r in successful if r.backend == "default"), None)

        print(f"\nFastest: {fastest.backend} ({fastest.avg_gen_time_s:.2f}s ± {fastest.std_gen_time_s:.2f}s)")
        if baseline and baseline.backend != fastest.backend:
            speedup = baseline.avg_gen_time_s / fastest.avg_gen_time_s
            diff_ms = (baseline.avg_gen_time_s - fastest.avg_gen_time_s) * 1000
            print(f"Speedup vs default: {speedup:.3f}x ({diff_ms:.0f}ms faster)")

    print(f"\nImages saved to: {output_dir}")

    return results


if __name__ == "__main__":
    main()
