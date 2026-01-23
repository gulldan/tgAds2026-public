#!/usr/bin/env python3
"""Viral Provocative Ads Generator: 30 Edgy Advertising Prompts.

Стиль: Провокация, постирония, мемы, TikTok/Instagram/Telegram тренды.
Цель: Вызвать эмоцию, желание, обсуждение. Черный и белый PR.

Структура:
- 10 русских промптов
- 10 английских промптов
- 10 испанских промптов

Каждый промпт включает:
- Визуальный промпт для FLUX.2 Klein (novelist-style)
- Текст-оверлей (провокационный, мемный)
- Опциональную reference картинку продукта

Запуск:
  API_BASE_URL=http://localhost:8000 uv run python scripts/generate_viral_ads_30.py

  # С reference картинкой:
  API_BASE_URL=http://localhost:8000 REFERENCE_IMAGE=./product.jpg uv run python scripts/generate_viral_ads_30.py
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
REFERENCE_IMAGE_PATH = os.environ.get("REFERENCE_IMAGE", None)


@dataclass
class ViralPrompt:
    """Viral advertising prompt with maximum emotional impact."""

    language: Language
    category: str  # meme, provocative, dark_humor, irony, flex, fomo, shock
    prompt: str  # Visual description for FLUX.2 Klein
    text_overlay: str  # Provocative text for banner
    style: str | None = None  # Optional style hint


def load_reference_image() -> str | None:
    """Load and encode reference image if provided."""
    if not REFERENCE_IMAGE_PATH:
        return None
    path = Path(REFERENCE_IMAGE_PATH)
    if not path.exists():
        print(f"Warning: Reference image not found: {path}")
        return None
    with open(path, "rb") as f:
        return base64.b64encode(f.read()).decode("utf-8")


# ============================================================================
# RUSSIAN PROMPTS (10) - Постирония, мемы, провокация
# ============================================================================

PROMPTS_RU: list[ViralPrompt] = [
    # 1. Токсичный позитив / TikTok brain rot
    ViralPrompt(
        language="ru",
        category="irony",
        prompt=(
            "Человек с застывшей улыбкой сидит в горящей комнате, вокруг хаос и огонь, "
            "но он спокойно держит чашку кофе с надписью 'всё норм'. Драматичное освещение "
            "от пламени создает адские тени на стенах. Дым клубится к потолку. "
            "Стиль: мем 'this is fine', кинематографичный апокалипсис. Настроение: "
            "отрицание реальности, токсичный оптимизм, генерация Z."
        ),
        text_overlay="Всё по плану 🔥",
        style="bold",
    ),
    # 2. Flex culture / Новые богатые
    ViralPrompt(
        language="ru",
        category="flex",
        prompt=(
            "Золотой унитаз в минималистичной белой ванной, на бачке небрежно лежит "
            "стопка наличных и AirPods Pro. Роскошный мрамор на полу отражает "
            "точечный свет сверху. Полотенце от Hermès на крючке. "
            "Стиль: Instagram flex, дорого-богато ирония. Абсурдная роскошь. "
            "Настроение: 'деньги не пахнут', показушность на максимум."
        ),
        text_overlay="Скромность — удел бедных",
        style="bold",
    ),
    # 3. Doom scrolling / Digital addiction
    ViralPrompt(
        language="ru",
        category="dark_humor",
        prompt=(
            "Скелет в худи сидит на диване, уставившись в светящийся экран смартфона. "
            "Вокруг гора пустых пачек от чипсов и энергетиков. Синий свет от экрана — "
            "единственный источник освещения в темной комнате. Паутина в углах. "
            "Часы на стене показывают 4:37. Стиль: мрачный мем, цифровая смерть. "
            "Настроение: doom scrolling до конца, 'ещё пять минуточек'."
        ),
        text_overlay="Листаю дальше. Сон для слабых",
        style="tech",
    ),
    # 4. FOMO инвестиции / Крипто-хайп
    ViralPrompt(
        language="ru",
        category="fomo",
        prompt=(
            "Ракета из биткоинов взлетает с крыши панельной хрущёвки, оставляя "
            "огненный след в ночном небе. Бабушки на лавочке внизу смотрят вверх "
            "с открытыми ртами. Контраст советской архитектуры и футуристического "
            "крипто-символа. Драматичное освещение от ракетного пламени. "
            "Стиль: постсоветский сюрреализм meets web3. Настроение: to the moon."
        ),
        text_overlay="Пока ты думал — они уже на Луне",
        style="tech",
    ),
    # 5. Anti-work / Тихое увольнение
    ViralPrompt(
        language="ru",
        category="provocative",
        prompt=(
            "Офисное кресло на колёсиках катится само по коридору к открытому окну "
            "небоскрёба, за которым закат. Пустые кабинки вокруг, мониторы горят "
            "заставками. Бумаги разлетаются от сквозняка. Кинематографичный свет "
            "заката заливает пространство золотом. Стиль: корпоративный horror. "
            "Настроение: quiet quitting, свобода через окно."
        ),
        text_overlay="Работа не волк. Волк — ты",
        style="corporate",
    ),
    # 6. Обесценивание / Therapist speak
    ViralPrompt(
        language="ru",
        category="irony",
        prompt=(
            "Огромный красный флаг буквально воткнут в торт на дне рождения, "
            "свечи горят вокруг него. Конфетти и серпантин в воздухе. "
            "Гости на заднем плане размыты, но видны их напряжённые улыбки. "
            "Праздничное освещение с цветными гирляндами. Стиль: millennial therapy "
            "speak визуализация. Настроение: red flag parade, токсичный праздник."
        ),
        text_overlay="Это не баг. Это твоя личность ❤️",
        style="vibrant",
    ),
    # 7. Hustle culture пародия
    ViralPrompt(
        language="ru",
        category="dark_humor",
        prompt=(
            "Человек спит на клавиатуре ноутбука, экран показывает 47 открытых вкладок. "
            "Рядом три пустых стакана от кофе и энергетик. На лице отпечатались клавиши. "
            "Утренний свет пробивается сквозь жалюзи. На стене мотивационный постер "
            "'Hustle harder'. Стиль: corporate burnout aesthetic. "
            "Настроение: грайндсет до смерти, сигма-мейл ирония."
        ),
        text_overlay="Отдых — для тех, кто не хочет Lambo",
        style="modern",
    ),
    # 8. Инфоцыгане / Успешный успех
    ViralPrompt(
        language="ru",
        category="provocative",
        prompt=(
            "Человек в дорогом костюме стоит на фоне арендованного Lamborghini "
            "с микрофоном-петличкой, снимая себя на телефон. Отражение в машине "
            "показывает маршрутку позади. Яркое солнце, тени от пальм. "
            "Стиль: инста-коуч пародия, fake it till you make it. "
            "Настроение: наставничество за 99к, успех на аренде."
        ),
        text_overlay="Как заработать миллион? Продай курс за 100к",
        style="bold",
    ),
    # 9. Экзистенциальный кризис / NPC energy
    ViralPrompt(
        language="ru",
        category="meme",
        prompt=(
            "Серый человек-NPC с пустыми глазами стоит в очереди одинаковых NPC, "
            "уходящей за горизонт. Все держат одинаковые смартфоны. Дождь. "
            "Неоновые вывески магазинов отражаются в лужах. Атмосферная дымка. "
            "Стиль: dystopian NPC meme, матрица потребления. "
            "Настроение: ты не главный герой, ты массовка."
        ),
        text_overlay="Ты особенный. Как и все остальные",
        style="tech",
    ),
    # 10. Ретро-ностальгия / Совок meets Z
    ViralPrompt(
        language="ru",
        category="irony",
        prompt=(
            "Советский продуктовый магазин с пустыми полками, но на единственной "
            "полке стоит сияющий iPhone в лучах света как священный артефакт. "
            "Продавщица в синем халате смотрит с благоговением. Очередь за кадром. "
            "Винтажное освещение люминесцентных ламп. Стиль: soviet aesthetics "
            "meets apple minimalism. Настроение: дефицит 2.0, но в телефонах."
        ),
        text_overlay="Дефицит вернулся. Но теперь в кредит",
        style="retro",
    ),
]

# ============================================================================
# ENGLISH PROMPTS (10) - Gen Z humor, TikTok brain rot, meme culture
# ============================================================================

PROMPTS_EN: list[ViralPrompt] = [
    # 1. Roman Empire obsession meme
    ViralPrompt(
        language="en",
        category="meme",
        prompt=(
            "A modern office worker in a suit sits at a desk, but his shadow on the wall "
            "is a Roman centurion with a helmet and spear. Multiple monitors show spreadsheets "
            "while the shadow shows battle maps. Dramatic side lighting creates the contrast. "
            "Style: duality meme, corporate warrior. Mood: 'how often do you think about "
            "the Roman Empire' energy, historical delusion."
        ),
        text_overlay="Average day at work. Average thoughts of conquest",
        style="corporate",
    ),
    # 2. Delulu is the solulu
    ViralPrompt(
        language="en",
        category="irony",
        prompt=(
            "A person wearing rose-tinted glasses so thick they're cartoonish, staring at "
            "a dumpster fire but seeing a fireplace in a cozy cabin (shown as a thought bubble). "
            "The contrast between grimy urban reality and imagined comfort. Harsh streetlight "
            "vs warm imaginary glow. Style: delusion visualization, cope maximalism. "
            "Mood: delulu is the solulu, manifesting gone wrong."
        ),
        text_overlay="Delusion is a lifestyle 💅",
        style="vibrant",
    ),
    # 3. Quiet luxury / Old money aesthetic
    ViralPrompt(
        language="en",
        category="flex",
        prompt=(
            "A beige cashmere sweater draped over an antique mahogany chair, beside it "
            "a first-edition book and a cup of tea in fine bone china. No logos visible anywhere. "
            "Soft window light from a library setting. Dust particles float in the air. "
            "Oil paintings blurred in background. Style: quiet luxury, stealth wealth, "
            "old money energy. Mood: if you know, you know."
        ),
        text_overlay="Loud logos? Couldn't be me",
        style="elegant",
    ),
    # 4. Capitalism horror / Late stage
    ViralPrompt(
        language="en",
        category="dark_humor",
        prompt=(
            "A happy meal box grown to the size of a coffin, a person climbing inside "
            "with a smile, corporate mascot waving goodbye. Fast food restaurant at night, "
            "fluorescent lights flickering. Other customers in line don't notice. "
            "Style: consumerism body horror, brand loyalty to death. "
            "Mood: I'm lovin' it (to the end), late capitalism absurdism."
        ),
        text_overlay="Customer for life. Literally",
        style="bold",
    ),
    # 5. Main character syndrome
    ViralPrompt(
        language="en",
        category="meme",
        prompt=(
            "A person walking in slow motion through a mundane grocery store, dramatic wind "
            "blowing their hair, spotlight following them while everyone else is frozen in "
            "grayscale. Shopping cart glows with golden light. Cinematic lens flare. "
            "Style: main character energy, protagonist delusion. "
            "Mood: the world is my movie set, NPC-free zone."
        ),
        text_overlay="Side characters stay to the side",
        style="modern",
    ),
    # 6. Touch grass / Chronically online
    ViralPrompt(
        language="en",
        category="irony",
        prompt=(
            "A pale hand reaching out of a pile of screens and devices, desperately trying "
            "to touch a single blade of grass that's just out of reach. The grass glows "
            "ethereally. Cables and chargers wrap around the arm like vines. Dark room "
            "except for screen glow and the grass's light. Style: digital escape, "
            "grass-touching journey. Mood: almost touched grass (didn't)."
        ),
        text_overlay="Grass is overrated anyway",
        style="tech",
    ),
    # 7. Ick culture / Red flag collection
    ViralPrompt(
        language="en",
        category="provocative",
        prompt=(
            "A museum display case containing ordinary items labeled as 'MAJOR ICK': "
            "someone's house keys, a water bottle, a normal jacket. Velvet ropes and "
            "spotlights treat them like precious artifacts. Visitors photograph them "
            "seriously. Gallery lighting, white walls. Style: dating app culture museum, "
            "ick archaeology. Mood: your personality is a red flag exhibition."
        ),
        text_overlay="Your existence is giving ick",
        style="minimalist",
    ),
    # 8. Girlboss gaslight gatekeep
    ViralPrompt(
        language="en",
        category="irony",
        prompt=(
            "A corporate boardroom but the chairs are thrones, the table is a battlefield map, "
            "and a woman in a power suit stands with one foot on the table, pointing forward "
            "like a general. Other executives cower. Lightning outside the window. "
            "Dramatic upward lighting. Style: girlboss empire energy, gaslight gatekeep "
            "visualization. Mood: she didn't lean in, she took over."
        ),
        text_overlay="Gaslight. Gatekeep. Girlboss. Repeat",
        style="corporate",
    ),
    # 9. Skibidi / Brain rot aesthetic
    ViralPrompt(
        language="en",
        category="meme",
        prompt=(
            "A human brain floating in a jar of energy drink, gaming LED lights surrounding it, "
            "multiple phone screens showing TikTok scrolling reflected in the glass. "
            "The brain has a small party hat. Neon pink and blue lighting. Vapor mist around. "
            "Style: brain rot visualization, dopamine pickle. "
            "Mood: skibidi toilet intellectual, chronically online anatomy."
        ),
        text_overlay="Brain rot is not a bug. It's a feature",
        style="vibrant",
    ),
    # 10. Hustle culture cemetery
    ViralPrompt(
        language="en",
        category="dark_humor",
        prompt=(
            "A graveyard where all tombstones are shaped like LinkedIn profile pictures, "
            "each with a motivational quote as the epitaph. One grave has a laptop placed on it "
            "like flowers. Sunrise light through fog, but phone screens glow from underground. "
            "Style: sigma grindset afterlife, hustle beyond death. "
            "Mood: the grind never stops (even then)."
        ),
        text_overlay="He died doing what he loved: Answering Slack at 3am",
        style="corporate",
    ),
]

# ============================================================================
# SPANISH PROMPTS (10) - Latino humor, telenovela drama, regional memes
# ============================================================================

PROMPTS_ES: list[ViralPrompt] = [
    # 1. Chancla power / Latino discipline
    ViralPrompt(
        language="es",
        category="meme",
        prompt=(
            "Una chancleta volando en cámara lenta a través de una cocina tradicional latina, "
            "dejando un rastro de fuego como misil. Una abuela en el fondo con pose de lanzamiento "
            "perfecta como pitcher profesional. Ollas burbujeando en la estufa. Luz dramática "
            "desde la ventana. Estilo: chancla ballistic missile, disciplina latina épica. "
            "Estado de ánimo: la chancla nunca falla, precisión de mamá."
        ),
        text_overlay="La chancla no perdona 🩴",
        style="bold",
    ),
    # 2. Telenovela drama marketing
    ViralPrompt(
        language="es",
        category="provocative",
        prompt=(
            "Una mujer llorando dramáticamente bajo la lluvia en un vestido de gala, "
            "pero está parada frente a un refrigerador abierto a las 3am comiendo sobras. "
            "Maquillaje corrido, iluminación del refrigerador como spotlight. Música dramática "
            "implícita. Estilo: telenovela meets midnight snack, drama doméstico. "
            "Estado de ánimo: traicionada por la dieta, venganza en carbohidratos."
        ),
        text_overlay="La dieta empieza el lunes. Otra vez",
        style="vibrant",
    ),
    # 3. Reggaeton success / Perreo capitalism
    ViralPrompt(
        language="es",
        category="flex",
        prompt=(
            "Un perreo apocalíptico en un yate de lujo, botellas de champagne explotando, "
            "LED lights por todas partes. La luna llena detrás crea siluetas. El mar está "
            "en calma total contrastando con la fiesta. Drones con luces en el cielo. "
            "Estilo: reggaetonero millonario, Bad Bunny energy. "
            "Estado de ánimo: de la calle al yate, sin escala."
        ),
        text_overlay="De chambear a champagne 🍾",
        style="bold",
    ),
    # 4. FOMO Latino / Family guilt
    ViralPrompt(
        language="es",
        category="irony",
        prompt=(
            "Un asiento vacío en una mesa familiar llena de comida abundante, todos mirando "
            "hacia la silla con expresión de decepción. Abuela con los brazos cruzados. "
            "La comida está perfectamente servida, vapor subiendo. Luz cálida de comedor. "
            "Estilo: guilt trip visualization, presión familiar. "
            "Estado de ánimo: '¿por qué no viniste?' energía, culpa infinita."
        ),
        text_overlay="La abuela se acordará. Siempre se acuerda",
        style="retro",
    ),
    # 5. Crypto bro latino
    ViralPrompt(
        language="es",
        category="fomo",
        prompt=(
            "Un tío en una reunión familiar mostrando gráficos de crypto en su celular "
            "a familiares confundidos. Su camiseta dice 'HODL'. Primos en el fondo "
            "escapando discretamente. Mesa de cumpleaños con pastel ignorado. "
            "Luz de flash de celular en su cara. Estilo: crypto-tío invasivo, "
            "shitcoins en familia. Estado de ánimo: nadie pidió el consejo."
        ),
        text_overlay="Mi tío sabe cuándo es el pump. Nunca el dump",
        style="tech",
    ),
    # 6. Siesta productivity / Anti-grindset
    ViralPrompt(
        language="es",
        category="irony",
        prompt=(
            "Un ejecutivo en traje durmiendo plácidamente en una hamaca de oficina "
            "mientras gráficos de éxito suben en las pantallas detrás de él. "
            "Ventilador de techo girando suavemente. Laptop cerrada con una nota "
            "'Vuelvo en 2 horas'. Luz dorada de tarde. Estilo: siesta capitalism, "
            "productividad mediterránea. Estado de ánimo: hustle culture está muerta."
        ),
        text_overlay="Mi siesta genera más que tu grindset",
        style="elegant",
    ),
    # 7. Picante challenge
    ViralPrompt(
        language="es",
        category="provocative",
        prompt=(
            "Una botella de salsa picante en un altar improvisado con velas, flores "
            "y fotos de gente llorando mientras comen. Humo dramático. La salsa "
            "brilla con luz divina desde arriba. Estética de altar religioso pero para chile. "
            "Estilo: spice worship, masoquismo culinario. "
            "Estado de ánimo: el que no llora, no es mexicano."
        ),
        text_overlay="No pica. Solo hace llorar a los débiles",
        style="vibrant",
    ),
    # 8. Mamá sabe todo / Intuición latina
    ViralPrompt(
        language="es",
        category="meme",
        prompt=(
            "Una mamá latina con ojos que brillan como escáner láser, viendo a través "
            "de las mentiras de su hijo. Rayos X visuales muestran el celular escondido "
            "en el bolsillo. Cocina de fondo con chancla lista. Luz dramática de interrogatorio. "
            "Estilo: detector de mentiras maternal, FBI de mamá. "
            "Estado de ánimo: ella ya sabía, solo quería que confesaras."
        ),
        text_overlay="¿Me vas a mentir? ¿A mí? ¿Tu madre?",
        style="bold",
    ),
    # 9. Sobremesa eterna
    ViralPrompt(
        language="es",
        category="irony",
        prompt=(
            "Un reloj derritiéndose estilo Dalí sobre una mesa de comedor familiar "
            "llena de tazas de café vacías y platos sucios. La familia sigue hablando, "
            "algunos dormidos pero aún sentados. Luz de tarde-noche-madrugada mezclada. "
            "Calendario en la pared muestra múltiples días tachados. "
            "Estilo: sobremesa surrealista, tiempo latino. Estado de ánimo: 'ya me voy' "
            "pero 3 horas después sigues ahí."
        ),
        text_overlay="'Ya me voy' y otras mentiras que digo",
        style="retro",
    ),
    # 10. Aesthetic pobreza / Humilde flex
    ViralPrompt(
        language="es",
        category="dark_humor",
        prompt=(
            "Un plato de arroz con huevo fotografiado como si fuera comida de restaurante "
            "5 estrellas: plato elegante, garnish de cilantro, iluminación profesional, "
            "fondo bokeh de cocina humilde. Manos con uñas perfectas sosteniendo cubiertos "
            "de plata sobre mesa de plástico. Estilo: struggle plate gourmet, "
            "pobreza aesthetic. Estado de ánimo: comer humilde, foto premium."
        ),
        text_overlay="Cenando en casa. La casa tiene 2 estrellas Michelin",
        style="elegant",
    ),
]


def generate_banner(prompt: ViralPrompt, reference_b64: str | None = None) -> dict | None:
    """Generate a single banner via API."""
    payload = {
        "prompt": prompt.prompt,
        "text": prompt.text_overlay,
        "style": prompt.style,
        "language": prompt.language,
        "variants_count": 1,
        "width": 1920,
        "height": 1080,
        "use_segmentation": True,
    }

    if reference_b64:
        payload["reference_image_base64"] = reference_b64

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
    all_prompts = PROMPTS_RU + PROMPTS_EN + PROMPTS_ES
    reference_b64 = load_reference_image()

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_dir = Path(f"test_results/viral_ads_{timestamp}")
    output_dir.mkdir(parents=True, exist_ok=True)

    print("=" * 70)
    print("🔥 VIRAL ADS GENERATOR - 30 Provocative Prompts")
    print("=" * 70)
    print(f"API: {API_BASE}")
    print(f"Reference image: {'Yes' if reference_b64 else 'No'}")
    print(f"Output: {output_dir}")
    print("=" * 70)

    results = []

    for i, prompt in enumerate(all_prompts, 1):
        lang_emoji = {"ru": "🇷🇺", "en": "🇺🇸", "es": "🇪🇸"}[prompt.language]
        print(f"\n[{i:02d}/30] {lang_emoji} {prompt.category.upper()}")
        print(f"  Text: {prompt.text_overlay}")

        start = time.time()
        result = generate_banner(prompt, reference_b64)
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
