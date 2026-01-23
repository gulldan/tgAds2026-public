#!/usr/bin/env python3
"""Test model orchestrator directly without API server.

Run with: uv run python scripts/test_orchestrator_local.py
"""

from __future__ import annotations

import io
import time

from PIL import Image


def create_test_image(width: int = 512, height: int = 512, color: str = "blue") -> Image.Image:
    """Create a test image."""
    return Image.new("RGB", (width, height), color=color)


def test_klein_generation():
    """Test Klein model generation."""
    from app.model_orchestrator import model_orchestrator

    print("\n=== Testing Klein Generation ===")

    prompt = "A beautiful sunset over mountains, minimalist style"

    start = time.time()
    images = model_orchestrator.generate_with_klein(prompt, variants=1)
    elapsed = time.time() - start

    print(f"Generated {len(images)} image(s)")
    print(f"Image size: {images[0].size}")
    print(f"Generation time: {elapsed:.2f}s")

    # Save test output
    images[0].save("/tmp/test_klein_output.png")
    print("Saved to /tmp/test_klein_output.png")

    return images[0]


def test_klein_with_reference():
    """Test Klein generation with reference image."""
    from app.model_orchestrator import model_orchestrator

    print("\n=== Testing Klein WITH Reference Image ===")

    # Create a blue reference image
    reference = create_test_image(512, 512, "blue")
    print(f"Reference image: {reference.size}, blue color")

    prompt = "A modern tech banner with blue tones"

    start = time.time()
    images = model_orchestrator.generate_with_klein(prompt, variants=1, reference_image=reference)
    elapsed = time.time() - start

    print(f"Generated {len(images)} image(s)")
    print(f"Image size: {images[0].size}")
    print(f"Generation time: {elapsed:.2f}s")

    # Save test output
    images[0].save("/tmp/test_klein_with_ref_output.png")
    print("Saved to /tmp/test_klein_with_ref_output.png")

    return images[0]


def test_qwen_edit(input_image: Image.Image):
    """Test Qwen-Edit model."""
    from app.model_orchestrator import model_orchestrator

    print("\n=== Testing Qwen-Edit ===")
    print("(This will download Qwen-Edit model if not cached - may take a while)")

    prompt = "Change the sky to a vibrant purple color"

    start = time.time()
    edited = model_orchestrator.edit_with_qwen(input_image, prompt)
    elapsed = time.time() - start

    print(f"Edited image size: {edited.size}")
    print(f"Edit time: {elapsed:.2f}s")

    # Save test output
    edited.save("/tmp/test_qwen_edit_output.png")
    print("Saved to /tmp/test_qwen_edit_output.png")

    return edited


def test_model_switching():
    """Test that model switching works correctly."""
    from app.model_orchestrator import ActiveModel, model_orchestrator

    print("\n=== Testing Model Switching ===")

    # Check initial state
    active = model_orchestrator.get_active_model()
    print(f"Current active model: {active.value}")

    # Switch to Klein
    print("\nSwitching to Klein...")
    model_orchestrator.ensure_klein()
    active = model_orchestrator.get_active_model()
    print(f"Active model after ensure_klein: {active.value}")
    assert active == ActiveModel.KLEIN, "Should be Klein"

    # Switch to Qwen-Edit (should unload Klein first)
    print("\nSwitching to Qwen-Edit (will unload Klein)...")
    model_orchestrator.ensure_qwen_edit()
    active = model_orchestrator.get_active_model()
    print(f"Active model after ensure_qwen_edit: {active.value}")
    assert active == ActiveModel.QWEN_EDIT, "Should be Qwen-Edit"

    # Switch back to Klein (should unload Qwen-Edit)
    print("\nSwitching back to Klein (will unload Qwen-Edit)...")
    model_orchestrator.ensure_klein()
    active = model_orchestrator.get_active_model()
    print(f"Active model after ensure_klein: {active.value}")
    assert active == ActiveModel.KLEIN, "Should be Klein"

    # Unload all
    print("\nUnloading all models...")
    model_orchestrator.unload_all()
    active = model_orchestrator.get_active_model()
    print(f"Active model after unload_all: {active.value}")
    assert active == ActiveModel.NONE, "Should be None"

    print("\nModel switching test PASSED!")


def test_object_store_download():
    """Test ObjectStore download method."""
    import anyio

    from app.object_store import ObjectStore

    print("\n=== Testing ObjectStore Download ===")

    store = ObjectStore()

    # First upload a test image
    test_image = create_test_image(100, 100, "green")
    buffer = io.BytesIO()
    test_image.save(buffer, format="PNG")
    image_bytes = buffer.getvalue()

    async def run_test():
        # Upload
        key = "test/download_test.png"
        stored = await store.upload(key, image_bytes, "image/png")
        print(f"Uploaded to: {stored.key}")

        # Download
        downloaded = await store.download(key)
        print(f"Downloaded {len(downloaded)} bytes")

        # Verify
        assert downloaded == image_bytes, "Downloaded bytes should match uploaded"
        print("Download verification PASSED!")

        # Clean up
        await store.delete(key)
        print("Cleaned up test file")

    anyio.run(run_test)


def main():
    """Run all tests."""
    import torch

    print("=" * 60)
    print("Testing Model Orchestrator and Object Store")
    print("=" * 60)
    print(f"CUDA available: {torch.cuda.is_available()}")
    if torch.cuda.is_available():
        print(f"GPU: {torch.cuda.get_device_name(0)}")
        print(f"VRAM: {torch.cuda.get_device_properties(0).total_memory / 1024**3:.1f} GB")

    # Test object store download
    try:
        test_object_store_download()
    except Exception as e:
        print(f"ObjectStore test failed (S3 not available?): {e}")

    # Test Klein generation
    generated_image = test_klein_generation()

    # Test Klein with reference image
    test_klein_with_reference()

    # Test Qwen-Edit
    test_qwen_edit(generated_image)

    # Test model switching
    test_model_switching()

    print("\n" + "=" * 60)
    print("All tests completed!")
    print("=" * 60)
    print("\nCheck output images:")
    print("  - /tmp/test_klein_output.png")
    print("  - /tmp/test_klein_with_ref_output.png")
    print("  - /tmp/test_qwen_edit_output.png")


if __name__ == "__main__":
    main()
