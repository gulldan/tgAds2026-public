"""Object segmentation using MobileSAM.

Provides efficient object segmentation for identifying "forbidden zones"
where text should not be placed. Uses ONNX runtime with optional
TensorRT acceleration.
"""

from __future__ import annotations

import logging
from pathlib import Path
from typing import TYPE_CHECKING

import cv2
import numpy as np

from .types import Rect

if TYPE_CHECKING:
    from numpy.typing import NDArray

logger = logging.getLogger(__name__)

# Model configuration - using Acly/MobileSAM repository
MOBILESAM_ENCODER_URL = "https://huggingface.co/Acly/MobileSAM/resolve/main/mobile_sam_image_encoder.onnx"
MOBILESAM_DECODER_URL = "https://huggingface.co/Acly/MobileSAM/resolve/main/sam_mask_decoder_single.onnx"
MOBILESAM_INPUT_SIZE = 1024  # SAM expects 1024x1024 input


def _get_default_model_dir() -> Path:
    """Get default MobileSAM model directory from settings."""
    from app.config import settings

    if settings.mobilesam_model_dir is not None:
        return settings.mobilesam_model_dir
    return settings.model_cache_dir / "mobilesam"


# Array shape constants
_BATCH_DIM = 4
_CHANNEL_DIM = 3
_MASK_THRESHOLD = 0.5


def _get_ort_providers() -> list[tuple[str, dict] | str]:
    """Get available ONNX Runtime execution providers in priority order."""
    providers: list[tuple[str, dict] | str] = []

    try:
        import onnxruntime as ort

        available = ort.get_available_providers()

        # Try CUDA first (TensorRT requires additional setup)
        if "CUDAExecutionProvider" in available:
            # Check if CUDA is actually functional
            try:
                import torch

                if torch.cuda.is_available():
                    providers.append(
                        (
                            "CUDAExecutionProvider",
                            {
                                "device_id": 0,
                                "arena_extend_strategy": "kSameAsRequested",
                            },
                        )
                    )
                    logger.info("CUDA available for ONNX Runtime")
            except Exception as exc:
                logger.debug("CUDA check failed, falling back to CPU", exc_info=exc)

        providers.append("CPUExecutionProvider")

    except ImportError:
        providers = ["CPUExecutionProvider"]

    return providers


_TRUSTED_MODEL_HOSTS = frozenset(
    {
        "huggingface.co",
        # Hugging Face CDN hosts for LFS files
        "cdn-lfs.hf.co",
        "cdn-lfs.huggingface.co",
        "cdn-lfs-us-1.hf.co",
        "cdn-lfs-eu-1.hf.co",
    }
)
_HTTP_OK = 200
_HTTP_REDIRECT_CODES = frozenset({301, 302, 303, 307, 308})
_MAX_REDIRECTS = 5


def _validate_trusted_host(hostname: str | None) -> None:
    """Validate that hostname is in the trusted hosts list."""
    if hostname is None or hostname not in _TRUSTED_MODEL_HOSTS:
        msg = f"Untrusted model host: {hostname}"
        raise ValueError(msg)


def _download_model(url: str, dest_path: Path) -> None:
    """Download ONNX model from a trusted host with redirect support.

    Only downloads from pre-approved hosts defined in _TRUSTED_MODEL_HOSTS.
    Follows HTTP redirects (301, 302, 303, 307, 308) up to _MAX_REDIRECTS times.
    Uses http.client for secure downloads.
    """
    if dest_path.exists():
        logger.debug("Model already exists at %s, skipping download", dest_path)
        return

    from http.client import HTTPSConnection
    from urllib.parse import urlparse

    dest_path.parent.mkdir(parents=True, exist_ok=True)
    logger.info("Downloading model from %s to %s", url, dest_path)

    current_url = url
    for redirect_count in range(_MAX_REDIRECTS + 1):
        parsed = urlparse(current_url)
        _validate_trusted_host(parsed.hostname)

        error: str | None = None
        conn: HTTPSConnection | None = None
        try:
            conn = HTTPSConnection(parsed.hostname)
            # Include query string in request path if present
            request_path = parsed.path
            if parsed.query:
                request_path = f"{parsed.path}?{parsed.query}"
            conn.request("GET", request_path)
            response = conn.getresponse()

            if response.status == _HTTP_OK:
                dest_path.write_bytes(response.read())
                logger.info("Model downloaded successfully")
                return

            if response.status in _HTTP_REDIRECT_CODES:
                location = response.getheader("Location")
                if not location:
                    error = f"Redirect {response.status} without Location header"
                else:
                    # Handle relative redirects
                    current_url = f"https://{parsed.hostname}{location}" if location.startswith("/") else location
                    logger.debug("Following redirect %d to %s", redirect_count + 1, current_url)
                    continue
            else:
                error = f"Download failed with status {response.status}"

        except ValueError:
            # Re-raise trusted host validation errors
            raise
        except OSError:
            # Re-raise our own errors
            raise
        except Exception:
            logger.exception("Failed to download model")
            raise
        finally:
            if conn is not None:
                conn.close()

        if error is not None:
            raise OSError(error)

    msg = f"Too many redirects (max {_MAX_REDIRECTS})"
    raise OSError(msg)


def _preprocess_for_sam(
    image: NDArray[np.uint8],
    target_size: int = MOBILESAM_INPUT_SIZE,
) -> tuple[NDArray[np.float32], tuple[int, int], float]:
    """Preprocess image for SAM encoder.

    Args:
        image: Input BGR image.
        target_size: Target size for SAM (1024).

    Returns:
        Tuple of (preprocessed_image, original_size, scale).
    """
    h, w = image.shape[:2]
    original_size = (w, h)

    # Calculate scale to fit in target_size
    scale = target_size / max(h, w)
    new_w = int(w * scale)
    new_h = int(h * scale)

    # Resize
    resized = cv2.resize(image, (new_w, new_h), interpolation=cv2.INTER_LINEAR)

    # Convert BGR to RGB
    rgb = cv2.cvtColor(resized, cv2.COLOR_BGR2RGB)

    # Pad to target_size x target_size
    padded = np.zeros((target_size, target_size, 3), dtype=np.uint8)
    padded[:new_h, :new_w] = rgb

    # Normalize to [0, 1] and convert to float32
    # Acly/MobileSAM encoder expects [H, W, 3] format (HWC, no batch)
    normalized = padded.astype(np.float32) / 255.0

    return normalized, original_size, scale


def _transform_boxes_for_sam(
    boxes: list[Rect],
    scale: float,
) -> NDArray[np.float32]:
    """Transform boxes to SAM coordinate system.

    Args:
        boxes: Bounding boxes in original image coordinates.
        scale: Scale factor applied during preprocessing.

    Returns:
        Boxes array in shape [N, 4] for SAM decoder.
    """
    if not boxes:
        return np.zeros((0, 4), dtype=np.float32)

    box_array = np.zeros((len(boxes), 4), dtype=np.float32)
    for i, box in enumerate(boxes):
        box_array[i] = [
            box.x * scale,
            box.y * scale,
            box.x2 * scale,
            box.y2 * scale,
        ]

    return box_array


def _postprocess_masks(
    masks: NDArray[np.float32],
    original_size: tuple[int, int],
    threshold: float = 0.0,
) -> NDArray[np.uint8]:
    """Postprocess SAM output masks.

    Args:
        masks: Raw mask output from SAM decoder.
        original_size: Original image size (width, height).
        threshold: Threshold for binarization.

    Returns:
        Combined binary mask at original resolution.
    """
    w, h = original_size

    # masks shape is typically [B, N, H, W] or [N, H, W]
    if masks.ndim == _BATCH_DIM:
        masks = masks[0]  # Remove batch dim

    # Take best mask per prompt (index 0 is typically best)
    if masks.ndim == _CHANNEL_DIM and masks.shape[0] > 1:
        # If multiple masks per prompt, take first (best quality)
        masks = masks[0:1]

    # Combine multiple masks with OR
    combined = np.any(masks > threshold, axis=0).astype(np.float32)

    # Resize to original dimensions
    combined_resized = cv2.resize(combined, (w, h), interpolation=cv2.INTER_LINEAR)

    # Binarize
    return (combined_resized > _MASK_THRESHOLD).astype(np.uint8) * 255


class MobileSAMSegmenter:
    """MobileSAM-based object segmenter using ONNX runtime.

    Implements the ObjectSegmenter protocol with efficient
    encoder-decoder architecture for batch processing.
    """

    __slots__ = (
        "_decoder_path",
        "_decoder_session",
        "_dilate_kernel_size",
        "_encoder_path",
        "_encoder_session",
        "_loaded",
    )

    def __init__(
        self,
        model_dir: Path | str | None = None,
        dilate_kernel_size: int = 24,
    ) -> None:
        """Initialize MobileSAM segmenter.

        Args:
            model_dir: Directory containing ONNX models. Defaults to settings.
            dilate_kernel_size: Kernel size for mask dilation.
        """
        model_dir = Path(model_dir) if model_dir is not None else _get_default_model_dir()
        self._encoder_path = model_dir / "mobile_sam_image_encoder.onnx"
        self._decoder_path = model_dir / "sam_mask_decoder_single.onnx"
        self._encoder_session = None
        self._decoder_session = None
        self._loaded = False
        self._dilate_kernel_size = dilate_kernel_size

    def _ensure_models_exist(self) -> None:
        """Download models if they don't exist."""
        _download_model(MOBILESAM_ENCODER_URL, self._encoder_path)
        _download_model(MOBILESAM_DECODER_URL, self._decoder_path)

    def load(self) -> None:
        """Load ONNX models into runtime."""
        if self._loaded:
            return

        self._ensure_models_exist()

        try:
            import onnxruntime as ort

            providers = _get_ort_providers()
            logger.info("Loading MobileSAM with providers: %s", providers)

            sess_options = ort.SessionOptions()
            sess_options.graph_optimization_level = ort.GraphOptimizationLevel.ORT_ENABLE_ALL

            # Enable memory optimization
            sess_options.enable_cpu_mem_arena = True
            sess_options.enable_mem_pattern = True

            self._encoder_session = ort.InferenceSession(
                str(self._encoder_path),
                sess_options,
                providers=providers,
            )
            self._decoder_session = ort.InferenceSession(
                str(self._decoder_path),
                sess_options,
                providers=providers,
            )

            self._loaded = True
            logger.info("MobileSAM loaded successfully")

        except ImportError:
            logger.warning("onnxruntime not available, MobileSAM disabled")
            raise
        except Exception:
            logger.exception("Failed to load MobileSAM")
            raise

    def encode(self, image: NDArray[np.uint8]) -> tuple[NDArray[np.float32], tuple[int, int], float]:
        """Encode image to SAM embedding.

        Args:
            image: Input BGR image.

        Returns:
            Tuple of (embedding, original_size, scale).
        """
        if not self._loaded:
            self.load()

        preprocessed, original_size, scale = _preprocess_for_sam(image)

        # Run encoder - Acly/MobileSAM uses "input_image" as input name
        encoder_inputs = {"input_image": preprocessed}
        embedding = self._encoder_session.run(None, encoder_inputs)[0]

        return embedding, original_size, scale

    def decode(
        self,
        embedding: NDArray[np.float32],
        boxes: list[Rect],
        original_size: tuple[int, int],
        scale: float,
    ) -> NDArray[np.uint8]:
        """Decode embedding with box prompts to masks.

        Args:
            embedding: Image embedding from encode().
            boxes: Bounding boxes as prompts.
            original_size: Original image size.
            scale: Scale factor from preprocessing.

        Returns:
            Combined binary mask at original resolution.
        """
        if not boxes:
            w, h = original_size
            return np.zeros((h, w), dtype=np.uint8)

        # Transform boxes to SAM coordinates
        box_array = _transform_boxes_for_sam(boxes, scale)

        # Prepare decoder inputs
        # MobileSAM decoder expects:
        # - image_embeddings: [1, 256, 64, 64]
        # - point_coords: [B, N, 2]
        # - point_labels: [B, N]
        # - mask_input: [1, 1, 256, 256]
        # - has_mask_input: [1]
        # - orig_im_size: [2]

        # For box prompts, we use two corner points
        num_boxes = len(boxes)
        point_coords = np.zeros((num_boxes, 2, 2), dtype=np.float32)
        point_labels = np.zeros((num_boxes, 2), dtype=np.float32)

        for i in range(num_boxes):
            # Top-left corner (label 2 for box)
            point_coords[i, 0] = [box_array[i, 0], box_array[i, 1]]
            point_labels[i, 0] = 2  # Box corner

            # Bottom-right corner (label 3 for box)
            point_coords[i, 1] = [box_array[i, 2], box_array[i, 3]]
            point_labels[i, 1] = 3  # Box corner

        # Mask input (no prior mask)
        mask_input = np.zeros((1, 1, 256, 256), dtype=np.float32)
        has_mask_input = np.array([0], dtype=np.float32)

        # Original size (scaled)
        orig_im_size = np.array([MOBILESAM_INPUT_SIZE, MOBILESAM_INPUT_SIZE], dtype=np.float32)

        # Process each box separately (to avoid batch dimension issues)
        all_masks = []
        for i in range(num_boxes):
            decoder_inputs = {
                "image_embeddings": embedding,
                "point_coords": point_coords[i : i + 1],
                "point_labels": point_labels[i : i + 1],
                "mask_input": mask_input,
                "has_mask_input": has_mask_input,
                "orig_im_size": orig_im_size,
            }

            try:
                masks, _, _ = self._decoder_session.run(None, decoder_inputs)
                all_masks.append(masks)
            except Exception:
                logger.warning("Decoder failed for box %d", i, exc_info=True)

        if not all_masks:
            w, h = original_size
            return np.zeros((h, w), dtype=np.uint8)

        # Combine all masks
        combined = np.concatenate(all_masks, axis=0)
        return _postprocess_masks(combined, original_size)

    def segment(
        self,
        image: NDArray[np.uint8],
        boxes: list[Rect],
    ) -> NDArray[np.uint8]:
        """Segment objects given bounding box prompts.

        Args:
            image: Input BGR image.
            boxes: Bounding boxes as prompts.

        Returns:
            Binary mask of segmented objects (dilated).
        """
        if not boxes:
            h, w = image.shape[:2]
            return np.zeros((h, w), dtype=np.uint8)

        # Encode once
        embedding, original_size, scale = self.encode(image)

        # Decode with all boxes
        mask = self.decode(embedding, boxes, original_size, scale)

        # Dilate mask to create "forbidden zone"
        if self._dilate_kernel_size > 0:
            kernel = cv2.getStructuringElement(
                cv2.MORPH_ELLIPSE,
                (self._dilate_kernel_size, self._dilate_kernel_size),
            )
            mask = cv2.dilate(mask, kernel, iterations=1)

        return mask

    def is_available(self) -> bool:
        """Check if MobileSAM is available."""
        try:
            import onnxruntime

            # Verify module is functional by checking version
            return hasattr(onnxruntime, "__version__")
        except ImportError:
            return False


class FallbackSegmenter:
    """Simple fallback segmenter using saliency thresholding.

    Used when MobileSAM is not available.
    """

    __slots__ = ("_dilate_kernel_size", "_threshold")

    def __init__(
        self,
        threshold: float = 0.3,
        dilate_kernel_size: int = 24,
    ) -> None:
        """Initialize fallback segmenter.

        Args:
            threshold: Saliency threshold for mask generation.
            dilate_kernel_size: Kernel size for mask dilation.
        """
        self._threshold = threshold
        self._dilate_kernel_size = dilate_kernel_size

    def segment(
        self,
        image: NDArray[np.uint8],
        boxes: list[Rect],
    ) -> NDArray[np.uint8]:
        """Create mask using simple saliency thresholding.

        Args:
            image: Input BGR image.
            boxes: Bounding boxes to include as regions of interest.

        Returns:
            Binary mask approximating objects.
        """
        from .saliency import compute_saliency, threshold_saliency

        h, w = image.shape[:2]
        saliency = compute_saliency(image)
        mask = threshold_saliency(saliency, threshold=self._threshold)

        # Add box regions to the mask (boxes indicate known objects)
        for box in boxes:
            x1 = max(0, box.x)
            y1 = max(0, box.y)
            x2 = min(w, box.x2)
            y2 = min(h, box.y2)
            mask[y1:y2, x1:x2] = 255

        # Dilate
        if self._dilate_kernel_size > 0:
            kernel = cv2.getStructuringElement(
                cv2.MORPH_ELLIPSE,
                (self._dilate_kernel_size, self._dilate_kernel_size),
            )
            mask = cv2.dilate(mask, kernel, iterations=1)

        return mask


def create_segmenter(
    *,
    prefer_mobilesam: bool = True,
    model_dir: Path | str | None = None,
    dilate_kernel_size: int = 24,
) -> MobileSAMSegmenter | FallbackSegmenter:
    """Create the best available segmenter.

    Args:
        prefer_mobilesam: Prefer MobileSAM if available.
        model_dir: Directory for ONNX models. Defaults to settings.
        dilate_kernel_size: Dilation kernel size.

    Returns:
        Segmenter instance (MobileSAM or fallback).
    """
    if prefer_mobilesam:
        resolved_dir = Path(model_dir) if model_dir is not None else _get_default_model_dir()
        segmenter = MobileSAMSegmenter(resolved_dir, dilate_kernel_size)
        if segmenter.is_available():
            logger.info("Using MobileSAM segmenter from %s", resolved_dir)
            return segmenter
        logger.info("MobileSAM not available, using fallback")

    return FallbackSegmenter(dilate_kernel_size=dilate_kernel_size)
