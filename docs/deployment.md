# Развертывание и запуск

Данный документ описывает процесс развертывания системы tgAds.

---

## Требования к оборудованию

### Минимальные требования

| Компонент | Требование |
|-----------|------------|
| GPU | NVIDIA с поддержкой CUDA (RTX 3080 или выше) |
| VRAM | 24 ГБ |
| RAM | 32 ГБ |
| Диск | 150 ГБ свободного места (модели, Docker images) |
| OS | Linux (Ubuntu 24.04+, Debian 13+) |

### Рекомендуемые требования

| Компонент | Требование |
|-----------|------------|
| GPU | NVIDIA RTX 4090 |
| VRAM | 24 ГБ |
| RAM | 32 ГБ |
| Диск | SSD 150 ГБ |
| OS | Linux с NVIDIA Container Toolkit |

---

## Необходимое ПО

### Docker и Docker Compose

```bash
# Ubuntu/Debian
sudo apt update
sudo apt install docker.io docker-compose-v2

# Добавить пользователя в группу docker
sudo usermod -aG docker $USER
newgrp docker
```

### NVIDIA Container Toolkit

Необходим для использования GPU в Docker-контейнерах.

```bash
# Добавить репозиторий NVIDIA
distribution=$(. /etc/os-release;echo $ID$VERSION_ID)
curl -s -L https://nvidia.github.io/nvidia-docker/gpgkey | sudo apt-key add -
curl -s -L https://nvidia.github.io/nvidia-docker/$distribution/nvidia-docker.list | sudo tee /etc/apt/sources.list.d/nvidia-docker.list

# Установить
sudo apt update
sudo apt install nvidia-container-toolkit

# Перезапустить Docker
sudo systemctl restart docker
```

### Hugging Face Token

Токен нужен для скачивания модели FLUX.2 Klein.

1. Зарегистрироваться на https://huggingface.co/
2. Перейти в Settings → Access Tokens
3. Создать токен с правами на чтение
4. Принять условия модели FLUX.2: https://huggingface.co/black-forest-labs/FLUX.2-klein-4B

---

## Быстрый запуск

### 1. Клонировать репозиторий

```bash
git clone <repository-url>
cd tgAds
```

### 2. Установить переменные окружения

```bash
export HF_TOKEN=hf_ваш_токен_huggingface
```

### 3. Запустить сервисы

```bash
docker compose up --build
```

Первый запуск занимает время на:
- Сборку Docker-образов
- Скачивание модели FLUX.2 (~15 ГБ)
- Скачивание модели MobileSAM (~200 МБ)

### 4. Проверить работоспособность

```bash
# Проверить API
curl http://localhost:8000/api/health

# Ожидаемый ответ
{"status": "ok"}
```

### 5. Открыть интерфейс

- Веб-интерфейс: http://localhost:4173
- API документация: http://localhost:8000/docs
- RustFS консоль: http://localhost:9001

---

## Docker Compose

### Структура сервисов

```yaml
services:
  postgres:      # База данных
  rustfs:        # S3-хранилище
  backend:       # API-сервер с моделями
  frontend:      # Web-интерфейс
```

### docker-compose.yml

```yaml
version: "3.8"

services:
  postgres:
    image: postgres:18
    environment:
      POSTGRES_USER: tgads
      POSTGRES_PASSWORD: tgads
      POSTGRES_DB: tgads
    volumes:
      - postgres-data:/var/lib/postgresql/data
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U tgads"]
      interval: 5s
      timeout: 5s
      retries: 5

  rustfs:
    image: rustfs/rustfs
    command: server /data --console-address :9001
    environment:
      RUSTFS_ROOT_USER: rustfsadmin
      RUSTFS_ROOT_PASSWORD: rustfsadmin
    volumes:
      - rustfs-data:/data
    ports:
      - "9000:9000"
      - "9001:9001"

  backend:
    build: ./backend
    environment:
      DATABASE_URL: postgresql+asyncpg://tgads:tgads@postgres:5432/tgads
      S3_ENDPOINT_URL: http://rustfs:9000
      S3_ACCESS_KEY_ID: rustfsadmin
      S3_SECRET_ACCESS_KEY: rustfsadmin
      S3_BUCKET: banners
      HF_TOKEN: ${HF_TOKEN}
      MODEL_REPO: black-forest-labs/FLUX.2-klein-4B
      PRELOAD_MODEL: "true"
    volumes:
      - ./models:/models
    ports:
      - "8000:8000"
    depends_on:
      postgres:
        condition: service_healthy
      rustfs:
        condition: service_started
    deploy:
      resources:
        reservations:
          devices:
            - driver: nvidia
              count: all
              capabilities: [gpu]

  frontend:
    build: ./frontend
    ports:
      - "4173:4173"
    depends_on:
      - backend

volumes:
  postgres-data:
  rustfs-data:

networks:
  default:
    name: tgads2026
```

---

## Переменные окружения

### Обязательные

| Переменная | Описание |
|------------|----------|
| `HF_TOKEN` | Токен Hugging Face для скачивания модели |

### Backend

| Переменная | По умолчанию | Описание |
|------------|--------------|----------|
| `DATABASE_URL` | — | Строка подключения PostgreSQL |
| `S3_ENDPOINT_URL` | — | URL S3-хранилища |
| `S3_ACCESS_KEY_ID` | — | Ключ доступа S3 |
| `S3_SECRET_ACCESS_KEY` | — | Секретный ключ S3 |
| `S3_BUCKET` | `banners` | Имя бакета |
| `MODEL_REPO` | `black-forest-labs/FLUX.2-klein-4B` | Репозиторий модели |
| `TORCH_DTYPE` | `bf16` | Тип данных PyTorch |
| `NUM_INFERENCE_STEPS` | `28` | Шаги диффузии |
| `GUIDANCE_SCALE` | `4.0` | Сила следования промпту |
| `GEN_WIDTH` | `1024` | Ширина генерации |
| `GEN_HEIGHT` | `576` | Высота генерации |
| `DEFAULT_WIDTH` | `1920` | Ширина выходного изображения |
| `DEFAULT_HEIGHT` | `1080` | Высота выходного изображения |
| `MAX_VARIANTS` | `6` | Максимум баннеров за запрос |
| `PRELOAD_MODEL` | `true` | Загружать модель при старте |
| `USE_CPU_OFFLOAD` | `false` | Использовать CPU для части вычислений |

### Frontend

| Переменная | По умолчанию | Описание |
|------------|--------------|----------|
| `VITE_API_URL` | `http://localhost:8000` | URL backend API |
| `VITE_API_BASE_URL` | `http://localhost:8000` | Альтернативный URL backend API (используется в Docker build) |
| `VITE_IMAGE_BASE_URL` | `http://localhost:9000` | Публичный URL RustFS/MinIO для изображений |

---

## Локальная разработка

### Backend

```bash
cd backend

# Установить зависимости
uv sync

# Запустить сервер разработки
uv run granian --interface asgi app.main:app --host 0.0.0.0 --port 8000 --reload

# Или без hot-reload
uv run granian --interface asgi app.main:app --host 0.0.0.0 --port 8000
```

**Требования для локального запуска**:
- Python 3.13+
- uv (менеджер пакетов)
- PostgreSQL (локальный или Docker)
- RustFS или MinIO (локальный или Docker)
- NVIDIA GPU с драйверами CUDA

### Frontend

```bash
cd frontend

# Установить зависимости
bun install

# Запустить dev-сервер
bun run dev

# Сборка production
bun run build

# Запуск production
bun run preview
```

### Вспомогательные сервисы через Docker

Можно запустить только PostgreSQL и RustFS через Docker:

```bash
docker compose up postgres rustfs -d
```

Затем запустить backend и frontend локально.

---

## Кэширование моделей

### Директория моделей

Модели кэшируются в директории `./models/` в корне проекта.

```
models/
├── flux.2-klein-4B/     # Модель генерации
├── mobile_sam/          # Модель сегментации
└── qwen-edit/           # Модель редактирования (опционально)
```

### Предзагрузка моделей

При первом запуске модели скачиваются с Hugging Face. Это занимает время и требует интернета.

**Для оффлайн-развертывания**:
1. Скачать модели на машине с интернетом
2. Скопировать директорию `models/` на целевую машину
3. Смонтировать при запуске Docker

### Переменные кэширования

```bash
# Hugging Face cache
export HF_HOME=/path/to/models

# PyTorch cache
export TORCH_HOME=/path/to/models/torch
```

---

## Мониторинг

### Health Check

```bash
curl http://localhost:8000/api/health
```

Ответ при нормальной работе:
```json
{"status": "ok"}
```

### Логи

```bash
# Все сервисы
docker compose logs -f

# Только backend
docker compose logs -f backend

# Только frontend
docker compose logs -f frontend
```

### Использование GPU

```bash
# Проверить видимость GPU в контейнере
docker compose exec backend nvidia-smi
```

### Использование памяти

```bash
# RAM
docker stats

# VRAM
nvidia-smi --query-gpu=memory.used,memory.free --format=csv
```

---

## Решение проблем

### GPU не виден в контейнере

**Симптомы**: `nvidia-smi` не работает, CUDA недоступна

**Решение**:
```bash
# Проверить NVIDIA Container Toolkit
sudo nvidia-ctk runtime configure --runtime=docker
sudo systemctl restart docker

# Проверить доступ
docker run --rm --gpus all nvidia/cuda:13.0-base nvidia-smi
```

### Недостаточно видеопамяти

**Симптомы**: `CUDA out of memory`

**Решения**:
1. Уменьшить `GEN_WIDTH` и `GEN_HEIGHT`
2. Уменьшить `MAX_VARIANTS`
3. Включить `USE_CPU_OFFLOAD=true`
4. Использовать более агрессивную квантизацию

### Модель не скачивается

**Симптомы**: Ошибка при загрузке из Hugging Face

**Решения**:
1. Проверить токен `HF_TOKEN`
2. Принять условия модели на Hugging Face
3. Проверить интернет-соединение
4. Скачать модель вручную и положить в `./models/`

### PostgreSQL не запускается

**Симптомы**: `Connection refused` при подключении к БД

**Решения**:
```bash
# Проверить статус
docker compose ps postgres

# Проверить логи
docker compose logs postgres

# Пересоздать volume (осторожно: удалит данные)
docker compose down -v
docker compose up
```

### Frontend не видит Backend

**Симптомы**: Ошибки CORS, `Network Error`

**Решения**:
1. Проверить что backend запущен: `curl http://localhost:8000/api/health`
2. Проверить переменную `VITE_API_URL`
3. Проверить настройки CORS в backend

---

## Обновление

### Обновление кода

```bash
git pull origin master
docker compose build
docker compose up -d
```

### Обновление моделей

```bash
# Удалить кэш моделей
rm -rf ./models/flux.2-klein-4B

# Перезапустить (скачает заново)
docker compose restart backend
```

### Миграции базы данных

При изменении схемы БД:
```bash
docker compose exec backend uv run alembic upgrade head
```

---

## Безопасность в production

### Рекомендации

1. **Не использовать дефолтные пароли**:
   ```yaml
   POSTGRES_PASSWORD: сгенерировать_случайный
   RUSTFS_ROOT_PASSWORD: сгенерировать_случайный
   ```

2. **Ограничить CORS**:
   ```yaml
   CORS_ORIGINS: "https://your-domain.com"
   ```

3. **Использовать HTTPS**:
   - Настроить reverse proxy (nginx, traefik)
   - Получить SSL-сертификат (Let's Encrypt)

4. **Ограничить порты**:
   - Не выставлять PostgreSQL наружу
   - Не выставлять RustFS консоль наружу

5. **Резервное копирование**:
   - Бэкапить PostgreSQL
   - Бэкапить S3-хранилище

---

## Масштабирование

### Горизонтальное масштабирование

Backend можно запустить в нескольких экземплярах:

```yaml
backend:
  deploy:
    replicas: 2
```

**Ограничения**:
- Каждый экземпляр требует свой GPU
- Нужен балансировщик нагрузки

### Внешние сервисы

Для production рекомендуется:
- PostgreSQL → управляемый сервис (RDS, Cloud SQL)
- S3 → AWS S3, Google Cloud Storage
- Балансировщик → nginx, Traefik, ALB
