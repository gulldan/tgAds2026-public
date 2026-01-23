FROM oven/bun:1-slim AS build

WORKDIR /app

COPY frontend/package.json frontend/bun.lock frontend/bunfig.toml /app/
COPY frontend/scripts /app/scripts
RUN bun install --frozen-lockfile

COPY frontend /app

ARG VITE_API_BASE_URL=http://localhost:8000
ENV VITE_API_BASE_URL=${VITE_API_BASE_URL}
ENV VITE_API_URL=${VITE_API_BASE_URL}
ARG VITE_IMAGE_BASE_URL
ENV VITE_IMAGE_BASE_URL=${VITE_IMAGE_BASE_URL}
ARG OPENAPI_SPEC_URL
ENV OPENAPI_SPEC_URL=${OPENAPI_SPEC_URL}

RUN bun run build

FROM oven/bun:1-slim AS runtime

WORKDIR /app

COPY --from=build /app/dist /app/dist
COPY --from=build /app/scripts /app/scripts

EXPOSE 4173

CMD ["bun", "scripts/serve.ts"]
