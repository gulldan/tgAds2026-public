#!/usr/bin/env python3
"""Viral Provocative Ads Generator V2: 30 Edgy Advertising Prompts.

ВАЖНО:
- style=None — стиль НЕ передаётся, всё описание в промпте
- text_style=None — шрифт выбирается РАНДОМНО из 27 рекламных шрифтов
- reference_image_base64 — ОБЯЗАТЕЛЬНО передаётся картинка товара

Стиль: Провокация, постирония, мемы, TikTok/Instagram/Telegram тренды 2024-2026.
Цель: Вызвать эмоцию, желание, обсуждение. Черный и белый PR.

Запуск:
  cd /mnt/data/tgAds/backend
  API_BASE_URL=http://localhost:8000 uv run python scripts/generate_viral_ads_v2.py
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
API_BASE = os.environ.get("API_BASE_URL", "http://localhost:8000")
IMAGES_DIR = Path(__file__).parent.parent / "product_images"


@dataclass
class ViralPrompt:
    """Viral advertising prompt with product reference."""

    language: Language
    category: str
    product_image: str  # Filename in product_images/
    prompt: str  # Full visual description with camera, lighting, grade
    text_overlay: str  # Provocative text


def load_image_base64(filename: str) -> str:
    """Load and encode product image."""
    path = IMAGES_DIR / filename
    if not path.exists():
        raise FileNotFoundError(f"Product image not found: {path}")
    with open(path, "rb") as f:
        return base64.b64encode(f.read()).decode("utf-8")


# ============================================================================
# 30 VIRAL PROMPTS — Полное описание визуала в промпте
# ============================================================================

PROMPTS: list[ViralPrompt] = [
    # === RUSSIAN (10) ===
    ViralPrompt(
        language="ru",
        category="meme",
        product_image="smartphone.jpg",
        prompt=(
            "A person with a frozen smile sits in a burning room surrounded by chaos and flames, "
            "calmly holding a premium smartphone. Dramatic lighting from the fire creates hellish shadows. "
            "Smoke billows toward the ceiling. The person looks completely unbothered. "
            "Camera: 35mm wide angle, eye level. Lighting: warm orange fire glow mixed with cool shadows. "
            "Color grade: high contrast, saturated oranges and deep blacks. "
            "Texture: cinematic film grain, atmospheric haze from smoke. "
            "Style: 'this is fine' meme energy, apocalyptic advertising, dark humor."
        ),
        text_overlay="Всё по плану",
    ),
    ViralPrompt(
        language="ru",
        category="flex",
        product_image="watch.jpg",
        prompt=(
            "A luxury watch resting on a stack of cash inside a golden toilet bowl. "
            "The bathroom is minimalist white marble with gold fixtures. "
            "Single dramatic spotlight from above creates harsh shadows. "
            "Camera: top-down 45 degree angle, shallow depth of field on the watch. "
            "Lighting: one hard key light, dark shadows, specular highlights on gold. "
            "Color grade: cool whites with warm gold accents, high contrast. "
            "Texture: smooth marble, crisp metal reflections. "
            "Style: absurd luxury, ironic flex culture, Instagram wealth parody."
        ),
        text_overlay="Скромность — удел нищих",
    ),
    ViralPrompt(
        language="ru",
        category="dark_humor",
        product_image="headphones.jpg",
        prompt=(
            "A skeleton wearing a hoodie sits on a couch, staring at a glowing smartphone screen. "
            "Premium wireless headphones on its skull. Empty chip bags and energy drink cans surround it. "
            "The phone's blue light is the only illumination in the dark room. "
            "Camera: medium shot, slightly low angle. Lighting: harsh blue screen glow, deep shadows. "
            "Color grade: desaturated except for blue phone light, crushed blacks. "
            "Texture: dusty surfaces, cobwebs in corners, gritty atmosphere. "
            "Style: doom scrolling visualization, digital death, chronically online aesthetic."
        ),
        text_overlay="Листаю дальше. Сон подождёт",
    ),
    ViralPrompt(
        language="ru",
        category="fomo",
        product_image="laptop.jpg",
        prompt=(
            "A rocket made of cryptocurrency symbols blasts off from a Soviet-era apartment building roof. "
            "An open laptop showing trading charts sits on the rooftop. "
            "Elderly women on benches below look up in amazement. "
            "Camera: wide angle from below, dramatic perspective. "
            "Lighting: rocket exhaust glow, city lights, dramatic dusk sky. "
            "Color grade: contrast between warm rocket flames and cold urban tones. "
            "Texture: brutalist concrete, digital holographic rocket trail. "
            "Style: post-Soviet meets Web3, absurdist crypto culture, to-the-moon energy."
        ),
        text_overlay="Пока ты думал — они уже на Луне",
    ),
    ViralPrompt(
        language="ru",
        category="provocative",
        product_image="coffee.jpg",
        prompt=(
            "An office chair with wheels rolling by itself toward an open window of a skyscraper. "
            "A premium coffee cup sits on the empty desk. Papers fly in the wind. "
            "Golden sunset light floods through floor-to-ceiling windows. "
            "Camera: wide establishing shot, cinematic framing. "
            "Lighting: dramatic golden hour backlighting, long shadows. "
            "Color grade: warm amber tones, silhouetted chair against bright window. "
            "Texture: sleek corporate glass and metal, floating papers. "
            "Style: quiet quitting visualization, corporate horror, freedom calling."
        ),
        text_overlay="Работа не волк. Волк — ты",
    ),
    ViralPrompt(
        language="ru",
        category="irony",
        product_image="cosmetics.jpg",
        prompt=(
            "A giant red flag literally planted in a birthday cake, candles burning around it. "
            "Luxury cosmetics products scattered on the party table. "
            "Confetti frozen in mid-air. Guests in background with forced smiles. "
            "Camera: close-up on cake, shallow depth of field. "
            "Lighting: colorful party lights, warm ambient glow. "
            "Color grade: oversaturated festive colors, the red flag pops intensely. "
            "Texture: creamy frosting, glossy cosmetic packaging, sparkly confetti. "
            "Style: millennial therapy speak visualization, red flag parade, toxic celebration."
        ),
        text_overlay="Это не баг. Это твоя личность",
    ),
    ViralPrompt(
        language="ru",
        category="dark_humor",
        product_image="energy_drink.jpg",
        prompt=(
            "A person asleep face-down on a laptop keyboard, key imprints on their face. "
            "Three empty coffee cups and energy drink cans surround them. "
            "Screen shows 47 open browser tabs. Motivational poster reads 'Hustle Harder'. "
            "Camera: slightly overhead angle, intimate framing. "
            "Lighting: harsh laptop screen glow, morning light through blinds. "
            "Color grade: sickly blue-white from screen, warm sunrise contrast. "
            "Texture: keyboard texture imprints, condensation on cans, tired skin. "
            "Style: burnout aesthetic, grindset parody, sigma male irony."
        ),
        text_overlay="Отдых — для тех, кто не хочет Lambo",
    ),
    ViralPrompt(
        language="ru",
        category="provocative",
        product_image="sunglasses.jpg",
        prompt=(
            "A person in an expensive suit stands in front of a rented Lamborghini with clip-on microphone, "
            "filming themselves for social media. Reflection in car shows a public bus behind them. "
            "Designer sunglasses prominently displayed. "
            "Camera: medium shot showing both subject and reflection. "
            "Lighting: bright sunny day, harsh shadows, glamorous. "
            "Color grade: Instagram-perfect saturation, warm sunny tones. "
            "Texture: glossy car paint, crisp suit fabric, obvious product placement. "
            "Style: info-gypsy parody, fake-it-till-you-make-it, Instagram coach satire."
        ),
        text_overlay="Как заработать миллион? Продай курс за 100к",
    ),
    ViralPrompt(
        language="ru",
        category="meme",
        product_image="sneakers.jpg",
        prompt=(
            "A gray featureless NPC character stands in an infinite queue of identical NPCs, "
            "all staring at identical smartphones. Rain falls. Neon store signs reflect in puddles. "
            "The featured sneakers glow unnaturally on the main NPC's feet. "
            "Camera: wide shot showing queue depth, atmospheric perspective. "
            "Lighting: neon signs, rainy reflections, moody urban night. "
            "Color grade: desaturated grays with neon color pops, cyberpunk palette. "
            "Texture: wet surfaces, digital glitch effects on NPCs, rain streaks. "
            "Style: NPC meme visualization, dystopian consumerism, you're-not-special energy."
        ),
        text_overlay="Ты особенный. Как и все остальные",
    ),
    ViralPrompt(
        language="ru",
        category="irony",
        product_image="perfume.jpg",
        prompt=(
            "A Soviet-era empty grocery store with bare shelves, but a single luxury perfume bottle "
            "sits spotlit on one shelf like a sacred artifact. A shop worker in blue smock stares reverently. "
            "Long queue shadows visible outside the frosted window. "
            "Camera: centered composition, perfume as focal point. "
            "Lighting: divine spotlight on perfume, dim fluorescent tubes elsewhere. "
            "Color grade: faded Soviet-era colors with golden perfume highlight. "
            "Texture: dusty shelves, vintage glass bottle, worn linoleum floor. "
            "Style: Soviet aesthetic meets luxury branding, deficit nostalgia, Apple minimalism parody."
        ),
        text_overlay="Дефицит вернулся. Но теперь в кредит",
    ),
    # === ENGLISH (10) ===
    ViralPrompt(
        language="en",
        category="meme",
        product_image="laptop.jpg",
        prompt=(
            "A modern office worker in a suit sits at a desk, but their shadow on the wall "
            "is a Roman centurion with helmet and spear. Multiple monitors show spreadsheets, "
            "the shadow shows battle maps. Laptop prominently on desk. "
            "Camera: profile shot capturing both person and dramatic shadow. "
            "Lighting: strong side light to create defined shadow, studio quality. "
            "Color grade: corporate cool tones, shadow slightly warmer. "
            "Texture: clean corporate surfaces, dramatic shadow edges. "
            "Style: Roman Empire meme, corporate warrior duality, historical delusion."
        ),
        text_overlay="Average day. Average thoughts of conquest",
    ),
    ViralPrompt(
        language="en",
        category="irony",
        product_image="sunglasses.jpg",
        prompt=(
            "A person wearing comically thick rose-tinted glasses stares at a dumpster fire "
            "but a thought bubble shows a cozy cabin fireplace. The glasses are designer brand. "
            "Harsh urban streetlight vs warm imaginary glow. "
            "Camera: split composition showing reality and delusion. "
            "Lighting: cold harsh streetlight on reality, warm golden imaginary. "
            "Color grade: stark contrast between gray reality and warm fantasy. "
            "Texture: grimy urban setting, glossy rose lenses, soft fantasy edges. "
            "Style: delulu-is-the-solulu visualization, cope maximalism, manifesting gone wrong."
        ),
        text_overlay="Delusion is a lifestyle",
    ),
    ViralPrompt(
        language="en",
        category="flex",
        product_image="bag.jpg",
        prompt=(
            "A beige cashmere sweater draped over antique mahogany chair, beside it a first-edition book "
            "and fine bone china teacup. A luxury leather bag sits perfectly placed. No visible logos. "
            "Dust particles float in soft window light from a private library. "
            "Camera: still life composition, shallow depth of field. "
            "Lighting: soft diffused window light, gentle shadows. "
            "Color grade: warm muted tones, creamy highlights, old money palette. "
            "Texture: cashmere softness, aged leather patina, fine china delicacy. "
            "Style: quiet luxury, stealth wealth, old money energy, if-you-know-you-know."
        ),
        text_overlay="Loud logos? Couldn't be me",
    ),
    ViralPrompt(
        language="en",
        category="dark_humor",
        product_image="sneakers2.jpg",
        prompt=(
            "A happy meal box grown to coffin size, a smiling person climbing inside wearing fresh sneakers. "
            "Corporate mascot waves goodbye. Fast food restaurant at night, fluorescent lights flickering. "
            "Other customers in queue don't notice. "
            "Camera: wide shot of surreal scene, horror movie framing. "
            "Lighting: harsh flickering fluorescent, sickly green cast. "
            "Color grade: fast food yellow-red palette, unsettling contrast. "
            "Texture: glossy cardboard, plastic seats, waxy corporate mascot. "
            "Style: consumerism body horror, brand loyalty to death, late capitalism absurdism."
        ),
        text_overlay="Customer for life. Literally",
    ),
    ViralPrompt(
        language="en",
        category="meme",
        product_image="headphones.jpg",
        prompt=(
            "A person walks through a mundane grocery store in cinematic slow motion, "
            "wind machine blowing their hair, personal spotlight following them. "
            "Premium headphones on, everyone else frozen in grayscale. Shopping cart glows golden. "
            "Camera: tracking shot, dramatic low angle. "
            "Lighting: golden spotlight on main character, flat gray on NPCs. "
            "Color grade: vibrant protagonist, desaturated background. "
            "Texture: lens flare, motion blur on hair, frozen background figures. "
            "Style: main character syndrome, protagonist delusion, NPC-free zone."
        ),
        text_overlay="Side characters stay to the side",
    ),
    ViralPrompt(
        language="en",
        category="irony",
        product_image="smartphone.jpg",
        prompt=(
            "A pale hand reaches desperately out of a pile of glowing screens and devices, "
            "trying to touch a single blade of grass that's just out of reach. "
            "The grass glows ethereally. Cables wrap around the arm like vines. Smartphone in hand. "
            "Camera: close-up on hand reaching, dramatic angle. "
            "Lighting: harsh device glow, ethereal grass light, dark surroundings. "
            "Color grade: blue screen light versus green grass glow, high contrast. "
            "Texture: tangled cables, desperate skin, luminous grass. "
            "Style: touch grass desperation, chronically online escape attempt, digital addiction."
        ),
        text_overlay="Grass is overrated anyway",
    ),
    ViralPrompt(
        language="en",
        category="provocative",
        product_image="watch.jpg",
        prompt=(
            "A museum display case containing ordinary items labeled as 'MAJOR ICK': "
            "house keys, a water bottle, a normal jacket. Velvet ropes and spotlights treat them "
            "like precious artifacts. A luxury watch displayed ironically as 'NOT AN ICK'. "
            "Camera: museum photography style, dramatic angles. "
            "Lighting: precise museum spotlights, dark background. "
            "Color grade: clean gallery whites, rich object colors. "
            "Texture: glass case reflections, velvet rope texture, museum labels. "
            "Style: dating culture museum, ick archaeology, red flag exhibition."
        ),
        text_overlay="Your existence is giving ick",
    ),
    ViralPrompt(
        language="en",
        category="irony",
        product_image="bag.jpg",
        prompt=(
            "A corporate boardroom where chairs are thrones, the table is a battlefield map. "
            "A woman in power suit stands with foot on table, pointing forward like a general. "
            "Other executives cower. Her designer bag on the throne. Lightning outside. "
            "Camera: dramatic low angle, epic scale. "
            "Lighting: stormy window light, dramatic shadows, power lighting. "
            "Color grade: dark corporate with lightning highlights, powerful contrast. "
            "Texture: rich fabrics, polished surfaces, storm clouds. "
            "Style: girlboss empire, gaslight gatekeep visualization, corporate conquest."
        ),
        text_overlay="Gaslight. Gatekeep. Girlboss",
    ),
    ViralPrompt(
        language="en",
        category="meme",
        product_image="energy_drink.jpg",
        prompt=(
            "A human brain floating in a jar filled with energy drink instead of formaldehyde. "
            "Gaming RGB lights surround it, phone screens showing TikTok reflected in glass. "
            "The brain wears a tiny party hat. Neon vapor mist swirls around. "
            "Camera: product shot style, centered composition. "
            "Lighting: RGB color cycling, neon pink and blue. "
            "Color grade: hypersaturated neon, glowing highlights. "
            "Texture: liquid distortion, glass reflections, vapor effects. "
            "Style: brain rot visualization, dopamine pickle, skibidi toilet intellectual."
        ),
        text_overlay="Brain rot is not a bug. It's a feature",
    ),
    ViralPrompt(
        language="en",
        category="dark_humor",
        product_image="laptop.jpg",
        prompt=(
            "A graveyard where all tombstones are shaped like LinkedIn profile pictures, "
            "each with a motivational quote as epitaph. One grave has a laptop placed on it "
            "like flowers, still showing Slack notifications. Sunrise through fog. "
            "Camera: wide establishing shot, haunting atmosphere. "
            "Lighting: misty sunrise, phone screens glowing from underground. "
            "Color grade: cold morning tones, ghostly blue glows. "
            "Texture: weathered stone, dewy grass, ethereal fog. "
            "Style: sigma grindset afterlife, hustle culture cemetery, work until death."
        ),
        text_overlay="He died doing what he loved: Answering Slack at 3am",
    ),
    # === SPANISH (10) ===
    ViralPrompt(
        language="es",
        category="meme",
        product_image="sneakers.jpg",
        prompt=(
            "A flip-flop (chancla) flying in slow motion through a traditional Latin kitchen, "
            "leaving a fire trail like a missile. A grandmother in the background with perfect "
            "pitcher throwing pose. Fresh sneakers on a kid running away visible at frame edge. "
            "Camera: action freeze frame, motion blur on chancla. "
            "Lighting: warm kitchen light, dramatic fire trail glow. "
            "Color grade: warm domestic tones, fire orange highlights. "
            "Texture: worn leather chancla, cozy kitchen details, motion effects. "
            "Style: chancla missile meme, Latina discipline epic, mom never misses."
        ),
        text_overlay="La chancla no perdona",
    ),
    ViralPrompt(
        language="es",
        category="provocative",
        product_image="pizza.jpg",
        prompt=(
            "A woman crying dramatically in the rain wearing an evening gown, "
            "but she's standing in front of an open refrigerator at 3am eating cold pizza. "
            "Dramatic telenovela makeup running. Fridge light as spotlight. "
            "Camera: medium shot, telenovela framing. "
            "Lighting: refrigerator glow as key light, dark kitchen background. "
            "Color grade: dramatic contrast, cold fridge light, smeared makeup colors. "
            "Texture: wet hair, running mascara, cold pizza texture. "
            "Style: telenovela meets midnight snack, domestic drama, diet revenge."
        ),
        text_overlay="La dieta empieza el lunes. Otra vez",
    ),
    ViralPrompt(
        language="es",
        category="flex",
        product_image="headphones.jpg",
        prompt=(
            "An apocalyptic perreo party on a mega yacht, champagne bottles exploding, "
            "LED lights everywhere. Full moon behind creates silhouettes. Calm sea contrasts chaos. "
            "Premium wireless headphones on the DJ. Drones with lights in the sky. "
            "Camera: wide epic shot capturing yacht scale. "
            "Lighting: party LED colors, moonlight rim, champagne spray highlights. "
            "Color grade: saturated party colors, tropical night palette. "
            "Texture: champagne spray, LED reflections on water, luxury yacht details. "
            "Style: reggaetonero millionaire, Bad Bunny energy, from the streets to the yacht."
        ),
        text_overlay="De chambear a champagne",
    ),
    ViralPrompt(
        language="es",
        category="irony",
        product_image="coffee.jpg",
        prompt=(
            "An empty chair at a full family dinner table loaded with abundant food. "
            "Everyone stares at the empty seat with disappointment. Grandmother arms crossed. "
            "A single coffee cup sits untouched at the empty place. Steam rises. "
            "Camera: the empty chair POV, facing disappointed family. "
            "Lighting: warm family dinner lighting, dramatic on empty seat. "
            "Color grade: warm domestic tones, guilt-inducing atmosphere. "
            "Texture: abundant food textures, worn family table, steam from dishes. "
            "Style: Latino family guilt trip visualization, abuela remembers, FOMO familiar."
        ),
        text_overlay="La abuela se acordará. Siempre se acuerda",
    ),
    ViralPrompt(
        language="es",
        category="fomo",
        product_image="smartphone.jpg",
        prompt=(
            "An uncle at a family gathering showing crypto charts on his phone to confused relatives. "
            "His t-shirt says 'HODL'. Cousins escape discretely in background. "
            "Birthday cake ignored on table. Phone flashlight on his face. "
            "Camera: family gathering snapshot style. "
            "Lighting: phone screen glow, party ambient light. "
            "Color grade: warm family tones, harsh phone light on face. "
            "Texture: rumpled HODL shirt, birthday decorations, smartphone screen. "
            "Style: crypto-tío invasion, shitcoins at Christmas, unsolicited advice energy."
        ),
        text_overlay="Mi tío sabe cuándo es el pump. Nunca el dump",
    ),
    ViralPrompt(
        language="es",
        category="irony",
        product_image="laptop.jpg",
        prompt=(
            "An executive in a full suit sleeping peacefully in an office hammock "
            "while success graphs rise on screens behind him. Ceiling fan turns slowly. "
            "Laptop closed with sticky note 'Vuelvo en 2 horas'. Golden afternoon light. "
            "Camera: peaceful wide shot, siesta composition. "
            "Lighting: warm golden afternoon through blinds, soft shadows. "
            "Color grade: warm Mediterranean tones, relaxed atmosphere. "
            "Texture: crisp suit fabric, woven hammock, gentle light beams. "
            "Style: siesta capitalism, Mediterranean productivity, anti-grindset."
        ),
        text_overlay="Mi siesta genera más que tu grindset",
    ),
    ViralPrompt(
        language="es",
        category="provocative",
        product_image="cream.jpg",
        prompt=(
            "A hot sauce bottle on an improvised altar with candles, flowers, and photos "
            "of people crying while eating. Dramatic smoke rises. Divine light beam from above. "
            "Religious altar aesthetic but for spicy food. Face cream jar as offering. "
            "Camera: devotional still life, sacred framing. "
            "Lighting: candle glow, dramatic beam from above. "
            "Color grade: warm altar tones, heavenly highlights. "
            "Texture: dripping candle wax, flower petals, smoke wisps. "
            "Style: spice worship, culinary masochism, Mexican food religion."
        ),
        text_overlay="No pica. Solo hace llorar a los débiles",
    ),
    ViralPrompt(
        language="es",
        category="meme",
        product_image="sunglasses.jpg",
        prompt=(
            "A Latina mother with eyes glowing like laser scanners, seeing through her child's lies. "
            "X-ray vision reveals hidden phone in pocket. Kitchen background with chancla ready. "
            "Designer sunglasses pushed up on her forehead. Interrogation lighting. "
            "Camera: close-up on glowing eyes, dramatic angle. "
            "Lighting: x-ray scan effect, interrogation spotlight. "
            "Color grade: warm kitchen with sci-fi scan overlay. "
            "Texture: determined expression, holographic scan lines. "
            "Style: maternal lie detector, FBI de mamá, she already knew."
        ),
        text_overlay="¿Me vas a mentir? ¿A mí? ¿Tu madre?",
    ),
    ViralPrompt(
        language="es",
        category="irony",
        product_image="watch.jpg",
        prompt=(
            "A Dalí-style melting clock draped over a family dinner table covered in empty "
            "coffee cups and dirty plates. Family still talking, some asleep but still seated. "
            "Light changes from afternoon to night to dawn. Calendar shows multiple days crossed. "
            "Luxury watch among melting clocks as the only solid timepiece. "
            "Camera: surreal wide composition. "
            "Lighting: time-lapse lighting changes, impossible mixed times. "
            "Color grade: surreal warm tones, time distortion effects. "
            "Texture: melting clock surfaces, coffee rings, tired faces. "
            "Style: sobremesa surrealista, Latino time concept, 'ya me voy' lies."
        ),
        text_overlay="'Ya me voy' y otras mentiras que digo",
    ),
    ViralPrompt(
        language="es",
        category="dark_humor",
        product_image="cosmetics.jpg",
        prompt=(
            "A simple plate of rice with fried egg photographed like a 5-star restaurant dish: "
            "elegant plating, cilantro garnish, professional lighting. Hands with perfect manicure "
            "hold silver cutlery over plastic table. Humble kitchen blurred in background. "
            "Luxury cosmetics visible in corner for the 'aesthetic'. "
            "Camera: overhead food photography, professional angles. "
            "Lighting: studio-quality food lighting, beauty dish. "
            "Color grade: Instagram food filter perfection, warm highlights. "
            "Texture: perfect egg yolk, garnish details, plastic table contrast. "
            "Style: struggle plate gourmet, humble flex, poverty aesthetic."
        ),
        text_overlay="Cenando en casa. La casa tiene 2 estrellas Michelin",
    ),
]


def generate_banner(prompt: ViralPrompt) -> dict | None:
    """Generate a single banner via API with reference image."""
    # Load product image
    try:
        reference_b64 = load_image_base64(prompt.product_image)
    except FileNotFoundError as e:
        print(f"  ❌ {e}")
        return None

    payload = {
        "prompt": prompt.prompt,
        "text": prompt.text_overlay,
        "style": None,  # НЕ ПЕРЕДАЁМ СТИЛЬ — всё в промпте
        "language": prompt.language,
        "variants_count": 1,
        "width": 1920,
        "height": 1080,
        "reference_image_base64": reference_b64,  # ОБЯЗАТЕЛЬНО КАРТИНКА ТОВАРА
        "text_style": None,  # НЕ ПЕРЕДАЁМ — рандомный рекламный шрифт
        "use_segmentation": True,
    }

    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        f"{API_BASE}/api/v1/banners/generate-with-text",
        data=data,
        headers={"Content-Type": "application/json"},
        method="POST",
    )

    try:
        with urllib.request.urlopen(req, timeout=300) as resp:
            result = json.loads(resp.read().decode("utf-8"))
            return result.get("data", {})
    except urllib.error.HTTPError as e:
        print(f"  ❌ HTTP {e.code}: {e.read().decode('utf-8', errors='ignore')[:200]}")
        return None
    except urllib.error.URLError as e:
        print(f"  ❌ Connection error: {e.reason}")
        return None
    except Exception as e:
        print(f"  ❌ Unexpected error: {e}")
        return None


def run_generation():
    """Run the full generation pipeline."""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_dir = Path(f"test_results/viral_ads_v2_{timestamp}")
    output_dir.mkdir(parents=True, exist_ok=True)

    print("=" * 70)
    print("🔥 VIRAL ADS GENERATOR V2 — 30 Provocative Prompts")
    print("=" * 70)
    print(f"API: {API_BASE}")
    print(f"Images dir: {IMAGES_DIR}")
    print(f"Output: {output_dir}")
    print()
    print("ВАЖНО:")
    print("  • style=None — стиль НЕ передаётся, всё в промпте")
    print("  • text_style=None — рандомный шрифт из 27 рекламных")
    print("  • reference_image — ОБЯЗАТЕЛЬНО картинка товара")
    print("=" * 70)

    results = []

    for i, prompt in enumerate(PROMPTS, 1):
        lang_emoji = {"ru": "🇷🇺", "en": "🇺🇸", "es": "🇪🇸"}[prompt.language]
        print(f"\n[{i:02d}/30] {lang_emoji} {prompt.category.upper()}")
        print(f"  Product: {prompt.product_image}")
        print(f"  Text: {prompt.text_overlay}")

        start = time.time()
        result = generate_banner(prompt)
        elapsed = time.time() - start

        if result and result.get("banners"):
            banner = result["banners"][0]
            print(f"  ✅ Generated in {elapsed:.1f}s")
            print(f"  📎 {banner.get('image_url', 'N/A')}")
            results.append(
                {
                    "index": i,
                    "language": prompt.language,
                    "category": prompt.category,
                    "product_image": prompt.product_image,
                    "text_overlay": prompt.text_overlay,
                    "image_url": banner.get("image_url"),
                    "id": banner.get("id"),
                    "generation_time": elapsed,
                }
            )
        else:
            print(f"  ❌ Failed after {elapsed:.1f}s")
            results.append(
                {
                    "index": i,
                    "language": prompt.language,
                    "category": prompt.category,
                    "product_image": prompt.product_image,
                    "text_overlay": prompt.text_overlay,
                    "error": True,
                    "generation_time": elapsed,
                }
            )

    # Save results
    results_file = output_dir / "results.json"
    with open(results_file, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)

    # Summary
    successful = len([r for r in results if not r.get("error")])
    print("\n" + "=" * 70)
    print(f"✅ DONE: {successful}/30 banners generated")
    print(f"📁 Results: {results_file}")
    print("=" * 70)

    return results


if __name__ == "__main__":
    run_generation()
