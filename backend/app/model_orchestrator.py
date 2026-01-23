"""Model orchestrator for managing Klein and Qwen-Edit models.

Handles complete loading/unloading of models with GPU memory management.
Only one model can be loaded at a time to maximize available VRAM.
"""

from __future__ import annotations

import gc
import logging
import os
import secrets
import threading
from enum import Enum
from typing import Any

import torch
from PIL import Image

from .config import settings

_log = logging.getLogger("orchestrator")


class ActiveModel(Enum):
    """Currently active model."""

    NONE = "none"
    KLEIN = "klein"
    QWEN_EDIT = "qwen_edit"


class ModelOrchestrator:
    """Orchestrator for managing model loading/unloading.

    Ensures only one model is loaded at a time to maximize VRAM usage.
    Provides complete unloading with GPU memory cleanup.
    """

    def __init__(self) -> None:
        """Initialize the orchestrator."""
        self._klein_pipe: Any = None
        self._qwen_pipe: Any = None
        self._active_model = ActiveModel.NONE
        self._lock = threading.Lock()
        self._configured = False
        self._klein_call_params: set[str] | None = None

    def _configure_torch(self) -> None:
        """Configure PyTorch settings."""
        if self._configured:
            return
        torch.set_grad_enabled(False)
        if torch.cuda.is_available():
            torch.backends.cuda.matmul.allow_tf32 = True
            torch.set_float32_matmul_precision("high")
            torch.backends.cudnn.benchmark = True
        self._configured = True

    def _torch_dtype(self) -> torch.dtype:
        """Get torch dtype from settings."""
        name = settings.torch_dtype.lower().strip()
        if name in ("bf16", "bfloat16"):
            return torch.bfloat16
        if name in ("fp16", "float16"):
            return torch.float16
        return torch.float32

    def _clear_gpu_memory(self) -> None:
        """Clear GPU memory completely."""
        gc.collect()
        if torch.cuda.is_available():
            torch.cuda.empty_cache()
            torch.cuda.synchronize()
        gc.collect()

    def _unload_current(self) -> None:
        """Completely unload the currently loaded model."""
        if self._active_model == ActiveModel.KLEIN and self._klein_pipe is not None:
            _log.info("Unloading Klein model from GPU memory...")
            del self._klein_pipe
            self._klein_pipe = None
            self._klein_call_params = None

        elif self._active_model == ActiveModel.QWEN_EDIT and self._qwen_pipe is not None:
            _log.info("Unloading Qwen-Edit model from GPU memory...")
            del self._qwen_pipe
            self._qwen_pipe = None

        self._clear_gpu_memory()
        self._active_model = ActiveModel.NONE
        _log.info("Model unloaded. GPU memory cleared.")

    def _load_klein(self) -> Any:
        """Load Klein model."""
        try:
            from diffusers import Flux2KleinPipeline
        except ImportError as exc:
            msg = "Flux2KleinPipeline not available. Install diffusers with FLUX.2 support."
            raise RuntimeError(msg) from exc

        self._configure_torch()
        dtype = self._torch_dtype()
        token = os.environ.get("HF_TOKEN") or os.environ.get("HUGGINGFACE_TOKEN")
        cache_dir = str(settings.model_cache_dir)

        _log.info("Loading Klein model: %s", settings.model_repo)
        pipe = Flux2KleinPipeline.from_pretrained(
            settings.model_repo,
            torch_dtype=dtype,
            token=token,
            cache_dir=cache_dir,
        )

        # Set attention backend if configured
        backend = settings.attention_backend.strip().lower()
        if backend:
            if backend in ("flash_attention_2", "flash-attention-2"):
                backend = "flash"
            try:
                pipe.transformer.set_attention_backend(backend)
                _log.info("Set attention backend: %s", backend)
            except Exception as exc:
                _log.warning("Failed to set attention backend: %s", exc)

        # Move to GPU or enable CPU offload
        if torch.cuda.is_available():
            if settings.use_cpu_offload:
                pipe.enable_model_cpu_offload()
                _log.info("Klein model loaded with CPU offload.")
            else:
                pipe.to("cuda")
                _log.info("Klein model loaded to CUDA.")
        else:
            pipe.to("cpu")
            _log.warning("CUDA not available. Running on CPU.")

        # Get call parameters for batching support
        import inspect

        try:
            self._klein_call_params = set(inspect.signature(pipe.__call__).parameters.keys())
            _log.info("Klein pipeline supports parameters: %s", sorted(self._klein_call_params))
        except Exception:
            self._klein_call_params = None

        return pipe

    def _load_qwen_edit(self) -> Any:
        """Load Qwen-Edit model."""
        try:
            from diffusers import QwenImageEditPipeline
        except ImportError as exc:
            msg = "QwenImageEditPipeline not available. Install diffusers with Qwen support."
            raise RuntimeError(msg) from exc

        self._configure_torch()
        token = os.environ.get("HF_TOKEN") or os.environ.get("HUGGINGFACE_TOKEN")
        cache_dir = str(settings.model_cache_dir)

        _log.info("Loading Qwen-Edit model: %s", settings.edit_model_repo)
        pipe = QwenImageEditPipeline.from_pretrained(
            settings.edit_model_repo,
            torch_dtype=torch.bfloat16,
            token=token,
            cache_dir=cache_dir,
        )

        # Always use CPU offload for Qwen-Edit (large model)
        pipe.enable_model_cpu_offload()
        _log.info("Qwen-Edit model loaded with CPU offload.")

        return pipe

    def get_active_model(self) -> ActiveModel:
        """Get the currently active model."""
        return self._active_model

    def ensure_klein(self) -> Any:
        """Ensure Klein model is loaded, unloading other models if necessary."""
        with self._lock:
            if self._active_model == ActiveModel.KLEIN and self._klein_pipe is not None:
                return self._klein_pipe

            # Unload current model first
            if self._active_model != ActiveModel.NONE:
                self._unload_current()

            # Load Klein
            self._klein_pipe = self._load_klein()
            self._active_model = ActiveModel.KLEIN
            return self._klein_pipe

    def ensure_qwen_edit(self) -> Any:
        """Ensure Qwen-Edit model is loaded, unloading other models if necessary."""
        with self._lock:
            if self._active_model == ActiveModel.QWEN_EDIT and self._qwen_pipe is not None:
                return self._qwen_pipe

            # Unload current model first
            if self._active_model != ActiveModel.NONE:
                self._unload_current()

            # Load Qwen-Edit
            self._qwen_pipe = self._load_qwen_edit()
            self._active_model = ActiveModel.QWEN_EDIT
            return self._qwen_pipe

    def unload_all(self) -> None:
        """Unload all models and free GPU memory."""
        with self._lock:
            self._unload_current()

    def generate_with_klein(
        self,
        prompt: str,
        variants: int,
        reference_image: Image.Image | None = None,
    ) -> list[Image.Image]:
        """Generate images with Klein model.

        Args:
            prompt: Text prompt for generation
            variants: Number of images to generate
            reference_image: Optional reference image for conditioning

        Returns:
            List of generated PIL Images
        """
        pipe = self.ensure_klein()
        device = "cuda" if torch.cuda.is_available() else "cpu"
        seed_base = secrets.randbelow(2**31 - 1)

        # Check if pipeline supports image conditioning
        supports_image = self._klein_call_params and "image" in self._klein_call_params
        if reference_image is not None and not supports_image:
            _log.warning(
                "Reference image provided but Flux2KleinPipeline does not support 'image' parameter. "
                "Using img2img pipeline instead."
            )

        images = []
        with torch.inference_mode():
            for i in range(variants):
                generator = torch.Generator(device=device).manual_seed(seed_base + i)

                kwargs: dict[str, Any] = {
                    "prompt": prompt,
                    "generator": generator,
                    "num_inference_steps": int(settings.num_inference_steps),
                    "guidance_scale": float(settings.guidance_scale),
                    "width": int(settings.gen_width),
                    "height": int(settings.gen_height),
                }

                # Add reference image if pipeline supports it
                if reference_image is not None and supports_image:
                    kwargs["image"] = reference_image
                    _log.info("Using reference image for generation")

                # Filter to valid parameters
                if self._klein_call_params:
                    filtered_kwargs = {k: v for k, v in kwargs.items() if k in self._klein_call_params}
                    removed = set(kwargs.keys()) - set(filtered_kwargs.keys())
                    if removed:
                        _log.debug("Filtered out unsupported parameters: %s", removed)
                    kwargs = filtered_kwargs

                output = pipe(**kwargs)
                images.append(output.images[0])

        return images

    def edit_with_qwen(
        self,
        image: Image.Image,
        prompt: str,
    ) -> Image.Image:
        """Edit an image with Qwen-Edit model.

        Args:
            image: Input image to edit
            prompt: Text prompt describing the edit

        Returns:
            Edited PIL Image
        """
        pipe = self.ensure_qwen_edit()

        with torch.inference_mode():
            _log.info("Editing image with prompt: %s", prompt[:100])
            output = pipe(
                image=image.convert("RGB"),
                prompt=prompt,
                negative_prompt=" ",
                num_inference_steps=settings.edit_num_inference_steps,
                true_cfg_scale=settings.edit_true_cfg_scale,
                generator=torch.Generator(device="cpu").manual_seed(42),
            )
            return output.images[0]


# Singleton instance
model_orchestrator = ModelOrchestrator()
