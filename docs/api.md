# API Справочник

Данный документ описывает REST API системы tgAds.

**Базовый URL**: `http://localhost:8000`

**Формат данных**: JSON

**Интерактивная документация**: http://localhost:8000/docs (Swagger UI)

---

## Содержание

- [Общие сведения](#общие-сведения)
- [Генерация баннеров](#генерация-баннеров)
- [Управление баннерами](#управление-баннерами)
- [Стили промптов](#стили-промптов)
- [Управление моделями](#управление-моделями)
- [Служебные эндпоинты](#служебные-эндпоинты)

---

## Общие сведения

### Формат ответа

Успешный ответ:
```json
{
  "data": { ... },
  "timestamp": "2026-01-18T12:00:00.000Z"
}
```

Ответ с ошибкой:
```json
{
  "detail": "Описание ошибки"
}
```

### HTTP-статусы

| Статус | Описание |
|--------|----------|
| 200 | Успешный запрос |
| 201 | Ресурс создан |
| 400 | Некорректный запрос |
| 404 | Ресурс не найден |
| 422 | Ошибка валидации |
| 500 | Внутренняя ошибка сервера |

---

## Генерация баннеров

### POST /api/v1/banners/generate

Генерация баннеров без текста.

**Тело запроса**:

```json
{
  "prompt": "Закат над горами в минималистичном стиле",
  "style": "minimalist",
  "language": "ru",
  "variants_count": 2,
  "width": 1920,
  "height": 1080,
  "reference_image_base64": "iVBORw0KGgo..."
}
```

**Параметры**:

| Параметр | Тип | Обязательный | По умолчанию | Описание |
|----------|-----|--------------|--------------|----------|
| prompt | string | да | — | Описание желаемого баннера (1-1000 символов) |
| style | string | да | — | Стиль оформления |
| language | string | да | — | Язык (ru, en, es) |
| variants_count | integer | нет | 1 | Количество вариантов (1-6) |
| width | integer | нет | 1920 | Ширина выходного изображения |
| height | integer | нет | 1080 | Высота выходного изображения |
| reference_image_base64 | string | нет | — | Референсное изображение (base64) для кондиционирования генерации |

**Допустимые значения style**:

| Значение | Описание |
|----------|----------|
| minimalist | Минималистичный |
| bold | Яркий, контрастный |
| elegant | Элегантный |
| modern | Современный |
| vibrant | Насыщенный |
| corporate | Корпоративный |
| promo | Промо, рекламный |
| retro | Ретро |
| tech | Технологичный |
| flat | Плоский дизайн |

**Пример ответа** (200 OK):

```json
{
  "data": {
    "banners": [
      {
        "id": "a1b2c3d4e5f6",
        "image_url": "http://localhost:9000/banners/a1b2c3d4e5f6.png",
        "text": "Закат над горами в минималистичном стиле",
        "style": "minimalist",
        "language": "ru"
      },
      {
        "id": "b2c3d4e5f6a1",
        "image_url": "http://localhost:9000/banners/b2c3d4e5f6a1.png",
        "text": "Закат над горами в минималистичном стиле",
        "style": "minimalist",
        "language": "ru"
      }
    ],
    "total_generated": 2,
    "generation_time": 18.5
  },
  "timestamp": "2026-01-18T12:00:00.000Z"
}
```

**Пример запроса** (curl):

```bash
curl -X POST http://localhost:8000/api/v1/banners/generate \
  -H "Content-Type: application/json" \
  -d '{
    "prompt": "Закат над горами",
    "style": "minimalist",
    "language": "ru",
    "variants_count": 1
  }'
```

**Пример с референсным изображением** (фото товара):

```bash
# Закодировать изображение в base64
REFERENCE=$(base64 -w 0 product_photo.png)

curl -X POST http://localhost:8000/api/v1/banners/generate \
  -H "Content-Type: application/json" \
  -d "{
    \"prompt\": \"Рекламный баннер для товара\",
    \"style\": \"modern\",
    \"language\": \"ru\",
    \"variants_count\": 1,
    \"reference_image_base64\": \"$REFERENCE\"
  }"
```

---

### POST /api/v1/banners/generate-with-text

Генерация баннеров с автоматическим размещением текста.

**Тело запроса**:

```json
{
  "prompt": "Закат над горами",
  "text": "Скидка 50%",
  "style": "minimalist",
  "language": "ru",
  "variants_count": 1,
  "width": 1920,
  "height": 1080,
  "reference_image_base64": "iVBORw0KGgo...",
  "text_style": {
    "font_family": "Montserrat",
    "font_size": 64,
    "font_weight": 700,
    "color": [255, 255, 255, 255],
    "stroke_color": [0, 0, 0, 220],
    "stroke_width": 4,
    "shadow_offset": [4, 4],
    "shadow_blur": 10,
    "shadow_color": [0, 0, 0, 200],
    "alignment": "left",
    "vertical_alignment": "top",
    "max_lines": 3
  },
  "safe_area": {
    "left": 0.05,
    "right": 0.05,
    "top": 0.05,
    "bottom": 0.05
  },
  "use_segmentation": true
}
```

**Дополнительные параметры**:

| Параметр | Тип | Обязательный | Описание |
|----------|-----|--------------|----------|
| text | string | да | Текст для размещения на баннере |
| reference_image_base64 | string | нет | Референсное изображение (base64) для кондиционирования |
| text_style | object | нет | Параметры стиля текста |
| safe_area | object | нет | Безопасная зона (отступы от краев) |
| use_segmentation | boolean | нет | Использовать сегментацию объектов (true) |

**Параметры text_style**:

| Параметр | Тип | По умолчанию | Описание |
|----------|-----|--------------|----------|
| font_family | string | "Montserrat" | Семейство шрифта |
| font_size | integer | 48 | Размер шрифта в пикселях |
| font_weight | integer | 700 | Насыщенность (400=normal, 700=bold) |
| color | [R,G,B,A] | [255,255,255,255] | Цвет текста RGBA |
| stroke_color | [R,G,B,A] | [0,0,0,220] | Цвет обводки RGBA |
| stroke_width | integer | 4 | Толщина обводки |
| shadow_offset | [x,y] | [4,4] | Смещение тени |
| shadow_blur | integer | 10 | Размытие тени |
| shadow_color | [R,G,B,A] | [0,0,0,200] | Цвет тени RGBA |
| alignment | string | "left" | Выравнивание (left, center, right) |
| vertical_alignment | string | "top" | Вертикальное выравнивание (top, middle, bottom) |
| max_lines | integer | 3 | Максимум строк |

**Параметры safe_area**:

| Параметр | Тип | По умолчанию | Описание |
|----------|-----|--------------|----------|
| left | float | 0.05 | Отступ слева (доля от ширины) |
| right | float | 0.05 | Отступ справа |
| top | float | 0.05 | Отступ сверху (доля от высоты) |
| bottom | float | 0.05 | Отступ снизу |

**Пример ответа** (200 OK):

```json
{
  "data": {
    "banners": [
      {
        "id": "c3d4e5f6a1b2",
        "image_url": "http://localhost:9000/banners/c3d4e5f6a1b2.png",
        "text": "Скидка 50%",
        "style": "minimalist",
        "language": "ru",
        "placement": {
          "rect": {
            "x": 96,
            "y": 54,
            "width": 500,
            "height": 150
          },
          "lines": ["Скидка 50%"],
          "scores": {
            "total_score": 0.35,
            "overlap_penalty": 0.0,
            "saliency_penalty": 0.15,
            "busyness_penalty": 0.12,
            "edge_penalty": 0.08,
            "position_name": "top_left"
          }
        }
      }
    ],
    "total_generated": 1,
    "generation_time": 20.3,
    "timing": {
      "decode_resize_ms": 42.5,
      "saliency_ms": 118.2,
      "segmentation_ms": 245.8,
      "scoring_ms": 28.4,
      "render_ms": 12.1,
      "total_ms": 447.0
    }
  },
  "timestamp": "2026-01-18T12:00:00.000Z"
}
```

---

### POST /api/v1/banners/edit

Редактирование существующего баннера с помощью ИИ.

**Тело запроса**:

```json
{
  "banner_id": "abc123",
  "prompt": "Добавь радугу на небо",
  "model": "qwen_edit",
  "reference_image_base64": "iVBORw0KGgo..."
}
```

**Параметры**:

| Параметр | Тип | Обязательный | Описание |
|----------|-----|--------------|----------|
| banner_id | string | да | ID баннера для редактирования |
| prompt | string | да | Инструкция для редактирования |
| model | string | нет | Модель: "klein" или "qwen_edit" |
| reference_image_base64 | string | нет | Референсное изображение (base64) вместо исходного баннера |

**Пример ответа** (200 OK):

```json
{
  "data": {
    "id": "edited_d4e5f6a1b2c3",
    "image_url": "http://localhost:9000/banners/edited_d4e5f6a1b2c3.png",
    "original_id": "abc123",
    "prompt": "Добавь радугу на небо",
    "model": "qwen_edit",
    "edit_time": 8.2,
    "version_number": 2,
    "root_id": "abc123",
    "parent_id": "abc123"
  },
  "timestamp": "2026-01-18T12:00:00.000Z"
}
```

---

## Управление баннерами

### GET /api/v1/banners

Получение списка баннеров с пагинацией и фильтрацией.

**Query-параметры**:

| Параметр | Тип | По умолчанию | Описание |
|----------|-----|--------------|----------|
| page | integer | 1 | Номер страницы |
| page_size | integer | 20 | Размер страницы (max 100) |
| style | string | — | Фильтр по стилю |
| language | string | — | Фильтр по языку |

**Параметры запроса**:

| Параметр | Тип | Описание |
|----------|-----|----------|
| scope | string | auto (по умолчанию), single, descendants, chain |

`auto` удаляет цепочку, если удаляется оригинал, и удаляет только текущую версию для правок.  
`single` удаляет только указанную версию и перепривязывает её прямых потомков к родителю.  
`descendants` удаляет версию и всех её потомков.  
`chain` удаляет весь набор версий (оригинал + все правки).

**Пример запроса**:

```bash
curl "http://localhost:8000/api/v1/banners?page=1&page_size=10&style=minimalist"
```

**Пример ответа** (200 OK):

```json
{
  "data": {
    "banners": [
      {
        "id": "a1b2c3d4e5f6",
        "image_url": "http://localhost:9000/banners/a1b2c3d4e5f6.png",
        "text": "Закат над горами",
        "style": "minimalist",
        "language": "ru",
        "created_at": "2026-01-18T12:00:00.000Z"
      }
    ],
    "total": 1,
    "page": 1,
    "page_size": 10,
    "total_pages": 1
  },
  "timestamp": "2026-01-18T12:00:00.000Z"
}
```

---

### GET /api/v1/banners/{id}

Получение информации о конкретном баннере.

**Параметры пути**:

| Параметр | Тип | Описание |
|----------|-----|----------|
| id | string | Идентификатор баннера |

**Пример запроса**:

```bash
curl http://localhost:8000/api/v1/banners/a1b2c3d4e5f6
```

**Пример ответа** (200 OK):

```json
{
  "data": {
    "id": "a1b2c3d4e5f6",
    "image_url": "http://localhost:9000/banners/a1b2c3d4e5f6.png",
    "image_key": "banners/a1b2c3d4e5f6.png",
    "text": "Закат над горами",
    "style": "minimalist",
    "language": "ru",
    "prompt": "Полный промпт генерации...",
    "created_at": "2026-01-18T12:00:00.000Z"
  },
  "timestamp": "2026-01-18T12:00:00.000Z"
}
```

**Ошибка** (404 Not Found):

```json
{
  "detail": "Banner not found"
}
```

---

### DELETE /api/v1/banners/{id}

Удаление баннера.

**Параметры пути**:

| Параметр | Тип | Описание |
|----------|-----|----------|
| id | string | Идентификатор баннера |

**Пример запроса**:

```bash
curl -X DELETE "http://localhost:8000/api/v1/banners/a1b2c3d4e5f6?scope=auto"
```

**Пример ответа** (200 OK):

```json
{
  "data": {
    "deleted": true,
    "id": "a1b2c3d4e5f6",
    "scope": "chain",
    "deleted_count": 3,
    "deleted_ids": [
      "a1b2c3d4e5f6",
      "b2c3d4e5f6a1",
      "c3d4e5f6a1b2"
    ],
    "reparented_ids": [],
    "storage_failed": []
  },
  "timestamp": "2026-01-18T12:00:00.000Z"
}
```

---

## Стили промптов

### GET /api/v1/styles

Получение списка доступных стилей.

**Пример запроса**:

```bash
curl http://localhost:8000/api/v1/styles
```

**Пример ответа** (200 OK):

```json
{
  "data": {
    "styles": [
      "minimalist",
      "bold",
      "elegant",
      "modern",
      "vibrant",
      "corporate",
      "promo",
      "retro",
      "tech",
      "flat"
    ]
  },
  "timestamp": "2026-01-18T12:00:00.000Z"
}
```

---

### GET /api/v1/style-profiles

Получение всех профилей стилей.

**Пример запроса**:

```bash
curl http://localhost:8000/api/v1/style-profiles
```

**Пример ответа** (200 OK):

```json
{
  "data": {
    "profiles": [
      {
        "key": "zen_air",
        "name": "Zen Air",
        "energy": "very calm, quiet confidence",
        "art_direction": "Ultra-minimal, museum-clean design...",
        "camera": "50mm look, stable tripod shot...",
        "lighting": "Soft window light, high-key...",
        "grade": "Clean filmic grade...",
        "texture": "Almost textureless...",
        "composition": "One hero element only...",
        "graphics": "Subtle geometric accents..."
      }
    ]
  },
  "timestamp": "2026-01-18T12:00:00.000Z"
}
```

---

### GET /api/v1/style-profiles/{key}

Получение конкретного профиля стиля.

**Параметры пути**:

| Параметр | Тип | Описание |
|----------|-----|----------|
| key | string | Ключ стиля |

**Пример запроса**:

```bash
curl http://localhost:8000/api/v1/style-profiles/zen_air
```

**Пример ответа** (200 OK):

```json
{
  "data": {
    "key": "zen_air",
    "name": "Zen Air",
    "energy": "very calm, quiet confidence",
    "art_direction": "Ultra-minimal, museum-clean design...",
    "camera": "50mm look, stable tripod shot...",
    "lighting": "Soft window light, high-key...",
    "grade": "Clean filmic grade...",
    "texture": "Almost textureless...",
    "composition": "One hero element only...",
    "graphics": "Subtle geometric accents..."
  },
  "timestamp": "2026-01-18T12:00:00.000Z"
}
```

---

### PUT /api/v1/style-profiles

Создание или обновление профиля стиля.

**Тело запроса**:

```json
{
  "key": "custom_style",
  "name": "Мой стиль",
  "energy": "энергичный, динамичный",
  "art_direction": "Яркие цвета, геометрические формы",
  "camera": "Широкоугольный объектив, динамичный ракурс",
  "lighting": "Контрастное освещение",
  "grade": "Насыщенная цветокоррекция",
  "texture": "Глянцевые поверхности",
  "composition": "Диагональные линии",
  "graphics": "Абстрактные элементы"
}
```

**Пример ответа** (200 OK):

```json
{
  "data": {
    "key": "custom_style",
    "name": "Мой стиль",
    "energy": "энергичный, динамичный",
    "art_direction": "Яркие цвета, геометрические формы",
    "camera": "Широкоугольный объектив, динамичный ракурс",
    "lighting": "Контрастное освещение",
    "grade": "Насыщенная цветокоррекция",
    "texture": "Глянцевые поверхности",
    "composition": "Диагональные линии",
    "graphics": "Абстрактные элементы",
    "updated_at": "2026-01-18T12:00:00.000Z"
  },
  "timestamp": "2026-01-18T12:00:00.000Z"
}
```

---

### POST /api/v1/style-profiles/{key}/reset

Сброс профиля стиля к значениям по умолчанию.

**Параметры пути**:

| Параметр | Тип | Описание |
|----------|-----|----------|
| key | string | Ключ стиля |

**Пример запроса**:

```bash
curl -X POST http://localhost:8000/api/v1/style-profiles/zen_air/reset
```

**Пример ответа** (200 OK):

```json
{
  "data": {
    "key": "zen_air",
    "name": "Zen Air",
    "energy": "very calm, quiet confidence",
    "art_direction": "Ultra-minimal, museum-clean design...",
    "reset": true
  },
  "timestamp": "2026-01-18T12:00:00.000Z"
}
```

---

### DELETE /api/v1/style-profiles/{key}

Удаление пользовательского профиля стиля.

**Параметры пути**:

| Параметр | Тип | Описание |
|----------|-----|----------|
| key | string | Ключ стиля |

**Пример запроса**:

```bash
curl -X DELETE http://localhost:8000/api/v1/style-profiles/custom_style
```

**Пример ответа** (200 OK):

```json
{
  "data": {
    "deleted": true,
    "key": "custom_style"
  },
  "timestamp": "2026-01-18T12:00:00.000Z"
}
```

**Ошибка** (400 Bad Request) — нельзя удалить базовый стиль:

```json
{
  "detail": "Cannot delete built-in style profile"
}
```

---

## Управление моделями

### GET /api/v1/models/active

Получение информации о текущей загруженной модели.

**Пример запроса**:

```bash
curl http://localhost:8000/api/v1/models/active
```

**Пример ответа** (200 OK):

```json
{
  "data": {
    "model": "klein",
    "loaded": true,
    "vram_usage_mb": 4200
  },
  "timestamp": "2026-01-18T12:00:00.000Z"
}
```

---

### POST /api/v1/models/switch/{model_name}

Переключение на другую модель.

**Параметры пути**:

| Параметр | Тип | Описание |
|----------|-----|----------|
| model_name | string | Имя модели: "klein" или "qwen_edit" |

**Пример запроса**:

```bash
curl -X POST http://localhost:8000/api/v1/models/switch/qwen_edit
```

**Пример ответа** (200 OK):

```json
{
  "data": {
    "previous_model": "klein",
    "current_model": "qwen_edit",
    "switch_time": 5.2
  },
  "timestamp": "2026-01-18T12:00:00.000Z"
}
```

---

### POST /api/v1/models/unload

Выгрузка всех моделей из памяти GPU.

**Пример запроса**:

```bash
curl -X POST http://localhost:8000/api/v1/models/unload
```

**Пример ответа** (200 OK):

```json
{
  "data": {
    "unloaded": true,
    "freed_vram_mb": 4200
  },
  "timestamp": "2026-01-18T12:00:00.000Z"
}
```

---

## Служебные эндпоинты

### GET /api/health

Проверка работоспособности сервиса.

**Пример запроса**:

```bash
curl http://localhost:8000/api/health
```

**Пример ответа** (200 OK):

```json
{
  "status": "ok"
}
```

---

### GET /docs

Swagger UI — интерактивная документация API.

Открыть в браузере: http://localhost:8000/docs

---

### GET /redoc

ReDoc — альтернативная документация API.

Открыть в браузере: http://localhost:8000/redoc

---

## Примеры использования

### Python

```python
import requests

# Генерация баннера
response = requests.post(
    "http://localhost:8000/api/v1/banners/generate",
    json={
        "prompt": "Закат над горами",
        "style": "minimalist",
        "language": "ru",
        "variants_count": 1
    }
)

banners = response.json()["data"]["banners"]
print(f"Сгенерировано: {len(banners)} баннеров")
print(f"URL: {banners[0]['image_url']}")
```

### JavaScript

```javascript
const response = await fetch('http://localhost:8000/api/v1/banners/generate', {
  method: 'POST',
  headers: {
    'Content-Type': 'application/json',
  },
  body: JSON.stringify({
    prompt: 'Закат над горами',
    style: 'minimalist',
    language: 'ru',
    variants_count: 1
  })
});

const { data } = await response.json();
console.log(`Сгенерировано: ${data.banners.length} баннеров`);
console.log(`URL: ${data.banners[0].image_url}`);
```

### cURL

```bash
# Генерация с текстом
curl -X POST http://localhost:8000/api/v1/banners/generate-with-text \
  -H "Content-Type: application/json" \
  -d '{
    "prompt": "Современный офис",
    "text": "Аренда от 500₽/м²",
    "style": "corporate",
    "language": "ru",
    "variants_count": 1,
    "use_segmentation": true
  }'
```
