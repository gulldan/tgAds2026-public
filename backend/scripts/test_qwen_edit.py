#!/usr/bin/env python3
"""Test Qwen-Edit model and model switching.

Run with: PYTHONPATH=. uv run python scripts/test_qwen_edit.py
"""

from __future__ import annotations

import time


def main():
    import torch

    from app.model_orchestrator import model_orchestrator

    print("=" * 60)
    print("Testing Qwen-Edit and Model Switching")
    print("=" * 60)
    print(f"CUDA available: {torch.cuda.is_available()}")
    if torch.cuda.is_available():
        print(f"GPU: {torch.cuda.get_device_name(0)}")
        mem = torch.cuda.get_device_properties(0).total_memory / 1024**3
        print(f"VRAM: {mem:.1f} GB")

    # First generate an image with Klein
    print("\n=== Step 1: Generate image with Klein ===")
    prompt = "A beautiful sunset over mountains"

    start = time.time()
    images = model_orchestrator.generate_with_klein(prompt, variants=1)
    elapsed = time.time() - start

    original = images[0]
    print(f"Generated: {original.size}, time: {elapsed:.2f}s")
    original.save("/tmp/qwen_test_original.png")
    print("Saved: /tmp/qwen_test_original.png")
    print(f"Active model: {model_orchestrator.get_active_model().value}")

    # Now edit with Qwen-Edit (will unload Klein first)
    print("\n=== Step 2: Edit with Qwen-Edit (will unload Klein) ===")
    print("(This may take a while to load Qwen-Edit model)")

    edit_prompt = "Change the sky to purple and add stars"

    start = time.time()
    edited = model_orchestrator.edit_with_qwen(original, edit_prompt)
    elapsed = time.time() - start

    print(f"Edited: {edited.size}, time: {elapsed:.2f}s")
    edited.save("/tmp/qwen_test_edited.png")
    print("Saved: /tmp/qwen_test_edited.png")
    print(f"Active model: {model_orchestrator.get_active_model().value}")

    # Switch back to Klein (will unload Qwen)
    print("\n=== Step 3: Switch back to Klein (will unload Qwen) ===")

    start = time.time()
    images = model_orchestrator.generate_with_klein("A forest with tall trees", variants=1)
    elapsed = time.time() - start

    print(f"Generated: {images[0].size}, time: {elapsed:.2f}s")
    images[0].save("/tmp/qwen_test_after_switch.png")
    print("Saved: /tmp/qwen_test_after_switch.png")
    print(f"Active model: {model_orchestrator.get_active_model().value}")

    # Unload all
    print("\n=== Step 4: Unload all models ===")
    model_orchestrator.unload_all()
    print(f"Active model: {model_orchestrator.get_active_model().value}")

    print("\n" + "=" * 60)
    print("Test complete!")
    print("=" * 60)
    print("\nOutput files:")
    print("  - /tmp/qwen_test_original.png")
    print("  - /tmp/qwen_test_edited.png")
    print("  - /tmp/qwen_test_after_switch.png")


if __name__ == "__main__":
    main()
