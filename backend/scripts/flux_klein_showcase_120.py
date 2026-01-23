#!/usr/bin/env python3
"""FLUX.2 Klein Showcase: 120 Diverse Advertising Prompts.

Based on official FLUX.2 Klein prompting best practices:
- Write like a novelist, not a search engine
- Structure: Subject → Setting → Details → Lighting → Atmosphere
- Lighting is critical - describe photographically
- Front-load important elements
- Medium length (30-80 words) optimal
- Style/mood annotations at the end
- No negative prompts - describe what you WANT

Prompt categories:
- Selling/Commercial (продающие)
- Bold/Provocative (дерзкие)
- Calm/Serene (спокойные)
- Challenging/Shocking (вызывающие)
- Emotional (эмоциональные)
- Post-irony/Memes (постирония)

Cultural adaptations:
- Russian: Soviet nostalgia, modern Russian meme culture, direct emotion
- English: Gen Z humor, minimalist, action-oriented
- Spanish: Latin warmth, family values, passionate expression

Run with:
  API_BASE_URL=http://localhost:8000 uv run python scripts/flux_klein_showcase_120.py

Sources:
- https://docs.bfl.ai/guides/prompting_guide_flux2_klein
- https://fal.ai/learn/devs/flux-2-klein-prompt-guide
- https://www.atlabs.ai/blog/flux-2-prompting-guide
"""

from __future__ import annotations

import json
import os
import random
import time
import urllib.error
import urllib.request
from dataclasses import dataclass
from datetime import datetime
from io import BytesIO
from pathlib import Path
from typing import Literal

from PIL import Image, ImageDraw, ImageFont

Language = Literal["ru", "en", "es"]


@dataclass
class AdvancedPrompt:
    """Advanced prompt following FLUX.2 Klein best practices."""

    language: Language
    category: str  # selling, bold, calm, challenging, emotional, meme
    mood: str  # For categorization
    prompt: str  # Full prose-style prompt with all details
    text_overlay: str  # Text to place on banner
    reference_hint: str | None = None  # Description of reference image if needed


# ============================================================================
# RUSSIAN PROMPTS (40) - Культурная адаптация для русскоязычной аудитории
# ============================================================================

PROMPTS_RU: list[AdvancedPrompt] = [
    # === SELLING / ПРОДАЮЩИЕ (8) ===
    AdvancedPrompt(
        language="ru",
        category="selling",
        mood="luxury",
        prompt=(
            "Премиальный смартфон с безрамочным экраном парит над зеркальной черной поверхности, "
            "его корпус из матового титана отражает мягкий градиентный свет от фиолетового к золотому. "
            "Вокруг устройства едва заметные частицы пыли танцуют в луче света, создавая ощущение "
            "музейной витрины для произведения искусства. Глубокие тени подчеркивают точность линий. "
            "Стиль: минималистичная технологическая роскошь. Настроение: желанный, недоступный."
        ),
        text_overlay="Тем, кто понимает",
    ),
    AdvancedPrompt(
        language="ru",
        category="selling",
        mood="urgency",
        prompt=(
            "Стопка золотых монет разлетается в замедленной съемке на угольно-черном фоне, "
            "каждая монета сверкает резкими бликами от направленного студийного света сверху. "
            "Некоторые монеты уже упали и лежат в художественном беспорядке, создавая ощущение "
            "упущенной возможности. Драматичное боковое освещение с жесткими тенями. "
            "Кинематографичная композиция в стиле рекламы инвестиционного банка."
        ),
        text_overlay="Каждую секунду кто-то богатеет. Это не ты",
    ),
    AdvancedPrompt(
        language="ru",
        category="selling",
        mood="comfort",
        prompt=(
            "Уютная чашка латте с идеальным латте-артом в виде листа стоит на деревянном столике "
            "у запотевшего окна кофейни, за которым виден размытый осенний город с желтыми листьями. "
            "Теплый золотистый свет проникает сквозь стекло, создавая мягкие рефлексы на керамике. "
            "Рядом небрежно лежит раскрытая книга. Атмосфера: хюгге, тепло, остановленное мгновение. "
            "Съемка на 50мм с малой глубиной резкости."
        ),
        text_overlay="Забей на всё. Выпей кофе",
    ),
    AdvancedPrompt(
        language="ru",
        category="selling",
        mood="exclusive",
        prompt=(
            "Черная матовая кредитная карта с минималистичным золотым логотипом лежит на срезе "
            "натурального черного мрамора с белыми прожилками. Единственный источник света — "
            "узкий луч сверху, создающий драматичный акцент на карте и глубокую тень. "
            "Вокруг абсолютная темнота, как в сейфовой комнате швейцарского банка. "
            "Стиль: тихая роскошь, андерстейтмент. Съемка сверху под углом 45 градусов."
        ),
        text_overlay="Для избранных. Без исключений",
    ),
    AdvancedPrompt(
        language="ru",
        category="selling",
        mood="speed",
        prompt=(
            "Курьер на электросамокате мчится по ночному городу, его силуэт размыт от скорости, "
            "а термосумка за спиной ярко светится неоновым оранжевым на фоне синих городских огней. "
            "Длинная выдержка создает световые трассы от фар и вывесок. Энергичное боковое освещение "
            "от витрин магазинов. Угол съемки низкий, динамичный, как в экшн-кино. "
            "Атмосфера: скорость, городской ритм, голод не ждет."
        ),
        text_overlay="20 минут. Или бесплатно",
    ),
    AdvancedPrompt(
        language="ru",
        category="selling",
        mood="health",
        prompt=(
            "Свежевыжатый зеленый смузи в прозрачном стакане с каплями конденсата, внутри видны "
            "слои шпината, банана и семян чиа. Стакан стоит на белом мраморе рядом с разбросанными "
            "листьями мяты и дольками лайма. Яркий естественный свет из окна слева создает чистые "
            "тени и подчеркивает свежесть ингредиентов. Фуд-фото стиль для wellness-бренда. "
            "Настроение: энергия, здоровье, осознанный выбор."
        ),
        text_overlay="Твое тело скажет спасибо. Или нет",
    ),
    AdvancedPrompt(
        language="ru",
        category="selling",
        mood="gaming",
        prompt=(
            "Игровая RGB-клавиатура и мышь на черном столе, залитые красно-фиолетовым светом "
            "от монитора, на котором виден размытый игровой интерфейс. На переднем плане — "
            "рука геймера на мыши в напряженной позе. Атмосферная дымка добавляет объем лучам света. "
            "Неоновые отблески на глянцевых поверхностях. Стиль: киберспорт, турнирная атмосфера. "
            "Съемка с низкого угла для ощущения мощи."
        ),
        text_overlay="Нубы плачут. Легенды апаются",
    ),
    AdvancedPrompt(
        language="ru",
        category="selling",
        mood="travel",
        prompt=(
            "Паспорт и посадочный талон лежат на деревянном столике в аэропорту, за панорамным окном "
            "виден самолет на взлетной полосе в золотых лучах рассветного солнца. Рядом стоит "
            "стаканчик кофе с именем на стенке. Мягкий утренний свет создает теплую атмосферу "
            "предвкушения. Легкая дымка на горизонте. Стиль: wanderlust, начало приключения. "
            "Настроение: свобода, новые горизонты."
        ),
        text_overlay="Мир ждёт. Ты ещё здесь?",
    ),
    # === BOLD / ДЕРЗКИЕ (7) ===
    AdvancedPrompt(
        language="ru",
        category="bold",
        mood="aggressive",
        prompt=(
            "Мускулистый бык из хромированной стали стоит в атакующей позе на фоне рушащихся "
            "биржевых графиков, его глаза горят красным лазерным светом. Вокруг летят осколки "
            "разбитого стекла и цифры. Драматичное контрастное освещение снизу создает угрожающие "
            "тени. Эпический масштаб, как постер блокбастера. Стиль: финансовый апокалипсис. "
            "Настроение: агрессия, доминирование, бычий рынок."
        ),
        text_overlay="Слабые продают. Ты покупаешь",
    ),
    AdvancedPrompt(
        language="ru",
        category="bold",
        mood="rebellion",
        prompt=(
            "Молодой человек в худи спиной к камере смотрит на ночной мегаполис с крыши небоскреба, "
            "ветер развевает ткань. Город внизу — море огней, отражающихся в стеклянных фасадах. "
            "Резкий контровой свет от рекламных экранов создает драматичный силуэт. "
            "Атмосфера: одиночество на вершине, путь наверх. Кинематографичная композиция, "
            "широкий угол для масштаба. Настроение: амбиции, вызов системе."
        ),
        text_overlay="Пока они спят — я строю империю",
    ),
    AdvancedPrompt(
        language="ru",
        category="bold",
        mood="provocative",
        prompt=(
            "Средний палец, сложенный из стодолларовых купюр, возвышается на фоне серой бетонной "
            "стены с граффити. Жесткое боковое освещение создает глубокие тени, подчеркивая текстуру "
            "денег и шероховатость бетона. Несколько купюр разлетаются от основания. "
            "Стиль: уличное искусство встречает капитализм. Настроение: провокация, f**k the system, "
            "деньги как инструмент свободы."
        ),
        text_overlay="Мнение тех, кто беднее — не мнение",
    ),
    AdvancedPrompt(
        language="ru",
        category="bold",
        mood="dark_humor",
        prompt=(
            "Роскошный золотой гроб стоит в шоуруме автосалона между Ferrari и Lamborghini, "
            "подсвеченный как премиальный автомобиль точечными потолочными светильниками. "
            "Ценник на стойке рядом. Глянцевый пол отражает все три объекта. Стерильное "
            "освещение автосалона контрастирует с мрачным юмором. Стиль: сюрреализм, черная комедия. "
            "Настроение: memento mori с сарказмом."
        ),
        text_overlay="Успех без выходных. Отдохнёшь потом",
    ),
    AdvancedPrompt(
        language="ru",
        category="bold",
        mood="challenge",
        prompt=(
            "Два боксера стоят лицом к лицу перед боем, между ними — смартфон, подвешенный в воздухе. "
            "Капли пота и интенсивный взгляд бойцов. Жесткое верхнее освещение как на ринге, "
            "создающее драматичные тени под глазами и скулами. Атмосфера напряжения перед ударом. "
            "Стиль: спортивная драма, UFC промо. Настроение: конкуренция, только один победит."
        ),
        text_overlay="В этой игре нет серебра",
    ),
    AdvancedPrompt(
        language="ru",
        category="bold",
        mood="sarcastic",
        prompt=(
            "Офисный работник в костюме сидит в идеально белом кубикле, его лицо — смайлик-эмодзи "
            "с улыбкой, приклеенный скотчем. Вокруг стерильно чисто, на столе только ноутбук и кактус. "
            "Флуоресцентное офисное освещение сверху без теней. Стиль: корпоративный сюрреализм. "
            "Настроение: токсичный позитив, «всё хорошо» когда всё плохо."
        ),
        text_overlay="Обожаю понедельники",
    ),
    AdvancedPrompt(
        language="ru",
        category="bold",
        mood="flex",
        prompt=(
            "Стопка наличных перевязана резинкой, на них небрежно брошены ключи от Porsche с брелоком, "
            "всё это лежит на мраморной барной стойке ночного клуба. На заднем плане размытые силуэты "
            "людей и цветные прожекторы. Резкий фокус на деньгах и ключах, боке на фоне. "
            "Стиль: новые русские 2.0, Instagram flex. Настроение: показная роскошь, нескромность."
        ),
        text_overlay="Скромность — болезнь бедных",
    ),
    # === CALM / СПОКОЙНЫЕ (6) ===
    AdvancedPrompt(
        language="ru",
        category="calm",
        mood="zen",
        prompt=(
            "Одинокий камень для медитации лежит в идеально расчесанном песке японского сада, "
            "вокруг него концентрические круги. Мягкий утренний туман создает глубину и таинственность. "
            "Деликатный естественный свет, приглушенные земляные тона. На дальнем плане — силуэт "
            "бамбуковой рощи. Стиль: ваби-саби, дзен-минимализм. Настроение: внутренний покой, "
            "осознанность, настоящий момент."
        ),
        text_overlay="Выдохни",
    ),
    AdvancedPrompt(
        language="ru",
        category="calm",
        mood="nature",
        prompt=(
            "Деревянный причал уходит в туманное утреннее озеро, окруженное хвойным лесом. "
            "На причале оставлены удочка и термос. Мягкий рассеянный свет проникает сквозь туман, "
            "создавая нежное свечение. Идеальная симметрия отражения в воде. Приглушенные серо-голубые "
            "и зеленые тона. Стиль: карельская идиллия, побег от города. Настроение: тишина, уединение."
        ),
        text_overlay="Здесь не ловит",
    ),
    AdvancedPrompt(
        language="ru",
        category="calm",
        mood="cozy",
        prompt=(
            "Пушистый рыжий кот свернулся на подоконнике, за окном медленно падает снег. "
            "Рядом стоит чашка с горячим какао, от которого поднимается пар. Мягкий свет от торшера "
            "создает теплое золотистое освещение. Вязаный плед на краю кадра. Глубина резкости "
            "на коте, фон слегка размыт. Стиль: скандинавский уют, хюгге. Настроение: безопасность, дом."
        ),
        text_overlay="Никуда не надо. Ты уже здесь",
    ),
    AdvancedPrompt(
        language="ru",
        category="calm",
        mood="mindful",
        prompt=(
            "Руки держат глиняную чашу с маття, зеленая пенка на поверхности образует идеальный круг. "
            "Простой деревянный стол, на нем бамбуковый венчик. Мягкий рассеянный свет сверху. "
            "Минималистичная композиция с большим количеством пустого пространства. "
            "Стиль: японская чайная церемония. Настроение: ритуал, присутствие в моменте, замедление."
        ),
        text_overlay="Ритуал важнее результата",
    ),
    AdvancedPrompt(
        language="ru",
        category="calm",
        mood="evening",
        prompt=(
            "Открытая терраса с видом на закатное море, на столике бокал белого вина и раскрытая книга. "
            "Страницы слегка колышутся от бриза. Теплый золотой свет заката окрашивает всё в медовые тона. "
            "Легкие белые занавески развеваются на ветру. Стиль: средиземноморская dolce vita. "
            "Настроение: заслуженный отдых, никуда не торопиться, вечная пятница."
        ),
        text_overlay="Когда-нибудь это будет твой вечер",
    ),
    AdvancedPrompt(
        language="ru",
        category="calm",
        mood="minimal",
        prompt=(
            "Единственный белый тюльпан в простой стеклянной вазе на белом фоне, тонкая тень падает "
            "на поверхность. Мягкий рассеянный студийный свет без жестких теней. Много пустого "
            "пространства вокруг цветка. Стиль: скандинавский минимализм, less is more. "
            "Настроение: простота, элегантность, отсутствие шума, фокус на главном."
        ),
        text_overlay="Меньше — это больше",
    ),
    # === CHALLENGING / ВЫЗЫВАЮЩИЕ (6) ===
    AdvancedPrompt(
        language="ru",
        category="challenging",
        mood="environmental",
        prompt=(
            "Белый медведь сидит на крошечной льдине посреди океана, вокруг бескрайняя темная вода "
            "без единого намека на другой лед. Серое пасмурное небо создает гнетущую атмосферу. "
            "Медведь смотрит прямо в камеру. Драматичный масштаб: огромный океан vs маленькое животное. "
            "Стиль: документальная фотография National Geographic. Настроение: одиночество, вымирание."
        ),
        text_overlay="Нам некуда идти",
    ),
    AdvancedPrompt(
        language="ru",
        category="challenging",
        mood="social",
        prompt=(
            "Ребенок с грязным лицом держит пустую миску, стоя на фоне мусорной свалки, которая уходит "
            "к горизонту. Контровой свет закатного солнца создает ореол вокруг фигуры, контрастируя "
            "с мрачностью окружения. Дым поднимается от горящих куч. Стиль: социальная документалистика. "
            "Настроение: несправедливость, призыв к действию, неудобная правда."
        ),
        text_overlay="Это тоже чьё-то детство",
    ),
    AdvancedPrompt(
        language="ru",
        category="challenging",
        mood="digital",
        prompt=(
            "Человеческое лицо разделено вертикально пополам: одна половина живая и эмоциональная, "
            "другая — пиксели и глитч-артефакты, распадающиеся в цифровой шум. Контрастное освещение "
            "подчеркивает границу между мирами. Фон — бесконечная матрица кода. Стиль: киберпанк-арт, "
            "критика диджитализации. Настроение: потеря идентичности в цифровую эпоху."
        ),
        text_overlay="Сколько тебя осталось настоящего?",
    ),
    AdvancedPrompt(
        language="ru",
        category="challenging",
        mood="time",
        prompt=(
            "Песочные часы стоят на офисном столе, но вместо песка сверху вниз сыпятся крошечные "
            "человеческие фигурки. Некоторые уже лежат кучкой внизу. На заднем плане размыто — "
            "календарь с перечеркнутыми датами. Студийное освещение, фокус на часах. "
            "Стиль: концептуальный сюрреализм. Настроение: жизнь утекает, ты не заметил."
        ),
        text_overlay="Каждый день — день чьей-то смерти",
    ),
    AdvancedPrompt(
        language="ru",
        category="challenging",
        mood="comparison",
        prompt=(
            "Экран смартфона показывает идеальную инстаграм-жизнь: пляж, коктейль, закат. "
            "Но за телефоном видна реальность — серое окно, грязная посуда, одиночество. "
            "Руки, держащие телефон, выглядят усталыми. Контраст освещения: яркий экран vs тусклая "
            "реальность. Стиль: социальная критика, deception of social media. Настроение: обман, маски."
        ),
        text_overlay="Лайки не лечат",
    ),
    AdvancedPrompt(
        language="ru",
        category="challenging",
        mood="consumption",
        prompt=(
            "Переполненная корзина из супермаркета плывет в океане среди пластикового мусора. "
            "В корзине — яркие упаковки товаров, контрастирующие с серой водой и умирающей рыбой "
            "вокруг. Пасмурное небо, тревожное освещение. Стиль: экологический сюрреализм. "
            "Настроение: потребительство убивает, неудобная связь между покупкой и последствием."
        ),
        text_overlay="Акция: 2 по цене планеты",
    ),
    # === EMOTIONAL / ЭМОЦИОНАЛЬНЫЕ (6) ===
    AdvancedPrompt(
        language="ru",
        category="emotional",
        mood="nostalgia",
        prompt=(
            "Старая детская карусель в заброшенном парке, краска облупилась, но одна лошадка "
            "всё еще ярко-красная. Туманный осенний день, желтые листья на земле. Мягкий рассеянный "
            "свет сквозь облака. В углу кадра — забытая детская игрушка. Стиль: меланхоличная "
            "ностальгия, советское детство. Настроение: утраченная невинность, время не вернуть."
        ),
        text_overlay="Мы все оттуда",
    ),
    AdvancedPrompt(
        language="ru",
        category="emotional",
        mood="love",
        prompt=(
            "Две пожилые руки с обручальными кольцами переплетены на белой больничной простыне. "
            "Кольца потертые от времени. Мягкий рассеянный свет из окна. Никаких лиц, только руки "
            "и часть простыни. Стиль: интимная портретная съемка. Настроение: вечная любовь, "
            "в болезни и здравии, тихая преданность."
        ),
        text_overlay="50 лет. Каждый день — выбор",
    ),
    AdvancedPrompt(
        language="ru",
        category="emotional",
        mood="hope",
        prompt=(
            "Маленький зеленый росток пробивается сквозь трещину в асфальте посреди серого города. "
            "Луч солнца падает именно на него, создавая контраст с тусклым окружением. "
            "Капля росы на листке. Низкий угол съемки, как будто с уровня земли. "
            "Стиль: городская поэзия. Настроение: надежда, жизнь найдет путь, сила маленьких вещей."
        ),
        text_overlay="Пробьёмся",
    ),
    AdvancedPrompt(
        language="ru",
        category="emotional",
        mood="farewell",
        prompt=(
            "Вокзал, пар от поезда, силуэт человека машет рукой вслед уходящему составу. "
            "Теплый вечерний свет фонарей создает ореолы в тумане. Пустой перрон с мокрым асфальтом, "
            "отражающим огни. Стиль: кинематографичная меланхолия, русская литература. "
            "Настроение: расставание, то, что не сказано, поезд ушёл."
        ),
        text_overlay="Следующий будет. Но не этот",
    ),
    AdvancedPrompt(
        language="ru",
        category="emotional",
        mood="pride",
        prompt=(
            "Руки рабочего, покрытые мозолями и въевшейся грязью, держат свежеиспеченный хлеб. "
            "Контраст грубых рук и нежной корочки хлеба. Теплое боковое освещение подчеркивает "
            "текстуру обоих. Фон темный, весь свет — на руках и хлебе. Стиль: честный труд. "
            "Настроение: достоинство работающего человека, гордость, неромантизированная красота."
        ),
        text_overlay="Не стыдно",
    ),
    AdvancedPrompt(
        language="ru",
        category="emotional",
        mood="reunion",
        prompt=(
            "Аэропорт, зал прилета — размытые силуэты бегут навстречу друг другу для объятий. "
            "Табло с рейсами на фоне. Естественный дневной свет из панорамных окон. "
            "Чемоданы брошены на пол в момент встречи. Стиль: документальный момент. "
            "Настроение: радость встречи, разлука окончена, дом там, где они."
        ),
        text_overlay="Добро пожаловать домой",
    ),
    # === MEMES / ПОСТИРОНИЯ (7) ===
    AdvancedPrompt(
        language="ru",
        category="meme",
        mood="relatable",
        prompt=(
            "Собака породы сиба-ину сидит за офисным столом в наушниках, смотрит в камеру "
            "с выражением «я видел некоторое дерьмо». На мониторе — Excel с миллионом строк. "
            "Офисное освещение, чашка с надписью «Держись». Стиль: doge meme meets corporate. "
            "Настроение: экзистенциальная усталость, но с юмором, понедельник."
        ),
        text_overlay="Созвон можно было бы сделать письмом",
    ),
    AdvancedPrompt(
        language="ru",
        category="meme",
        mood="chaos",
        prompt=(
            "Горящая комната, в которой пёс в костюме говорит «это нормально», держа чашку кофе. "
            "Всё вокруг в огне, но пёс абсолютно спокоен. Яркий контраст между хаосом и невозмутимостью. "
            "Стиль: This Is Fine meme, но фотореалистично. Настроение: отрицание реальности, "
            "типичный 2024, всё горит но мы продолжаем."
        ),
        text_overlay="Квартал закроем",
    ),
    AdvancedPrompt(
        language="ru",
        category="meme",
        mood="ironic",
        prompt=(
            "Кот в костюме сидит во главе стола переговоров, все места вокруг занимают люди в костюмах, "
            "которые внимательно слушают и записывают. На флипчарте — каракули. "
            "Серьезное корпоративное освещение. Стиль: когда притворяешься, что понимаешь. "
            "Настроение: самозванец, fake it till you make it."
        ),
        text_overlay="Синергия блокчейн-решений в Q4",
    ),
    AdvancedPrompt(
        language="ru",
        category="meme",
        mood="absurd",
        prompt=(
            "Человек стоит в супермаркете перед холодильником с продуктами, дверь открыта 10 минут, "
            "за ним очередь из раздраженных покупателей. Лицо — глубокая философская задумчивость. "
            "Холодный свет из холодильника на лице. Стиль: бытовой сюрреализм. "
            "Настроение: микро-решения как экзистенциальный выбор."
        ),
        text_overlay="Брать или не брать молоко",
    ),
    AdvancedPrompt(
        language="ru",
        category="meme",
        mood="dark",
        prompt=(
            "Человек обнимает гигантскую таблетку антидепрессанта как плюшевую игрушку на кровати. "
            "Комната в полумраке, единственный свет — от телевизора с помехами. "
            "Много подушек и одеял вокруг. Стиль: millennial depression aesthetic. "
            "Настроение: нормализация того, что не нормально, юмор как копинг."
        ),
        text_overlay="Лучший друг интроверта",
    ),
    AdvancedPrompt(
        language="ru",
        category="meme",
        mood="zoomer",
        prompt=(
            "Скелет сидит за компьютером, на экране — крутящийся значок загрузки. Календарь на стене "
            "показывает прошлый год. Паутина в углах. Тусклое освещение. На столе — пустые банки "
            "энергетиков. Стиль: waiting skeleton meme фотореализм. Настроение: бесконечное ожидание, "
            "ответа на резюме, загрузки, чего угодно."
        ),
        text_overlay="Ждём ответа от HR",
    ),
    AdvancedPrompt(
        language="ru",
        category="meme",
        mood="self_aware",
        prompt=(
            "Человек смотрит на два красных глаза кнопки: одна говорит «лечь спать вовремя», "
            "другая — «посмотреть ещё одно видео». Рука тянется ко второй. Пот на лбу. "
            "Драматичное освещение снизу как в фильме ужасов. Стиль: мем с двумя кнопками, "
            "но синематик. Настроение: ежедневный провал силы воли."
        ),
        text_overlay="Каждую ночь один и тот же выбор",
    ),
]

# ============================================================================
# ENGLISH PROMPTS (40) - Gen Z humor, minimalist, action-oriented
# ============================================================================

PROMPTS_EN: list[AdvancedPrompt] = [
    # === SELLING / COMMERCIAL (8) ===
    AdvancedPrompt(
        language="en",
        category="selling",
        mood="luxury",
        prompt=(
            "A flagship smartphone with an edge-to-edge display floats above a mirror-black obsidian surface, "
            "its brushed titanium frame catching gradients of deep violet transitioning to warm gold. "
            "Microscopic dust particles dance in the spotlight beam, giving the scene a museum-exhibit quality. "
            "Deep shadows accentuate every precise edge and curve. Style: minimalist tech luxury. "
            "Mood: aspirational, exclusive, object of desire."
        ),
        text_overlay="For Those Who Know",
    ),
    AdvancedPrompt(
        language="en",
        category="selling",
        mood="fomo",
        prompt=(
            "A stack of golden coins explodes in slow motion against a pitch-black void, each coin catching "
            "sharp directional light from above. Some coins have already landed in artful disorder on a "
            "reflective surface below. Hard side lighting creates dramatic shadows and brilliant highlights. "
            "Cinematic composition reminiscent of investment bank advertising. Mood: missed opportunity, urgency."
        ),
        text_overlay="Someone's Getting Rich Right Now. Not You",
    ),
    AdvancedPrompt(
        language="en",
        category="selling",
        mood="cozy",
        prompt=(
            "A perfectly crafted oat milk latte with a fern leaf art design sits on a reclaimed wood table "
            "by a rain-streaked window, beyond which autumn leaves blur in bokeh. Warm golden light streams "
            "through, creating soft shadows and gentle highlights on the ceramic cup. An open Moleskine journal "
            "lies nearby. Style: Brooklyn coffee shop aesthetic. Mood: pause, breathe, main character moment."
        ),
        text_overlay="Touch Grass Later. Coffee First",
    ),
    AdvancedPrompt(
        language="en",
        category="selling",
        mood="premium",
        prompt=(
            "A matte black credit card with a single rose-gold logo rests on a slab of Nero Marquina marble "
            "with dramatic white veining. A single overhead spotlight creates a museum-like focus on the card, "
            "surrounding darkness suggesting a private vault. Style: quiet luxury, stealth wealth. "
            "Shot from 45 degrees above. Mood: if you know, you know."
        ),
        text_overlay="No Waitlist. By Invitation Only",
    ),
    AdvancedPrompt(
        language="en",
        category="selling",
        mood="speed",
        prompt=(
            "A delivery rider on an electric bike blazes through neon-lit city streets at night, motion blur "
            "streaking the background while the glowing orange insulated bag stays sharp. Long exposure creates "
            "light trails from headlights and storefronts. Low angle, dynamic action movie framing. "
            "Style: cyberpunk delivery. Mood: speed, urban pulse, instant gratification."
        ),
        text_overlay="15 Minutes Or It's On Us",
    ),
    AdvancedPrompt(
        language="en",
        category="selling",
        mood="wellness",
        prompt=(
            "A fresh green smoothie in a clear glass shows visible layers of spinach, mango, and chia seeds, "
            "condensation droplets running down the sides. It sits on white Carrara marble surrounded by "
            "scattered mint leaves and lime wedges. Bright natural side light creates clean shadows. "
            "Style: clean wellness brand photography. Mood: glow-up, self-care, that girl aesthetic."
        ),
        text_overlay="Your Body Keeps Score. Feed It Right",
    ),
    AdvancedPrompt(
        language="en",
        category="selling",
        mood="gaming",
        prompt=(
            "An RGB mechanical keyboard and wireless mouse bathed in red-purple light from a monitor showing "
            "a blurred game UI. A player's hand grips the mouse with competitive intensity. Atmospheric haze "
            "adds volume to the light beams. Neon reflections on glossy surfaces. Style: esports broadcast. "
            "Low angle for power. Mood: ranked anxiety, one more game, built different."
        ),
        text_overlay="Casuals Cry. Legends Queue",
    ),
    AdvancedPrompt(
        language="en",
        category="selling",
        mood="wanderlust",
        prompt=(
            "A passport and boarding pass rest on a gate-side table in an airport terminal, a jet visible "
            "through floor-to-ceiling windows in golden sunrise light. A takeaway coffee cup sits nearby, "
            "name handwritten on the sleeve. Soft morning glow creates warmth and anticipation. Light haze "
            "on the horizon. Style: travel content creator aesthetic. Mood: anywhere but here, new chapter."
        ),
        text_overlay="The World's Not Gonna See Itself",
    ),
    # === BOLD / PROVOCATIVE (7) ===
    AdvancedPrompt(
        language="en",
        category="bold",
        mood="aggressive",
        prompt=(
            "A massive chrome bull sculpture mid-charge against a backdrop of collapsing stock charts and "
            "shattered glass, its eyes glowing with red laser intensity. Digital numbers and debris fly "
            "through the air. Dramatic under-lighting creates menacing shadows. Epic blockbuster scale. "
            "Style: financial apocalypse marketing. Mood: dominate, conquer, bull market energy."
        ),
        text_overlay="Weak Hands Sell. You Buy",
    ),
    AdvancedPrompt(
        language="en",
        category="bold",
        mood="ambition",
        prompt=(
            "A figure in a hoodie stands with their back to camera on a skyscraper rooftop, overlooking "
            "a sea of city lights below. Wind ripples the fabric. Harsh backlight from billboard screens "
            "creates a dramatic silhouette. Wide angle emphasizes the scale of the city beneath. "
            "Style: hustle culture hero shot. Mood: loneliness at the top, grind now shine later."
        ),
        text_overlay="They're Sleeping. You're Building",
    ),
    AdvancedPrompt(
        language="en",
        category="bold",
        mood="rebellious",
        prompt=(
            "A middle finger sculpted entirely from hundred-dollar bills rises against a graffiti-covered "
            "concrete wall. Hard side lighting emphasizes the texture of both money and urban decay. "
            "A few bills scatter from the base. Style: street art meets capitalism critique. "
            "Mood: provocation, f the system, money is freedom."
        ),
        text_overlay="Opinions From Broke People Aren't Opinions",
    ),
    AdvancedPrompt(
        language="en",
        category="bold",
        mood="dark_humor",
        prompt=(
            "A luxurious gold-plated coffin stands in a car dealership showroom between a Ferrari and "
            "Lamborghini, spotlit like a premium vehicle with a price tag on a stand. The polished floor "
            "reflects all three objects. Sterile showroom lighting. Style: surreal dark comedy. "
            "Mood: memento mori with sarcasm, rest when you're dead."
        ),
        text_overlay="Grind 24/7. Rest Later",
    ),
    AdvancedPrompt(
        language="en",
        category="bold",
        mood="competition",
        prompt=(
            "Two boxers face off inches apart, a smartphone suspended between them in mid-air. Sweat glistens, "
            "eyes locked with fierce intensity. Harsh overhead ring lighting creates dramatic shadows under "
            "eyes and cheekbones. Pre-fight tension electricity. Style: UFC promotional photography. "
            "Mood: there is no silver medal, winner takes all."
        ),
        text_overlay="Second Place Is First Loser",
    ),
    AdvancedPrompt(
        language="en",
        category="bold",
        mood="satire",
        prompt=(
            "An office worker in a suit sits in a pristine white cubicle, but their face is a smile emoji "
            "taped on with visible tape edges. The desk holds only a laptop and a small cactus. "
            "Flat fluorescent overhead lighting, no shadows. Style: corporate surrealism. "
            "Mood: toxic positivity, everything is fine when nothing is."
        ),
        text_overlay="Living My Best Life",
    ),
    AdvancedPrompt(
        language="en",
        category="bold",
        mood="flex",
        prompt=(
            "A thick stack of cash held by a rubber band with Porsche keys and fob tossed casually on top, "
            "all sitting on a marble nightclub bar. Blurred silhouettes and colored spotlights in background. "
            "Sharp focus on money and keys, heavy bokeh behind. Style: influencer flex, stealth wealth "
            "parody. Mood: shameless, loud money, no apologies."
        ),
        text_overlay="Humility Is A Poor Person's Trait",
    ),
    # === CALM / SERENE (6) ===
    AdvancedPrompt(
        language="en",
        category="calm",
        mood="zen",
        prompt=(
            "A single meditation stone rests in perfectly raked sand of a Japanese zen garden, concentric "
            "circles radiating outward. Soft morning mist creates depth and mystery. Muted earth tones "
            "and delicate natural light. Bamboo grove silhouette in the distant background. "
            "Style: wabi-sabi minimalism. Mood: inner stillness, present moment, digital detox."
        ),
        text_overlay="Breathe",
    ),
    AdvancedPrompt(
        language="en",
        category="calm",
        mood="escape",
        prompt=(
            "A weathered wooden dock extends into a misty morning lake surrounded by evergreen forest. "
            "A fishing rod and thermos have been left on the dock. Soft diffused light penetrates the fog, "
            "creating a gentle luminous glow. Perfect mirror reflection on still water. Muted gray-blue "
            "and green palette. Style: Pacific Northwest cabin aesthetic. Mood: off-grid, unreachable."
        ),
        text_overlay="No Signal Here",
    ),
    AdvancedPrompt(
        language="en",
        category="calm",
        mood="hygge",
        prompt=(
            "A fluffy ginger cat curled up on a window seat, snow falling gently outside. A steaming mug of "
            "hot cocoa nearby, wisps of steam rising. Warm lamp light creates golden tones throughout. "
            "A chunky knit blanket drapes at the frame edge. Shallow depth of field on the cat. "
            "Style: Scandinavian hygge. Mood: safe, warm, nowhere to be."
        ),
        text_overlay="Already Home",
    ),
    AdvancedPrompt(
        language="en",
        category="calm",
        mood="ritual",
        prompt=(
            "Hands cradling a handmade ceramic matcha bowl, green foam forming a perfect circle on the surface. "
            "Simple wooden table, bamboo whisk beside the bowl. Soft diffused overhead light. "
            "Minimalist composition with generous negative space. Style: Japanese tea ceremony. "
            "Mood: ritual over result, presence, intentional slowness."
        ),
        text_overlay="The Process Is The Point",
    ),
    AdvancedPrompt(
        language="en",
        category="calm",
        mood="golden_hour",
        prompt=(
            "An open terrace overlooking a sunset sea, a glass of white wine and an open book on a small table. "
            "Pages flutter slightly in the breeze. Golden hour light bathes everything in honey tones. "
            "Sheer white curtains billow gently. Style: Mediterranean dolce vita. "
            "Mood: earned rest, nowhere to rush, endless Friday."
        ),
        text_overlay="Someday This Will Be Your View",
    ),
    AdvancedPrompt(
        language="en",
        category="calm",
        mood="minimal",
        prompt=(
            "A single white tulip in a simple clear glass vase against a pure white background, casting "
            "a delicate shadow. Soft diffused studio light, no harsh edges. Abundant negative space "
            "surrounding the flower. Style: Scandinavian minimalism, less is more. "
            "Mood: clarity, elegance, signal in the noise."
        ),
        text_overlay="Less. But Better",
    ),
    # === CHALLENGING / THOUGHT-PROVOKING (6) ===
    AdvancedPrompt(
        language="en",
        category="challenging",
        mood="climate",
        prompt=(
            "A polar bear sits on a tiny ice floe in the middle of endless dark ocean, no other ice visible "
            "to the horizon. Gray overcast sky creates an oppressive atmosphere. The bear looks directly "
            "at the camera. Dramatic scale: vast ocean vs small animal. Style: National Geographic "
            "documentary. Mood: isolation, extinction, inconvenient truth."
        ),
        text_overlay="We Have Nowhere Else To Go",
    ),
    AdvancedPrompt(
        language="en",
        category="challenging",
        mood="inequality",
        prompt=(
            "A child with a dirty face holds an empty bowl, standing against a mountainous landfill extending "
            "to the horizon. Backlit by setting sun creating a halo around the small figure, contrasting "
            "the grim surroundings. Smoke rises from burning piles. Style: social documentary photography. "
            "Mood: injustice, call to action, uncomfortable privilege."
        ),
        text_overlay="This Is Also Someone's Childhood",
    ),
    AdvancedPrompt(
        language="en",
        category="challenging",
        mood="identity",
        prompt=(
            "A human face split vertically: one half alive and emotional, the other half pixelating and "
            "fragmenting into digital noise and glitch artifacts. Contrasting lighting emphasizes the "
            "boundary between worlds. Background: infinite matrix of scrolling code. Style: cyberpunk art, "
            "digitalization critique. Mood: identity loss in the algorithm age."
        ),
        text_overlay="How Much Of You Is Still Real?",
    ),
    AdvancedPrompt(
        language="en",
        category="challenging",
        mood="mortality",
        prompt=(
            "An hourglass sits on an office desk, but instead of sand, tiny human figures fall from top to "
            "bottom, some already piled at the base. Blurred background shows a calendar with crossed-out "
            "dates. Studio lighting focused on the hourglass. Style: conceptual surrealism. "
            "Mood: time slipping away, you didn't notice."
        ),
        text_overlay="Every Day Is Someone's Last Day",
    ),
    AdvancedPrompt(
        language="en",
        category="challenging",
        mood="authenticity",
        prompt=(
            "A smartphone screen shows a perfect Instagram life: beach, cocktail, sunset. But behind the phone, "
            "reality is visible: gray window, dirty dishes, lonely room. The hands holding the phone look "
            "exhausted. Lighting contrast: bright screen vs dim reality. Style: social media critique. "
            "Mood: deception, curated lives, the lie we all tell."
        ),
        text_overlay="Likes Don't Heal",
    ),
    AdvancedPrompt(
        language="en",
        category="challenging",
        mood="consumption",
        prompt=(
            "An overflowing shopping cart floats in an ocean among plastic debris. The cart is full of "
            "brightly colored consumer products, contrasting with gray water and dying fish around it. "
            "Overcast sky, ominous lighting. Style: ecological surrealism. "
            "Mood: consumerism kills, uncomfortable link between buying and consequence."
        ),
        text_overlay="Sale: Buy 2 Pay With 1 Planet",
    ),
    # === EMOTIONAL / HEARTFELT (6) ===
    AdvancedPrompt(
        language="en",
        category="emotional",
        mood="nostalgia",
        prompt=(
            "An old carousel in an abandoned amusement park, paint peeling, but one horse still bright red. "
            "Foggy autumn day, yellow leaves scattered on the ground. Soft diffused light through clouds. "
            "A forgotten stuffed animal in the corner of the frame. Style: melancholic nostalgia. "
            "Mood: lost innocence, time doesn't wait, childhood was here."
        ),
        text_overlay="We All Came From Somewhere",
    ),
    AdvancedPrompt(
        language="en",
        category="emotional",
        mood="devotion",
        prompt=(
            "Two elderly hands with worn wedding bands intertwined on white hospital sheets. The rings "
            "are dulled from decades of wear. Soft diffused window light. No faces visible, just the hands "
            "and bed linen. Style: intimate portrait photography. Mood: eternal love, in sickness and "
            "health, quiet devotion that lasts."
        ),
        text_overlay="50 Years. Every Day A Choice",
    ),
    AdvancedPrompt(
        language="en",
        category="emotional",
        mood="resilience",
        prompt=(
            "A tiny green sprout pushes through a crack in gray city asphalt, surrounded by concrete. "
            "A single sunbeam falls exactly on it, contrasting with the dull surroundings. A dewdrop "
            "glistens on its leaf. Low angle, ground-level perspective. Style: urban poetry. "
            "Mood: hope, life finds a way, strength in small things."
        ),
        text_overlay="We'll Make It Through",
    ),
    AdvancedPrompt(
        language="en",
        category="emotional",
        mood="departure",
        prompt=(
            "A train station platform, steam from a locomotive, a silhouette waving goodbye to a departing "
            "train. Warm evening lamplight creates halos in the mist. Empty wet platform reflecting the "
            "lights. Style: cinematic melancholy. Mood: farewell, things unsaid, the one that left."
        ),
        text_overlay="There'll Be Another. But Not This One",
    ),
    AdvancedPrompt(
        language="en",
        category="emotional",
        mood="dignity",
        prompt=(
            "Calloused, dirt-stained worker's hands hold a freshly baked loaf of bread. The contrast "
            "between rough hands and soft bread crust. Warm side lighting highlights the texture of both. "
            "Dark background, all focus on hands and bread. Style: honest labor portrait. "
            "Mood: working class dignity, pride, unglamorous beauty."
        ),
        text_overlay="Nothing To Be Ashamed Of",
    ),
    AdvancedPrompt(
        language="en",
        category="emotional",
        mood="reunion",
        prompt=(
            "Airport arrivals hall, blurred figures running toward each other for an embrace. Flight board "
            "visible in background. Natural daylight from panoramic windows. Abandoned suitcases on the "
            "floor in the moment of meeting. Style: documentary candid moment. "
            "Mood: joy of reunion, separation over, home is where they are."
        ),
        text_overlay="Welcome Home",
    ),
    # === MEMES / POST-IRONY (7) ===
    AdvancedPrompt(
        language="en",
        category="meme",
        mood="relatable",
        prompt=(
            "A Shiba Inu dog sits at an office desk wearing noise-canceling headphones, staring at the camera "
            "with a 'I've seen things' expression. Monitor shows an Excel spreadsheet with endless rows. "
            "Office fluorescent lighting, coffee mug reads 'Hang In There'. Style: corporate doge. "
            "Mood: existential fatigue but make it cute, Monday energy."
        ),
        text_overlay="This Meeting Could've Been An Email",
    ),
    AdvancedPrompt(
        language="en",
        category="meme",
        mood="denial",
        prompt=(
            "A dog in a business suit sits in a room engulfed in flames, calmly holding a coffee cup, "
            "saying 'this is fine'. Everything around is on fire but the dog is unbothered. Sharp contrast "
            "between chaos and calm. Style: photorealistic This Is Fine meme. "
            "Mood: denial, typical 2024, everything's burning but we continue."
        ),
        text_overlay="We'll Hit Our Targets",
    ),
    AdvancedPrompt(
        language="en",
        category="meme",
        mood="imposter",
        prompt=(
            "A cat in a suit sits at the head of a boardroom table, surrounded by humans in business attire "
            "who are taking notes intently. A flipchart shows incomprehensible scribbles. Serious corporate "
            "lighting. Style: imposter syndrome visualization. Mood: fake it till you make it, nobody knows."
        ),
        text_overlay="Synergizing Blockchain Solutions In Q4",
    ),
    AdvancedPrompt(
        language="en",
        category="meme",
        mood="overthinking",
        prompt=(
            "A person stands in a supermarket aisle, refrigerator door open for way too long, a line of "
            "annoyed shoppers behind them. Face shows deep philosophical contemplation. Cold fridge light "
            "illuminates their face. Style: everyday surrealism. "
            "Mood: micro-decisions as existential crisis, overthinking champion."
        ),
        text_overlay="To Oat Milk Or Not To Oat Milk",
    ),
    AdvancedPrompt(
        language="en",
        category="meme",
        mood="coping",
        prompt=(
            "A person hugs a giant antidepressant pill like a teddy bear in bed. Room in semi-darkness, "
            "only light from a TV showing static. Surrounded by pillows and blankets. "
            "Style: millennial/gen-z depression aesthetic. Mood: normalizing the not-normal, humor as coping."
        ),
        text_overlay="Introvert's Best Friend",
    ),
    AdvancedPrompt(
        language="en",
        category="meme",
        mood="waiting",
        prompt=(
            "A skeleton sits at a computer desk, screen showing an endless loading spinner. Wall calendar "
            "shows last year's date. Cobwebs in corners. Dim lighting. Empty energy drink cans scattered. "
            "Style: photorealistic waiting skeleton meme. Mood: eternal waiting, for HR response, "
            "for loading, for anything."
        ),
        text_overlay="Still Waiting On That Email Back",
    ),
    AdvancedPrompt(
        language="en",
        category="meme",
        mood="self_sabotage",
        prompt=(
            "A person sweating intensely looks at two red buttons: one says 'Go To Bed On Time', the other "
            "'One More Episode'. Hand clearly reaching for the second one. Dramatic horror movie under-lighting. "
            "Style: cinematic two buttons meme. Mood: daily willpower failure, self-aware destruction."
        ),
        text_overlay="Same Choice Every Night",
    ),
]

# ============================================================================
# SPANISH PROMPTS (40) - Latin warmth, passion, family values, emotional depth
# ============================================================================

PROMPTS_ES: list[AdvancedPrompt] = [
    # === SELLING / COMERCIALES (8) ===
    AdvancedPrompt(
        language="es",
        category="selling",
        mood="luxury",
        prompt=(
            "Un smartphone insignia con pantalla sin bordes flota sobre una superficie de obsidiana negra "
            "espejada, su marco de titanio cepillado captura gradientes de violeta profundo a dorado cálido. "
            "Partículas de polvo microscópicas danzan en el haz de luz, dando una calidad de exhibición "
            "de museo. Sombras profundas acentúan cada borde preciso. Estilo: lujo tecnológico minimalista. "
            "Estado de ánimo: aspiracional, exclusivo, objeto de deseo."
        ),
        text_overlay="Para los que saben",
    ),
    AdvancedPrompt(
        language="es",
        category="selling",
        mood="urgency",
        prompt=(
            "Una pila de monedas doradas explota en cámara lenta contra un fondo negro absoluto, cada moneda "
            "atrapando luz direccional desde arriba. Algunas ya han caído en desorden artístico abajo. "
            "Iluminación lateral dura crea sombras dramáticas. Composición cinematográfica estilo "
            "publicidad de banca de inversión. Ánimo: oportunidad perdida, urgencia, el tiempo es oro."
        ),
        text_overlay="Alguien se está haciendo rico ahora. No eres tú",
    ),
    AdvancedPrompt(
        language="es",
        category="selling",
        mood="comfort",
        prompt=(
            "Un café con leche perfectamente elaborado con arte latte de hoja descansa en una mesa de madera "
            "junto a una ventana empañada por la lluvia, hojas de otoño difuminadas afuera en bokeh. "
            "Luz dorada cálida entra creando sombras suaves. Una libreta Moleskine abierta al lado. "
            "Estilo: cafetería de barrio con encanto. Ánimo: pausa, respira, momento para ti."
        ),
        text_overlay="El mundo puede esperar. Primero el café",
    ),
    AdvancedPrompt(
        language="es",
        category="selling",
        mood="family",
        prompt=(
            "Una mesa de domingo llena de platos caseros: paella humeante en el centro, pan recién horneado, "
            "aceitunas, vino tinto. Manos de diferentes generaciones alcanzando los platos. Luz de ventana "
            "lateral crea un ambiente cálido dorado. Mantel de lino arrugado, copas medio llenas. "
            "Estilo: tradición mediterránea, familia. Ánimo: herencia, amor en cada plato, domingo eterno."
        ),
        text_overlay="La receta de la abuela. Sin sustitutos",
    ),
    AdvancedPrompt(
        language="es",
        category="selling",
        mood="speed",
        prompt=(
            "Un repartidor en bicicleta eléctrica cruza calles nocturnas iluminadas con neón, su silueta "
            "borrosa por la velocidad mientras la bolsa térmica naranja brillante permanece nítida. "
            "Exposición larga crea trazos de luces de faros y escaparates. Ángulo bajo, dinámico. "
            "Estilo: delivery ciberpunk urbano. Ánimo: rapidez, pulso urbano, hambre no espera."
        ),
        text_overlay="20 minutos o gratis. Sin excusas",
    ),
    AdvancedPrompt(
        language="es",
        category="selling",
        mood="passion",
        prompt=(
            "Zapatos de flamenco rojos con tacones gastados descansan sobre un suelo de madera oscura, "
            "polvo de baile visible en el aire iluminado por un foco teatral desde arriba. Sombras "
            "dramáticas, atmósfera de tablao vacío después de la función. Una rosa roja marchita cerca. "
            "Estilo: pasión española, arte que duele. Ánimo: entrega total, el baile como vida."
        ),
        text_overlay="El arte cuesta. ¿Tú qué das?",
    ),
    AdvancedPrompt(
        language="es",
        category="selling",
        mood="health",
        prompt=(
            "Un batido verde fresco en vaso transparente muestra capas de espinaca, mango y chía, gotas "
            "de condensación bajando por los lados. Sobre mármol blanco rodeado de hojas de menta y "
            "rodajas de limón. Luz natural brillante lateral crea sombras limpias. Estilo: wellness "
            "mediterráneo. Ánimo: energía, cuidado personal, decisión consciente."
        ),
        text_overlay="Tu cuerpo lleva la cuenta. Aliméntalo bien",
    ),
    AdvancedPrompt(
        language="es",
        category="selling",
        mood="fiesta",
        prompt=(
            "Una barra de bar con cócteles coloridos brillando bajo luces ultravioleta, manos brindando "
            "en el aire, confeti cayendo. El bartender en acción borrosa al fondo. Reflejos en el cristal "
            "y el metal de la barra. Estilo: noche de fiesta latina. Ánimo: celebración, la vida es ahora, "
            "mañana no existe."
        ),
        text_overlay="La vida son dos días. Hoy es uno",
    ),
    # === BOLD / ATREVIDOS (7) ===
    AdvancedPrompt(
        language="es",
        category="bold",
        mood="aggressive",
        prompt=(
            "Un toro de acero cromado masivo en pose de embestida frente a gráficos bursátiles que colapsan, "
            "sus ojos brillan con intensidad láser roja. Números digitales y escombros vuelan por el aire. "
            "Iluminación dramática desde abajo crea sombras amenazantes. Escala épica de blockbuster. "
            "Estilo: apocalipsis financiero. Ánimo: dominación, mercado alcista, sin piedad."
        ),
        text_overlay="Los débiles venden. Tú compras",
    ),
    AdvancedPrompt(
        language="es",
        category="bold",
        mood="ambition",
        prompt=(
            "Una figura en sudadera de espaldas a la cámara mira una ciudad de luces desde la azotea de "
            "un rascacielos, el viento agita la tela. Mar de luces urbanas abajo. Contraluz duro de "
            "pantallas publicitarias crea silueta dramática. Ángulo amplio para escala. "
            "Estilo: héroe del hustle. Ánimo: soledad en la cima, mientras duermen yo construyo."
        ),
        text_overlay="Mientras duermen, yo construyo",
    ),
    AdvancedPrompt(
        language="es",
        category="bold",
        mood="rebellion",
        prompt=(
            "Un dedo medio esculpido completamente con billetes de euro se alza contra una pared de "
            "hormigón cubierta de grafiti. Luz lateral dura enfatiza la textura del dinero y la pared. "
            "Algunos billetes se dispersan desde la base. Estilo: arte callejero contra capitalismo. "
            "Ánimo: provocación, que les jodan, el dinero es libertad."
        ),
        text_overlay="Las opiniones de los pobres no cuentan",
    ),
    AdvancedPrompt(
        language="es",
        category="bold",
        mood="dark_humor",
        prompt=(
            "Un ataúd dorado de lujo está en un concesionario entre un Ferrari y un Lamborghini, "
            "iluminado como un vehículo premium con etiqueta de precio. El suelo brillante refleja "
            "los tres objetos. Iluminación estéril de showroom. Estilo: comedia negra surrealista. "
            "Ánimo: memento mori con sarcasmo, descansarás cuando mueras."
        ),
        text_overlay="24/7. Ya descansarás",
    ),
    AdvancedPrompt(
        language="es",
        category="bold",
        mood="challenge",
        prompt=(
            "Dos boxeadores cara a cara antes del combate, un smartphone suspendido entre ellos. Sudor "
            "brillante, miradas de intensidad feroz. Luz cenital dura de ring crea sombras bajo ojos "
            "y pómulos. Tensión de pre-combate. Estilo: promoción UFC. Ánimo: sin segundo lugar, "
            "el ganador se lo lleva todo."
        ),
        text_overlay="El segundo es el primer perdedor",
    ),
    AdvancedPrompt(
        language="es",
        category="bold",
        mood="street",
        prompt=(
            "Un graffitero de espaldas rocía una pared en un callejón nocturno, su spray crea una nube "
            "de color que brilla bajo una farola. Murales vibrantes cubren las paredes circundantes. "
            "Charcos reflejan las luces urbanas. Estilo: cultura urbana latina. "
            "Ánimo: expresión, las calles hablan, arte ilegal es arte libre."
        ),
        text_overlay="Las paredes tienen voz",
    ),
    AdvancedPrompt(
        language="es",
        category="bold",
        mood="matador",
        prompt=(
            "Un traje de luces dorado colgado en un perchero de madera vieja, capote rojo sangre doblado "
            "al lado, estoque brillante apoyado contra la pared. Luz de vela crea sombras dramáticas. "
            "Arena vacía visible por una ventana. Estilo: ritual antes de la batalla. "
            "Ánimo: valentía, enfrentar la muerte, gloria o nada."
        ),
        text_overlay="El miedo es para los que miran",
    ),
    # === CALM / TRANQUILOS (6) ===
    AdvancedPrompt(
        language="es",
        category="calm",
        mood="siesta",
        prompt=(
            "Una hamaca de red cuelga entre dos naranjos en un patio andaluz con azulejos, un sombrero "
            "de paja descansa en el asiento. Sombras de hojas crean patrones en el suelo blanco. "
            "Luz de mediodía suave filtrada por las hojas. Una jarra de sangría en una mesita cercana. "
            "Estilo: siesta mediterránea perfecta. Ánimo: descanso, el tiempo se detiene, paz."
        ),
        text_overlay="El mundo puede esperar",
    ),
    AdvancedPrompt(
        language="es",
        category="calm",
        mood="beach",
        prompt=(
            "Dos sillas de playa vacías frente al mar Caribe turquesa, una sombrilla de paja da sombra. "
            "Dos mojitos sudando sobre la mesa entre las sillas. Huellas de pies en la arena llevan al "
            "agua. Luz de atardecer dorada crea largas sombras. Estilo: paraíso tropical. "
            "Ánimo: escapada, todo lo que necesitas está aquí."
        ),
        text_overlay="Aquí no llegan los emails",
    ),
    AdvancedPrompt(
        language="es",
        category="calm",
        mood="abuela",
        prompt=(
            "Manos arrugadas de abuela amasan pan en una tabla de madera vieja cubierta de harina. "
            "Luz de ventana lateral cálida ilumina la escena. Delantal floral, cocina rústica al fondo "
            "borroso. Masa suave y elástica entre los dedos. Estilo: tradición familiar, amor casero. "
            "Ánimo: herencia, recetas sin medir, el amor tiene sabor."
        ),
        text_overlay="El secreto está en las manos",
    ),
    AdvancedPrompt(
        language="es",
        category="calm",
        mood="pueblo",
        prompt=(
            "Una calle empedrada de pueblo blanco al atardecer, geranios rojos en macetas de barro, "
            "una puerta azul antigua entreabierta. Gato durmiendo en un escalón. Luz dorada del ocaso "
            "pinta las paredes encaladas. Nadie a la vista, silencio. Estilo: España profunda, raíces. "
            "Ánimo: simplicidad, donde el tiempo va despacio, hogar."
        ),
        text_overlay="De aquí venimos",
    ),
    AdvancedPrompt(
        language="es",
        category="calm",
        mood="vineyard",
        prompt=(
            "Viñedos que se extienden hasta el horizonte al amanecer, hileras perfectas de vides con "
            "racimos de uvas maduras. Niebla baja entre las plantas crea profundidad. Luz rosada del "
            "alba. Una cesta de mimbre medio llena de uvas en primer plano. Estilo: La Rioja eterna. "
            "Ánimo: paciencia, la tierra da, tradición generacional."
        ),
        text_overlay="Las cosas buenas llevan tiempo",
    ),
    AdvancedPrompt(
        language="es",
        category="calm",
        mood="guitar",
        prompt=(
            "Una guitarra española vieja apoyada contra una silla de madera en un patio sombreado, "
            "su madera gastada cuenta historias. Jazmín trepando por la pared al fondo. Luz de tarde "
            "filtrada crea sombras suaves. Un vaso de vino tinto olvidado en el suelo. "
            "Estilo: melancolía hermosa. Ánimo: canciones no cantadas, tiempo detenido."
        ),
        text_overlay="La música está en el silencio",
    ),
    # === CHALLENGING / DESAFIANTES (6) ===
    AdvancedPrompt(
        language="es",
        category="challenging",
        mood="climate",
        prompt=(
            "Un oso polar sentado en un pequeño témpano de hielo en medio de un océano oscuro sin fin, "
            "ningún otro hielo visible hasta el horizonte. Cielo gris plomizo crea atmósfera opresiva. "
            "El oso mira directamente a la cámara. Escala dramática: océano vasto vs animal pequeño. "
            "Estilo: documental National Geographic. Ánimo: aislamiento, extinción, verdad incómoda."
        ),
        text_overlay="No tenemos otro sitio",
    ),
    AdvancedPrompt(
        language="es",
        category="challenging",
        mood="migration",
        prompt=(
            "Un bote inflable sobrecargado de personas cruza un mar oscuro de noche, la única luz viene "
            "de un barco de rescate en el horizonte lejano. Olas amenazan la pequeña embarcación. "
            "Rostros tensos visibles en la oscuridad. Estilo: fotoperiodismo de crisis. "
            "Ánimo: desesperación, humanidad, frontera entre vida y muerte."
        ),
        text_overlay="Nadie elige este viaje",
    ),
    AdvancedPrompt(
        language="es",
        category="challenging",
        mood="digital",
        prompt=(
            "Un rostro humano dividido verticalmente: una mitad viva y emocional, la otra pixelada y "
            "fragmentándose en ruido digital y artefactos glitch. Iluminación contrastante enfatiza "
            "la frontera. Fondo: matriz infinita de código. Estilo: arte ciberpunk crítico. "
            "Ánimo: pérdida de identidad en la era del algoritmo."
        ),
        text_overlay="¿Cuánto de ti sigue siendo real?",
    ),
    AdvancedPrompt(
        language="es",
        category="challenging",
        mood="inequality",
        prompt=(
            "Vista dividida: a la izquierda, niños jugando en un parque lujoso con equipamiento nuevo; "
            "a la derecha, niños en un descampado con basura jugando con una pelota desinflada. "
            "Mismo cielo azul sobre ambos. Iluminación idéntica. Estilo: contraste social directo. "
            "Ánimo: injusticia, código postal es destino, misma infancia diferente vida."
        ),
        text_overlay="Mismo sol. Distinto mundo",
    ),
    AdvancedPrompt(
        language="es",
        category="challenging",
        mood="elder",
        prompt=(
            "Una persona mayor sentada sola en un banco de residencia, mirando por la ventana mientras "
            "afuera la vida pasa: familias, niños jugando. Un teléfono viejo en su regazo sin llamadas. "
            "Luz de ventana fría, interior institucional. Estilo: documental social. "
            "Ánimo: abandono, soledad de los mayores, familia olvidada."
        ),
        text_overlay="Un día serás tú",
    ),
    AdvancedPrompt(
        language="es",
        category="challenging",
        mood="plastic",
        prompt=(
            "Una tortuga marina rodeada de bolsas de plástico y basura flotante en agua turbia, "
            "intentando nadar hacia arriba. Rayos de luz penetran desde la superficie mostrando "
            "la magnitud de la contaminación. Estilo: fotografía submarina de conservación. "
            "Ánimo: urgencia, el mar ahogado en plástico, cada bolsa cuenta."
        ),
        text_overlay="Tu basura. Su océano",
    ),
    # === EMOTIONAL / EMOCIONALES (6) ===
    AdvancedPrompt(
        language="es",
        category="emotional",
        mood="mother",
        prompt=(
            "Una madre joven sostiene a su bebé recién nacido contra su pecho, ojos cerrados ambos, "
            "momento de conexión absoluta. Luz natural suave de ventana envuelve la escena en calidez. "
            "Detalles: mano diminuta del bebé agarrando un dedo, lágrimas de felicidad. "
            "Estilo: maternidad pura, intimidad sagrada. Ánimo: amor incondicional, milagro de la vida."
        ),
        text_overlay="Todo empieza aquí",
    ),
    AdvancedPrompt(
        language="es",
        category="emotional",
        mood="farewell",
        prompt=(
            "Estación de tren, vapor de locomotora, silueta de una persona agitando la mano hacia "
            "un tren que se aleja. Luz cálida de farolas crea halos en la niebla. Andén vacío mojado "
            "reflejando las luces. Estilo: melancolía cinematográfica. "
            "Ánimo: despedida, lo no dicho, el tren ya partió."
        ),
        text_overlay="Habrá otro. Pero no será este",
    ),
    AdvancedPrompt(
        language="es",
        category="emotional",
        mood="abuelo",
        prompt=(
            "Un abuelo enseña a pescar a su nieto pequeño en un muelle de madera al amanecer, "
            "sus siluetas contra el sol naciente, cañas de pescar en paralelo. Niebla sobre el lago. "
            "Termos y galletas entre ellos. Estilo: herencia, tradición pasada. "
            "Ánimo: momentos que forman personas, tiempo bien invertido, legado."
        ),
        text_overlay="Lo que enseñas, queda",
    ),
    AdvancedPrompt(
        language="es",
        category="emotional",
        mood="resilience",
        prompt=(
            "Un pequeño brote verde emerge de una grieta en el asfalto gris de una ciudad, rodeado "
            "de hormigón. Un rayo de sol cae exactamente sobre él, contrastando con el entorno apagado. "
            "Gota de rocío en la hoja. Ángulo bajo desde el suelo. Estilo: poesía urbana. "
            "Ánimo: esperanza, la vida encuentra camino, fuerza en lo pequeño."
        ),
        text_overlay="Salimos de esta",
    ),
    AdvancedPrompt(
        language="es",
        category="emotional",
        mood="quinceañera",
        prompt=(
            "Una quinceañera en vestido rosa baila el vals con su padre en un salón decorado, "
            "ambos con ojos brillantes de emoción. Guirnaldas de luces crean bokeh mágico alrededor. "
            "Otros invitados borrosos observan. Estilo: tradición latina, rito de paso. "
            "Ánimo: padre e hija, niña a mujer, momento irrepetible."
        ),
        text_overlay="Siempre serás mi pequeña",
    ),
    AdvancedPrompt(
        language="es",
        category="emotional",
        mood="immigrant",
        prompt=(
            "Manos sosteniendo una foto vieja en blanco y negro de una familia, al fondo se ve "
            "un aeropuerto moderno desenfocado. La foto muestra la misma persona décadas antes "
            "en su país de origen. Contraste de tiempos. Estilo: historia de inmigración. "
            "Ánimo: raíces, viaje sin retorno, lo que dejamos atrás."
        ),
        text_overlay="De allá vengo. Aquí estoy",
    ),
    # === MEMES / POSTIRONÍA (7) ===
    AdvancedPrompt(
        language="es",
        category="meme",
        mood="relatable",
        prompt=(
            "Un perro Shiba Inu sentado en un escritorio de oficina con auriculares, mirando a la cámara "
            "con expresión de 'he visto cosas'. Monitor muestra Excel con filas infinitas. Luz "
            "fluorescente de oficina, taza dice 'Aguanta'. Estilo: doge corporativo. "
            "Ánimo: cansancio existencial pero cute, energía de lunes."
        ),
        text_overlay="Esta reunión podía haber sido un email",
    ),
    AdvancedPrompt(
        language="es",
        category="meme",
        mood="denial",
        prompt=(
            "Un perro en traje de negocios sentado en una habitación en llamas, sosteniendo tranquilamente "
            "una taza de café. Todo arde pero él está impasible. Contraste fuerte entre caos y calma. "
            "Estilo: meme This Is Fine fotorrealista. Ánimo: negación, típico 2024, todo arde pero seguimos."
        ),
        text_overlay="Cerramos el trimestre bien",
    ),
    AdvancedPrompt(
        language="es",
        category="meme",
        mood="procrastination",
        prompt=(
            "Persona en pijama a las 3am frente al refrigerador abierto, luz fría iluminando su cara "
            "pensativa. Detrás se ve un portátil abierto con trabajo pendiente. Cocina oscura, solo "
            "la luz del frigo. Estilo: vida nocturna del procrastinador. "
            "Ánimo: evitación productiva, a las 3am todo tiene sentido."
        ),
        text_overlay="Mañana empiezo la dieta",
    ),
    AdvancedPrompt(
        language="es",
        category="meme",
        mood="family_group",
        prompt=(
            "Un smartphone mostrando un grupo de WhatsApp familiar con 847 mensajes sin leer, "
            "mayormente stickers de buenos días y cadenas de oración. Mano temblorosa sosteniendo "
            "el teléfono. Fondo: mesa de comedor con mantel de flores. Estilo: terror familiar. "
            "Ánimo: amor agotador, la tía insiste, no puedes salirte."
        ),
        text_overlay="Tía Paqui envió un audio de 7 minutos",
    ),
    AdvancedPrompt(
        language="es",
        category="meme",
        mood="siesta_fail",
        prompt=(
            "Una persona acostada intentando dormir siesta, pero con los ojos muy abiertos mientras "
            "un reloj muestra las 16:47. Luz de tarde entra por la persiana. Expresión de frustración. "
            "Almohada abrazada. Estilo: siesta española fallida. "
            "Ánimo: el cuerpo no coopera, siestas prometidas nunca cumplidas."
        ),
        text_overlay="Solo 20 minutitos. Hace 2 horas",
    ),
    AdvancedPrompt(
        language="es",
        category="meme",
        mood="drama",
        prompt=(
            "Un gato mirando dramáticamente por la ventana mientras llueve, como protagonista de "
            "telenovela latina. Música imaginaria de fondo. Luz gris melancólica. Planta marchita "
            "al lado. Estilo: melodrama gatuno. Ánimo: drama innecesario pero aesthetic."
        ),
        text_overlay="Y así, sin más, se fue",
    ),
    AdvancedPrompt(
        language="es",
        category="meme",
        mood="monday",
        prompt=(
            "Un esqueleto vestido de oficinista llega a su escritorio el lunes, la computadora ya "
            "muestra 200 emails nuevos. Telaraña conecta al teclado. Planta de escritorio también es "
            "esqueleto. Luz gris deprimente. Estilo: skeleton meme oficinista. "
            "Ánimo: la semana no perdona, ya estoy muerto por dentro."
        ),
        text_overlay="Feliz lunes, guerrero",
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
    background: tuple[int, int, int] = (15, 15, 15),
    padding: int = 8,
    labels: list[str] | None = None,
) -> Image.Image:
    """Build a grid collage from images."""
    cols, rows = grid
    cell_w, cell_h = size
    label_height = 24 if labels else 0
    width = cols * cell_w + max(0, cols - 1) * padding
    height = rows * (cell_h + label_height) + max(0, rows - 1) * padding
    canvas = Image.new("RGB", (width, height), color=background)
    draw = ImageDraw.Draw(canvas)

    try:
        font = ImageFont.truetype("/usr/share/fonts/TTF/DejaVuSans.ttf", 11)
    except OSError:
        try:
            font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 11)
        except OSError:
            font = ImageFont.load_default()

    for index, img in enumerate(images):
        if index >= cols * rows:
            break
        col = index % cols
        row = index // cols
        x = col * (cell_w + padding)
        y = row * (cell_h + label_height + padding)

        canvas.paste(resize_for_grid(img, size), (x, y))

        if labels and index < len(labels):
            label_y = y + cell_h + 2
            # Truncate long labels
            label_text = labels[index][:40] + "..." if len(labels[index]) > 40 else labels[index]
            draw.text((x + 4, label_y), label_text, fill=(180, 180, 180), font=font)

    return canvas


def load_image_from_url(url: str) -> Image.Image:
    """Load image from URL."""
    with urllib.request.urlopen(url, timeout=60) as response:
        payload = response.read()
    return Image.open(BytesIO(payload)).convert("RGB")


def http_get_json(api_base_url: str, path: str) -> dict:
    """Make HTTP GET request."""
    url = f"{api_base_url}{path}"
    with urllib.request.urlopen(url, timeout=30) as response:
        return json.loads(response.read().decode("utf-8"))


def http_post_json(api_base_url: str, path: str, payload: dict, timeout: int = 120) -> dict:
    """Make HTTP POST request."""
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
    """Wait for API to become healthy."""
    print(f"Connecting to API at {api_base_url}...")
    start = time.time()
    while True:
        try:
            health = http_get_json(api_base_url, "/api/health")
            if health.get("data", {}).get("status") == "healthy":
                print("API is ready!")
                return True
        except (urllib.error.URLError, TimeoutError):
            pass
        if time.time() - start > timeout:
            print(f"API not available after {timeout}s")
            return False
        time.sleep(2)


def generate_banner_no_style(
    api_base_url: str,
    prompt: AdvancedPrompt,
) -> tuple[dict, float]:
    """Generate a banner without specifying style - everything in prompt."""
    payload = {
        "prompt": prompt.prompt,
        "text": prompt.text_overlay,
        "style": random.choice(["minimalist", "modern", "bold", "elegant"]),  # Random base, prompt overrides
        "language": prompt.language,
        "variants_count": 1,
        "use_segmentation": True,
    }

    start = time.perf_counter()
    response = http_post_json(api_base_url, "/api/v1/banners/generate-with-text", payload)
    elapsed = time.perf_counter() - start

    return response, elapsed


def main() -> None:
    """Main entry point."""
    root = Path(__file__).resolve().parents[1]
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_dir = root / "test_results" / f"flux_klein_showcase_{timestamp}"
    output_dir.mkdir(parents=True, exist_ok=True)

    api_base_url = os.environ.get("API_BASE_URL", "http://localhost:8000").strip().rstrip("/")

    print("=" * 90)
    print("  FLUX.2 Klein Showcase: 120 Diverse Advertising Prompts")
    print("  Based on Official FLUX.2 Klein Best Practices")
    print("=" * 90)
    print(f"  API: {api_base_url}")
    print(f"  Output: {output_dir}")
    print()
    print("  Prompt Engineering Best Practices Applied:")
    print("  - Write like a novelist, not a search engine")
    print("  - Structure: Subject → Setting → Details → Lighting → Atmosphere")
    print("  - Lighting described photographically (source, quality, direction, temperature)")
    print("  - Front-loaded important elements")
    print("  - Style/mood annotations at prompt end")
    print()
    print("  Categories: selling, bold, calm, challenging, emotional, meme")
    print("  Languages: Russian (40), English (40), Spanish (40)")
    print("=" * 90)

    if not wait_for_api(api_base_url):
        raise SystemExit("Backend API is not available.")

    all_prompts: dict[str, list[AdvancedPrompt]] = {
        "ru": PROMPTS_RU,
        "en": PROMPTS_EN,
        "es": PROMPTS_ES,
    }

    log_lines = [
        f"timestamp={timestamp}",
        f"api_base_url={api_base_url}",
        "total_prompts=120",
        "",
        "# FLUX.2 Klein Best Practices Applied:",
        "# - Prose-style descriptions (novelist, not keywords)",
        "# - Subject → Setting → Details → Lighting → Atmosphere structure",
        "# - Photographic lighting descriptions",
        "# - Style/mood annotations",
        "# - Medium length (30-80 words)",
        "",
    ]

    results_by_language: dict[str, list[tuple[AdvancedPrompt, Image.Image, dict]]] = {
        "ru": [],
        "en": [],
        "es": [],
    }

    total_prompts = sum(len(prompts) for prompts in all_prompts.values())
    current = 0

    for lang, prompts in all_prompts.items():
        lang_name = {"ru": "Русский", "en": "English", "es": "Español"}[lang]
        print(f"\n{'=' * 70}")
        print(f"[{lang_name}] Generating {len(prompts)} banners...")
        print(f"{'=' * 70}")
        log_lines.append(f"\n# {lang_name} ({lang})")

        for idx, prompt in enumerate(prompts, 1):
            current += 1
            cat_short = prompt.category[:10]
            mood_short = prompt.mood[:12]
            print(f"  [{current:3d}/{total_prompts}] {cat_short:10s} | {mood_short:12s} | ", end="", flush=True)

            try:
                response, elapsed = generate_banner_no_style(api_base_url, prompt)
                banner_data = response["data"]["banners"][0]
                image = load_image_from_url(banner_data["image_url"])

                # Save individual image
                safe_mood = prompt.mood.replace(" ", "_").replace("/", "_")
                filename = f"{lang}_{idx:02d}_{prompt.category}_{safe_mood}.png"
                filepath = output_dir / filename
                image.save(filepath, format="PNG", quality=95)

                results_by_language[lang].append((prompt, image, banner_data))

                log_lines.extend(
                    [
                        f"{lang}_{idx}_category={prompt.category}",
                        f"{lang}_{idx}_mood={prompt.mood}",
                        f"{lang}_{idx}_text={prompt.text_overlay}",
                        f"{lang}_{idx}_elapsed={elapsed:.2f}s",
                    ]
                )

                text_preview = prompt.text_overlay[:35] + "..." if len(prompt.text_overlay) > 35 else prompt.text_overlay
                print(f'"{text_preview}" ({elapsed:.1f}s)')

            except Exception as e:
                print(f"ERROR: {e}")
                log_lines.append(f"{lang}_{idx}_error={str(e)}")

    # Build collages
    print(f"\n{'=' * 70}")
    print("Building collages...")
    print(f"{'=' * 70}")

    for lang, results in results_by_language.items():
        if not results:
            continue

        images = [r[1] for r in results]
        labels = [f"{r[0].category}/{r[0].mood}: {r[0].text_overlay}" for r in results]

        # 8 columns x 5 rows = 40 images
        collage = build_grid(
            images,
            size=(384, 216),
            grid=(8, 5),
            padding=6,
            labels=labels,
        )

        lang_name = {"ru": "russian", "en": "english", "es": "spanish"}[lang]
        collage_path = output_dir / f"collage_{lang_name}.png"
        collage.save(collage_path, format="PNG", quality=95)
        print(f"  Saved: collage_{lang_name}.png ({len(images)} banners)")

    # Master collage (all languages - sample)
    all_images = []
    all_labels = []
    lang_labels = {"ru": "RU", "en": "EN", "es": "ES"}
    for lang in ["ru", "en", "es"]:
        for prompt, image, _ in results_by_language[lang]:
            all_images.append(image)
            all_labels.append(f"[{lang_labels[lang]}] {prompt.category}")

    if all_images:
        # 12 columns x 10 rows = 120 images
        master = build_grid(
            all_images,
            size=(256, 144),
            grid=(12, 10),
            padding=4,
            labels=all_labels,
        )
        master_path = output_dir / "collage_all_120.png"
        master.save(master_path, format="PNG", quality=95)
        print(f"  Saved: collage_all_120.png ({len(all_images)} banners)")

    # Save prompts JSON
    prompts_json = {
        "generated_at": timestamp,
        "api_base_url": api_base_url,
        "best_practices": {
            "source": "https://docs.bfl.ai/guides/prompting_guide_flux2_klein",
            "principles": [
                "Write like a novelist, not a search engine",
                "Structure: Subject → Setting → Details → Lighting → Atmosphere",
                "Lighting is critical - describe photographically",
                "Front-load important elements",
                "Medium length (30-80 words) optimal",
                "Style/mood annotations at prompt end",
                "No negative prompts - describe what you WANT",
            ],
        },
        "categories": ["selling", "bold", "calm", "challenging", "emotional", "meme"],
        "prompts": {
            lang: [
                {
                    "category": p.category,
                    "mood": p.mood,
                    "prompt": p.prompt,
                    "text_overlay": p.text_overlay,
                }
                for p in prompts
            ]
            for lang, prompts in all_prompts.items()
        },
    }

    prompts_path = output_dir / "prompts_120.json"
    prompts_path.write_text(json.dumps(prompts_json, ensure_ascii=False, indent=2), encoding="utf-8")

    # Save log
    log_path = output_dir / "generation.log"
    log_path.write_text("\n".join(log_lines) + "\n", encoding="utf-8")

    # Unload models
    try:
        http_post_json(api_base_url, "/api/v1/models/unload", {})
        print("\nModels unloaded.")
    except urllib.error.URLError:
        pass

    print("\n" + "=" * 90)
    print("  SHOWCASE COMPLETE!")
    print("=" * 90)
    print(f"  Output: {output_dir}")
    print(f"  Total: {sum(len(r) for r in results_by_language.values())} banners")
    print(f"  Prompts: {prompts_path}")
    print("=" * 90)


if __name__ == "__main__":
    main()
