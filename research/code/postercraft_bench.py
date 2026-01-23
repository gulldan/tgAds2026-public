from __future__ import annotations

import base64
import csv
import dataclasses
import hashlib
import json
import logging
import os
import re
import shutil
import subprocess
import sys
import threading
import time
from dataclasses import dataclass, field
from io import BytesIO
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from PIL import Image

# Optional deps
try:
    from tqdm import tqdm
except Exception:  # pragma: no cover
    tqdm = None  # type: ignore

# NVML (peak VRAM per PID)
try:
    import pynvml  # type: ignore
except Exception:  # pragma: no cover
    pynvml = None  # type: ignore


# ----------------------------
# Config
# ----------------------------


@dataclass(frozen=True)
class BenchConfig:
    # Where PosterCraft repo is cloned
    repo_dir: Path = Path("./PosterCraft")

    # Which python to use to run PosterCraft scripts (venv python recommended)
    python_bin: str = sys.executable

    # Output directory for benchmark artifacts
    out_dir: Path = Path("./bench_out_postercraft")

    # PosterCraft scripts
    script_main: str = "inference.py"
    script_offload: str = "inference_offload.py"

    # PosterCraft CLI defaults
    # IMPORTANT: enable_recap triggers prompt rewriting (Qwen-based). For exact on-image text, keep it OFF by default.
    enable_recap: bool = True
    num_inference_steps: int = 28
    guidance_scale: float = 3.5
    seed: int = 42
    pipeline_path: str = "black-forest-labs/FLUX.1-dev"
    custom_transformer_path: str = "PosterCraft/PosterCraft-v1_RL"
    qwen_model_path: str = "Qwen/Qwen3-8B"

    # Target sizes
    work_w: int = 1600
    work_h: int = 900
    final_w: int = 1920
    final_h: int = 1080

    # Languages for on-image text (visual instructions remain EN)
    langs: Tuple[str, ...] = ("ru", "en", "es", "zh")

    # Styles (2 styles requested)
    styles: Tuple[str, ...] = ("promo_sale", "corporate_clean")

    # If True: always use offload script; else: try main then fallback to offload on failure/OOM
    force_offload: bool = False

    # Safety cap (set to None to run all)
    limit_jobs: Optional[int] = None

    # Logging
    log_level: str = "INFO"
    gpu_poll_sec: float = 0.2

    # HTML embedding
    embed_jpeg_quality: int = 82  # 1..95
    embed_max_w: int = 1920  # resize before embedding to keep HTML sane
    embed_format: str = "JPEG"  # JPEG recommended for size

    # If you want to pin GPU selection: export CUDA_VISIBLE_DEVICES=0
    cuda_visible_devices: Optional[str] = None

    # Output discovery / scanning
    scan_depth_root: int = 2
    scan_depth_outputs: int = 6


# ----------------------------
# Logging setup
# ----------------------------


def setup_logging(cfg: BenchConfig) -> logging.Logger:
    cfg.out_dir.mkdir(parents=True, exist_ok=True)
    logs_dir = cfg.out_dir / "logs"
    logs_dir.mkdir(parents=True, exist_ok=True)

    logger = logging.getLogger("postercraft_bench")
    logger.setLevel(getattr(logging, cfg.log_level.upper(), logging.INFO))
    logger.handlers.clear()

    fmt = logging.Formatter("%(asctime)s | %(levelname)s | %(message)s")

    ch = logging.StreamHandler(sys.stdout)
    ch.setFormatter(fmt)
    logger.addHandler(ch)

    fh = logging.FileHandler(logs_dir / "bench.log", encoding="utf-8")
    fh.setFormatter(fmt)
    logger.addHandler(fh)

    return logger


# ----------------------------
# Styles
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


# ----------------------------
# Briefs
# ----------------------------


@dataclass(frozen=True)
class Brief:
    key: str
    niche: str
    subject_en: str
    brand: str
    offer: Dict[str, str]  # lang -> offer text
    sub: Dict[str, str]  # lang -> subheadline / descriptor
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
# Records
# ----------------------------


@dataclass
class Record:
    job_id: str
    brief_key: str
    niche: str
    style: str
    lang: str
    script_used: str
    cmd: List[str]
    prompt: str
    prompt_sha1: str
    started_at: float
    finished_at: float
    seconds: float
    exit_code: int
    peak_vram_mb: Optional[float]
    raw_image_found: Optional[str]
    out_image_1600: Optional[str]
    out_image_1920: Optional[str]
    job_log: str
    error: Optional[str] = None
    meta: Dict[str, Any] = field(default_factory=dict)


# ----------------------------
# Prompt builder
# ----------------------------


def build_prompt(brief: Brief, style: str, lang: str, cfg: BenchConfig) -> str:
    style_tokens = STYLE_TOKENS_EN[style]
    offer = brief.offer[lang]
    sub = brief.sub[lang]
    cta = brief.cta[lang]

    return (
        f"{style_tokens}. "
        "Wide horizontal banner, aspect ratio 16:9, designed for Telegram Ads. "
        f"Visual subject: {brief.subject_en}. "
        f"Brand name text: {brief.brand}. "
        "IMPORTANT: Render the following text EXACTLY as provided, character-for-character. "
        "Do not add extra words. Do not change spelling. Do not translate. "
        "Keep all text fully inside the frame with safe margins.\n\n"
        f'HEADLINE (exact): "{offer}"\n'
        f'SUBHEADLINE (exact): "{sub}"\n'
        f'CTA (exact): "{cta}"\n'
        f'BRAND (exact): "{brief.brand}"\n'
    ).strip()


# ----------------------------
# Image postprocess (FIX: letterbox, NO CROP)
# ----------------------------


def ensure_rgb(im: Image.Image) -> Image.Image:
    return im.convert("RGB") if im.mode != "RGB" else im


def _median(xs: List[int]) -> int:
    xs2 = sorted(xs)
    n = len(xs2)
    if n == 0:
        return 255
    mid = n // 2
    if n % 2 == 1:
        return xs2[mid]
    return (xs2[mid - 1] + xs2[mid]) // 2


def estimate_bg_color(im: Image.Image) -> Tuple[int, int, int]:
    im = ensure_rgb(im)
    w, h = im.size
    pts = [
        (0, 0),
        (w - 1, 0),
        (0, h - 1),
        (w - 1, h - 1),
        (w // 2, 0),
        (w // 2, h - 1),
        (0, h // 2),
        (w - 1, h // 2),
    ]
    rs: List[int] = []
    gs: List[int] = []
    bs: List[int] = []
    for x, y in pts:
        r, g, b = im.getpixel((int(x), int(y)))
        rs.append(int(r))
        gs.append(int(g))
        bs.append(int(b))
    return (_median(rs), _median(gs), _median(bs))


def letterbox_to_aspect(im: Image.Image, aspect_w: int, aspect_h: int) -> Image.Image:
    im = ensure_rgb(im)
    w, h = im.size
    target_aspect = aspect_w / aspect_h
    cur_aspect = w / h

    if abs(cur_aspect - target_aspect) < 1e-4:
        return im

    bg = estimate_bg_color(im)
    if cur_aspect > target_aspect:
        new_w = w
        new_h = int((w / target_aspect) + 0.9999)
    else:
        new_h = h
        new_w = int((h * target_aspect) + 0.9999)

    canvas = Image.new("RGB", (new_w, new_h), color=bg)
    ox = (new_w - w) // 2
    oy = (new_h - h) // 2
    canvas.paste(im, (ox, oy))
    return canvas


def resize_image(im: Image.Image, w: int, h: int) -> Image.Image:
    return im.resize((w, h), resample=Image.LANCZOS)


def postprocess_to_targets(
    raw_path: Path, out_1600: Path, out_1920: Path, cfg: BenchConfig
) -> None:
    im = Image.open(raw_path)
    im = ensure_rgb(im)
    im = letterbox_to_aspect(im, 16, 9)

    im_1600 = resize_image(im, cfg.work_w, cfg.work_h)
    out_1600.parent.mkdir(parents=True, exist_ok=True)
    im_1600.save(out_1600, format="PNG")

    im_1920 = resize_image(im_1600, cfg.final_w, cfg.final_h)
    out_1920.parent.mkdir(parents=True, exist_ok=True)
    im_1920.save(out_1920, format="PNG")


# ----------------------------
# Output discovery (FIX)
# ----------------------------

IMG_EXTS = {".png", ".jpg", ".jpeg", ".webp"}

SKIP_DIRS = {
    ".git",
    ".github",
    "__pycache__",
    ".venv",
    "venv",
    "env",
    "site-packages",
    "dist",
    "build",
    "hf_cache",
    ".cache",
    "cache",
    "wandb",
}


def candidate_output_dirs(repo_dir: Path) -> List[Path]:
    names = [
        "outputs",
        "output",
        "results",
        "result",
        "samples",
        "sample",
        "generated",
        "gen",
        "runs",
    ]
    dirs: List[Path] = []
    for n in names:
        p = repo_dir / n
        if p.exists() and p.is_dir():
            dirs.append(p)
    dirs.append(repo_dir)  # shallow scan
    return dirs


def _walk_images(root: Path, max_depth: int) -> List[Path]:
    out: List[Path] = []
    root = root.resolve()
    root_parts_n = len(root.parts)

    for cur, dirnames, filenames in os.walk(root):
        cur_p = Path(cur)
        rel_depth = len(cur_p.resolve().parts) - root_parts_n
        if rel_depth > max_depth:
            dirnames[:] = []
            continue

        dirnames[:] = [
            d for d in dirnames if d not in SKIP_DIRS and not d.startswith(".")
        ]

        for fn in filenames:
            p = cur_p / fn
            if p.suffix.lower() in IMG_EXTS and p.is_file():
                out.append(p)
    return out


def list_images_under(repo_dir: Path, cfg: BenchConfig) -> List[Path]:
    dirs = candidate_output_dirs(repo_dir)
    imgs: List[Path] = []
    for d in dirs:
        max_depth = cfg.scan_depth_root if d == repo_dir else cfg.scan_depth_outputs
        imgs.extend(_walk_images(d, max_depth=max_depth))
    return imgs


PATH_PAT = re.compile(r"([A-Za-z0-9_./\\\\:-]+\\.(?:png|jpg|jpeg|webp))", re.IGNORECASE)


def extract_image_paths_from_output(combined: str, repo_dir: Path) -> List[Path]:
    cands: List[Path] = []
    for m in PATH_PAT.finditer(combined or ""):
        raw = m.group(1).strip().strip("\"',;:[](){}<>")
        raw = raw.replace("\\\\", "/").replace("\\", "/")
        p = Path(raw)
        if not p.is_absolute():
            p = (repo_dir / p).resolve()
        if p.exists() and p.is_file() and p.suffix.lower() in IMG_EXTS:
            cands.append(p)

    uniq: List[Path] = []
    seen: set[str] = set()
    for p in cands:
        sp = str(p)
        if sp not in seen:
            seen.add(sp)
            uniq.append(p)
    return uniq


def pick_best_image(
    repo_dir: Path,
    cfg: BenchConfig,
    pre_images: List[Path],
    post_images: List[Path],
    combined: str,
    started_at: float,
) -> Optional[Path]:
    parsed = extract_image_paths_from_output(combined, repo_dir)
    if parsed:
        return max(parsed, key=lambda p: p.stat().st_mtime)

    pre_set = {str(p.resolve()) for p in pre_images}
    new_imgs = [p for p in post_images if str(p.resolve()) not in pre_set]
    if new_imgs:
        return max(new_imgs, key=lambda p: p.stat().st_mtime)

    touched = []
    for p in post_images:
        try:
            if p.stat().st_mtime >= started_at - 0.25:
                touched.append(p)
        except Exception:
            pass
    if touched:
        return max(touched, key=lambda p: p.stat().st_mtime)

    return None


# ----------------------------
# GPU monitor (peak vram per PID)
# ----------------------------


class VramMonitor:
    def __init__(self, logger: logging.Logger, poll_sec: float = 0.2):
        self.logger = logger
        self.poll_sec = poll_sec
        self._stop = threading.Event()
        self._thread: Optional[threading.Thread] = None
        self.peak_mb: Optional[float] = None

    def start(self, pid: int) -> None:
        if pynvml is None:
            self.logger.debug("pynvml not installed; VRAM peak will be None.")
            self.peak_mb = None
            return

        def run() -> None:
            try:
                pynvml.nvmlInit()
                device_count = pynvml.nvmlDeviceGetCount()
                peak = 0.0
                while not self._stop.is_set():
                    for i in range(device_count):
                        h = pynvml.nvmlDeviceGetHandleByIndex(i)
                        try:
                            procs = pynvml.nvmlDeviceGetComputeRunningProcesses_v2(h)
                        except Exception:
                            procs = []
                        for pr in procs:
                            if int(getattr(pr, "pid", -1)) == pid:
                                used = float(getattr(pr, "usedGpuMemory", 0)) / (
                                    1024**2
                                )
                                if used > peak:
                                    peak = used
                    time.sleep(self.poll_sec)
                self.peak_mb = peak if peak > 0 else 0.0
            except Exception as e:
                self.logger.debug("VRAM monitor failed: %s", e)
                self.peak_mb = None
            finally:
                try:
                    pynvml.nvmlShutdown()
                except Exception:
                    pass

        self._thread = threading.Thread(target=run, daemon=True)
        self._thread.start()

    def stop(self) -> None:
        self._stop.set()
        if self._thread is not None:
            self._thread.join(timeout=2.0)


# ----------------------------
# CLI runner (stream stdout/stderr to log)
# ----------------------------

OOM_PAT = re.compile(r"out of memory|cuda oom|CUDA error", re.IGNORECASE)


def run_command_streaming(
    cmd: List[str],
    cwd: Path,
    env: Dict[str, str],
    job_log_path: Path,
    logger: logging.Logger,
    append: bool = False,
) -> Tuple[int, str, Optional[float]]:
    job_log_path.parent.mkdir(parents=True, exist_ok=True)
    combined_lines: List[str] = []

    mode = "a" if append else "w"
    with job_log_path.open(mode, encoding="utf-8") as lf:
        lf.write("\n" if append else "")
        lf.write("CMD:\n" + " ".join(cmd) + "\n\n")
        lf.flush()

        proc = subprocess.Popen(
            cmd,
            cwd=str(cwd),
            env=env,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            bufsize=1,
            universal_newlines=True,
        )

        monitor = VramMonitor(
            logger, poll_sec=float(env.get("BENCH_GPU_POLL_SEC", "0.2"))
        )
        monitor.start(proc.pid)

        try:
            assert proc.stdout is not None
            for line in proc.stdout:
                combined_lines.append(line)
                lf.write(line)
                lf.flush()
        finally:
            rc = proc.wait()
            monitor.stop()
            peak_mb = monitor.peak_mb
            lf.write(f"\n\n[bench] exit_code={rc} peak_vram_mb={peak_mb}\n")
            lf.flush()

    return rc, "".join(combined_lines), monitor.peak_mb


# ----------------------------
# HTML (embedded)
# ----------------------------


def img_to_data_uri(path: Path, max_w: int, fmt: str, quality: int) -> str:
    im = Image.open(path).convert("RGB")
    w, h = im.size
    if w > max_w:
        nh = max(1, int(h * (max_w / w)))
        im = im.resize((max_w, nh), resample=Image.LANCZOS)
    buf = BytesIO()
    save_kwargs: Dict[str, Any] = {}
    if fmt.upper() == "JPEG":
        save_kwargs = {"quality": int(quality), "optimize": True}
    im.save(buf, format=fmt.upper(), **save_kwargs)
    b64 = base64.b64encode(buf.getvalue()).decode("ascii")
    mime = "image/jpeg" if fmt.upper() == "JPEG" else "image/png"
    return f"data:{mime};base64,{b64}"


def write_html_embedded(
    cfg: BenchConfig, records: List[Record], logger: logging.Logger
) -> Path:
    out_path = cfg.out_dir / "index_embedded.html"

    def esc(s: str) -> str:
        return (
            (s or "")
            .replace("&", "&amp;")
            .replace("<", "&lt;")
            .replace(">", "&gt;")
            .replace('"', "&quot;")
        )

    by_lang: Dict[str, List[Record]] = {}
    for r in records:
        by_lang.setdefault(r.lang, []).append(r)

    html: List[str] = []
    html.append("<html><head><meta charset='utf-8'><style>")
    html.append("""
    body { font-family: ui-sans-serif, system-ui, -apple-system, Segoe UI, Roboto, Arial; margin: 18px; }
    h1 { margin: 10px 0 16px; }
    h2 { margin: 18px 0 10px; }
    .hint { color: #444; font-size: 13px; }
    .grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 10px; }
    .card { border: 1px solid #ddd; padding: 10px; border-radius: 10px; background: #fff; }
    .meta { font-size: 12px; color: #333; line-height: 1.35; margin-bottom: 8px; }
    img { width: 100%; height: auto; border-radius: 8px; }
    .err { color: #b00; white-space: pre-wrap; font-size: 11px; }
    code { background:#f6f6f6; padding:2px 4px; border-radius:6px; }
    """)
    html.append("</style></head><body>")

    html.append("<h1>PosterCraft benchmark (embedded images)</h1>")
    html.append(
        "<div class='hint'>"
        "Картинки встроены base64; можно переносить один HTML. "
        "Постпроцессинг: letterbox до 16:9 (без кропа) + ресайз до 1920×1080."
        "</div>"
    )

    for lang in sorted(by_lang.keys()):
        items = sorted(by_lang[lang], key=lambda r: (r.style, r.brief_key))
        html.append(f"<h2>Language: {esc(lang)}</h2>")
        html.append("<div class='grid'>")
        for r in items:
            html.append("<div class='card'>")
            html.append(
                "<div class='meta'>"
                f"<b>{esc(r.style)}</b> • <b>{esc(r.niche)}</b><br>"
                f"brief=<code>{esc(r.brief_key)}</code> • rc={r.exit_code} • {r.seconds:.1f}s"
                + (
                    f" • peakVRAM={r.peak_vram_mb:.0f}MB"
                    if r.peak_vram_mb is not None
                    else ""
                )
                + "<br>"
                f"script=<code>{esc(r.script_used)}</code>"
                "</div>"
            )
            if r.error:
                html.append(f"<div class='err'>{esc(r.error)}</div>")
            elif r.out_image_1920:
                try:
                    data_uri = img_to_data_uri(
                        Path(r.out_image_1920),
                        cfg.embed_max_w,
                        cfg.embed_format,
                        cfg.embed_jpeg_quality,
                    )
                    html.append(f"<img src='{data_uri}'>")
                except Exception as e:
                    html.append(f"<div class='err'>embed failed: {esc(str(e))}</div>")
            else:
                html.append("<div class='err'>no output image</div>")
            html.append("</div>")
        html.append("</div>")

    html.append("</body></html>")
    out_path.write_text("\n".join(html), encoding="utf-8")
    logger.info("Wrote HTML report: %s", out_path)
    return out_path


# ----------------------------
# Records writers
# ----------------------------


def write_jsonl(path: Path, records: List[Record]) -> None:
    with path.open("w", encoding="utf-8") as f:
        for r in records:
            f.write(json.dumps(dataclasses.asdict(r), ensure_ascii=False) + "\n")


def write_csv(path: Path, records: List[Record]) -> None:
    cols = [
        "job_id",
        "brief_key",
        "niche",
        "style",
        "lang",
        "script_used",
        "seconds",
        "exit_code",
        "peak_vram_mb",
        "raw_image_found",
        "out_image_1600",
        "out_image_1920",
        "job_log",
        "error",
        "prompt_sha1",
    ]
    with path.open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(cols)
        for r in records:
            row = [getattr(r, c) for c in cols]
            w.writerow(row)


# ----------------------------
# Main benchmark
# ----------------------------


def make_env(cfg: BenchConfig) -> Dict[str, str]:
    env = dict(os.environ)
    if cfg.cuda_visible_devices is not None:
        env["CUDA_VISIBLE_DEVICES"] = cfg.cuda_visible_devices
    env["BENCH_GPU_POLL_SEC"] = str(cfg.gpu_poll_sec)
    return env


def prompt_sha1(prompt: str) -> str:
    return hashlib.sha1(prompt.encode("utf-8")).hexdigest()


def build_cmd(cfg: BenchConfig, script: str, prompt: str) -> List[str]:
    cmd = [
        cfg.python_bin,
        script,
        "--prompt",
        prompt,
        "--num_inference_steps",
        str(cfg.num_inference_steps),
        "--guidance_scale",
        str(cfg.guidance_scale),
        "--seed",
        str(cfg.seed),
        "--pipeline_path",
        cfg.pipeline_path,
        "--custom_transformer_path",
        cfg.custom_transformer_path,
        "--qwen_model_path",
        cfg.qwen_model_path,
        "--enable_recap",
    ]
    if cfg.enable_recap:
        cmd.append("--enable_recap")
    return cmd


def run_one_job(
    cfg: BenchConfig,
    logger: logging.Logger,
    brief: Brief,
    style: str,
    lang: str,
    idx: int,
) -> Record:
    job_id = f"pc_{idx:04d}_{brief.key}_{style}_{lang}"
    logs_dir = cfg.out_dir / "logs" / "jobs"
    job_log = logs_dir / f"{job_id}.log"

    started_at = time.time()
    prompt = build_prompt(brief, style, lang, cfg)
    sha = prompt_sha1(prompt)
    env = make_env(cfg)

    main_script_path = cfg.repo_dir / cfg.script_main
    off_script_path = cfg.repo_dir / cfg.script_offload

    def attempt(
        script_name: str, append_log: bool
    ) -> Tuple[int, str, Optional[float], Optional[Path]]:
        cmd = build_cmd(cfg, script_name, prompt)
        pre_imgs = list_images_under(cfg.repo_dir, cfg)
        run_started = time.time()
        rc, combined, peak_mb = run_command_streaming(
            cmd, cfg.repo_dir, env, job_log, logger, append=append_log
        )
        post_imgs = list_images_under(cfg.repo_dir, cfg)
        raw_img = pick_best_image(
            cfg.repo_dir, cfg, pre_imgs, post_imgs, combined, run_started
        )
        return rc, combined, peak_mb, raw_img

    script_used = cfg.script_offload if cfg.force_offload else cfg.script_main
    cmd = build_cmd(cfg, script_used, prompt)

    logger.info(
        "JOB START %s | niche=%s | style=%s | lang=%s", job_id, brief.niche, style, lang
    )
    logger.info("  prompt_sha1=%s", sha)
    logger.info("  script=%s recap=%s", script_used, cfg.enable_recap)

    rc = -1
    combined = ""
    error: Optional[str] = None
    peak_mb: Optional[float] = None
    raw_img: Optional[Path] = None
    seconds: float = 0.0

    try:
        t0 = time.perf_counter()
        if script_used == cfg.script_offload and not off_script_path.exists():
            raise FileNotFoundError(
                f"Missing {cfg.script_offload} in repo: {cfg.repo_dir}"
            )

        rc, combined, peak_mb, raw_img = attempt(script_used, append_log=False)
        t1 = time.perf_counter()
        seconds = float(t1 - t0)

        if (
            (not cfg.force_offload)
            and rc != 0
            and OOM_PAT.search(combined)
            and off_script_path.exists()
        ):
            logger.warning(
                "OOM/FAIL detected. Retrying with offload script for %s", job_id
            )
            script_used = cfg.script_offload
            t0 = time.perf_counter()
            rc2, combined2, peak_mb2, raw_img2 = attempt(script_used, append_log=True)
            t1 = time.perf_counter()
            seconds = float(t1 - t0)

            rc, combined = rc2, combined2
            if peak_mb2 is not None:
                peak_mb = peak_mb2
            if raw_img2 is not None:
                raw_img = raw_img2

        raw_found = str(raw_img) if raw_img else None

        out_raw_dir = cfg.out_dir / "raw"
        out_1600_dir = cfg.out_dir / "img_1600x900"
        out_1920_dir = cfg.out_dir / "img_1920x1080"
        out_raw_dir.mkdir(parents=True, exist_ok=True)
        out_1600_dir.mkdir(parents=True, exist_ok=True)
        out_1920_dir.mkdir(parents=True, exist_ok=True)

        out_raw_path = (
            out_raw_dir / f"{job_id}{raw_img.suffix.lower() if raw_img else '.png'}"
        )
        out_1600_path = out_1600_dir / f"{job_id}.png"
        out_1920_path = out_1920_dir / f"{job_id}.png"

        if rc == 0 and raw_img is not None and raw_img.exists():
            shutil.copy2(raw_img, out_raw_path)
            postprocess_to_targets(out_raw_path, out_1600_path, out_1920_path, cfg)
            out_1600 = str(out_1600_path)
            out_1920 = str(out_1920_path)
        else:
            out_1600 = None
            out_1920 = None
            if rc != 0:
                error = f"PosterCraft exit_code={rc}"
            elif raw_img is None:
                error = (
                    "No output image found after run (could not detect saved image)."
                )

        finished_at = time.time()
        logger.info(
            "JOB END   %s | rc=%s | %.1fs | raw=%s", job_id, rc, seconds, raw_found
        )

        return Record(
            job_id=job_id,
            brief_key=brief.key,
            niche=brief.niche,
            style=style,
            lang=lang,
            script_used=script_used,
            cmd=cmd,
            prompt=prompt,
            prompt_sha1=sha,
            started_at=started_at,
            finished_at=finished_at,
            seconds=seconds,
            exit_code=rc,
            peak_vram_mb=peak_mb,
            raw_image_found=raw_found,
            out_image_1600=out_1600,
            out_image_1920=out_1920,
            job_log=str(job_log),
            error=error,
            meta={"brand": brief.brand},
        )

    except Exception as e:
        finished_at = time.time()
        error = f"Exception: {e}"
        logger.exception("JOB CRASH %s", job_id)
        return Record(
            job_id=job_id,
            brief_key=brief.key,
            niche=brief.niche,
            style=style,
            lang=lang,
            script_used=script_used,
            cmd=cmd,
            prompt=prompt,
            prompt_sha1=sha,
            started_at=started_at,
            finished_at=finished_at,
            seconds=float(max(0.0, finished_at - started_at)),
            exit_code=rc,
            peak_vram_mb=peak_mb,
            raw_image_found=str(raw_img) if raw_img else None,
            out_image_1600=None,
            out_image_1920=None,
            job_log=str(job_log),
            error=error,
            meta={"brand": brief.brand},
        )


def run_bench(cfg: BenchConfig) -> List[Record]:
    logger = setup_logging(cfg)

    if not cfg.repo_dir.exists():
        raise FileNotFoundError(
            f"PosterCraft repo not found at: {cfg.repo_dir} (git clone it first)"
        )

    main_script = cfg.repo_dir / cfg.script_main
    off_script = cfg.repo_dir / cfg.script_offload
    if not main_script.exists():
        raise FileNotFoundError(f"Missing {cfg.script_main} in repo: {cfg.repo_dir}")
    if not off_script.exists():
        logger.warning("Missing %s; fallback may not work.", cfg.script_offload)

    briefs = BRIEFS()

    jobs: List[Tuple[Brief, str, str]] = []
    for b in briefs:
        for style in cfg.styles:
            for lang in cfg.langs:
                jobs.append((b, style, lang))

    if cfg.limit_jobs is not None:
        jobs = jobs[: int(cfg.limit_jobs)]

    logger.info(
        "Total jobs: %d (briefs=%d, styles=%d, langs=%d, limit=%s)",
        len(jobs),
        len(briefs),
        len(cfg.styles),
        len(cfg.langs),
        cfg.limit_jobs,
    )

    records: List[Record] = []
    it = tqdm(jobs, desc="PosterCraft bench") if tqdm else jobs

    t_start = time.perf_counter()
    for idx, (b, style, lang) in enumerate(it):
        rec = run_one_job(cfg, logger, b, style, lang, idx)
        records.append(rec)

        if (idx + 1) % 5 == 0 or (idx + 1) == len(jobs):
            write_jsonl(cfg.out_dir / "records.jsonl", records)
            write_csv(cfg.out_dir / "records.csv", records)

        done = idx + 1
        elapsed = time.perf_counter() - t_start
        rate = done / max(1e-6, elapsed)
        eta = (len(jobs) - done) / max(1e-6, rate)
        logger.info(
            "PROGRESS %d/%d | %.3f job/s | ETA %.1f min",
            done,
            len(jobs),
            rate,
            eta / 60.0,
        )

    write_jsonl(cfg.out_dir / "records.jsonl", records)
    write_csv(cfg.out_dir / "records.csv", records)
    write_html_embedded(cfg, records, logger)

    logger.info("DONE. Output dir: %s", cfg.out_dir.resolve())
    return records


if __name__ == "__main__":
    cfg = BenchConfig(
        repo_dir=Path(os.environ.get("POSTERCRAFT_REPO", "./")),
        out_dir=Path(os.environ.get("BENCH_OUT", "../../data/bench_out_postercraft")),
        python_bin=os.environ.get("PYTHON_BIN", sys.executable),
        force_offload=os.environ.get("FORCE_OFFLOAD", "0") == "1",
        limit_jobs=int(os.environ["LIMIT_JOBS"])
        if "LIMIT_JOBS" in os.environ
        else None,
        cuda_visible_devices=os.environ.get("CUDA_VISIBLE_DEVICES")
        if "CUDA_VISIBLE_DEVICES" in os.environ
        else None,
        enable_recap=os.environ.get("ENABLE_RECAP", "0") == "1",
    )
    run_bench(cfg)
