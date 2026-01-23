# syntax=docker/dockerfile:1

ARG CUDA_VERSION=13.1.0
ARG UBUNTU_VERSION=24.04
ARG PYTHON_VERSION=3.13

# ---------- builder ----------
FROM nvidia/cuda:${CUDA_VERSION}-devel-ubuntu${UBUNTU_VERSION} AS builder
ENV DEBIAN_FRONTEND=noninteractive \
    PYTHONUNBUFFERED=1

WORKDIR /app

# Минимум для скачивания uv, git (если есть git-зависимости), и сборки sdists при необходимости
RUN apt-get update && apt-get install -y --no-install-recommends \
      ca-certificates curl git build-essential pkg-config \
    && rm -rf /var/lib/apt/lists/*

# uv как standalone binary (без pip), ставим в /usr/local/bin
# UV_INSTALL_DIR официально поддержан installer'ом
RUN curl -LsSf https://astral.sh/uv/install.sh | env UV_INSTALL_DIR="/usr/local/bin" sh
# (Если хочешь фиксировать версию: https://astral.sh/uv/<VERSION>/install.sh) :contentReference[oaicite:6]{index=6}

# Кладём managed Python в доступное место, и просим uv НЕ трогать системный Python
ENV UV_PYTHON_INSTALL_DIR=/opt/uv/python \
    UV_PYTHON_BIN_DIR=/opt/uv/bin \
    UV_PYTHON_PREFERENCE=only-managed \
    PATH=/opt/uv/bin:/usr/local/bin:$PATH

# Ставим Python 3.13 (uv качает managed сборки; это нормальный поддерживаемый сценарий)
RUN uv python install "${PYTHON_VERSION:-3.13}" \
 && uv venv /app/.venv --python "${PYTHON_VERSION:-3.13}"

# Кэшируем зависимости: сначала только pyproject/lock
COPY backend/pyproject.toml backend/uv.lock /app/

# Создаём venv на Python 3.13 и синкаем зависимости
RUN uv venv /app/.venv --python ${PYTHON_VERSION:-3.13}
ENV VIRTUAL_ENV=/app/.venv \
    PATH=/app/.venv/bin:$PATH

RUN uv sync --no-dev --active --frozen

# Потом код
COPY backend/ /app/
RUN python -m compileall app

# ---------- runtime ----------
FROM nvidia/cuda:${CUDA_VERSION}-runtime-ubuntu${UBUNTU_VERSION} AS runtime
ENV PYTHONUNBUFFERED=1
WORKDIR /app

# Системные зависимости: OpenGL, шрифты (для skia-python), сертификаты
RUN apt-get update && apt-get install -y --no-install-recommends \
      ca-certificates \
      libgl1 \
      libglib2.0-0 \
      libegl1 \
      libglvnd0 \
      libfontconfig1 \
      libfreetype6 \
      fonts-dejavu-core \
      fontconfig \
    && rm -rf /var/lib/apt/lists/*

# Забираем managed Python и venv
COPY --from=builder /opt/uv /opt/uv
COPY --from=builder /app /app

# Установка рекламных шрифтов в системную директорию для fontconfig
RUN mkdir -p /usr/local/share/fonts/advertising \
    && cp /app/fonts/*.ttf /app/fonts/*.otf /usr/local/share/fonts/advertising/ 2>/dev/null || true \
    && fc-cache -f -v

ENV UV_PYTHON_BIN_DIR=/opt/uv/bin \
    PATH=/app/.venv/bin:/opt/uv/bin:/usr/local/bin:$PATH \
    LD_LIBRARY_PATH=/usr/local/cuda/lib64:/usr/local/nvidia/lib:/usr/local/nvidia/lib64

EXPOSE 8000


CMD ["granian", "app.main:app", "--interface", "asgi", "--host", "0.0.0.0", "--port", "8000", "--workers", "1"]
