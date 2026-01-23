#!/usr/bin/env python3
"""Simple test for Klein reference image support.

Run with: PYTHONPATH=. uv run python scripts/test_klein_reference.py
"""

from __future__ import annotations

import time

from PIL import Image


def create_test_image(width: int = 512, height: int = 512, color: str = "blue") -> Image.Image:
    """Create a test image."""
    return Image.new("RGB", (width, height), color=color)


def main():
    import torch

    from app.model_orchestrator import model_orchestrator

    print("=" * 60)
    print("Testing Klein Reference Image Support")
    print("=" * 60)
    print(f"CUDA available: {torch.cuda.is_available()}")
    if torch.cuda.is_available():
        print(f"GPU: {torch.cuda.get_device_name(0)}")

    # Load Klein and check supported parameters
    print("\n=== Loading Klein and checking parameters ===")
    pipe = model_orchestrator.ensure_klein()

    params = model_orchestrator._klein_call_params
    print(f"Supported parameters: {sorted(params) if params else 'unknown'}")
    print(f"'image' parameter supported: {'image' in params if params else 'unknown'}")

    # Test generation without reference
    print("\n=== Test 1: Generation WITHOUT reference ===")
    prompt = "A beautiful mountain landscape"

    start = time.time()
    images = model_orchestrator.generate_with_klein(prompt, variants=1)
    elapsed = time.time() - start

    print(f"Result: {len(images)} image(s), size {images[0].size}")
    print(f"Time: {elapsed:.2f}s")
    images[0].save("/tmp/klein_no_ref.png")
    print("Saved: /tmp/klein_no_ref.png")

    # Test generation WITH reference
    print("\n=== Test 2: Generation WITH reference ===")
    reference = create_test_image(512, 512, "red")
    print(f"Reference: {reference.size}, red color")

    start = time.time()
    images = model_orchestrator.generate_with_klein(prompt, variants=1, reference_image=reference)
    elapsed = time.time() - start

    print(f"Result: {len(images)} image(s), size {images[0].size}")
    print(f"Time: {elapsed:.2f}s")
    images[0].save("/tmp/klein_with_ref.png")
    print("Saved: /tmp/klein_with_ref.png")

    # Check active model
    print(f"\nActive model: {model_orchestrator.get_active_model().value}")

    # Unload
    print("\n=== Unloading model ===")
    model_orchestrator.unload_all()
    print(f"Active model after unload: {model_orchestrator.get_active_model().value}")

    print("\n" + "=" * 60)
    print("Test complete!")
    print("Compare /tmp/klein_no_ref.png and /tmp/klein_with_ref.png")
    print("=" * 60)


if __name__ == "__main__":
    main()
