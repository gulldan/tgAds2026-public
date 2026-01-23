"""Edit model runtime management for Qwen-Image-Edit.

Handles model loading with 4-bit quantization, Klein model offloading,
and image editing with thread-safe concurrency control.
"""

from __future__ import annotations

import gc
import logging
import os
import threading
from io import BytesIO
from typing import TYPE_CHECKING, Any

import torch
from PIL import Image

if TYPE_CHECKING:
    from .model_runtime import ModelManager

from .config import settings

_log = logging.getLogger("edit_runtime")


class EditModelManager:
    """Manager for Qwen-Image-Edit pipeline with Klein model offloading."""

    def __init__(self, klein_manager: ModelManager) -> None:
        """Initialize the edit model manager."""
        self._klein_manager = klein_manager
        self._pipe: Any = None
        self._load_lock = threading.Lock()
        self._semaphore = threading.Semaphore(1)  # Only one edit at a time
        self._klein_offloaded = False

    def _offload_klein(self) -> None:
        """Offload Klein model to free GPU memory."""
        if not self._klein_manager.is_loaded():
            return

        _log.info("Offloading Klein model to CPU...")
        try:
            # Move model to CPU and clear CUDA cache
            self._klein_manager.offload_to_cpu()
            torch.cuda.empty_cache()
            gc.collect()
            self._klein_offloaded = True
            _log.info("Klein model offloaded successfully.")
        except Exception as exc:
            _log.warning("Failed to offload Klein model: %s", exc)

    def _reload_klein(self) -> None:
        """Reload Klein model back to GPU."""
        if not self._klein_offloaded or not self._klein_manager.is_loaded():
            return

        _log.info("Reloading Klein model to GPU...")
        try:
            self._klein_manager.reload_to_gpu()
            self._klein_offloaded = False
            _log.info("Klein model reloaded successfully.")
        except Exception as exc:
            _log.warning("Failed to reload Klein model: %s", exc)

    def _create_pipeline(self) -> Any:
        """Create Qwen-Image-Edit pipeline from pre-quantized 4-bit model."""
        # Import here to avoid loading at startup
        try:
            from diffusers import QwenImageEditPipeline
        except ImportError as exc:
            msg = "QwenImageEditPipeline not available. Install diffusers with Qwen support: pip install diffusers>=0.32.0"
            raise RuntimeError(msg) from exc

        # Offload Klein first
        self._offload_klein()

        token = os.environ.get("HF_TOKEN") or os.environ.get("HUGGINGFACE_TOKEN")
        cache_dir = str(settings.model_cache_dir)

        _log.info("Loading pre-quantized 4-bit Qwen-Image-Edit model: %s", settings.edit_model_repo)

        # Load pre-quantized 4-bit model (ovedrive/qwen-image-edit-4bit)
        pipe = QwenImageEditPipeline.from_pretrained(
            settings.edit_model_repo,
            torch_dtype=torch.bfloat16,
            token=token,
            cache_dir=cache_dir,
        )

        # Enable CPU offload for memory efficiency
        pipe.enable_model_cpu_offload()
        _log.info("Qwen-Image-Edit model loaded with CPU offload.")

        return pipe

    def load(self) -> Any:
        """Load and return the edit pipeline."""
        if self._pipe is not None:
            return self._pipe
        with self._load_lock:
            if self._pipe is None:
                self._pipe = self._create_pipeline()
        return self._pipe

    def unload(self) -> None:
        """Unload edit model and reload Klein."""
        with self._load_lock:
            if self._pipe is not None:
                _log.info("Unloading Qwen-Image-Edit model...")
                del self._pipe
                self._pipe = None
                torch.cuda.empty_cache()
                gc.collect()

            # Reload Klein model
            self._reload_klein()

    def edit(self, image: Image.Image, prompt: str) -> Image.Image:
        """Edit an image with a text prompt.

        Args:
            image: Input PIL Image to edit
            prompt: Text prompt describing the desired edit

        Returns:
            Edited PIL Image
        """
        pipe = self.load()

        with self._semaphore, torch.inference_mode():
            _log.info("Running image edit with prompt: %s", prompt[:100])

            output = pipe(
                image=image.convert("RGB"),
                prompt=prompt,
                negative_prompt=" ",
                num_inference_steps=settings.edit_num_inference_steps,
                true_cfg_scale=settings.edit_true_cfg_scale,
                generator=torch.Generator(device="cpu").manual_seed(42),
            )

            result = output.images[0]
            _log.info("Image edit completed.")
            return result

    def edit_from_bytes(self, image_bytes: bytes, prompt: str) -> bytes:
        """Edit an image from bytes.

        Args:
            image_bytes: Input image as bytes
            prompt: Text prompt describing the desired edit

        Returns:
            Edited image as PNG bytes
        """
        image = Image.open(BytesIO(image_bytes))
        result = self.edit(image, prompt)

        buffer = BytesIO()
        result.save(buffer, format="PNG")
        return buffer.getvalue()


# Singleton instance - will be initialized with klein_manager in main.py
edit_model_manager: EditModelManager | None = None


def get_edit_manager(klein_manager: ModelManager) -> EditModelManager:
    """Get or create the edit model manager singleton."""
    global edit_model_manager
    if edit_model_manager is None:
        edit_model_manager = EditModelManager(klein_manager)
    return edit_model_manager
