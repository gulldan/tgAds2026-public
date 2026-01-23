# Frontend

Данный документ описывает клиентскую часть системы tgAds.

---

## Стек технологий

| Компонент | Технология | Назначение |
|-----------|------------|------------|
| UI-библиотека | React | Построение интерфейса |
| Язык | TypeScript | Статическая типизация |
| Сборщик | Vite | Сборка и hot-reload |
| Стили | Tailwind CSS | Utility-first CSS |
| Маршрутизация | React Router | Клиентская навигация |
| Загрузка данных | SWR | Кэширование и ревалидация |
| Иконки | Lucide React | SVG-иконки |
| Тесты | Vitest | Unit и integration тесты |
| Линтер | Biome | Проверка и форматирование кода |

---

## Структура проекта

```
frontend/
├── src/
│   ├── App.tsx              # Корневой компонент, маршруты
│   ├── main.tsx             # Точка входа
│   ├── index.css            # Глобальные стили
│   │
│   ├── pages/               # Страницы приложения
│   │   ├── GeneratorPage/   # Генерация баннеров
│   │   ├── GalleryPage/     # Галерея созданных баннеров
│   │   ├── BannerEditPage/  # Редактирование баннера
│   │   └── SettingsPage/    # Настройки стилей
│   │
│   ├── components/          # Переиспользуемые компоненты
│   │   └── ui/              # Базовые UI-элементы
│   │
│   ├── api/                 # Работа с API
│   │   ├── client.ts        # API-клиент
│   │   ├── types.ts         # TypeScript-типы
│   │   └── hooks/           # React-хуки для запросов
│   │
│   ├── hooks/               # Общие хуки
│   ├── services/            # Сервисы (скачивание, экспорт)
│   ├── constants/           # Константы
│   ├── utils/               # Утилиты
│   └── i18n/                # Переводы
│
├── public/                  # Статические файлы
├── tests/                   # Тесты
├── package.json             # Зависимости
├── vite.config.ts           # Конфигурация Vite
└── tailwind.config.js       # Конфигурация Tailwind
```

---

## Страницы

### GeneratorPage — Генератор баннеров

**URL**: `/`

**Назначение**: Создание новых баннеров.

**Элементы интерфейса**:

| Элемент | Тип | Описание |
|---------|-----|----------|
| Поле описания | Textarea | Текстовое описание желаемого баннера |
| Выбор стиля | Dropdown | Один из 8 предустановленных стилей |
| Выбор языка | Dropdown | Язык интерфейса (ru, en, es) |
| Количество вариантов | Slider | От 1 до 6 баннеров за раз |
| Кнопка генерации | Button | Запуск генерации |
| Индикатор прогресса | Progress bar | Отображение хода генерации |
| Результаты | Grid | Сетка сгенерированных баннеров |

**Поток работы**:
1. Пользователь вводит описание
2. Выбирает стиль и параметры
3. Нажимает "Сгенерировать"
4. Отображается индикатор прогресса
5. После завершения показываются результаты
6. Пользователь может скачать или перейти в редактор

---

### GalleryPage — Галерея баннеров

**URL**: `/gallery`

**Назначение**: Просмотр и управление созданными баннерами.

**Элементы интерфейса**:

| Элемент | Описание |
|---------|----------|
| Фильтр по стилю | Показать только баннеры определенного стиля |
| Фильтр по языку | Показать только баннеры на выбранном языке |
| Сетка баннеров | Превью с информацией |
| Пагинация | Навигация по страницам (20 на страницу) |
| Действия | Скачать, удалить, редактировать |

**Информация о баннере**:
- Превью изображения
- Промпт (усеченный)
- Стиль
- Дата создания

---

### BannerEditPage — Редактор баннера

**URL**: `/gallery/:id/edit`

**Назначение**: Полнофункциональный редактор баннера с редактированием текста и AI-редактированием изображения.

**Файл**: `src/pages/BannerEditPage/BannerEditPage.tsx`

#### Структура интерфейса

```
┌─────────────────────────────────────────────────────────────────┐
│  [Undo] [Redo]                              [Download] [Back]   │  ← Верхняя панель
├─────────────────────────────────────┬───────────────────────────┤
│                                     │  [Слои] [Типография] [AI] │  ← Вкладки
│                                     ├───────────────────────────┤
│         ХОЛСТ РЕДАКТИРОВАНИЯ        │                           │
│                                     │     БОКОВАЯ ПАНЕЛЬ        │
│      ┌─────────────────────┐        │                           │
│      │   Фоновое изображение│        │  • Список слоев           │
│      │                     │        │  • Настройки шрифта       │
│      │   [ Текстовый слой ]│        │  • AI редактор            │
│      │                     │        │                           │
│      └─────────────────────┘        │                           │
│                                     │                           │
│  ↑↓ перемещение · Tab переключение  │                           │
└─────────────────────────────────────┴───────────────────────────┘
```

#### Вкладка "Слои" (Layers Panel)

| Функция | Описание |
|---------|----------|
| Список слоев | Все текстовые слои с номерами |
| Выбор слоя | Клик по слою делает его активным |
| Видимость | Кнопка Eye/EyeOff для скрытия слоя |
| Удаление | Кнопка Trash для удаления (минимум 1 слой) |
| Добавление | Кнопка "Добавить слой" создает новый |

#### Вкладка "Типография" (Typography Panel)

| Параметр | Диапазон | Описание |
|----------|----------|----------|
| Текст | Textarea | Многострочное редактирование |
| Шрифт | Inter, Montserrat, etc. | Выбор из списка |
| Вес шрифта | 100-900 | Light, Regular, Bold, Black |
| Размер | 12-200 px | Слайдер |
| Цвет | HEX | Выбор цвета текста |
| Выравнивание | Left/Center/Right | 3 кнопки |
| Межбуквенный интервал | -0.1 - 0.5 em | Слайдер |
| Высота строки | 0.8 - 2.0 | Слайдер |
| Фон за текстом | Вкл/Выкл | Чекбокс |
| Цвет фона | HEX | Если фон включен |
| Прозрачность фона | 0-100% | Слайдер |
| Отступ фона | px | Padding вокруг текста |
| Скругление фона | px | Border-radius |

#### Вкладка "AI Редактор"

| Элемент | Описание |
|---------|----------|
| Выбор модели | **Qwen Edit** (точное редактирование) или **FLUX.2 Klein** (быстрая перегенерация) |
| Референс изображение | Необязательная картинка для редактирования вместо исходного баннера |
| Поле промпта | Текстовое описание изменений (макс 500 символов) |
| Счетчик символов | Отображение использованных символов |
| Прогресс-бар | Индикатор во время редактирования |
| Кнопка "Применить AI" | Запуск редактирования |

**Модели AI:**

| Модель | ID | Описание | Время |
|--------|-----|----------|-------|
| Qwen Edit | `qwen_edit` | Точное редактирование деталей | ~42 сек |
| FLUX.2 Klein | `klein` | Быстрая перегенерация с референсом | ~5 сек |

#### Горячие клавиши

| Клавиша | Действие |
|---------|----------|
| ↑ / ↓ | Переместить слой вверх/вниз |
| Tab | Переключиться на следующий слой |
| Shift+Tab | Переключиться на предыдущий слой |
| Enter | Начать редактирование текста |
| Delete / Backspace | Удалить активный слой |
| Escape | Отменить редактирование |

#### Холст редактирования (EditorCanvas)

**Файл**: `src/pages/EditorPage/EditorCanvas.tsx`

- Размер: 1200×600 px (масштабируется под экран)
- Фоновое изображение баннера
- Текстовые слои с drag-and-drop
- Подсветка активного слоя (синяя рамка)
- Двойной клик — редактирование текста in-place

#### История изменений (useHistory)

```typescript
const { canUndo, canRedo, undo, redo, addToHistory } = useHistory<EditorState>()
```

Сохраняет состояние:
- `layers` — массив текстовых слоев
- `activeLayerId` — ID активного слоя
- `background` — настройки фона

#### Flow AI-редактирования

```
1. Пользователь выбирает модель (Qwen Edit / Klein)
2. (Опционально) загружает референсное изображение
3. Вводит промпт: "Добавь закат на небо"
4. Нажимает "Применить AI"
5. Запускается имитация прогресса (2% каждые 500ms)
6. API запрос: POST /api/v1/banners/edit
   {
     "banner_id": "abc123",
     "prompt": "Добавь закат на небо",
     "model": "qwen_edit",
     "reference_image_base64": "iVBORw0KGgo..."
   }
7. Получение ответа с новым image_url
8. Обновление фона на холсте
9. Навигация на /gallery/{newId}/edit
10. Отображение "Изображение отредактировано"
```

#### Экспорт баннера

```typescript
const handleExport = async () => {
  await exportAndDownload(layers, background, {
    format: "png",
    filename: `banner_${id}.png`
  })
}
```

Использует Canvas API для рендеринга слоев поверх фона и скачивания результата.

---

### SettingsPage — Настройки стилей

**URL**: `/settings`

**Назначение**: Управление профилями стилей промптов.

**Элементы интерфейса**:

| Элемент | Описание |
|---------|----------|
| Список стилей | Все доступные профили |
| Редактор профиля | Форма с полями профиля |
| Кнопка сохранения | Сохранить изменения |
| Кнопка сброса | Вернуть к значениям по умолчанию |
| Создание нового | Добавить пользовательский стиль |

**Поля профиля**:
- Название
- Энергия/настроение
- Арт-дирекшн
- Камера
- Освещение
- Цветокоррекция
- Текстуры
- Композиция
- Графические элементы

---

## API-клиент

### client.ts

Модуль предоставляет типизированный клиент для работы с backend API.

**Методы**:

```typescript
const apiClient = {
  // Проверка работоспособности
  healthCheck(): Promise<HealthResponse>

  // Генерация баннеров
  generateBanners(request: GenerateRequest): Promise<GenerateResponse>
  generateBannersWithText(request: GenerateWithTextRequest): Promise<GenerateWithTextResponse>

  // Управление баннерами
  listBanners(params: ListParams): Promise<BannersListResponse>
  getBanner(id: string): Promise<Banner>
  deleteBanner(id: string): Promise<void>

  // Редактирование
  editBanner(request: EditRequest): Promise<EditResponse>

  // Стили
  listStyles(): Promise<string[]>
  listStyleProfiles(): Promise<StyleProfile[]>
  getStyleProfile(key: string): Promise<StyleProfile>
  updateStyleProfile(profile: StyleProfile): Promise<StyleProfile>
  resetStyleProfile(key: string): Promise<StyleProfile>
}
```

**Обработка ошибок**:
- Все методы возвращают Promise
- При ошибке бросается исключение с сообщением от сервера
- HTTP-статусы 4xx/5xx преобразуются в ошибки

---

### types.ts

Файл содержит TypeScript-типы, соответствующие схемам backend API.

**Основные типы**:

```typescript
interface Banner {
  id: string
  image_url: string
  text: string
  style: string
  language: string
  created_at: string
}

interface GenerateRequest {
  prompt: string
  style: string
  language: string
  variants_count: number
  width?: number
  height?: number
}

interface TextStyle {
  font_family: string
  font_size: number
  font_weight: number
  color: [number, number, number, number]
  stroke_color: [number, number, number, number]
  stroke_width: number
  shadow_offset: [number, number]
  shadow_blur: number
  shadow_color: [number, number, number, number]
  alignment: 'left' | 'center' | 'right'
  vertical_alignment: 'top' | 'middle' | 'bottom'
  max_lines: number
}

interface StyleProfile {
  key: string
  name: string
  energy: string
  art_direction: string
  camera: string
  lighting: string
  grade: string
  texture: string
  composition: string
  graphics: string
}
```

---

## Хуки

### useGenerateBanners

Хук для генерации баннеров без текста.

```typescript
const { generate, isLoading, error, data } = useGenerateBanners()

// Использование
await generate({
  prompt: "Закат над морем",
  style: "minimalist",
  language: "ru",
  variants_count: 2
})
```

---

### useGenerateBannersWithText

Хук для генерации баннеров с текстом.

```typescript
const { generate, isLoading, error, data } = useGenerateBannersWithText()

// Использование
await generate({
  prompt: "Закат над морем",
  text: "Скидка 50%",
  style: "minimalist",
  language: "ru",
  variants_count: 1,
  use_segmentation: true
})
```

---

### useProgressSimulation

Хук для симуляции прогресса во время генерации.

```typescript
const { progress, start, reset } = useProgressSimulation()

// Использование
start()  // Начать анимацию прогресса
// progress = 0...95 (плавно растет)
reset()  // Сбросить на 0
```

**Зачем нужен**: Генерация занимает 15-30 секунд. Индикатор прогресса показывает пользователю, что процесс идет, даже если точный прогресс неизвестен.

---

### useToggle

Хук для управления булевым состоянием.

```typescript
const [isOpen, toggle, setIsOpen] = useToggle(false)

toggle()      // Переключить
setIsOpen(true)  // Установить явно
```

---

### useLocalStorage

Хук для сохранения состояния в localStorage.

```typescript
const [value, setValue] = useLocalStorage('key', defaultValue)
```

**Применение**: Сохранение предпочтений пользователя (выбранный стиль, язык).

---

### useHistory

Хук для реализации undo/redo.

```typescript
const { state, set, undo, redo, canUndo, canRedo } = useHistory(initialState)
```

**Применение**: Редактор баннера — отмена/повтор изменений.

---

### useDownload

Хук для скачивания файлов.

```typescript
const { download, isDownloading } = useDownload()

download(url, filename)
```

---

## Сервисы

### downloadService

Скачивание баннеров с возможностью выбора формата.

```typescript
async function downloadBanner(url: string, format: 'png' | 'jpg'): Promise<void>
```

---

### canvasExportService

Экспорт изображений через Canvas API.

```typescript
async function exportToFormat(
  imageUrl: string,
  format: 'png' | 'jpg' | 'webp',
  quality?: number
): Promise<Blob>
```

---

## Интернационализация

### translations.ts

Файл содержит переводы интерфейса на поддерживаемые языки.

**Поддерживаемые языки**:
- Русский (ru)
- Английский (en)
- Испанский (es)

**Структура**:

```typescript
const translations = {
  ru: {
    generator: {
      title: "Генератор баннеров",
      promptPlaceholder: "Опишите желаемый баннер...",
      generateButton: "Сгенерировать",
      // ...
    },
    gallery: {
      title: "Галерея",
      // ...
    }
  },
  en: {
    // ...
  }
}
```

---

## Стилизация

### Tailwind CSS

Проект использует Tailwind CSS для стилизации.

**Преимущества**:
- Быстрая разработка без написания CSS
- Консистентность дизайна через токены
- Автоматическое удаление неиспользуемых стилей

**Примеры классов**:

```jsx
// Кнопка
<button className="bg-blue-600 hover:bg-blue-700 text-white px-4 py-2 rounded-lg">
  Сгенерировать
</button>

// Карточка
<div className="bg-white rounded-xl shadow-lg p-6">
  {/* контент */}
</div>

// Сетка
<div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
  {/* элементы */}
</div>
```

---

## Константы

### colors.ts

Цветовая палитра приложения.

```typescript
export const colors = {
  primary: '#3B82F6',
  secondary: '#10B981',
  error: '#EF4444',
  warning: '#F59E0B',
  background: '#F3F4F6',
  surface: '#FFFFFF',
  text: '#1F2937',
  textSecondary: '#6B7280'
}
```

---

### editor.ts

Константы редактора.

```typescript
export const EDITOR = {
  MIN_ZOOM: 0.5,
  MAX_ZOOM: 3,
  DEFAULT_ZOOM: 1,
  CANVAS_PADDING: 20
}
```

---

## Тестирование

**Запуск тестов**:

```bash
cd frontend
bun run test              # Watch mode
bun run test:coverage     # С покрытием
bun run test:ui           # Vitest UI
```

**Структура тестов**:

```
frontend/
├── src/
│   └── components/
│       └── Button/
│           ├── Button.tsx
│           └── Button.test.tsx  # Тест рядом с компонентом
└── tests/
    └── integration/
        └── GeneratorPage.test.tsx
```

**Пример теста**:

```typescript
import { render, screen, fireEvent } from '@testing-library/react'
import { GeneratorForm } from './GeneratorForm'

describe('GeneratorForm', () => {
  it('enables button when prompt is entered', () => {
    render(<GeneratorForm onSubmit={vi.fn()} />)

    const input = screen.getByPlaceholderText(/описание/i)
    const button = screen.getByRole('button', { name: /сгенерировать/i })

    expect(button).toBeDisabled()

    fireEvent.change(input, { target: { value: 'Тестовый промпт' } })

    expect(button).toBeEnabled()
  })
})
```

---

## Проверка кода

**Форматирование**:

```bash
bun run format
```

**Линтер**:

```bash
bun run lint
```

**Проверка типов**:

```bash
bun run typecheck
```

---

## Сборка

**Для разработки**:

```bash
bun run dev
```

Запускает dev-сервер с hot-reload на http://localhost:3000

Для тестирования с контейнерами backend и rustfs:

```bash
VITE_API_URL=http://localhost:8000 VITE_IMAGE_BASE_URL=http://localhost:9000 bun run dev
```

Или добавить переменные в `frontend/.env.local`.

**Для production**:

```bash
bun run build
bun run preview
```

Создает оптимизированную сборку в `dist/` и запускает preview-сервер на http://localhost:4173
