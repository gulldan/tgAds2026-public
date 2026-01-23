#!/usr/bin/env python3
"""Test script for generation with reference image and AI editing.

Run with: uv run python scripts/test_generation_and_edit.py
"""

from __future__ import annotations

import base64
import io
import sys
import time

import httpx
from PIL import Image

API_BASE = "http://localhost:8000/api/v1"


def create_test_image(width: int = 256, height: int = 256, color: str = "red") -> str:
    """Create a test image and return as base64."""
    img = Image.new("RGB", (width, height), color=color)
    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    return base64.b64encode(buffer.getvalue()).decode("utf-8")


def test_health() -> bool:
    """Check if API is healthy."""
    print("\n=== Testing API Health ===")
    try:
        response = httpx.get(f"{API_BASE.replace('/v1', '')}/health", timeout=10)
        data = response.json()
        print(f"Status: {data['data']['status']}")
        return data["data"]["status"] == "healthy"
    except Exception as e:
        print(f"Error: {e}")
        return False


def test_generate_without_reference() -> str | None:
    """Test banner generation without reference image."""
    print("\n=== Testing Generation WITHOUT Reference Image ===")

    payload = {
        "prompt": "A beautiful sunset over mountains",
        "style": "minimalist",
        "language": "en",
        "variants_count": 1,
    }

    try:
        start = time.time()
        response = httpx.post(f"{API_BASE}/banners/generate", json=payload, timeout=300)
        elapsed = time.time() - start

        if response.status_code != 200:
            print(f"Error: {response.status_code} - {response.text}")
            return None

        data = response.json()
        banner = data["data"]["banners"][0]
        print(f"Generated banner ID: {banner['id']}")
        print(f"Image URL: {banner['image_url']}")
        print(f"Generation time: {elapsed:.2f}s")
        return banner["id"]
    except Exception as e:
        print(f"Error: {e}")
        return None


def test_generate_with_reference() -> str | None:
    """Test banner generation with reference image."""
    print("\n=== Testing Generation WITH Reference Image ===")

    # Create a red test image as reference
    reference_base64 = create_test_image(256, 256, "blue")
    print(f"Created reference image (blue 256x256), base64 length: {len(reference_base64)}")

    payload = {
        "prompt": "A modern tech banner with blue tones",
        "style": "tech",
        "language": "en",
        "variants_count": 1,
        "reference_image_base64": reference_base64,
    }

    try:
        start = time.time()
        response = httpx.post(f"{API_BASE}/banners/generate", json=payload, timeout=300)
        elapsed = time.time() - start

        if response.status_code != 200:
            print(f"Error: {response.status_code} - {response.text}")
            return None

        data = response.json()
        banner = data["data"]["banners"][0]
        print(f"Generated banner ID: {banner['id']}")
        print(f"Image URL: {banner['image_url']}")
        print(f"Generation time: {elapsed:.2f}s")
        return banner["id"]
    except Exception as e:
        print(f"Error: {e}")
        return None


def test_get_active_model() -> str | None:
    """Get currently active model."""
    print("\n=== Getting Active Model ===")
    try:
        response = httpx.get(f"{API_BASE}/models/active", timeout=10)
        data = response.json()
        model = data["data"]["active_model"]
        print(f"Active model: {model}")
        return model
    except Exception as e:
        print(f"Error: {e}")
        return None


def test_edit_with_qwen(banner_id: str) -> str | None:
    """Test editing a banner with Qwen-Edit model."""
    print("\n=== Testing Edit with Qwen-Edit ===")
    print("(This will download Qwen-Edit model if not cached)")

    payload = {
        "banner_id": banner_id,
        "prompt": "Change the background color to green",
        "model": "qwen_edit",
    }

    try:
        start = time.time()
        response = httpx.post(f"{API_BASE}/banners/edit", json=payload, timeout=600)
        elapsed = time.time() - start

        if response.status_code != 200:
            print(f"Error: {response.status_code} - {response.text}")
            return None

        data = response.json()
        result = data["data"]
        print(f"Edited banner ID: {result['id']}")
        print(f"Image URL: {result['image_url']}")
        print(f"Model used: {result['model']}")
        print(f"Edit time: {elapsed:.2f}s (includes model loading if first time)")
        return result["id"]
    except Exception as e:
        print(f"Error: {e}")
        return None


def test_edit_with_klein(banner_id: str) -> str | None:
    """Test editing a banner with Klein model (regeneration with reference)."""
    print("\n=== Testing Edit with Klein ===")
    print("(This will switch from Qwen-Edit to Klein, freeing GPU memory)")

    payload = {
        "banner_id": banner_id,
        "prompt": "A vibrant colorful abstract pattern",
        "model": "klein",
    }

    try:
        start = time.time()
        response = httpx.post(f"{API_BASE}/banners/edit", json=payload, timeout=300)
        elapsed = time.time() - start

        if response.status_code != 200:
            print(f"Error: {response.status_code} - {response.text}")
            return None

        data = response.json()
        result = data["data"]
        print(f"Edited banner ID: {result['id']}")
        print(f"Image URL: {result['image_url']}")
        print(f"Model used: {result['model']}")
        print(f"Edit time: {elapsed:.2f}s")
        return result["id"]
    except Exception as e:
        print(f"Error: {e}")
        return None


def test_unload_models() -> bool:
    """Test unloading all models."""
    print("\n=== Testing Model Unload ===")
    try:
        response = httpx.post(f"{API_BASE}/models/unload", timeout=30)
        data = response.json()
        print(f"Unloaded: {data['data']['unloaded']}")
        return data["data"]["unloaded"]
    except Exception as e:
        print(f"Error: {e}")
        return False


def main():
    """Run all tests."""
    print("=" * 60)
    print("Testing Banner Generation and AI Editing")
    print("=" * 60)

    # Check health first
    if not test_health():
        print("\nAPI is not healthy. Make sure the backend is running.")
        sys.exit(1)

    # Test generation without reference
    banner_id = test_generate_without_reference()
    if not banner_id:
        print("\nGeneration without reference failed.")
        sys.exit(1)

    # Check active model (should be Klein after generation)
    test_get_active_model()

    # Test generation with reference
    banner_with_ref = test_generate_with_reference()
    if not banner_with_ref:
        print("\nGeneration with reference failed.")
        # Continue anyway to test editing

    # Test edit with Qwen-Edit (will switch models)
    edited_id = test_edit_with_qwen(banner_id)
    if not edited_id:
        print("\nEdit with Qwen-Edit failed.")
        sys.exit(1)

    # Check that model switched to Qwen
    test_get_active_model()

    # Test edit with Klein (will switch back)
    klein_edited = test_edit_with_klein(edited_id)
    if not klein_edited:
        print("\nEdit with Klein failed.")
        sys.exit(1)

    # Check that model switched back to Klein
    test_get_active_model()

    # Test unload
    test_unload_models()
    test_get_active_model()

    print("\n" + "=" * 60)
    print("All tests completed!")
    print("=" * 60)


if __name__ == "__main__":
    main()
