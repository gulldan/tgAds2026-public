"""Model runtime management for FLUX.2 image generation.

Handles model loading, configuration, and image generation with thread-safe
semaphore-based concurrency control.
"""

from __future__ import annotations

import contextlib
import inspect
import logging
import os
import secrets
import threading
from typing import Any

import torch

try:
    from diffusers import Flux2KleinPipeline
except Exception:  # pragma: no cover
    Flux2KleinPipeline = None

from .config import settings


class ModelManager:
    """Manager for FLUX.2 image generation pipeline."""

    def __init__(self) -> None:
        """Initialize the model manager with default state."""
        self._pipe: Any = None
        self._load_lock = threading.Lock()
        self._semaphore = threading.Semaphore(settings.max_concurrent_jobs)
        self._configured = False
        self._call_params: set[str] | None = None
        self._log = logging.getLogger("model")

    def _torch_dtype(self) -> torch.dtype:
        name = settings.torch_dtype.lower().strip()
        if name in ("bf16", "bfloat16"):
            return torch.bfloat16
        if name in ("fp16", "float16"):
            return torch.float16
        if name in ("fp32", "float32"):
            return torch.float32
        msg = f"Unsupported torch dtype: {settings.torch_dtype}"
        raise ValueError(msg)

    def _configure_torch(self) -> None:
        if self._configured:
            return
        torch.set_grad_enabled(False)
        if torch.cuda.is_available():
            torch.backends.cuda.matmul.allow_tf32 = True
            torch.set_float32_matmul_precision("high")
            torch.backends.cudnn.benchmark = True
        self._configured = True

    def _maybe_set_attention_backend(self, pipe: Any) -> None:
        backend = settings.attention_backend.strip().lower()
        if not backend:
            return
        if backend in ("flash_attention_2", "flash-attention-2"):
            backend = "flash"
        try:
            pipe.transformer.set_attention_backend(backend)
            self._log.info("Set attention backend: %s", backend)
        except Exception as exc:  # pragma: no cover
            self._log.warning("Failed to set attention backend '%s': %s", backend, exc)

    def _create_pipeline(self) -> Any:
        if Flux2KleinPipeline is None:
            msg = "Flux2KleinPipeline is not available. Install diffusers with FLUX.2 support."
            raise RuntimeError(msg)
        self._configure_torch()
        dtype = self._torch_dtype()
        token = os.environ.get("HF_TOKEN") or os.environ.get("HUGGINGFACE_TOKEN")
        cache_dir = settings.model_cache_dir
        try:
            cache_dir.mkdir(parents=True, exist_ok=True)
        except Exception as exc:  # pragma: no cover
            self._log.warning("Failed to create model cache dir '%s': %s", cache_dir, exc)

        self._log.info("Loading model: %s", settings.model_repo)
        pipe = Flux2KleinPipeline.from_pretrained(
            settings.model_repo,
            torch_dtype=dtype,
            token=token,
            cache_dir=str(cache_dir),
        )
        self._maybe_set_attention_backend(pipe)

        if torch.cuda.is_available():
            if settings.use_cpu_offload:
                pipe.enable_model_cpu_offload()
                self._log.info("Enabled model CPU offload.")
            else:
                pipe.to("cuda")
                self._log.info("Model moved to CUDA.")
        else:
            pipe.to("cpu")
            self._log.warning("CUDA not available. Running on CPU (slow).")

        with contextlib.suppress(Exception):
            pipe.set_progress_bar_config(disable=True)

        return pipe

    def load(self) -> Any:
        """Load and return the image generation pipeline."""
        if self._pipe is not None:
            return self._pipe
        with self._load_lock:
            if self._pipe is None:
                self._pipe = self._create_pipeline()
                try:
                    self._call_params = set(inspect.signature(self._pipe.__call__).parameters.keys())
                except Exception:
                    self._call_params = None
        return self._pipe

    def is_loaded(self) -> bool:
        """Return True if the model pipeline is loaded."""
        return self._pipe is not None

    def offload_to_cpu(self) -> None:
        """Move the pipeline to CPU if loaded."""
        if self._pipe is None:
            return
        self._pipe.to("cpu")

    def reload_to_gpu(self) -> None:
        """Move the pipeline back to GPU or re-enable CPU offload."""
        if self._pipe is None:
            return
        if settings.use_cpu_offload:
            self._pipe.enable_model_cpu_offload()
        else:
            self._pipe.to("cuda")

    def _prune_kwargs_for_call(self, pipe: Any, kwargs: dict[str, Any]) -> dict[str, Any]:
        try:
            sig = inspect.signature(pipe.__call__)
            allowed = set(sig.parameters.keys())
            return {key: value for key, value in kwargs.items() if key in allowed}
        except Exception:  # pragma: no cover
            return kwargs

    def generate(self, prompt: str, variants: int) -> list[Any]:
        """Generate images from a text prompt."""
        pipe = self.load()
        device = "cuda" if torch.cuda.is_available() else "cpu"
        seed_base = secrets.randbelow(2**31 - 1)
        generators = [torch.Generator(device=device).manual_seed(seed_base + index) for index in range(variants)]

        supports_batch = bool(self._call_params and "num_images_per_prompt" in self._call_params)
        use_batch = bool(settings.enable_batching and supports_batch and variants > 1)

        if use_batch:
            kwargs: dict[str, Any] = {
                "prompt": prompt,
                "generator": generators,
                "num_inference_steps": int(settings.num_inference_steps),
                "guidance_scale": float(settings.guidance_scale),
                "width": int(settings.gen_width),
                "height": int(settings.gen_height),
                "num_images_per_prompt": int(variants),
            }
            kwargs = self._prune_kwargs_for_call(pipe, kwargs)

            def _run_batch() -> list[Any]:
                output = pipe(**kwargs)
                images = list(output.images)
                if len(images) != variants:
                    msg = "Unexpected number of images returned"
                    raise RuntimeError(msg)
                return images

        with self._semaphore, torch.inference_mode():
            if use_batch:
                try:
                    return _run_batch()
                except Exception as exc:
                    self._log.warning("Batch generation failed, falling back: %s", exc)

            images = []
            for generator in generators:
                single_kwargs: dict[str, Any] = {
                    "prompt": prompt,
                    "generator": generator,
                    "num_inference_steps": int(settings.num_inference_steps),
                    "guidance_scale": float(settings.guidance_scale),
                    "width": int(settings.gen_width),
                    "height": int(settings.gen_height),
                    "num_images_per_prompt": 1,
                }
                single_kwargs = self._prune_kwargs_for_call(pipe, single_kwargs)
                output = pipe(**single_kwargs)
                images.append(output.images[0])

        return images
