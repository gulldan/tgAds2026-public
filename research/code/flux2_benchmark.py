from __future__ import annotations

import base64
import csv
import dataclasses
import gc
import hashlib
import json
import logging
import os
import sys
import time
import traceback
from dataclasses import dataclass, field
from io import BytesIO
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
from urllib.parse import quote

import torch
from PIL import Image

try:
    # Requires diffusers with FLUX.2 support
    from diffusers import Flux2KleinPipeline  # type: ignore
except Exception:  # pragma: no cover
    Flux2KleinPipeline = None  # type: ignore


# ----------------------------
# Config
# ----------------------------


@dataclass(frozen=True)
class BenchConfig:
    out_dir: Path = Path("./bench_out_flux2_compare")

    # Two modes to compare:
    # - "quant4": diffusers/FLUX.2-dev-bnb-4bit on GPU (no offload)
    # - "full_offload": black-forest-labs/FLUX.2-dev in bf16 + enable_model_cpu_offload()
    modes: Tuple[str, ...] = ("quant4", "full_offload")

    # Models
    repo_quant4: str = "diffusers/FLUX.2-dev-bnb-4bit"
    repo_full: str = "black-forest-labs/FLUX.2-klein-4B"
    torch_dtype: str = "bf16"  # bf16 recommended

    # Generation
    num_inference_steps: int = 28
    guidance_scale: float = 4.0

    # Generate smaller then upscale to 1920x1080
    gen_w: int = 1536
    gen_h: int = 864
    out_w: int = 1920
    out_h: int = 1080

    # Optional (if your build supports it). Example from HF blog: "_flash_3_hub"
    attention_backend: str = ""

    # Content grid
    langs: Tuple[str, ...] = ("ru", "en", "es", "zh")
    styles: Tuple[str, ...] = ("promo_sale", "corporate_clean")
    angles: Tuple[str, ...] = ("product_hero", "lifestyle", "abstract_graphic")

    # Deterministic per-job seed: base_seed + hash(job_id) % seed_mod
    base_seed: int = 42
    seed_mod: int = 10_000_000

    # Safety cap
    limit_jobs: Optional[int] = None

    # HTML previews
    thumb_w: int = 520
    thumb_jpeg_quality: int = 80

    # Logging
    log_level: str = "INFO"


def _torch_dtype(name: str) -> torch.dtype:
    n = name.lower().strip()
    if n in ("bf16", "bfloat16"):
        return torch.bfloat16
    if n in ("fp16", "float16"):
        return torch.float16
    raise ValueError(f"Unsupported dtype: {name}")


def setup_logging(level: str) -> logging.Logger:
    logging.basicConfig(
        level=getattr(logging, level.upper(), logging.INFO),
        format="%(asctime)s | %(levelname)s | %(message)s",
        stream=sys.stdout,
    )
    return logging.getLogger("flux2_bench")


# ----------------------------
# Styles / Angles
# ----------------------------

STYLE_TOKENS_EN: Dict[str, str] = {
    "promo_sale": (
        "bold promo sale banner, high contrast, dynamic diagonal shapes, modern clean typography, "
        "attention-grabbing, strong hierarchy, CTA button-like element, Telegram Ads creative"
    ),
    "corporate_clean": (
        "minimal corporate clean banner, lots of whitespace, neat grid, premium modern typography, "
        "subtle gradients, calm trustworthy, Telegram Ads creative"
    ),
}

ANGLE_TOKENS_EN: Dict[str, str] = {
    "product_hero": "hero product centered, clean background, product-focused, studio lighting",
    "lifestyle": "lifestyle usage scene, human/hands in frame, emotion, trust, natural light",
    "abstract_graphic": "abstract shapes, geometry, graphic design, no people, clean composition",
}


# ----------------------------
# Briefs (14)
# ----------------------------


@dataclass(frozen=True)
class Brief:
    key: str
    niche: str
    subject_en: str
    brand: str
    offer: Dict[str, str]  # lang -> offer text
    sub: Dict[str, str]  # lang -> subheadline
    cta: Dict[str, str]  # lang -> CTA


def BRIEFS() -> List[Brief]:
    return [
        Brief(
            key="psych_relationships",
            niche="Online school: psychology/relationships",
            subject_en="warm pastel scene of a couple talking calmly, soft light, cozy atmosphere",
            brand="CloserMind",
            offer={
                "ru": "Станьте ближе",
                "en": "Get closer",
                "es": "Estén más cerca",
                "zh": "更亲近",
            },
            sub={
                "ru": "Онлайн-курсы по психологии отношений",
                "en": "Online relationship psychology course",
                "es": "Curso online de psicología de pareja",
                "zh": "在线亲密关系心理课程",
            },
            cta={
                "ru": "Перейти в канал",
                "en": "Open channel",
                "es": "Abrir canal",
                "zh": "打开频道",
            },
        ),
        Brief(
            key="psych_center",
            niche="Psychological center / self-growth",
            subject_en="person meditating at sunrise, calm gradients, peaceful minimal background",
            brand="AGATA",
            offer={
                "ru": "Откройте силу внутри",
                "en": "Find your inner strength",
                "es": "Descubre tu fuerza",
                "zh": "发现内在力量",
            },
            sub={
                "ru": "Психологический центр • консультации",
                "en": "Psychology center • consultations",
                "es": "Centro psicológico • consultas",
                "zh": "心理中心 · 咨询服务",
            },
            cta={"ru": "Записаться", "en": "Book", "es": "Reservar", "zh": "预约"},
        ),
        Brief(
            key="beauty_education",
            niche="Cosmetology / beauty education",
            subject_en="professional cosmetology workspace, beige & gold tones, clean premium look",
            brand="DermaPro",
            offer={
                "ru": "Станьте экспертом",
                "en": "Become an expert",
                "es": "Sé experta",
                "zh": "成为专家",
            },
            sub={
                "ru": "Онлайн-школа косметологов",
                "en": "Online cosmetology school",
                "es": "Escuela online de cosmetología",
                "zh": "在线美容培训学校",
            },
            cta={"ru": "Записаться", "en": "Enroll", "es": "Inscribirme", "zh": "报名"},
        ),
        Brief(
            key="kids_education",
            niche="Kids education (parents)",
            subject_en="kids learning with laptops and colorful playful shapes, friendly vibe",
            brand="KidSkill",
            offer={
                "ru": "Развитие будущего",
                "en": "Future skills",
                "es": "Habilidades del futuro",
                "zh": "未来技能",
            },
            sub={
                "ru": "Курсы для детей: IT, английский, творчество",
                "en": "Kids courses: IT, English, creativity",
                "es": "Cursos para niños: IT, inglés, creatividad",
                "zh": "少儿课程：IT、英语、创意",
            },
            cta={
                "ru": "Бесплатный урок",
                "en": "Free lesson",
                "es": "Clase gratis",
                "zh": "免费试听",
            },
        ),
        Brief(
            key="interior_design",
            niche="Interior design courses",
            subject_en="modern living room interior, elegant neutral palette, clean composition",
            brand="Diskill",
            offer={
                "ru": "Пространства мечты",
                "en": "Design dream spaces",
                "es": "Diseña espacios soñados",
                "zh": "打造理想空间",
            },
            sub={
                "ru": "Онлайн-курс по дизайну интерьера",
                "en": "Online interior design course",
                "es": "Curso online de interiorismo",
                "zh": "在线室内设计课程",
            },
            cta={
                "ru": "Вводный урок",
                "en": "Intro lesson",
                "es": "Clase inicial",
                "zh": "入门课",
            },
        ),
        Brief(
            key="hr_channel",
            niche="HR / recruiting channel",
            subject_en="business handshake, simple icons of hiring, blue-white corporate palette",
            brand="RecruitingHub",
            offer={
                "ru": "Сильные команды",
                "en": "Build strong teams",
                "es": "Crea equipos fuertes",
                "zh": "打造强团队",
            },
            sub={
                "ru": "HR-инсайты и лучшие практики найма",
                "en": "HR insights and hiring best practices",
                "es": "Insights de RRHH y mejores prácticas",
                "zh": "HR洞察与招聘最佳实践",
            },
            cta={
                "ru": "Подписаться",
                "en": "Subscribe",
                "es": "Suscribirme",
                "zh": "订阅",
            },
        ),
        Brief(
            key="consulting_blog",
            niche="Consulting / expert blog",
            subject_en="expert in suit with subtle charts background, premium calm look",
            brand="BizGrowth",
            offer={
                "ru": "Больше прибыли",
                "en": "Increase profit",
                "es": "Aumenta tu beneficio",
                "zh": "提升利润",
            },
            sub={
                "ru": "Стратегии, кейсы, аналитика",
                "en": "Strategies, cases, analytics",
                "es": "Estrategias, casos, analítica",
                "zh": "策略、案例、分析",
            },
            cta={
                "ru": "Получить чек-лист",
                "en": "Get checklist",
                "es": "Obtener checklist",
                "zh": "领取清单",
            },
        ),
        Brief(
            key="online_education_generic",
            niche="Online education (generic)",
            subject_en="students studying with laptops, knowledge icons, dynamic but clean",
            brand="LearnWide",
            offer={
                "ru": "Учитесь и развивайтесь",
                "en": "Learn and grow",
                "es": "Aprende y crece",
                "zh": "学习与成长",
            },
            sub={
                "ru": "Курсы: IT, маркетинг, дизайн",
                "en": "Courses: IT, marketing, design",
                "es": "Cursos: IT, marketing, diseño",
                "zh": "课程：IT、营销、设计",
            },
            cta={"ru": "Начать", "en": "Start", "es": "Empezar", "zh": "开始"},
        ),
        Brief(
            key="crypto_finance",
            niche="Crypto / finance info",
            subject_en="futuristic abstract blockchain network, dark background with teal accents, restrained",
            brand="CryptoPulse",
            offer={
                "ru": "Мир криптовалют",
                "en": "Crypto world",
                "es": "Mundo cripto",
                "zh": "加密世界",
            },
            sub={
                "ru": "Новости и обучение без кликбейта",
                "en": "News & learning, no hype",
                "es": "Noticias y aprendizaje, sin hype",
                "zh": "资讯与学习，不炒作",
            },
            cta={
                "ru": "Открыть канал",
                "en": "Open channel",
                "es": "Abrir canal",
                "zh": "打开频道",
            },
        ),
        Brief(
            key="personal_blog",
            niche="Personal blog (expert/coach)",
            subject_en="friendly author portrait vibe, warm tones, subtle handwritten accents",
            brand="FirstHand",
            offer={
                "ru": "Инсайты из опыта",
                "en": "Insights from experience",
                "es": "Insights de experiencia",
                "zh": "经验洞察",
            },
            sub={
                "ru": "Истории, лайфхаки, разборы",
                "en": "Stories, tips, breakdowns",
                "es": "Historias, consejos, análisis",
                "zh": "故事、技巧、解析",
            },
            cta={"ru": "Читать", "en": "Read", "es": "Leer", "zh": "阅读"},
        ),
        Brief(
            key="marketplace_ecom",
            niche="Marketplace / e-commerce deals",
            subject_en="shopping cart concept, boxes, clean promo graphics, bright but not messy",
            brand="DealRadar",
            offer={
                "ru": "Скидки и новинки",
                "en": "Deals & new drops",
                "es": "Ofertas y novedades",
                "zh": "优惠与上新",
            },
            sub={
                "ru": "Подборки выгодных предложений",
                "en": "Curated best offers",
                "es": "Selección de mejores ofertas",
                "zh": "精选好价推荐",
            },
            cta={"ru": "Смотреть", "en": "View", "es": "Ver", "zh": "查看"},
        ),
        Brief(
            key="b2c_high_cpm",
            niche="B2C high-CPM services",
            subject_en="premium business team, subtle gold accents, confident but not aggressive",
            brand="PrimeLead",
            offer={
                "ru": "Ценность в деталях",
                "en": "Value matters",
                "es": "El valor importa",
                "zh": "价值为先",
            },
            sub={
                "ru": "Сильный оффер + понятные преимущества",
                "en": "Strong offer + clear benefits",
                "es": "Oferta fuerte + beneficios claros",
                "zh": "强卖点 + 清晰优势",
            },
            cta={
                "ru": "Узнать",
                "en": "Learn more",
                "es": "Saber más",
                "zh": "了解更多",
            },
        ),
        Brief(
            key="universal_business",
            niche="Universal business niche",
            subject_en="neutral trustworthy business collage: handshake, icons of industries, clean grid",
            brand="AnyBiz",
            offer={
                "ru": "Рост для бизнеса",
                "en": "Business growth",
                "es": "Crecimiento",
                "zh": "业务增长",
            },
            sub={
                "ru": "Реклама в Telegram для разных ниш",
                "en": "Telegram Ads for multiple niches",
                "es": "Telegram Ads para varias nichos",
                "zh": "适用于多行业的Telegram广告",
            },
            cta={"ru": "Старт", "en": "Start", "es": "Empezar", "zh": "开始"},
        ),
        Brief(
            key="viral_meme",
            niche="Viral / meme-ish (within reason)",
            subject_en="surprising playful collage, neon accents, light glitch effect, humorous tone",
            brand="BuzzWave",
            offer={
                "ru": "Неожиданно, да?",
                "en": "Didn’t expect this",
                "es": "No lo esperabas",
                "zh": "没想到吧",
            },
            sub={
                "ru": "Лёгкий юмор, чистый дизайн, без трэша",
                "en": "Light humor, clean design, no trash",
                "es": "Humor ligero, diseño limpio, sin basura",
                "zh": "轻幽默，干净设计，不低俗",
            },
            cta={"ru": "Посмотреть", "en": "See", "es": "Ver", "zh": "查看"},
        ),
    ]


# ----------------------------
# Prompt builder
# ----------------------------


def build_prompt(
    cfg: BenchConfig, brief: Brief, style: str, angle: str, lang: str
) -> str:
    style_tokens = STYLE_TOKENS_EN[style]
    angle_tokens = ANGLE_TOKENS_EN[angle]

    offer = brief.offer[lang]
    sub = brief.sub[lang]
    cta = brief.cta[lang]

    lines = [
        f"{style_tokens}. {angle_tokens}.",
        "Wide horizontal banner layout, aspect ratio 16:9, designed for Ads in Telegram.",
        "Clean margins and safe area; keep all typography fully inside frame; no cropping.",
        "",
        "QUALITY CONSTRAINTS:",
        "- Clean, sharp, high-detail, professional graphic design; no artifacts or distortions. realistic",
        "- If people appear: natural anatomy and proportions. If hands appear: exactly five fingers per hand.",
        "- Prefer no hands in frame unless explicitly required by the scene.",
        "- Do not add any extra text, watermarks, signatures, UI elements, QR codes, or random symbols.",
        "",
        f"Visual subject (EN): {brief.subject_en}.",
        f"Brand name: {brief.brand}.",
        "",
        "IMPORTANT TEXT INSTRUCTIONS:",
        "- Render ALL text exactly as provided below (no changes, no extra characters, no translation, no rewriting).",
        "- Preserve case, punctuation, symbols, accents, and spacing.",
        "- Keep text fully inside frame, crisp and readable; no overlaps; no cropping.",
        "",
        "TEXT_TO_RENDER_EXACTLY:",
        f"- HEADLINE: {offer}",
        f"- SUBHEADLINE: {sub}",
        f"- CTA: {cta}",
        f"- BRAND: {brief.brand}",
    ]

    return "\n".join(lines).strip()


# ----------------------------
# Image postprocess
# ----------------------------


def ensure_rgb(im: Image.Image) -> Image.Image:
    return im.convert("RGB") if im.mode != "RGB" else im


def center_crop_to_aspect(im: Image.Image, aspect_w: int, aspect_h: int) -> Image.Image:
    im = ensure_rgb(im)
    w, h = im.size
    target_aspect = aspect_w / aspect_h
    cur_aspect = w / h
    if abs(cur_aspect - target_aspect) < 1e-4:
        return im
    if cur_aspect > target_aspect:
        new_w = int(h * target_aspect)
        left = (w - new_w) // 2
        return im.crop((left, 0, left + new_w, h))
    new_h = int(w / target_aspect)
    top = (h - new_h) // 2
    return im.crop((0, top, w, top + new_h))


def resize(im: Image.Image, w: int, h: int) -> Image.Image:
    return im.resize((w, h), resample=Image.LANCZOS)


def postprocess_banner(im: Image.Image, cfg: BenchConfig) -> Image.Image:
    im = center_crop_to_aspect(im, 16, 9)
    return resize(im, cfg.out_w, cfg.out_h)


# ----------------------------
# Records
# ----------------------------


@dataclass
class Record:
    job_id: str
    mode: str
    repo_id: str
    lang: str
    style: str
    angle: str
    brief_key: str
    niche: str
    seed: int
    prompt_sha1: str
    seconds: float
    max_mem_alloc_mb: float
    max_mem_reserved_mb: float
    out_path: str
    error: Optional[str] = None
    meta: Dict[str, Any] = field(default_factory=dict)


def write_jsonl(path: Path, records: List[Record]) -> None:
    with path.open("w", encoding="utf-8") as f:
        for r in records:
            f.write(json.dumps(dataclasses.asdict(r), ensure_ascii=False) + "\n")


def write_csv(path: Path, records: List[Record]) -> None:
    cols = [
        "job_id",
        "mode",
        "repo_id",
        "lang",
        "style",
        "angle",
        "brief_key",
        "niche",
        "seed",
        "prompt_sha1",
        "seconds",
        "max_mem_alloc_mb",
        "max_mem_reserved_mb",
        "out_path",
        "error",
    ]
    with path.open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(cols)
        for r in records:
            w.writerow([getattr(r, c) for c in cols])


# ----------------------------
# HTML report (embedded thumbs)
# ----------------------------


def _safe_rel_url(out_dir: Path, out_path: str) -> str:
    p = Path(out_path)
    try:
        rel = p.relative_to(out_dir)
    except Exception:
        rel = Path(os.path.relpath(str(p), start=str(out_dir)))
    return quote(rel.as_posix(), safe="/")


def _img_to_data_uri(path: Path, thumb_w: int, quality: int) -> str:
    im = Image.open(path).convert("RGB")
    w, h = im.size
    if w > thumb_w:
        nh = max(1, int(h * (thumb_w / w)))
        im = im.resize((thumb_w, nh), resample=Image.LANCZOS)
    buf = BytesIO()
    im.save(buf, format="JPEG", quality=int(quality), optimize=True)
    b64 = base64.b64encode(buf.getvalue()).decode("ascii")
    return f"data:image/jpeg;base64,{b64}"


def write_html(out_dir: Path, records: List[Record], cfg: BenchConfig) -> Path:
    def esc(s: str) -> str:
        return (
            (s or "")
            .replace("&", "&amp;")
            .replace("<", "&lt;")
            .replace(">", "&gt;")
            .replace('"', "&quot;")
        )

    index = out_dir / "index_embedded.html"

    groups: Dict[str, Dict[str, Dict[str, List[Record]]]] = {}
    for r in records:
        groups.setdefault(r.mode, {}).setdefault(r.lang, {}).setdefault(
            r.style, []
        ).append(r)

    css = (
        "body { font-family: ui-sans-serif, system-ui, -apple-system, Segoe UI, Roboto, Arial; margin: 18px; }\n"
        "h1 { margin: 10px 0 12px; }\n"
        "h2 { margin: 18px 0 10px; }\n"
        "h3 { margin: 14px 0 8px; }\n"
        ".grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 10px; }\n"
        ".card { border: 1px solid #ddd; padding: 10px; border-radius: 10px; background: #fff; }\n"
        ".meta { font-size: 12px; color: #333; line-height: 1.35; margin-bottom: 8px; }\n"
        "img { width: 100%; height: auto; border-radius: 8px; }\n"
        ".err { color: #b00; white-space: pre-wrap; font-size: 11px; }\n"
        "code { background:#f6f6f6; padding:2px 4px; border-radius:6px; }\n"
    )

    html: List[str] = []
    html.append("<html><head><meta charset='utf-8'><style>")
    html.append(css)
    html.append("</style></head><body>")
    html.append("<h1>FLUX.2 banner benchmark (embedded previews)</h1>")
    html.append(
        "<div class='meta'>Gen: <code>1536×864</code> ➜ upscale/crop to <code>1920×1080</code>. "
        "Preview thumbnails are embedded.</div>"
    )

    for mode in sorted(groups.keys()):
        html.append(f"<h2>Mode: {esc(mode)}</h2>")
        for lang in sorted(groups[mode].keys()):
            html.append(f"<h3>Language: {esc(lang)}</h3>")
            for style in sorted(groups[mode][lang].keys()):
                items = sorted(
                    groups[mode][lang][style], key=lambda r: (r.angle, r.brief_key)
                )
                html.append(f"<div class='meta'><b>Style:</b> {esc(style)}</div>")
                html.append("<div class='grid'>")
                for r in items:
                    html.append("<div class='card'>")
                    html.append(
                        "<div class='meta'>"
                        f"<b>{esc(r.niche)}</b><br>"
                        f"brief=<code>{esc(r.brief_key)}</code> • angle=<code>{esc(r.angle)}</code><br>"
                        f"time={r.seconds:.1f}s • vram_alloc={r.max_mem_alloc_mb:.0f}MB • vram_res={r.max_mem_reserved_mb:.0f}MB<br>"
                        f"repo=<code>{esc(r.repo_id)}</code>"
                        "</div>"
                    )
                    if r.error:
                        html.append(f"<div class='err'>{esc(r.error)}</div>")
                    else:
                        p = Path(r.out_path)
                        rel = _safe_rel_url(out_dir, r.out_path)
                        try:
                            data_uri = _img_to_data_uri(
                                p, cfg.thumb_w, cfg.thumb_jpeg_quality
                            )
                            html.append(
                                f"<a href='{esc(rel)}'><img src='{data_uri}'></a>"
                            )
                        except Exception as e:
                            html.append(
                                f"<div class='err'>preview failed: {esc(str(e))}</div>"
                            )
                    html.append("</div>")
                html.append("</div>")

    html.append("</body></html>")
    index.write_text("\n".join(html), encoding="utf-8")
    return index


# ----------------------------
# Model loading
# ----------------------------


def _require_diffusers() -> None:
    if Flux2KleinPipeline is None:
        raise RuntimeError(
            "Flux2KleinPipeline is not available. Install diffusers with FLUX.2 support. "
            "Example: pip install -U git+https://github.com/huggingface/diffusers.git"
        )


def _maybe_set_attention_backend(pipe: Any, backend: str, log: logging.Logger) -> None:
    if not backend:
        return
    try:
        pipe.transformer.set_attention_backend(backend)
        log.info("Set attention backend: %s", backend)
    except Exception as e:
        log.warning("Could not set attention backend '%s': %s", backend, e)


def load_pipe(
    mode: str, cfg: BenchConfig, hf_token: Optional[str], log: logging.Logger
) -> Tuple[Any, str]:
    _require_diffusers()
    dtype = _torch_dtype(cfg.torch_dtype)

    if mode == "quant4":
        repo = cfg.repo_quant4
        log.info("Loading 4-bit pipeline: %s", repo)
        pipe = Flux2KleinPipeline.from_pretrained(
            repo, torch_dtype=dtype, token=hf_token
        )
        if torch.cuda.is_available():
            pipe.to("cuda")
        _maybe_set_attention_backend(pipe, cfg.attention_backend, log)
        return pipe, repo

    if mode == "full_offload":
        repo = cfg.repo_full
        log.info("Loading full bf16 pipeline: %s", repo)
        pipe = Flux2KleinPipeline.from_pretrained(
            repo, torch_dtype=dtype, token=hf_token
        )
        _maybe_set_attention_backend(pipe, cfg.attention_backend, log)

        if not torch.cuda.is_available():
            log.warning("CUDA not available; running on CPU (will be very slow).")
            pipe.to("cpu")
            return pipe, repo

        # accelerate hooks
        try:
            pipe.enable_model_cpu_offload()
            log.info("Enabled model CPU offload.")
        except Exception as e:
            raise RuntimeError(f"enable_model_cpu_offload() failed: {e}") from e

        return pipe, repo

    raise ValueError(f"Unknown mode: {mode}")


def unload_pipe(pipe: Any) -> None:
    try:
        pipe.to("cpu")
    except Exception:
        pass
    del pipe
    gc.collect()
    if torch.cuda.is_available():
        torch.cuda.empty_cache()
        try:
            torch.cuda.ipc_collect()
        except Exception:
            pass


# ----------------------------
# Generation
# ----------------------------


def _prune_kwargs_for_call(pipe: Any, kwargs: Dict[str, Any]) -> Dict[str, Any]:
    # Different diffusers versions may differ; keep only supported kwargs.
    try:
        import inspect

        sig = inspect.signature(pipe.__call__)
        allowed = set(sig.parameters.keys())
        return {k: v for k, v in kwargs.items() if k in allowed}
    except Exception:
        return kwargs


def _job_seed(cfg: BenchConfig, job_id: str) -> int:
    h = hashlib.sha1(job_id.encode("utf-8")).hexdigest()
    return int(cfg.base_seed + (int(h[:8], 16) % cfg.seed_mod))


def _prompt_sha1(prompt: str) -> str:
    return hashlib.sha1(prompt.encode("utf-8")).hexdigest()


def generate_one(pipe: Any, prompt: str, seed: int, cfg: BenchConfig) -> Image.Image:
    device = "cuda" if torch.cuda.is_available() else "cpu"
    gen = torch.Generator(device=device).manual_seed(int(seed))

    kwargs: Dict[str, Any] = {
        "prompt": prompt,
        "generator": gen,
        "num_inference_steps": int(cfg.num_inference_steps),
        "guidance_scale": float(cfg.guidance_scale),
        "width": int(cfg.gen_w),
        "height": int(cfg.gen_h),
    }
    kwargs = _prune_kwargs_for_call(pipe, kwargs)

    with torch.inference_mode():
        out = pipe(**kwargs)

    im = ensure_rgb(out.images[0])
    return postprocess_banner(im, cfg)


def run_one_job(
    pipe: Any,
    repo_id: str,
    mode: str,
    cfg: BenchConfig,
    log: logging.Logger,
    brief: Brief,
    style: str,
    angle: str,
    lang: str,
    idx: int,
) -> Record:
    job_id = f"flux2_{mode}_{idx:04d}_{brief.key}_{style}_{angle}_{lang}"
    prompt = build_prompt(cfg, brief, style, angle, lang)
    sha = _prompt_sha1(prompt)
    seed = _job_seed(cfg, job_id)

    out_sub = cfg.out_dir / "images" / mode / lang / style / angle
    out_sub.mkdir(parents=True, exist_ok=True)
    out_path = out_sub / f"{brief.key}.png"

    if torch.cuda.is_available():
        torch.cuda.reset_peak_memory_stats()
        torch.cuda.synchronize()

    t0 = time.perf_counter()
    err: Optional[str] = None
    try:
        im = generate_one(pipe, prompt, seed, cfg)
        im.save(out_path)
    except Exception:
        err = "".join(traceback.format_exception(*sys.exc_info()))

    if torch.cuda.is_available():
        torch.cuda.synchronize()
        max_alloc = torch.cuda.max_memory_allocated() / (1024**2)
        max_res = torch.cuda.max_memory_reserved() / (1024**2)
    else:
        max_alloc = 0.0
        max_res = 0.0

    t1 = time.perf_counter()

    return Record(
        job_id=job_id,
        mode=mode,
        repo_id=repo_id,
        lang=lang,
        style=style,
        angle=angle,
        brief_key=brief.key,
        niche=brief.niche,
        seed=seed,
        prompt_sha1=sha,
        seconds=float(t1 - t0),
        max_mem_alloc_mb=float(max_alloc),
        max_mem_reserved_mb=float(max_res),
        out_path=str(out_path),
        error=err,
        meta={"brand": brief.brand},
    )


# ----------------------------
# Main
# ----------------------------


def run_bench(cfg: BenchConfig) -> List[Record]:
    log = setup_logging(cfg.log_level)

    cfg.out_dir.mkdir(parents=True, exist_ok=True)
    (cfg.out_dir / "images").mkdir(parents=True, exist_ok=True)

    torch.set_grad_enabled(False)
    if torch.cuda.is_available():
        torch.backends.cuda.matmul.allow_tf32 = True
        torch.set_float32_matmul_precision("high")

    # You almost certainly need HF_TOKEN for black-forest-labs gated repos
    hf_token = os.environ.get("HF_TOKEN") or os.environ.get("HUGGINGFACE_TOKEN")

    briefs = BRIEFS()
    jobs: List[Tuple[str, Brief, str, str, str]] = []
    for mode in cfg.modes:
        for b in briefs:
            for style in cfg.styles:
                for angle in cfg.angles:
                    for lang in cfg.langs:
                        jobs.append((mode, b, style, angle, lang))

    if cfg.limit_jobs is not None:
        jobs = jobs[: int(cfg.limit_jobs)]

    log.info(
        "Total jobs: %d (modes=%d, briefs=%d, styles=%d, angles=%d, langs=%d, limit=%s)",
        len(jobs),
        len(cfg.modes),
        len(briefs),
        len(cfg.styles),
        len(cfg.angles),
        len(cfg.langs),
        cfg.limit_jobs,
    )

    records: List[Record] = []
    t_start = time.perf_counter()

    # Load per-mode once, run all its jobs, unload, then next mode.
    for mode in cfg.modes:
        mode_jobs = [
            (b, style, angle, lang) for (m, b, style, angle, lang) in jobs if m == mode
        ]
        if not mode_jobs:
            continue

        pipe, repo_id = load_pipe(mode, cfg, hf_token, log)
        log.info("Loaded mode=%s repo=%s", mode, repo_id)

        try:
            for b, style, angle, lang in mode_jobs:
                global_idx = len(records)
                rec = run_one_job(
                    pipe, repo_id, mode, cfg, log, b, style, angle, lang, global_idx
                )
                records.append(rec)

                done = len(records)
                elapsed = time.perf_counter() - t_start
                rate = done / max(1e-6, elapsed)

                if rec.error:
                    log.error(
                        "(%d/%d | %.3f job/s) %s ERROR",
                        done,
                        len(jobs),
                        rate,
                        rec.job_id,
                    )
                else:
                    log.info(
                        "(%d/%d | %.3f job/s) %s | %.1fs | vram=%.0fMB",
                        done,
                        len(jobs),
                        rate,
                        rec.job_id,
                        rec.seconds,
                        rec.max_mem_alloc_mb,
                    )

                # periodic checkpoints
                if done % 10 == 0 or done == len(jobs):
                    write_jsonl(cfg.out_dir / "records.jsonl", records)
                    write_csv(cfg.out_dir / "records.csv", records)

        finally:
            unload_pipe(pipe)

    # Final reports
    write_jsonl(cfg.out_dir / "records.jsonl", records)
    write_csv(cfg.out_dir / "records.csv", records)
    write_html(cfg.out_dir, records, cfg)

    log.info("DONE. Output: %s", cfg.out_dir.resolve())
    return records


if __name__ == "__main__":
    # Env overrides (простые, чтобы не городить argparse)
    cfg = BenchConfig(
        out_dir=Path(os.environ.get("BENCH_OUT", "./data/bench_out_flux2_klein_4b_42")),
        modes=tuple(
            [
                m.strip()
                for m in os.environ.get("MODES", "full_offload").split(",")
                if m.strip()
            ]
        ),
        num_inference_steps=int(os.environ.get("STEPS", "4")),
        guidance_scale=float(os.environ.get("GUIDANCE", "1")),
        gen_w=int(os.environ.get("GEN_W", "1024")),
        gen_h=int(os.environ.get("GEN_H", "1024")),
        limit_jobs=int(os.environ["LIMIT_JOBS"])
        if "LIMIT_JOBS" in os.environ
        else None,
        attention_backend=os.environ.get("ATTN_BACKEND", ""),
        log_level=os.environ.get("LOG_LEVEL", "INFO"),
    )
    run_bench(cfg)
