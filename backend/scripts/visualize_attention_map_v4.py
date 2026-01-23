#!/usr/bin/env python3
"""Generate attention map visualizations - FINAL version for presentation.

Stage 6 shows HEATMAP of good areas (green = good, red = bad)
"""

from __future__ import annotations

import sys
from pathlib import Path

backend_dir = Path(__file__).parent.parent
sys.path.insert(0, str(backend_dir))

import cv2
import numpy as np

from app.text_placement.busyness import OpenCVBusynessComputer
from app.text_placement.saliency import OpenCVSaliencyComputer, threshold_saliency


def add_overlay_number(image: np.ndarray, number: int, label: str) -> np.ndarray:
    """Add big semi-transparent number and label in center of image."""
    result = image.copy()
    h, w = result.shape[:2]

    overlay = result.copy()
    font = cv2.FONT_HERSHEY_SIMPLEX
    number_text = str(number)

    # Calculate font size to be ~40% of image height
    target_height = int(h * 0.4)
    font_scale = 1.0
    while True:
        (tw, th), baseline = cv2.getTextSize(number_text, font, font_scale, 20)
        if th >= target_height or font_scale > 20:
            break
        font_scale += 0.5

    (tw, th), _ = cv2.getTextSize(number_text, font, font_scale, 20)
    num_x = (w - tw) // 2
    num_y = (h + th) // 2 - 30

    # White number with black outline
    cv2.putText(overlay, number_text, (num_x, num_y), font, font_scale, (0, 0, 0), 28)
    cv2.putText(overlay, number_text, (num_x, num_y), font, font_scale, (255, 255, 255), 14)

    # Label below number
    label_scale = 2.2
    (lw, lh), _ = cv2.getTextSize(label, font, label_scale, 5)
    label_x = (w - lw) // 2
    label_y = num_y + 70

    cv2.putText(overlay, label, (label_x, label_y), font, label_scale, (0, 0, 0), 10)
    cv2.putText(overlay, label, (label_x, label_y), font, label_scale, (255, 255, 255), 5)

    # Blend (semi-transparent)
    alpha = 0.7
    result = cv2.addWeighted(overlay, alpha, result, 1 - alpha, 0)

    return result


def apply_colormap_bright(
    array: np.ndarray,
    colormap: int = cv2.COLORMAP_JET,
    alpha: float = 0.7,
    base_image: np.ndarray | None = None,
) -> np.ndarray:
    """Apply bright colormap."""
    array_enhanced = np.clip(array * 1.3, 0, 1)
    array_8bit = (array_enhanced * 255).astype(np.uint8)

    colored = cv2.applyColorMap(array_8bit, colormap)

    # Boost saturation
    hsv = cv2.cvtColor(colored, cv2.COLOR_BGR2HSV)
    hsv[:, :, 1] = np.clip(hsv[:, :, 1] * 1.4, 0, 255).astype(np.uint8)
    hsv[:, :, 2] = np.clip(hsv[:, :, 2] * 1.1, 0, 255).astype(np.uint8)
    colored = cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR)

    if base_image is not None:
        blended = cv2.addWeighted(base_image, 1 - alpha, colored, alpha, 0)
        return blended

    return colored


def create_good_areas_heatmap(saliency, busyness, mask, base_image):
    """Create heatmap showing GOOD areas for text (green/yellow = good, red = bad)."""
    # Combined "badness" score
    mask_norm = mask.astype(np.float32) / 255.0
    bad_score = (1.5 * saliency + 1.0 * busyness + 3.0 * mask_norm) / 5.5

    # Invert to get "goodness" score
    good_score = 1.0 - bad_score
    good_score = np.clip(good_score * 1.2, 0, 1)  # Boost contrast

    # Custom green-yellow-red colormap (green = good, red = bad)
    # Use COLORMAP_RdYlGn reversed
    good_8bit = (good_score * 255).astype(np.uint8)

    # Create custom colormap: red -> yellow -> green
    lut = np.zeros((256, 1, 3), dtype=np.uint8)
    for i in range(256):
        if i < 128:
            # Red to Yellow
            lut[i, 0] = [0, int(i * 2), 255]  # BGR: blue=0, green increases, red=255
        else:
            # Yellow to Green
            lut[i, 0] = [0, 255, int(255 - (i - 128) * 2)]  # BGR: blue=0, green=255, red decreases

    colored = cv2.LUT(cv2.merge([good_8bit, good_8bit, good_8bit]), lut)

    # Boost saturation
    hsv = cv2.cvtColor(colored, cv2.COLOR_BGR2HSV)
    hsv[:, :, 1] = np.clip(hsv[:, :, 1] * 1.5, 0, 255).astype(np.uint8)
    hsv[:, :, 2] = np.clip(hsv[:, :, 2] * 1.2, 0, 255).astype(np.uint8)
    colored = cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR)

    # Blend with base image
    blended = cv2.addWeighted(base_image, 0.3, colored, 0.7, 0)

    return blended


def create_combined_score_map(saliency, busyness, mask):
    """Create combined scoring map."""
    mask_norm = mask.astype(np.float32) / 255.0
    combined = (1.5 * saliency + 1.0 * busyness + 3.0 * mask_norm) / 5.5
    return combined.astype(np.float32)


def visualize_pipeline_v4(input_path: str | Path, output_dir: str | Path):
    """Create visualizations with heatmap for final stage."""
    input_path = Path(input_path)
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    print(f"Loading: {input_path}")
    image = cv2.imread(str(input_path))
    if image is None:
        raise ValueError(f"Cannot load: {input_path}")

    h, w = image.shape[:2]
    print(f"Size: {w}x{h}")

    stages = []

    # Stage 1: Original
    print("1. Original...")
    stage1 = add_overlay_number(image.copy(), 1, "ORIGINAL")
    stages.append(stage1)
    cv2.imwrite(str(output_dir / "01_original.png"), stage1)

    # Stage 2: Saliency
    print("2. Saliency...")
    saliency_computer = OpenCVSaliencyComputer(analysis_size=384)
    saliency_map, regions = saliency_computer.find_regions(image, max_regions=3, expand_for_sam=True)

    saliency_vis = apply_colormap_bright(saliency_map, cv2.COLORMAP_JET, alpha=0.75, base_image=image)
    stage2 = add_overlay_number(saliency_vis, 2, "SALIENCY")
    stages.append(stage2)
    cv2.imwrite(str(output_dir / "02_saliency.png"), stage2)

    # Stage 3: Busyness
    print("3. Busyness...")
    busyness_computer = OpenCVBusynessComputer(analysis_size=384, block_size=16)
    busyness_map = busyness_computer.compute(image)

    busyness_vis = apply_colormap_bright(busyness_map, cv2.COLORMAP_HOT, alpha=0.75, base_image=image)
    stage3 = add_overlay_number(busyness_vis, 3, "BUSYNESS")
    stages.append(stage3)
    cv2.imwrite(str(output_dir / "03_busyness.png"), stage3)

    # Stage 4: Object Mask
    print("4. Object Mask...")
    object_mask = threshold_saliency(saliency_map, threshold=0.35)
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (24, 24))
    object_mask = cv2.dilate(object_mask, kernel, iterations=1)

    mask_vis = image.copy()
    red_overlay = np.zeros_like(image)
    red_overlay[:, :, 2] = 255
    mask_vis[object_mask > 0] = cv2.addWeighted(mask_vis[object_mask > 0], 0.4, red_overlay[object_mask > 0], 0.6, 0)
    contours, _ = cv2.findContours(object_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    cv2.drawContours(mask_vis, contours, -1, (0, 255, 0), 4)

    stage4 = add_overlay_number(mask_vis, 4, "OBJECTS")
    stages.append(stage4)
    cv2.imwrite(str(output_dir / "04_object_mask.png"), stage4)

    # Stage 5: Combined Score (bad areas)
    print("5. Combined Score...")
    combined = create_combined_score_map(saliency_map, busyness_map, object_mask)
    combined_vis = apply_colormap_bright(combined, cv2.COLORMAP_JET, alpha=0.8, base_image=image)

    stage5 = add_overlay_number(combined_vis, 5, "SCORE")
    stages.append(stage5)
    cv2.imwrite(str(output_dir / "05_combined.png"), stage5)

    # Stage 6: Good Areas HEATMAP (green = good, red = bad)
    print("6. Good Areas Heatmap...")
    good_areas_vis = create_good_areas_heatmap(saliency_map, busyness_map, object_mask, image)

    stage6 = add_overlay_number(good_areas_vis, 6, "RESULT")
    stages.append(stage6)
    cv2.imwrite(str(output_dir / "06_good_areas.png"), stage6)

    # Create 2x3 grid
    print("7. Creating grid...")

    thumb_h = h
    thumb_w = w
    grid_h = thumb_h * 2
    grid_w = thumb_w * 3

    grid = np.zeros((grid_h, grid_w, 3), dtype=np.uint8)

    for i, stage in enumerate(stages):
        row = i // 3
        col = i % 3
        resized = cv2.resize(stage, (thumb_w, thumb_h))
        y1 = row * thumb_h
        y2 = y1 + thumb_h
        x1 = col * thumb_w
        x2 = x1 + thumb_w
        grid[y1:y2, x1:x2] = resized

    # Add title
    title_height = 100
    final = np.zeros((grid_h + title_height, grid_w, 3), dtype=np.uint8)
    final[:title_height, :] = (30, 30, 30)
    final[title_height:, :] = grid

    title = "TEXT PLACEMENT PIPELINE"
    font = cv2.FONT_HERSHEY_SIMPLEX
    (tw, _), _ = cv2.getTextSize(title, font, 3.5, 6)
    cv2.putText(final, title, ((grid_w - tw) // 2, 70), font, 3.5, (255, 255, 255), 6)

    cv2.imwrite(str(output_dir / "07_pipeline_grid.png"), final)

    print(f"\nDone! Main file: {output_dir / '07_pipeline_grid.png'}")

    return output_dir / "07_pipeline_grid.png"


def main():
    default_input = Path(__file__).parent.parent / "test_person_product.jpg"
    default_output = Path(__file__).parent.parent / "attention_map_v4"

    input_path = Path(sys.argv[1]) if len(sys.argv) > 1 else default_input
    output_dir = Path(sys.argv[2]) if len(sys.argv) > 2 else default_output

    if not input_path.exists():
        print(f"Error: {input_path} not found")
        sys.exit(1)

    visualize_pipeline_v4(input_path, output_dir)


if __name__ == "__main__":
    main()
