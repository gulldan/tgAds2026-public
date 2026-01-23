#!/usr/bin/env python3
"""Tvorog Banner Generator - SELLING EDITION (30 banners).

Professional selling prompts following FLUX.2 Klein best practices:
- NO preset styles (style=None) - full control in prompt
- Subject-first, lighting-detailed prose
- Focus on product benefits, quality, emotion
- Clear value proposition in each image

Categories:
- Premium/Quality: luxury positioning, best ingredients
- Health/Fitness: protein, nutrition, gains
- Natural/Organic: farm fresh, pure ingredients
- Family/Tradition: emotional connection, heritage
- Lifestyle: morning routine, everyday moments

Run:
  API_BASE_URL=http://localhost:8000 python scripts/tvorog_banners_30.py
"""

from __future__ import annotations

import base64
import json
import os
import time
import urllib.error
import urllib.request
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Literal

Language = Literal["ru", "en", "es"]


@dataclass
class TvorogPrompt:
    """Selling-focused tvorog prompt."""

    language: Language
    category: str
    mood: str
    prompt: str
    text_overlay: str
    edit_prompt: str | None = None


# ============================================================================
# RUSSIAN SELLING PROMPTS (10)
# ============================================================================

PROMPTS_RU: list[TvorogPrompt] = [
    TvorogPrompt(
        language="ru",
        category="premium",
        mood="luxury",
        prompt=(
            "A pristine cottage cheese package elegantly positioned on polished black marble with subtle "
            "white veining, a silver spoon and fresh mint sprig arranged with care beside it. A single "
            "overhead spotlight creates a tight pool of warm light on the product, condensation beads "
            "catching individual highlights like tiny diamonds. The surrounding space falls to sophisticated "
            "shadow. The package label is crisp and readable, premium typography visible. "
            "Style: luxury food advertising, Vogue food editorial quality. Lighting: single dramatic "
            "spotlight from above, warm 3200K temperature. Mood: aspirational, uncompromising quality."
        ),
        text_overlay="Премиум качество. Без компромиссов",
        edit_prompt="Enhance the luxury lighting and make the package look even more premium",
    ),
    TvorogPrompt(
        language="ru",
        category="health",
        mood="protein",
        prompt=(
            "A cottage cheese package prominently displayed on a clean gym bench surface, perfectly lit "
            "by natural morning light streaming through industrial windows. A sleek protein shaker and "
            "resistance band visible in soft focus behind. The package is the hero, its label showing "
            "protein content clearly. Light catches the fresh condensation on the package surface. "
            "Athletic, clean composition with breathing room. Style: Nike advertising cleanliness, "
            "professional fitness photography. Lighting: bright natural gym light, motivational energy. "
            "Mood: fuel for champions, healthy choice, strength."
        ),
        text_overlay="32г белка в каждой порции",
        edit_prompt="Make the protein content more visible on the package",
    ),
    TvorogPrompt(
        language="ru",
        category="natural",
        mood="farm",
        prompt=(
            "A cottage cheese package surrounded by nature's bounty on a rustic linen cloth: wild berries "
            "with morning dew still clinging, a small jar of golden honey with wooden dipper, fresh wheat "
            "stalks. Through a soft-focus window behind, green pastures stretch to the horizon where cows "
            "graze peacefully. Warm natural daylight from the left creates gentle shadows that define "
            "texture. Every element speaks of purity and origin. Style: organic brand photography, "
            "farm-to-table editorial. Lighting: soft diffused natural light, pastoral warmth. "
            "Mood: pure ingredients, honest product, nature's gift."
        ),
        text_overlay="Только молоко. Только закваска. Только натуральное",
        edit_prompt="Enhance the natural pastoral atmosphere and product freshness",
    ),
    TvorogPrompt(
        language="ru",
        category="family",
        mood="tradition",
        prompt=(
            "A cottage cheese package at the center of a warm family breakfast table, loving hands "
            "serving a bowl of cottage cheese to a child. Morning sunlight pours through kitchen "
            "windows, illuminating steam rising from fresh tea. Traditional ceramic dishes, fresh "
            "bread, and fruit complete the scene. The package is prominent but integrated into the "
            "family moment. Style: heartwarming family advertising, Danone warmth. Lighting: golden "
            "morning light, warm and inviting. Mood: family love, daily ritual, trusted quality."
        ),
        text_overlay="Традиция заботы. Каждое утро",
        edit_prompt="Make the family moment warmer and the product more central",
    ),
    TvorogPrompt(
        language="ru",
        category="lifestyle",
        mood="morning",
        prompt=(
            "A cottage cheese package on a stylish breakfast tray with a modern aesthetic: minimalist "
            "ceramic bowl filled with cottage cheese topped with granola and fresh berries, steaming "
            "coffee in a designer cup, morning newspaper partially visible. Bright, clean morning light "
            "floods the scene from a large window. Urban apartment view softly blurred in background. "
            "The package design is contemporary and appealing. Style: lifestyle Instagram elevated, "
            "modern living. Lighting: bright natural daylight, fresh and energizing. "
            "Mood: perfect morning start, urban wellness, intentional living."
        ),
        text_overlay="Начни день правильно",
        edit_prompt="Enhance the modern lifestyle atmosphere and morning freshness",
    ),
    TvorogPrompt(
        language="ru",
        category="health",
        mood="diet",
        prompt=(
            "A cottage cheese package as the centerpiece of a healthy meal prep scene: portion "
            "containers with measured cottage cheese, colorful vegetables, lean proteins visible "
            "around it. A fitness tracker and water bottle complete the wellness setup. Clean, "
            "organized kitchen counter with bright even lighting. The package shows nutritional "
            "information clearly. Style: health and fitness magazine quality, clean eating aesthetic. "
            "Lighting: bright, even, clinical cleanliness. Mood: smart nutrition, conscious choice, results."
        ),
        text_overlay="Идеальный перекус. Минимум калорий. Максимум пользы",
        edit_prompt="Make the healthy lifestyle elements more prominent",
    ),
    TvorogPrompt(
        language="ru",
        category="premium",
        mood="chef",
        prompt=(
            "A cottage cheese package on a professional chef's stainless steel workspace, chef's hands "
            "in white visible plating an elegant dish that features the cottage cheese. Steam rises, "
            "professional lighting creates dramatic atmosphere. The package sits prominently, label "
            "facing camera, suggesting this is the chef's choice. High-end restaurant kitchen "
            "environment with copper pots visible. Style: culinary excellence, Michelin star kitchen. "
            "Lighting: professional restaurant spots, dramatic culinary. Mood: chef's secret, quality "
            "ingredient, professional standard."
        ),
        text_overlay="Выбор шеф-поваров",
        edit_prompt="Enhance the professional kitchen atmosphere and chef's endorsement feel",
    ),
    TvorogPrompt(
        language="ru",
        category="natural",
        mood="fresh",
        prompt=(
            "A cottage cheese package fresh from the refrigerator with visible condensation droplets, "
            "positioned on a clean white surface next to fresh dairy elements: a glass bottle of milk, "
            "a small pitcher of cream. Soft natural light from the side emphasizes the freshness and "
            "cold temperature. The package looks just-opened, inviting. Clean, minimal composition. "
            "Style: dairy advertising, freshness focus. Lighting: cool, fresh natural light suggesting "
            "refrigerated quality. Mood: pure freshness, just-made quality, cold and delicious."
        ),
        text_overlay="Свежесть в каждой ложке",
        edit_prompt="Enhance the fresh, cold, just-from-fridge feeling",
    ),
    TvorogPrompt(
        language="ru",
        category="family",
        mood="kids",
        prompt=(
            "A cottage cheese package in a bright, cheerful kitchen scene with a happy child enjoying "
            "a bowl of cottage cheese with fruit. Mother smiles warmly in soft focus background. "
            "Colorful kid-friendly elements without being cartoonish - real family moment. The package "
            "is clearly visible with child-appropriate serving suggestion. Bright, warm lighting creates "
            "safe, happy atmosphere. Style: family brand advertising, trusted choice. Lighting: warm, "
            "happy daylight. Mood: healthy kids, happy family, mom-approved."
        ),
        text_overlay="Вкусно и полезно. Мама знает лучше",
        edit_prompt="Make the child's enjoyment more visible and the scene warmer",
    ),
    TvorogPrompt(
        language="ru",
        category="lifestyle",
        mood="everyday",
        prompt=(
            "A cottage cheese package in an authentic everyday moment: someone's hand opening it at "
            "the kitchen counter, simple home environment that feels real and relatable. Regular "
            "kitchen with lived-in touches, morning light through window. Not styled perfection but "
            "genuine life. The product is the reliable constant. Natural, documentary-style lighting. "
            "Style: authentic life moment, relatable advertising. Lighting: natural home light, "
            "real and honest. Mood: everyday essential, trusted companion, always there."
        ),
        text_overlay="Творог на каждый день",
        edit_prompt="Keep the authentic feel while making the product more prominent",
    ),
]

# ============================================================================
# ENGLISH SELLING PROMPTS (10)
# ============================================================================

PROMPTS_EN: list[TvorogPrompt] = [
    TvorogPrompt(
        language="en",
        category="fitness",
        mood="gains",
        prompt=(
            "A cottage cheese package commanding attention on a clean gym environment surface, morning "
            "light streaming through windows creating motivational atmosphere. A shaker bottle and "
            "resistance bands in artistic arrangement nearby. The package label prominently shows "
            "protein content. Sweat-fresh energy without being gross. Athletic, aspirational, clean. "
            "Style: Under Armour/Nike campaign quality, fitness lifestyle. Lighting: bright, energizing "
            "natural gym light. Mood: fuel your potential, smart nutrition, athlete's choice."
        ),
        text_overlay="Fuel Your Goals. 32g Protein",
        edit_prompt="Enhance the athletic energy and protein message visibility",
    ),
    TvorogPrompt(
        language="en",
        category="wellness",
        mood="clean",
        prompt=(
            "A cottage cheese package on pristine white marble in a sun-flooded modern kitchen, "
            "surrounded by fresh berries in a ceramic bowl and organic honey. Green plants soften "
            "the background, everything speaks of wellness and intentional living. The package glows "
            "in bright natural light, looking pure and wholesome. Minimalist, aspirational. "
            "Style: Goop/wellness brand aesthetic, clean eating editorial. Lighting: bright, pure "
            "natural daylight flooding in. Mood: clean eating, pure choice, intentional health."
        ),
        text_overlay="Clean Eating. Pure Protein. Real Results",
        edit_prompt="Enhance the clean wellness atmosphere and natural brightness",
    ),
    TvorogPrompt(
        language="en",
        category="premium",
        mood="artisan",
        prompt=(
            "A cottage cheese package as the star of a rustic-elegant food scene on olive wood, "
            "surrounded by artisanal elements: crusty sourdough bread, heirloom tomatoes, fresh herbs. "
            "Soft window light creates beautiful shadows that define texture and quality. "
            "Farm-to-table aesthetic with elevated execution. The package suggests craft and care. "
            "Style: Bon Appétit cover quality, artisanal food photography. Lighting: soft, warm "
            "window light with gentle shadows. Mood: crafted with care, quality ingredients, taste the difference."
        ),
        text_overlay="Crafted Quality. Taste the Difference",
        edit_prompt="Enhance the artisanal textures and premium quality feel",
    ),
    TvorogPrompt(
        language="en",
        category="lifestyle",
        mood="busy",
        prompt=(
            "A cottage cheese package in a busy professional's morning: laptop open, coffee ready, "
            "the package being grabbed for a quick healthy breakfast. Modern kitchen with city view "
            "through window. Fast-paced but health-conscious lifestyle. The product is the smart, "
            "quick solution. Dynamic energy, real moment. Style: modern professional lifestyle, "
            "LinkedIn meets wellness. Lighting: bright morning light, energizing. Mood: busy but healthy, "
            "smart choice, no excuses."
        ),
        text_overlay="Busy Life. Smart Nutrition",
        edit_prompt="Enhance the busy professional energy while keeping the product central",
    ),
    TvorogPrompt(
        language="en",
        category="health",
        mood="weight",
        prompt=(
            "A cottage cheese package in a weight management context: measuring tape, food scale, "
            "healthy portioned meal visible. The package prominently shows low calorie, high protein "
            "benefits. Clean, clinical but not cold - supportive and encouraging. Bright, honest "
            "lighting. Style: weight loss program advertising, results-focused. Lighting: bright, "
            "clean, no hiding. Mood: your partner in results, honest nutrition, real progress."
        ),
        text_overlay="High Protein. Low Calories. Real Results",
        edit_prompt="Make the nutritional benefits more visible and the scene more encouraging",
    ),
    TvorogPrompt(
        language="en",
        category="family",
        mood="breakfast",
        prompt=(
            "A cottage cheese package at the center of a beautiful family breakfast table: parents "
            "and children sharing a healthy morning meal. Warm sunlight fills a welcoming kitchen. "
            "The product is being served with love, part of the family routine. Genuine smiles, "
            "real connection. Style: wholesome family advertising, trusted brand. Lighting: warm "
            "golden morning light. Mood: family nutrition, trusted choice, morning love."
        ),
        text_overlay="Nourish Your Family",
        edit_prompt="Enhance the family warmth and product centrality",
    ),
    TvorogPrompt(
        language="en",
        category="premium",
        mood="gourmet",
        prompt=(
            "A cottage cheese package in an upscale culinary setting: beautiful plated dish featuring "
            "cottage cheese as a key ingredient, restaurant-quality presentation. Professional food "
            "styling with the package visible as the source ingredient. Dramatic culinary lighting. "
            "Style: high-end food magazine, Michelin-adjacent. Lighting: professional food photography "
            "spots, dramatic but appetizing. Mood: elevate your cooking, gourmet ingredient, chef-worthy."
        ),
        text_overlay="Elevate Every Dish",
        edit_prompt="Enhance the gourmet presentation and culinary excellence",
    ),
    TvorogPrompt(
        language="en",
        category="natural",
        mood="organic",
        prompt=(
            "A cottage cheese package in a natural, organic context: farm elements visible, "
            "wholesome ingredients surrounding it - fresh milk, natural grains, green leaves. "
            "Soft, warm light suggests countryside purity. No artificial anything in sight. "
            "The product is clearly positioned as natural and pure. Style: organic brand advertising, "
            "farm-fresh authenticity. Lighting: soft natural light, pastoral and pure. "
            "Mood: from nature, pure ingredients, nothing artificial."
        ),
        text_overlay="Pure & Natural. Farm Fresh Quality",
        edit_prompt="Enhance the organic natural feel and purity messaging",
    ),
    TvorogPrompt(
        language="en",
        category="lifestyle",
        mood="snack",
        prompt=(
            "A cottage cheese package as the perfect snack moment: office desk setting or home relaxation, "
            "the package being enjoyed as a satisfying healthy snack. Portion-controlled, convenient, "
            "smart. Modern, relatable context. The product fills the hunger gap intelligently. "
            "Style: snack brand advertising, smart choice positioning. Lighting: natural, everyday. "
            "Mood: smart snacking, satisfying choice, guilt-free."
        ),
        text_overlay="The Smart Snack. Satisfy Your Hunger",
        edit_prompt="Make the snacking moment more relatable and satisfying",
    ),
    TvorogPrompt(
        language="en",
        category="health",
        mood="recovery",
        prompt=(
            "A cottage cheese package in a post-workout recovery context: someone relaxing after exercise, "
            "the package as their recovery fuel. Healthy glow, satisfied expression, athletic environment. "
            "The protein-rich product aids muscle recovery. Encouraging, aspirational. Style: fitness "
            "recovery advertising, athletic lifestyle. Lighting: warm, rewarding post-exercise light. "
            "Mood: reward your effort, smart recovery, gains preserved."
        ),
        text_overlay="Recover Stronger. Protein That Works",
        edit_prompt="Enhance the recovery moment and athletic achievement feel",
    ),
]

# ============================================================================
# SPANISH SELLING PROMPTS (10)
# ============================================================================

PROMPTS_ES: list[TvorogPrompt] = [
    TvorogPrompt(
        language="es",
        category="family",
        mood="tradition",
        prompt=(
            "A cottage cheese package at the heart of a warm Latin family breakfast: abuela serving "
            "her grandchildren, colorful traditional kitchen with azulejo tiles, morning light "
            "streaming through windows. The package is central to the family tradition, passed down "
            "with love. Genuine warmth, real family connection. Style: Latin American family "
            "advertising, heritage brand. Lighting: warm golden morning light through windows. "
            "Mood: family tradition, abuela's love, trusted for generations."
        ),
        text_overlay="El sabor de la tradición familiar",
        edit_prompt="Enhance the family warmth and traditional atmosphere",
    ),
    TvorogPrompt(
        language="es",
        category="fresh",
        mood="mercado",
        prompt=(
            "A cottage cheese package displayed among fresh produce at a vibrant morning market: "
            "tropical fruits, fresh vegetables, morning energy all around. Early sunlight creates "
            "beautiful long shadows. The package stands out as premium among the freshness. "
            "Authentic market atmosphere, real life vitality. Style: market freshness, authentic "
            "Latin life. Lighting: bright early morning market light. Mood: fresh every day, "
            "quality you can trust, alive with flavor."
        ),
        text_overlay="Fresco cada día. Calidad que puedes confiar",
        edit_prompt="Enhance the market freshness and morning vitality",
    ),
    TvorogPrompt(
        language="es",
        category="health",
        mood="fitness",
        prompt=(
            "A cottage cheese package in a Latin fitness context: active person, outdoor exercise "
            "environment, healthy lifestyle visible. The package is the smart nutrition choice. "
            "Energetic, aspirational, culturally relevant. Bright, motivating light. Style: Latin "
            "American fitness advertising, active lifestyle. Lighting: bright, energizing outdoor "
            "light. Mood: strong and healthy, smart choice, fuel your passion."
        ),
        text_overlay="Fuerza y salud. Proteína para tu vida activa",
        edit_prompt="Enhance the fitness energy and Latin vitality",
    ),
    TvorogPrompt(
        language="es",
        category="premium",
        mood="quality",
        prompt=(
            "A cottage cheese package presented with premium positioning: elegant table setting, "
            "quality ingredients surrounding it, sophisticated but warm atmosphere. The package "
            "suggests superior quality and careful selection. Style: premium Latin food brand, "
            "quality positioning. Lighting: warm, elegant, sophisticated. Mood: quality without "
            "compromise, for those who appreciate the best."
        ),
        text_overlay="Calidad premium. Para quienes saben elegir",
        edit_prompt="Enhance the premium quality positioning",
    ),
    TvorogPrompt(
        language="es",
        category="kids",
        mood="merienda",
        prompt=(
            "A cottage cheese package as the perfect kids' snack: happy children enjoying cottage "
            "cheese with fruit, mom present and approving. Bright, cheerful kitchen, after-school "
            "energy. The product is fun but nutritious. Style: family snack advertising, mom-approved. "
            "Lighting: bright, happy afternoon light. Mood: kids love it, mom approves it, healthy "
            "and delicious."
        ),
        text_overlay="La merienda perfecta. Nutritivo y delicioso",
        edit_prompt="Enhance the kids' enjoyment and mom's approval",
    ),
    TvorogPrompt(
        language="es",
        category="natural",
        mood="puro",
        prompt=(
            "A cottage cheese package surrounded by pure, natural ingredients: fresh milk, natural "
            "elements, countryside feeling. No artificial anything. The product is positioned as "
            "pure and natural as possible. Clean, honest presentation. Style: natural food "
            "advertising, purity focus. Lighting: soft, natural, honest light. Mood: pure ingredients, "
            "nothing artificial, nature's goodness."
        ),
        text_overlay="100% Natural. Sin conservantes. Puro sabor",
        edit_prompt="Enhance the natural purity and ingredient honesty",
    ),
    TvorogPrompt(
        language="es",
        category="lifestyle",
        mood="desayuno",
        prompt=(
            "A cottage cheese package as part of a complete healthy breakfast: fresh fruit, whole "
            "grains, the cottage cheese as the protein foundation. Beautiful morning table setting, "
            "inviting and appetizing. Bright morning light makes everything look fresh and delicious. "
            "Style: breakfast advertising, healthy start. Lighting: bright, fresh morning light. "
            "Mood: start your day right, complete nutrition, energizing breakfast."
        ),
        text_overlay="El desayuno completo. Empieza bien el día",
        edit_prompt="Enhance the complete breakfast appeal and morning freshness",
    ),
    TvorogPrompt(
        language="es",
        category="recipe",
        mood="versatile",
        prompt=(
            "A cottage cheese package shown with multiple recipe possibilities: savory and sweet "
            "applications visible, demonstrating versatility. Beautiful food styling shows the "
            "product's many uses. Inspiring, encouraging cooking creativity. Style: recipe "
            "inspiration advertising, versatility showcase. Lighting: bright, appetizing food "
            "photography. Mood: endless possibilities, creative cooking, one ingredient many dishes."
        ),
        text_overlay="Mil recetas. Un ingrediente increíble",
        edit_prompt="Enhance the recipe versatility and creative inspiration",
    ),
    TvorogPrompt(
        language="es",
        category="diet",
        mood="ligero",
        prompt=(
            "A cottage cheese package positioned for diet-conscious consumers: light, fresh "
            "presentation, healthy portion visible, nutritional benefits suggested. Not restrictive "
            "but smart and satisfying. Style: light eating advertising, smart choice. Lighting: "
            "bright, clean, light and fresh. Mood: eating light, feeling right, smart nutrition "
            "without sacrifice."
        ),
        text_overlay="Ligero pero satisfactorio. Tu aliado para comer bien",
        edit_prompt="Enhance the light, healthy positioning while keeping it satisfying",
    ),
    TvorogPrompt(
        language="es",
        category="trust",
        mood="confianza",
        prompt=(
            "A cottage cheese package with trust-building elements: quality certifications visible "
            "(suggested, not specific), clean production implied, brand reliability communicated. "
            "Professional, trustworthy presentation. The product you can count on. Style: trust "
            "and quality advertising, brand reliability. Lighting: honest, clear, professional. "
            "Mood: quality you can trust, brand you know, always consistent."
        ),
        text_overlay="Calidad garantizada. Confianza en cada compra",
        edit_prompt="Enhance the trust and quality assurance messaging",
    ),
]


# Combine all prompts
ALL_PROMPTS = PROMPTS_RU + PROMPTS_EN + PROMPTS_ES


def http_get_json(api_base_url: str, path: str, timeout: int = 30) -> dict:
    url = f"{api_base_url}{path}"
    request = urllib.request.Request(url, method="GET")
    with urllib.request.urlopen(request, timeout=timeout) as response:
        return json.loads(response.read().decode("utf-8"))


def http_post_json(api_base_url: str, path: str, payload: dict, timeout: int = 180) -> dict:
    url = f"{api_base_url}{path}"
    body = json.dumps(payload).encode("utf-8")
    request = urllib.request.Request(
        url,
        data=body,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(request, timeout=timeout) as response:
        return json.loads(response.read().decode("utf-8"))


def wait_for_api(api_base_url: str, timeout: int = 120) -> bool:
    print(f"Connecting to API at {api_base_url}...")
    start = time.time()
    while True:
        try:
            health = http_get_json(api_base_url, "/api/health")
            if health.get("data", {}).get("status") == "healthy":
                print("API is healthy!")
                return True
        except (urllib.error.URLError, ConnectionRefusedError):
            pass
        if time.time() - start > timeout:
            print("Timeout waiting for API")
            return False
        time.sleep(2)


def load_reference_images(images_dir: Path) -> list[tuple[str, str]]:
    images = []
    for ext in ["*.jpg", "*.jpeg", "*.png"]:
        for img_path in sorted(images_dir.glob(ext)):
            if img_path.stat().st_size > 1000:
                with open(img_path, "rb") as f:
                    b64 = base64.b64encode(f.read()).decode("ascii")
                    images.append((img_path.name, b64))
    return images


def generate_banner(
    api_base_url: str,
    prompt: TvorogPrompt,
    reference_image_b64: str,
) -> tuple[dict, float]:
    """Generate selling banner with NO preset style."""
    payload = {
        "prompt": prompt.prompt,
        "text": prompt.text_overlay,
        "style": None,  # NO PRESET STYLE
        "language": prompt.language,
        "variants_count": 1,
        "use_segmentation": True,
        "reference_image_base64": reference_image_b64,
        "text_style": {
            "font_size": 72,
            "font_weight": 700,
            "color": [255, 255, 255, 255],
            "stroke_color": [0, 0, 0, 200],
            "stroke_width": 4.0,
            "shadow_offset": [4, 4],
            "shadow_blur": 8.0,
            "shadow_color": [0, 0, 0, 230],
            "alignment": "center",
            "vertical_alignment": "bottom",
            "max_lines": 2,
        },
        "safe_area": {"left": 0.08, "right": 0.08, "top": 0.08, "bottom": 0.15},
    }

    start = time.perf_counter()
    response = http_post_json(api_base_url, "/api/v1/banners/generate-with-text", payload)
    elapsed = time.perf_counter() - start

    return response, elapsed


def edit_banner(api_base_url: str, banner_id: str, edit_prompt: str) -> tuple[dict, float]:
    payload = {
        "banner_id": banner_id,
        "prompt": edit_prompt,
        "model": "qwen_edit",
    }

    start = time.perf_counter()
    response = http_post_json(api_base_url, "/api/v1/banners/edit", payload)
    elapsed = time.perf_counter() - start

    return response, elapsed


def main():
    api_base_url = os.environ.get("API_BASE_URL", "http://localhost:8000")
    images_dir = Path(__file__).parent / "tvorog"
    output_dir = Path(__file__).parent.parent / "tvorog_banners_output"
    output_dir.mkdir(exist_ok=True)

    print("=" * 80)
    print("TVOROG BANNER GENERATOR - SELLING EDITION (30 banners)")
    print("Professional selling prompts | NO preset styles")
    print("=" * 80)
    print(f"API: {api_base_url}")
    print(f"Images: {images_dir}")
    print()

    if not wait_for_api(api_base_url):
        return

    reference_images = load_reference_images(images_dir)
    if not reference_images:
        print("ERROR: No product images found")
        return

    print(f"Loaded {len(reference_images)} product images")
    print()

    results = []
    total_gen_time = 0
    total_edit_time = 0

    for i, prompt in enumerate(ALL_PROMPTS, 1):
        ref_name, ref_b64 = reference_images[(i - 1) % len(reference_images)]

        print(f"[{i:02d}/30] {prompt.language.upper()} | {prompt.category} | {prompt.mood}")
        print(f'         "{prompt.text_overlay}"')

        try:
            gen_response, gen_time = generate_banner(api_base_url, prompt, ref_b64)
            total_gen_time += gen_time

            if "data" not in gen_response or "banners" not in gen_response["data"]:
                print(f"         GEN ERROR: {gen_response}")
                results.append({"index": i, "error": str(gen_response)})
                print()
                continue

            banner = gen_response["data"]["banners"][0]
            banner_id = banner["id"]
            print(f"         GEN: {banner['image_url']} ({gen_time:.1f}s)")

            result = {
                "index": i,
                "language": prompt.language,
                "category": prompt.category,
                "mood": prompt.mood,
                "text_overlay": prompt.text_overlay,
                "product_image": ref_name,
                "generated_id": banner_id,
                "generated_url": banner["image_url"],
                "generation_time": gen_time,
            }

            if prompt.edit_prompt:
                try:
                    edit_response, edit_time = edit_banner(api_base_url, banner_id, prompt.edit_prompt)
                    total_edit_time += edit_time

                    if "data" in edit_response and "id" in edit_response["data"]:
                        edited = edit_response["data"]
                        print(f"         EDIT: {edited['image_url']} ({edit_time:.1f}s)")
                        result["edited_id"] = edited["id"]
                        result["edited_url"] = edited["image_url"]
                        result["edit_time"] = edit_time
                    else:
                        print(f"         EDIT ERR: {edit_response}")
                        result["edit_error"] = str(edit_response)

                except Exception as e:
                    print(f"         EDIT ERR: {e}")
                    result["edit_error"] = str(e)

            results.append(result)

        except Exception as e:
            print(f"         ERROR: {e}")
            results.append({"index": i, "error": str(e)})

        print()

    results_file = output_dir / f"results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    with open(results_file, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)

    print("=" * 80)
    print("COMPLETE")
    print("=" * 80)
    successful_gen = sum(1 for r in results if "generated_id" in r)
    successful_edit = sum(1 for r in results if "edited_id" in r)
    print(f"Generated: {successful_gen}/30 | Edited: {successful_edit}/30")
    print(f"Gen time: {total_gen_time:.1f}s | Edit time: {total_edit_time:.1f}s")
    print(f"Results: {results_file}")

    for lang in ["ru", "en", "es"]:
        lang_results = [r for r in results if r.get("language") == lang and "generated_id" in r]
        print(f"\n{lang.upper()}: {len(lang_results)}/10")
        for r in lang_results:
            e = " +edit" if "edited_id" in r else ""
            print(f"  [{r['category']}] {r['text_overlay']}{e}")


if __name__ == "__main__":
    main()
