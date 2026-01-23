# Backend

Telegram Ads banner generation backend with AI-powered image generation and intelligent text placement.

## Features

- **FLUX.2 Image Generation**: Generate high-quality banner images using FLUX.2 model
- **Intelligent Text Placement**: Automatic text positioning avoiding salient objects
- **Multiple Styles**: 10 distinct visual styles (minimalist, bold, elegant, modern, etc.)
- **S3 Storage**: S3-compatible object storage for generated banners
- **PostgreSQL**: Metadata persistence with async SQLAlchemy

## Local setup (uv)
1) `uv sync`
2) `uv run granian app.main:app --interface asgi --host 0.0.0.0 --port 8000 --workers 1`

## API Endpoints

### Banner Generation
- `POST /api/v1/banners/generate` - Generate banner images (no text)
- `POST /api/v1/banners/generate-with-text` - Generate banners with intelligent text placement

### Banner Management
- `GET /api/v1/banners` - List banners with pagination
- `GET /api/v1/banners/{id}` - Get specific banner
- `DELETE /api/v1/banners/{id}` - Delete banner

### Styles
- `GET /api/v1/styles` - List available styles
- `GET /api/v1/styles/{id}` - Get style details

## Text Placement Pipeline

The text placement system uses a multi-stage analysis pipeline:

1. **Saliency Detection**: OpenCV StaticSaliencyFineGrained identifies important visual regions
2. **Object Segmentation**: MobileSAM (or fallback) segments foreground objects
3. **Busyness Analysis**: Texture complexity scoring via Laplacian variance
4. **Candidate Scoring**: Multi-factor scoring (overlap, saliency, busyness, edge proximity)
5. **Text Rendering**: Skia/HarfBuzz rendering with Pillow fallback

## Environment
- `HF_TOKEN` or `HUGGINGFACE_TOKEN` for gated models
- `MODEL_REPO` (default: `black-forest-labs/FLUX.2-klein-4B`)
- `MODEL_CACHE_DIR` for local model cache (default: `models`)
- `HF_HOME` to keep Hugging Face cache inside the same volume
- `TORCH_DTYPE`, `USE_CPU_OFFLOAD`, `ATTENTION_BACKEND`, `PYTORCH_CUDA_ALLOC_CONF` for GPU memory behavior
- `DATABASE_URL` for Postgres metadata storage
- `S3_ENDPOINT_URL`, `S3_PUBLIC_URL`, `S3_ACCESS_KEY_ID`, `S3_SECRET_ACCESS_KEY`, `S3_BUCKET` for RustFS (S3-compatible)
- `S3_PUBLIC_READ`, `S3_OBJECT_ACL` to allow unauthenticated reads from the browser
- `GEN_WIDTH`, `GEN_HEIGHT`, `DEFAULT_WIDTH`, `DEFAULT_HEIGHT` for generation and output sizes
- `MAX_VARIANTS`, `ENABLE_BATCHING`, `NUM_INFERENCE_STEPS`, `GUIDANCE_SCALE`

See `.env.example` for full list.

RustFS notes:
- `S3_PUBLIC_URL` must be reachable by the browser to render images.
- `S3_PUBLIC_READ=true` applies a public-read bucket policy for generated images.

## Testing

```bash
uv run pytest tests/ -v
```

## Linting

```bash
uv run ruff check ./app
uv run ty check ./app
```
