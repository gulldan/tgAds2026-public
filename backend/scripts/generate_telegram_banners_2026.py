#!/usr/bin/env python3
"""Generate Telegram banner ads based on 2026 trends in Russian, English, and Spanish.

This script generates diverse banner prompts covering:
- Commercial advertising (tech, crypto, e-commerce)
- Social advertising (health, safety, charity)
- Environmental issues (climate, plastic, recycling)
- Social problems (education, equality, mental health)

Each language preserves its cultural nuances and uses selling headlines.

Run with:
  API_BASE_URL=http://localhost:8000 uv run python scripts/generate_telegram_banners_2026.py
"""

from __future__ import annotations

import json
import os
import time
import urllib.error
import urllib.request
from dataclasses import dataclass
from datetime import datetime
from io import BytesIO
from pathlib import Path
from typing import Literal

from PIL import Image, ImageDraw, ImageFont

# Available styles in the API
STYLES = [
    "minimalist",
    "bold",
    "elegant",
    "modern",
    "vibrant",
    "corporate",
    "promo",
    "retro",
    "tech",
    "flat",
]

Language = Literal["ru", "en", "es"]


@dataclass
class BannerPrompt:
    """A banner prompt with metadata."""

    language: Language
    style: str
    category: str
    prompt: str
    text: str
    object_description: str


# ============================================================================
# RUSSIAN PROMPTS - Сохраняем культурный оттенок, эмоциональность
# ============================================================================

PROMPTS_RU: list[BannerPrompt] = [
    # --- COMMERCIAL ADS ---
    # 1. minimalist - AI Assistant
    BannerPrompt(
        language="ru",
        style="minimalist",
        category="AI и Технологии",
        object_description="голосовой AI-ассистент",
        prompt=(
            "Голосовой AI-ассистент в виде элегантной светящейся сферы парит над "
            "минималистичным рабочим столом. Чистый белый фон, мягкий дневной свет, "
            "ощущение спокойствия и высоких технологий."
        ),
        text="Забудь про рутину навсегда",
    ),
    # 2. bold - Crypto
    BannerPrompt(
        language="ru",
        style="bold",
        category="Криптовалюта",
        object_description="криптокошелек с голограммой",
        prompt=(
            "Физический криптокошелек с голографическим графиком роста. Неоновое "
            "освещение, ночной город на фоне, драматичные контрасты. Атмосфера "
            "финансового успеха."
        ),
        text="Пока ты спишь — деньги работают",
    ),
    # 3. elegant - Premium
    BannerPrompt(
        language="ru",
        style="elegant",
        category="Премиум сервис",
        object_description="золотая карта на бархате",
        prompt=(
            "Премиальная золотая карта на глубоком бордовом бархате. Мягкий "
            "точечный свет, благородные блики. Атмосфера эксклюзивности."
        ),
        text="Для тех, кто выбирает лучшее",
    ),
    # 4. modern - Smart Home
    BannerPrompt(
        language="ru",
        style="modern",
        category="Умный дом",
        object_description="умный хаб с голографическим интерфейсом",
        prompt=(
            "Компактный умный хаб с голографическим интерфейсом в современной "
            "гостиной. Панорамные окна, закатный город. Теплый свет смешивается "
            "с холодным свечением технологий."
        ),
        text="Дом, который думает за тебя",
    ),
    # 5. vibrant - Food Delivery
    BannerPrompt(
        language="ru",
        style="vibrant",
        category="Доставка еды",
        object_description="яркий боул с едой",
        prompt=(
            "Красочный поке-боул с лососем и авокадо на ярком столике уличного "
            "кафе. Гирлянды огней, праздничная атмосфера, сочные цвета."
        ),
        text="Голод не ждёт — закажи сейчас",
    ),
    # 6. corporate - B2B
    BannerPrompt(
        language="ru",
        style="corporate",
        category="Бизнес решения",
        object_description="планшет с AI-дашбордом",
        prompt=(
            "Планшет с AI-дашбордом на стеклянном столе переговорной. Панорамный "
            "вид на бизнес-центр. Профессиональное холодное освещение."
        ),
        text="Рост продаж на 340% за квартал",
    ),
    # 7. promo - Gaming
    BannerPrompt(
        language="ru",
        style="promo",
        category="Игры",
        object_description="лимитированный игровой контроллер",
        prompt=(
            "Лимитированный RGB-контроллер под софитами. Туман, лучи света, капли конденсата. Атмосфера эксклюзивного дропа."
        ),
        text="Осталось 127 штук — успей забрать",
    ),
    # 8. retro - Nostalgia
    BannerPrompt(
        language="ru",
        style="retro",
        category="Ретро",
        object_description="ретро-консоль 90-х",
        prompt=(
            "Портативная ретро-консоль с пиксельной игрой на столе советского "
            "кафе. Неоновые вывески, теплая ностальгия, vaporwave эстетика."
        ),
        text="Верни детство за 999₽",
    ),
    # 9. tech - Drones
    BannerPrompt(
        language="ru",
        style="tech",
        category="Технологии",
        object_description="компактный дрон с AI-камерой",
        prompt=(
            "Компактный дрон с AI-камерой в футуристичной лаборатории. Голубое техническое освещение, хромированные поверхности."
        ),
        text="Снимай как профи без опыта",
    ),
    # 10. flat - Eco Products
    BannerPrompt(
        language="ru",
        style="flat",
        category="Эко товары",
        object_description="эко-набор в крафтовой упаковке",
        prompt=(
            "Экологичные товары в крафтовой упаковке на пастельном розовом фоне. "
            "Flat lay композиция, чистые формы, зеленые листья."
        ),
        text="Меняй привычки — спасай планету",
    ),
    # --- SOCIAL ADS ---
    # 11. minimalist - Mental Health
    BannerPrompt(
        language="ru",
        style="minimalist",
        category="Ментальное здоровье",
        object_description="человек в позе медитации",
        prompt=(
            "Силуэт человека в позе медитации на фоне рассветного неба. "
            "Минималистичная композиция, мягкие пастельные тона, ощущение покоя."
        ),
        text="Выгорание — не приговор. Позвони",
    ),
    # 12. bold - Stop Violence
    BannerPrompt(
        language="ru",
        style="bold",
        category="Социальная реклама",
        object_description="разбитое зеркало с отражением",
        prompt=(
            "Разбитое зеркало с размытым отражением лица. Драматичное контрастное "
            "освещение, темный фон. Сильная эмоциональная композиция."
        ),
        text="Молчание убивает. Заяви",
    ),
    # 13. elegant - Charity
    BannerPrompt(
        language="ru",
        style="elegant",
        category="Благотворительность",
        object_description="детские руки держат игрушку",
        prompt=("Детские руки бережно держат мягкую игрушку. Теплый мягкий свет, элегантная простота, трогательная атмосфера."),
        text="100₽ = тёплый ужин для ребёнка",
    ),
    # 14. modern - Education
    BannerPrompt(
        language="ru",
        style="modern",
        category="Образование",
        object_description="студент с VR-очками",
        prompt=(
            "Студент в VR-очках изучает 3D-модель молекулы в современной "
            "библиотеке. Теплое дневное освещение, атмосфера прогресса."
        ),
        text="Бесплатное образование для каждого",
    ),
    # 15. vibrant - Blood Donation
    BannerPrompt(
        language="ru",
        style="vibrant",
        category="Донорство",
        object_description="капля крови в форме сердца",
        prompt=(
            "Стилизованная капля крови в форме сердца на ярком красном фоне. Оптимистичная энергичная атмосфера, чистый дизайн."
        ),
        text="Твоя кровь — чья-то жизнь",
    ),
    # --- ENVIRONMENTAL ADS ---
    # 16. corporate - Climate Action
    BannerPrompt(
        language="ru",
        style="corporate",
        category="Изменение климата",
        object_description="земной шар с термометром",
        prompt=(
            "Земной шар с встроенным термометром показывающим рост температуры. "
            "Корпоративный стиль, инфографика, серьезная атмосфера."
        ),
        text="1.5° решают всё. Действуй сейчас",
    ),
    # 17. promo - Ocean Cleanup
    BannerPrompt(
        language="ru",
        style="promo",
        category="Защита океана",
        object_description="черепаха запутанная в пластике",
        prompt=(
            "Морская черепаха с пластиковыми отходами вокруг неё в подводной сцене. Драматичное освещение, призыв к действию."
        ),
        text="8 млн тонн в год. Откажись от пластика",
    ),
    # 18. retro - Forest Protection
    BannerPrompt(
        language="ru",
        style="retro",
        category="Защита лесов",
        object_description="советский плакат о защите природы",
        prompt=(
            "Стилизация под советский плакат: могучее дерево, призывные "
            "геометрические формы. Ретро-эстетика с экологическим посылом."
        ),
        text="Сохрани лес — сохрани Россию",
    ),
    # 19. tech - Electric Transport
    BannerPrompt(
        language="ru",
        style="tech",
        category="Электротранспорт",
        object_description="электромобиль на зарядке",
        prompt=(
            "Футуристический электромобиль на зарядной станции ночью. Голубые "
            "неоновые акценты, чистые линии, технологичная атмосфера."
        ),
        text="0 выбросов. Будущее уже здесь",
    ),
    # 20. flat - Zero Waste
    BannerPrompt(
        language="ru",
        style="flat",
        category="Zero Waste",
        object_description="многоразовые товары flat lay",
        prompt=(
            "Многоразовые экологичные товары: бутылка, сумка, контейнеры — "
            "аккуратно разложены на мятном фоне. Flat lay, чистые формы."
        ),
        text="Ноль отходов — это просто",
    ),
]


# ============================================================================
# ENGLISH PROMPTS - Direct, action-oriented, call-to-action style
# ============================================================================

PROMPTS_EN: list[BannerPrompt] = [
    # --- COMMERCIAL ADS ---
    # 1. minimalist - AI Writing
    BannerPrompt(
        language="en",
        style="minimalist",
        category="AI & Tech",
        object_description="sleek AI writing device",
        prompt=(
            "Sleek AI writing device with glowing edges displays floating text. "
            "Clean white desk, natural window light, calm productivity mood."
        ),
        text="Write 10x Faster. Try Free",
    ),
    # 2. bold - DeFi
    BannerPrompt(
        language="en",
        style="bold",
        category="Crypto & DeFi",
        object_description="tokenized asset card",
        prompt=(
            "Tokenized real estate card hovers above dramatic night cityscape "
            "with blockchain visualizations. High contrast neon lighting."
        ),
        text="Your Portfolio Never Sleeps",
    ),
    # 3. elegant - Wellness
    BannerPrompt(
        language="en",
        style="elegant",
        category="Wellness",
        object_description="premium wellness ring",
        prompt=(
            "Rose gold wellness ring on polished white marble with soft morning "
            "light. Subtle reflections, refined minimal styling."
        ),
        text="Track Health. Silently. Beautifully",
    ),
    # 4. modern - AI Shopping
    BannerPrompt(
        language="en",
        style="modern",
        category="E-commerce",
        object_description="AR shopping interface",
        prompt=(
            "AR shopping interface floats above curated products with AI recommendations. Modern apartment, dusk cityscape view."
        ),
        text="AI Finds What You Actually Want",
    ),
    # 5. vibrant - Music
    BannerPrompt(
        language="en",
        style="vibrant",
        category="Entertainment",
        object_description="wireless earbuds with sound waves",
        prompt=(
            "Premium earbuds emit colorful sound waves at vibrant night market. Festive lights, neon signs, energetic music vibe."
        ),
        text="3 Months Free. Limited Offer",
    ),
    # 6. corporate - Enterprise AI
    BannerPrompt(
        language="en",
        style="corporate",
        category="B2B Solutions",
        object_description="enterprise AI dashboard",
        prompt=(
            "Large curved display shows AI operations dashboard in glass boardroom. "
            "Financial district view, professional cool lighting."
        ),
        text="Cut Costs 47%. See ROI in 30 Days",
    ),
    # 7. promo - Flash Sale
    BannerPrompt(
        language="en",
        style="promo",
        category="E-commerce Promo",
        object_description="gift boxes with countdown",
        prompt=(
            "Stacked premium gift boxes with holographic countdown under dramatic "
            "spotlights. Stadium promo atmosphere, fog effects."
        ),
        text="70% OFF Ends in 3 Hours",
    ),
    # 8. retro - Gaming
    BannerPrompt(
        language="en",
        style="retro",
        category="Gaming",
        object_description="arcade joystick with neon",
        prompt=("Classic arcade joystick with RGB underglow on retro diner table. Neon reflections, 80s meets cyberpunk fusion."),
        text="Nostalgia Hits Different. Play Now",
    ),
    # 9. tech - Robotics
    BannerPrompt(
        language="en",
        style="tech",
        category="Robotics",
        object_description="personal robot assistant",
        prompt=(
            "Compact robot assistant with glowing blue core in futuristic home lab. "
            "Crisp tech lighting, chrome accents, innovation mood."
        ),
        text="Your Personal AI Butler. Pre-Order",
    ),
    # 10. flat - Sustainable Fashion
    BannerPrompt(
        language="en",
        style="flat",
        category="Sustainability",
        object_description="eco clothing flat lay",
        prompt=("Eco-friendly clothing in perfect flat lay on recycled paper. Earthy tones, clean shapes, plant accents."),
        text="Look Good. Do Good. Shop Now",
    ),
    # --- SOCIAL ADS ---
    # 11. minimalist - Mental Health
    BannerPrompt(
        language="en",
        style="minimalist",
        category="Mental Health",
        object_description="meditation silhouette",
        prompt=(
            "Person silhouette in meditation pose against sunrise sky. Minimal composition, soft pastels, peaceful atmosphere."
        ),
        text="It's OK Not To Be OK. Text HELP",
    ),
    # 12. bold - Domestic Violence
    BannerPrompt(
        language="en",
        style="bold",
        category="Social Awareness",
        object_description="broken mirror reflection",
        prompt=(
            "Broken mirror with blurred face reflection. Dramatic contrast "
            "lighting, dark background, powerful emotional composition."
        ),
        text="Break The Silence. Call 1-800-799-7233",
    ),
    # 13. elegant - Children Charity
    BannerPrompt(
        language="en",
        style="elegant",
        category="Charity",
        object_description="child hands holding toy",
        prompt=("Child's hands gently holding soft toy. Warm soft light, elegant simplicity, touching atmosphere."),
        text="$5 = One Child's Hot Meal",
    ),
    # 14. modern - Education Access
    BannerPrompt(
        language="en",
        style="modern",
        category="Education",
        object_description="student with VR headset",
        prompt=(
            "Student in VR headset exploring 3D molecule in modern library. Warm daylight, atmosphere of progress and innovation."
        ),
        text="Free Education For Every Child",
    ),
    # 15. vibrant - Blood Donation
    BannerPrompt(
        language="en",
        style="vibrant",
        category="Healthcare",
        object_description="heart-shaped blood drop",
        prompt=("Stylized blood drop in heart shape on bright red background. Optimistic energetic mood, clean bold design."),
        text="1 Hour = 3 Lives Saved. Donate",
    ),
    # --- ENVIRONMENTAL ADS ---
    # 16. corporate - Climate
    BannerPrompt(
        language="en",
        style="corporate",
        category="Climate Action",
        object_description="earth globe with thermometer",
        prompt=(
            "Earth globe with embedded thermometer showing rising temperature. Corporate infographic style, serious urgent mood."
        ),
        text="2030 Is The Deadline. Act Now",
    ),
    # 17. promo - Ocean Plastic
    BannerPrompt(
        language="en",
        style="promo",
        category="Ocean Conservation",
        object_description="sea turtle with plastic",
        prompt=("Sea turtle surrounded by plastic waste in underwater scene. Dramatic lighting, urgent call to action."),
        text="8M Tons/Year. Skip The Straw",
    ),
    # 18. retro - Forest Fire
    BannerPrompt(
        language="en",
        style="retro",
        category="Forest Protection",
        object_description="vintage forest poster style",
        prompt=("Vintage national park poster style: majestic forest, bold geometric shapes. Retro aesthetic with eco message."),
        text="Only You Can Prevent Wildfires",
    ),
    # 19. tech - EV Revolution
    BannerPrompt(
        language="en",
        style="tech",
        category="Clean Energy",
        object_description="electric car charging",
        prompt=("Futuristic electric car at charging station at night. Blue neon accents, clean lines, high-tech atmosphere."),
        text="Zero Emissions. Infinite Possibilities",
    ),
    # 20. flat - Zero Waste
    BannerPrompt(
        language="en",
        style="flat",
        category="Zero Waste",
        object_description="reusable items flat lay",
        prompt=("Reusable eco items: bottle, bag, containers arranged on mint background. Flat lay, clean graphic composition."),
        text="Small Changes. Big Impact. Start Today",
    ),
]


# ============================================================================
# SPANISH PROMPTS - Emotional, family-oriented, Latin cultural nuances
# ============================================================================

PROMPTS_ES: list[BannerPrompt] = [
    # --- COMMERCIAL ADS ---
    # 1. minimalist - Asistente IA
    BannerPrompt(
        language="es",
        style="minimalist",
        category="IA y Tecnología",
        object_description="asistente de voz IA",
        prompt=(
            "Asistente de voz IA como esfera luminosa flotando sobre escritorio "
            "blanco minimalista. Luz natural suave, sensación de calma tecnológica."
        ),
        text="Tu vida más fácil. Pruébalo gratis",
    ),
    # 2. bold - Cripto
    BannerPrompt(
        language="es",
        style="bold",
        category="Cripto y Finanzas",
        object_description="billetera cripto holográfica",
        prompt=(
            "Billetera cripto física con gráfico holográfico. Iluminación neón "
            "dramática, ciudad nocturna de fondo, atmósfera de éxito."
        ),
        text="Tu dinero trabaja 24/7. Únete",
    ),
    # 3. elegant - Premium
    BannerPrompt(
        language="es",
        style="elegant",
        category="Servicios Premium",
        object_description="tarjeta dorada sobre terciopelo",
        prompt=("Tarjeta dorada premium sobre terciopelo burdeos. Luz puntual suave, brillos nobles, sensación de exclusividad."),
        text="Porque tú mereces lo mejor",
    ),
    # 4. modern - Hogar Inteligente
    BannerPrompt(
        language="es",
        style="modern",
        category="Casa Inteligente",
        object_description="hub inteligente holográfico",
        prompt=("Hub de casa inteligente con interfaz holográfica en sala moderna. Ventanales con vista a ciudad al atardecer."),
        text="Tu hogar te entiende. Descúbrelo",
    ),
    # 5. vibrant - Delivery
    BannerPrompt(
        language="es",
        style="vibrant",
        category="Comida y Delivery",
        object_description="bowl colorido de comida",
        prompt=(
            "Colorido poke bowl con salmón y aguacate en mesa de café callejero. "
            "Luces festivas, colores vibrantes, ambiente alegre."
        ),
        text="¿Hambre? En 15 min en tu puerta",
    ),
    # 6. corporate - Negocios
    BannerPrompt(
        language="es",
        style="corporate",
        category="Soluciones Empresariales",
        object_description="tablet con dashboard IA",
        prompt=(
            "Tablet con dashboard de IA en sala de juntas de cristal. Vista "
            "panorámica a centro financiero, iluminación profesional."
        ),
        text="Duplica tus ventas en 90 días",
    ),
    # 7. promo - Gaming
    BannerPrompt(
        language="es",
        style="promo",
        category="Gaming",
        object_description="control RGB edición limitada",
        prompt=(
            "Control de videojuegos edición limitada con RGB bajo focos. Niebla, rayos de luz, atmósfera de evento exclusivo."
        ),
        text="Solo 200 unidades. ¡No te quedes sin él!",
    ),
    # 8. retro - Nostalgia
    BannerPrompt(
        language="es",
        style="retro",
        category="Gaming Retro",
        object_description="consola portátil años 90",
        prompt=(
            "Consola portátil estilo años 90 con juego pixelado en cafetería "
            "retro. Letreros neón, nostalgia cálida, estética vaporwave."
        ),
        text="Revive tu infancia. Oferta especial",
    ),
    # 9. tech - Drones
    BannerPrompt(
        language="es",
        style="tech",
        category="Tecnología",
        object_description="dron compacto con IA",
        prompt=(
            "Dron compacto con cámara IA en laboratorio futurista. Iluminación técnica azul, superficies cromadas, innovación."
        ),
        text="Graba como profesional. Sin experiencia",
    ),
    # 10. flat - Productos Eco
    BannerPrompt(
        language="es",
        style="flat",
        category="Eco y Sostenibilidad",
        object_description="productos eco en flat lay",
        prompt=(
            "Productos ecológicos en empaque kraft sobre fondo rosa pastel. Flat lay, formas limpias, hojas verdes como acentos."
        ),
        text="Cuida el planeta. Empieza hoy",
    ),
    # --- SOCIAL ADS ---
    # 11. minimalist - Salud Mental
    BannerPrompt(
        language="es",
        style="minimalist",
        category="Salud Mental",
        object_description="silueta en meditación",
        prompt=(
            "Silueta de persona meditando contra cielo de amanecer. Composición minimalista, tonos pastel suaves, paz interior."
        ),
        text="No estás solo. Llama ahora",
    ),
    # 12. bold - Violencia de Género
    BannerPrompt(
        language="es",
        style="bold",
        category="Conciencia Social",
        object_description="espejo roto con reflejo",
        prompt=(
            "Espejo roto con reflejo difuso de rostro. Iluminación dramática "
            "contrastada, fondo oscuro, composición emocional poderosa."
        ),
        text="Rompe el silencio. Denuncia: 016",
    ),
    # 13. elegant - Ayuda a Niños
    BannerPrompt(
        language="es",
        style="elegant",
        category="Beneficencia",
        object_description="manos de niño con juguete",
        prompt=(
            "Manos de niño sosteniendo con cariño un peluche. Luz cálida suave, simplicidad elegante, atmósfera conmovedora."
        ),
        text="5€ = comida caliente para un niño",
    ),
    # 14. modern - Educación
    BannerPrompt(
        language="es",
        style="modern",
        category="Educación",
        object_description="estudiante con gafas VR",
        prompt=(
            "Estudiante con gafas VR explorando molécula 3D en biblioteca moderna. Luz natural cálida, atmósfera de progreso."
        ),
        text="Educación gratuita para todos",
    ),
    # 15. vibrant - Donación de Sangre
    BannerPrompt(
        language="es",
        style="vibrant",
        category="Salud",
        object_description="gota de sangre en forma de corazón",
        prompt=(
            "Gota de sangre estilizada en forma de corazón sobre fondo rojo "
            "vibrante. Atmósfera optimista y energética, diseño limpio."
        ),
        text="Tu sangre salva vidas. Dona hoy",
    ),
    # --- ENVIRONMENTAL ADS ---
    # 16. corporate - Cambio Climático
    BannerPrompt(
        language="es",
        style="corporate",
        category="Acción Climática",
        object_description="globo terráqueo con termómetro",
        prompt=(
            "Globo terráqueo con termómetro mostrando aumento de temperatura. "
            "Estilo infográfico corporativo, atmósfera seria y urgente."
        ),
        text="El planeta no espera. Actúa ahora",
    ),
    # 17. promo - Océanos
    BannerPrompt(
        language="es",
        style="promo",
        category="Protección del Océano",
        object_description="tortuga marina con plástico",
        prompt=(
            "Tortuga marina rodeada de residuos plásticos bajo el agua. Iluminación dramática, urgencia, llamado a la acción."
        ),
        text="Di no al plástico. El mar te lo agradece",
    ),
    # 18. retro - Bosques
    BannerPrompt(
        language="es",
        style="retro",
        category="Protección Forestal",
        object_description="cartel vintage de bosque",
        prompt=(
            "Estilo cartel vintage de parque nacional: árbol majestuoso, "
            "formas geométricas audaces. Estética retro con mensaje eco."
        ),
        text="Un árbol = vida. Planta el tuyo",
    ),
    # 19. tech - Movilidad Eléctrica
    BannerPrompt(
        language="es",
        style="tech",
        category="Energía Limpia",
        object_description="coche eléctrico cargando",
        prompt=(
            "Coche eléctrico futurista en estación de carga nocturna. Acentos neón azules, líneas limpias, atmósfera high-tech."
        ),
        text="Cero emisiones. El futuro es eléctrico",
    ),
    # 20. flat - Zero Waste
    BannerPrompt(
        language="es",
        style="flat",
        category="Zero Waste",
        object_description="productos reutilizables flat lay",
        prompt=("Productos reutilizables: botella, bolsa, contenedores sobre fondo menta. Flat lay, composición gráfica limpia."),
        text="Pequeños cambios, gran impacto",
    ),
]


def resize_for_grid(image: Image.Image, size: tuple[int, int]) -> Image.Image:
    """Resize image for grid placement."""
    return image.resize(size, resample=Image.LANCZOS)


def build_grid(
    images: list[Image.Image],
    size: tuple[int, int],
    grid: tuple[int, int],
    *,
    background: tuple[int, int, int] = (20, 20, 20),
    padding: int = 12,
    labels: list[str] | None = None,
) -> Image.Image:
    """Build a grid collage from images."""
    cols, rows = grid
    cell_w, cell_h = size
    label_height = 28 if labels else 0
    width = cols * cell_w + max(0, cols - 1) * padding
    height = rows * (cell_h + label_height) + max(0, rows - 1) * padding
    canvas = Image.new("RGB", (width, height), color=background)
    draw = ImageDraw.Draw(canvas)

    try:
        font = ImageFont.truetype("/usr/share/fonts/TTF/DejaVuSans.ttf", 12)
    except OSError:
        try:
            font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 12)
        except OSError:
            font = ImageFont.load_default()

    for index, image in enumerate(images):
        if index >= cols * rows:
            break
        col = index % cols
        row = index // cols
        x = col * (cell_w + padding)
        y = row * (cell_h + label_height + padding)

        canvas.paste(resize_for_grid(image, size), (x, y))

        if labels and index < len(labels):
            label_y = y + cell_h + 4
            draw.text((x + 4, label_y), labels[index], fill=(200, 200, 200), font=font)

    return canvas


def load_image_from_url(url: str) -> Image.Image:
    """Load image from URL."""
    with urllib.request.urlopen(url) as response:
        payload = response.read()
    return Image.open(BytesIO(payload)).convert("RGB")


def http_get_json(api_base_url: str, path: str) -> dict:
    """Make HTTP GET request and return JSON."""
    url = f"{api_base_url}{path}"
    with urllib.request.urlopen(url) as response:
        content = response.read()
        return json.loads(content.decode("utf-8"))


def http_post_json(api_base_url: str, path: str, payload: dict) -> dict:
    """Make HTTP POST request and return JSON."""
    url = f"{api_base_url}{path}"
    body = json.dumps(payload).encode("utf-8")
    request = urllib.request.Request(
        url,
        data=body,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(request) as response:
        content = response.read()
        return json.loads(content.decode("utf-8"))


def wait_for_api(api_base_url: str, timeout: int = 120) -> bool:
    """Wait for API to become healthy."""
    print(f"Waiting for API at {api_base_url}...")
    start = time.time()
    while True:
        try:
            health = http_get_json(api_base_url, "/api/health")
            if health.get("data", {}).get("status") == "healthy":
                print("API is healthy!")
                return True
        except urllib.error.URLError:
            pass
        if time.time() - start > timeout:
            print(f"API not healthy after {timeout}s")
            return False
        time.sleep(2)


def generate_banner(
    api_base_url: str,
    prompt: BannerPrompt,
    *,
    with_text: bool = True,
) -> tuple[dict, float]:
    """Generate a banner using the API."""
    if with_text:
        payload = {
            "prompt": prompt.prompt,
            "text": prompt.text,
            "style": prompt.style,
            "language": prompt.language,
            "variants_count": 1,
            "use_segmentation": True,
        }
        endpoint = "/api/v1/banners/generate-with-text"
    else:
        payload = {
            "prompt": prompt.prompt,
            "style": prompt.style,
            "language": prompt.language,
            "variants_count": 1,
        }
        endpoint = "/api/v1/banners/generate"

    start = time.perf_counter()
    response = http_post_json(api_base_url, endpoint, payload)
    elapsed = time.perf_counter() - start

    return response, elapsed


def main() -> None:
    """Main entry point."""
    root = Path(__file__).resolve().parents[1]
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_dir = root / "test_results" / f"telegram_banners_2026_{timestamp}"
    output_dir.mkdir(parents=True, exist_ok=True)

    api_base_url = os.environ.get("API_BASE_URL", "http://localhost:8000").strip().rstrip("/")

    print("=" * 80)
    print("  Telegram Banner Generator 2026")
    print("  Trends: Commercial, Social Ads, Environmental, Cultural Diversity")
    print("=" * 80)
    print(f"  API: {api_base_url}")
    print(f"  Output: {output_dir}")
    print("  Languages: Russian (ru), English (en), Spanish (es)")
    print(f"  Styles: {', '.join(STYLES)}")
    print(f"  Total prompts: {len(PROMPTS_RU) + len(PROMPTS_EN) + len(PROMPTS_ES)}")
    print("=" * 80)

    if not wait_for_api(api_base_url):
        raise SystemExit("Backend API is not available.")

    all_prompts: dict[str, list[BannerPrompt]] = {
        "ru": PROMPTS_RU,
        "en": PROMPTS_EN,
        "es": PROMPTS_ES,
    }

    log_lines = [
        f"timestamp={timestamp}",
        f"api_base_url={api_base_url}",
        f"styles={','.join(STYLES)}",
        "languages=ru,en,es",
        "",
        "# Categories:",
        "# - Commercial: AI, Crypto, E-commerce, Gaming, Premium Services",
        "# - Social Ads: Mental Health, Violence Awareness, Charity, Education, Healthcare",
        "# - Environmental: Climate Change, Ocean Conservation, Forests, Clean Energy, Zero Waste",
        "",
        "# Cultural Notes:",
        "# - Russian: Emotional, direct, cultural references",
        "# - English: Action-oriented, call-to-action, statistics",
        "# - Spanish: Warm, family-oriented, Latin emotional style",
        "",
    ]

    results_by_language: dict[str, list[tuple[BannerPrompt, Image.Image, dict]]] = {
        "ru": [],
        "en": [],
        "es": [],
    }

    total_prompts = sum(len(prompts) for prompts in all_prompts.values())
    current = 0

    for lang, prompts in all_prompts.items():
        lang_name = {"ru": "Русский", "en": "English", "es": "Español"}[lang]
        print(f"\n{'=' * 60}")
        print(f"[{lang_name}] Generating {len(prompts)} banners...")
        print(f"{'=' * 60}")
        log_lines.append(f"\n# {lang_name} ({lang})")

        for idx, prompt in enumerate(prompts, 1):
            current += 1
            category_short = prompt.category[:25] + "..." if len(prompt.category) > 25 else prompt.category
            print(f"  [{current:2d}/{total_prompts}] {prompt.style:12s} | {category_short:28s}")

            try:
                response, elapsed = generate_banner(api_base_url, prompt, with_text=True)
                banner_data = response["data"]["banners"][0]
                image = load_image_from_url(banner_data["image_url"])

                # Save individual image
                safe_category = (
                    prompt.category.replace(" ", "_")
                    .replace("&", "and")
                    .replace("á", "a")
                    .replace("é", "e")
                    .replace("í", "i")
                    .replace("ó", "o")
                    .replace("ú", "u")
                    .replace("ñ", "n")
                )
                filename = f"{lang}_{idx:02d}_{prompt.style}_{safe_category}.png"
                filepath = output_dir / filename
                image.save(filepath, format="PNG", quality=95)

                results_by_language[lang].append((prompt, image, banner_data))

                log_lines.extend(
                    [
                        f"{lang}_{idx}_style={prompt.style}",
                        f"{lang}_{idx}_category={prompt.category}",
                        f"{lang}_{idx}_text={prompt.text}",
                        f"{lang}_{idx}_elapsed_sec={elapsed:.2f}",
                        f"{lang}_{idx}_path={filepath.name}",
                    ]
                )

                print(f'           Text: "{prompt.text}" ({elapsed:.1f}s)')

            except Exception as e:
                print(f"           ERROR: {e}")
                log_lines.append(f"{lang}_{idx}_error={str(e)}")

    # Build collages for each language
    print(f"\n{'=' * 60}")
    print("Building collages...")
    print(f"{'=' * 60}")

    for lang, results in results_by_language.items():
        if not results:
            continue

        images = [r[1] for r in results]
        labels = [f"{r[0].style}: {r[0].text[:30]}..." if len(r[0].text) > 30 else f"{r[0].style}: {r[0].text}" for r in results]

        # Calculate grid based on number of images
        num_images = len(images)
        cols = 4
        rows = (num_images + cols - 1) // cols

        collage = build_grid(
            images,
            size=(480, 270),
            grid=(cols, rows),
            padding=12,
            labels=labels,
        )

        lang_name = {"ru": "russian", "en": "english", "es": "spanish"}[lang]
        collage_path = output_dir / f"collage_{lang_name}.png"
        collage.save(collage_path, format="PNG", quality=95)
        log_lines.append(f"collage_{lang}_path={collage_path.name}")
        print(f"  Saved: collage_{lang_name}.png ({num_images} banners)")

    # Build master collage (all languages)
    all_images = []
    all_labels = []
    lang_labels = {"ru": "RU", "en": "EN", "es": "ES"}
    for lang in ["ru", "en", "es"]:
        for prompt, image, _ in results_by_language[lang]:
            all_images.append(image)
            all_labels.append(f"[{lang_labels[lang]}] {prompt.style}")

    if all_images:
        total = len(all_images)
        cols = 6
        rows = (total + cols - 1) // cols

        master_collage = build_grid(
            all_images,
            size=(320, 180),
            grid=(cols, rows),
            padding=8,
            labels=all_labels,
        )
        master_path = output_dir / "collage_all_languages.png"
        master_collage.save(master_path, format="PNG", quality=95)
        log_lines.append(f"master_collage_path={master_path.name}")
        print(f"  Saved: collage_all_languages.png ({total} banners)")

    # Save prompts as JSON for reference
    prompts_json = {
        "generated_at": timestamp,
        "api_base_url": api_base_url,
        "categories": {
            "commercial": [
                "AI & Technology",
                "Crypto & DeFi",
                "E-commerce",
                "Gaming",
                "Premium Services",
                "Smart Home",
                "Food Delivery",
            ],
            "social": [
                "Mental Health",
                "Violence Awareness",
                "Charity",
                "Education Access",
                "Blood Donation",
            ],
            "environmental": [
                "Climate Action",
                "Ocean Conservation",
                "Forest Protection",
                "Electric Vehicles",
                "Zero Waste",
            ],
        },
        "cultural_notes": {
            "ru": "Emotional, direct, cultural references, Soviet-era nostalgia elements",
            "en": "Action-oriented, statistics-driven, call-to-action focused",
            "es": "Warm, family-oriented, Latin emotional style, inclusive language",
        },
        "prompts": {
            lang: [
                {
                    "style": p.style,
                    "category": p.category,
                    "object": p.object_description,
                    "prompt": p.prompt,
                    "text": p.text,
                }
                for p in prompts
            ]
            for lang, prompts in all_prompts.items()
        },
    }

    prompts_path = output_dir / "prompts.json"
    prompts_path.write_text(json.dumps(prompts_json, ensure_ascii=False, indent=2), encoding="utf-8")
    log_lines.append(f"prompts_json_path={prompts_path.name}")

    # Save log
    log_path = output_dir / "generation_run.log"
    log_path.write_text("\n".join(log_lines) + "\n", encoding="utf-8")

    # Unload models to free memory
    try:
        http_post_json(api_base_url, "/api/v1/models/unload", {})
        print("\nModels unloaded.")
    except urllib.error.URLError:
        pass

    print("\n" + "=" * 80)
    print("  Generation Complete!")
    print("=" * 80)
    print(f"  Output directory: {output_dir}")
    print(f"  Total banners: {sum(len(r) for r in results_by_language.values())}")
    print(f"  Prompts JSON: {prompts_path}")
    print(f"  Log file: {log_path}")
    print("=" * 80)


if __name__ == "__main__":
    main()
