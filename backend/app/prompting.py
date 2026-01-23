"""Prompt building system for FLUX.2 image generation.

Manages style profiles and prompt construction for banner generation.
Key rule: NO text rendering in images - text placement happens post-generation.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

from .schemas import BannerStyle, Language


@dataclass(frozen=True)
class StyleProfile:
    """Visual style profile defining art direction for image generation."""

    key: str
    name: str
    energy: str
    art_direction: str
    camera: str
    lighting: str
    grade: str
    texture: str
    composition: str
    graphics: str


# Fewer styles, much stronger separation (calm -> bold -> feral).
STYLE_PROFILES: dict[str, StyleProfile] = {
    "zen_air": StyleProfile(
        key="zen_air",
        name="Zen Air",
        energy="very calm, quiet confidence, breathable",
        art_direction=(
            "Ultra-minimal, museum-clean design. Few elements, perfect alignment, "
            "generous whitespace used as design, soft neutral palette, premium restraint."
        ),
        camera="50mm look, stable tripod shot, straight lines, no distortion, gentle depth.",
        lighting="Soft window light, high-key, delicate shadows, no harsh highlights.",
        grade="Clean filmic grade, slightly warm whites, low contrast, natural tones.",
        texture="Almost textureless; optional ultra-subtle paper grain.",
        composition=(
            "One hero element only. Balanced negative space as part of the design, "
            "but no deliberate empty rectangle/strip for text. Nothing busy near edges."
        ),
        graphics="Subtle geometric accents only (thin lines, faint gradients). No loud shapes.",
    ),
    "soft_story": StyleProfile(
        key="soft_story",
        name="Soft Story",
        energy="calm but emotional, warm, human",
        art_direction=(
            "Cozy editorial lifestyle. Soft materials, gentle color accents, approachable mood, human warmth without clutter."
        ),
        camera="35mm or 50mm, shallow-to-moderate depth of field, natural perspective.",
        lighting="Motivated daylight, soft shadows, gentle highlight bloom.",
        grade="Warm cinematic grade, soft contrast, creamy midtones.",
        texture="Subtle film grain, tactile materials, realistic reflections.",
        composition=(
            "A clear story moment with lived-in detail. Keep the frame visually rich and coherent, "
            "avoid intentionally empty text zones. Prioritize readability of the image itself."
        ),
        graphics="Soft shapes, rounded corners, tasteful overlays only if explicitly requested.",
    ),
    "boardroom_clarity": StyleProfile(
        key="boardroom_clarity",
        name="Boardroom Clarity",
        energy="controlled, conservative, high trust",
        art_direction=(
            "Corporate precision. Grid-first layout, restrained palette, polished surfaces, credible and professional."
        ),
        camera="28–35mm, crisp focus, straight geometry, clean edges.",
        lighting="Studio-softbox feel, even illumination, controlled specular highlights.",
        grade="Neutral film grade, accurate whites, modest contrast.",
        texture="Very light grain, smooth materials, high clarity.",
        composition=(
            "Strong hierarchy: one hero + supporting shape language. Keep UI-free frame. "
            "No intentional empty headline strip; let composition feel complete."
        ),
        graphics="Abstract dashboard-like blocks as shapes (not real UI). Clean icons only if requested.",
    ),
    "chrome_future": StyleProfile(
        key="chrome_future",
        name="Chrome Future",
        energy="confident, sharp, modern tech",
        art_direction=(
            "Hyper-clean futuristic product look. Glass, chrome, precise geometry, controlled neon accents. Feels engineered."
        ),
        camera="24–35mm, subtle perspective, crisp focus plane, cinematic micro-contrast.",
        lighting="Clean key + precise rim light, controlled reflections, crisp separation.",
        grade="Cool cinematic grade, deep blacks, clean highlights, restrained neon accents.",
        texture="Fine film grain + polished material micro-texture; mild lens character optional.",
        composition=(
            "Hero object/product centered or rule-of-thirds. Full-bleed, complete composition, "
            "no deliberately empty text box. Edges stay clean and uncluttered."
        ),
        graphics="Geometric lines, holographic accents, subtle light rays.",
    ),
    "neon_noir": StyleProfile(
        key="neon_noir",
        name="Neon Noir",
        energy="bold, moody, high drama",
        art_direction=(
            "Night thriller vibe. Rain, reflections, neon glow, dramatic silhouettes. "
            "Feels like a film still from a noir cyber city."
        ),
        camera="40mm anamorphic feel, shallow depth, bokeh highlights, slight vignette.",
        lighting="Strong motivated neon rim light, deep shadows, wet reflections, controlled bloom.",
        grade="Teal/magenta cinematic grade, high contrast, rich blacks.",
        texture="Noticeable film grain, rain particles, mist, realistic flare (not overdone).",
        composition="Dynamic framing, one focal point, full-bleed cinematic scene, no intentional blank text zones.",
        graphics="Minimal. Let lighting do the drama. No UI overlays.",
    ),
    "riot_punk": StyleProfile(
        key="riot_punk",
        name="Riot Punk",
        energy="provocative, loud, rebellious",
        art_direction=(
            "DIY punk zine poster. Stencils, ripped paper collage, bold blocks, aggressive contrast. "
            "Feels like street posters at midnight."
        ),
        camera="Flash photography vibe, slight dutch angle, raw framing.",
        lighting="Hard on-camera flash + harsh shadows, brutal highlights.",
        grade="High contrast, gritty blacks, punchy saturation, imperfect print feel.",
        texture="Photocopy noise, halftone dots, paper tears, ink bleed, heavy grain.",
        composition="Big bold shapes, extreme hierarchy, full frame energy, no clean empty headline strip.",
        graphics="Collage, tape, torn edges, paint splatter. Legible, intentional, not messy-random.",
    ),
    "acid_rave": StyleProfile(
        key="acid_rave",
        name="Acid Rave",
        energy="wild, kinetic, dopamine overload",
        art_direction=(
            "Rave flyer energy. Electric colors, strobe vibes, motion trails, aggressive gradients, "
            "glitchy geometry. Intentionally intense."
        ),
        camera="Wide or fisheye feel, dynamic perspective, motion blur used as design.",
        lighting="Strobe light, laser beams, neon spill, high-energy highlights.",
        grade="Hyper-saturated grade, deep contrast, luminous highlights, intentional color clash.",
        texture="Glitch artifacts (tasteful), scanlines optional, heavy grain, light leaks.",
        composition="Explosive focal center, full-bleed, controlled chaos, no intentional empty text strip.",
        graphics="Aggressive shapes, zigzags, warped grids, bold gradients. No UI.",
    ),
    "surreal_fever": StyleProfile(
        key="surreal_fever",
        name="Surreal Fever",
        energy="uncanny, emotional, dreamlike",
        art_direction=(
            "Dream logic: impossible objects, surreal scale, symbolic props, uncanny calm. "
            "Feels like an auteur film scene that sticks in your head."
        ),
        camera="24–35mm, cinematic depth, occasional lens distortion, intentional framing.",
        lighting="Theatrical spotlighting, chiaroscuro pockets, volumetric haze.",
        grade="Moody cinematic grade, rich shadows, coherent but unusual palette choices.",
        texture="Film grain, subtle haze, tactile surfaces, gentle bloom.",
        composition="One clear surreal idea, complete composition, no deliberate blank text zones, clean edges.",
        graphics="Minimal overlays. The concept carries the emotion.",
    ),
}

# Backward-compatible aliases from older style names -> new distinct profiles.
STYLE_ALIASES: dict[str, str] = {
    "minimalist": "zen_air",
    "elegant": "zen_air",
    "corporate": "boardroom_clarity",
    "modern": "chrome_future",
    "tech": "neon_noir",
    "vibrant": "acid_rave",
    "promo": "riot_punk",
    "retro": "surreal_fever",
    "flat": "riot_punk",
    "bold": "neon_noir",
}

# NOTE: language is kept for backward compatibility with call sites.
# We intentionally do NOT ask the model to render any text, regardless of language.
LANGUAGE_HINTS: dict[Language, str] = {
    "ru": "Do not render any text or letters in the image.",
    "en": "Do not render any text or letters in the image.",
}

BANNER_BASE = (
    "Telegram Ads banner, 16:9 landscape. High quality. "
    "Full-bleed composition: the frame should feel complete and alive, not designed around a blank text box. "
    "Keep key content inside a safe area (about 10–12% inset from all edges). "
    "Maintain clean margins near edges without creating big empty strips."
)

TYPOGRAPHY_FREE_RULES = (
    "Typography-free requirement: keep the image free of any glyphs, letters, numbers, captions, signage, labels, "
    "watermarks, QR codes, or watermark-like marks. No accidental logos."
)

CLEAN_FRAME_RULES = (
    "Clean frame: no UI overlays, no app-like interface elements, no random stickers, no extra branding "
    "unless explicitly requested."
)

CINEMATIC_GLUE = (
    "Cinematic still-frame coherence: motivated lighting, coherent shadows, realistic reflections, "
    "depth and separation, tasteful contrast, subtle film grain, gentle highlight bloom, "
    "and a deliberate color grade that matches the chosen style."
)

LIVELINESS_GLUE = (
    "Make it feel alive: a clear moment in time, believable materials, micro-details that support the scene, "
    "and clean subject-background separation. Keep it intentional and readable."
)

# Strip quoted/copy-like segments from user briefs to prevent accidental typography attempts.
_QUOTED_PATTERNS = [
    re.compile(r'"[^"]*"'),
    re.compile(r"'[^']*'"),
    re.compile(r"“[^”]*”"),
    re.compile(r"«[^»]*»"),
]

# Remove trailing "copy spec" fragments like: "text: ...", "CTA: ...", "заголовок: ...".
_COPY_TAIL_PATTERN = re.compile(
    r"(?im)\b(?:text|headline|subheadline|cta|call to action|copy|caption|tagline|"
    r"текст|заголовок|подзаголовок|кнопка|призыв)\b\s*[:=\-]\s*.*$"
)


def _canonical_style_key(style: BannerStyle) -> str:
    raw = str(style)
    if raw in STYLE_PROFILES:
        return raw
    return STYLE_ALIASES.get(raw, "zen_air")


def _strip_quoted_text(s: str) -> str:
    out = s
    for pat in _QUOTED_PATTERNS:
        out = pat.sub("", out)
    return out


def _sanitize_user_prompt(s: str, *, strip_quotes: bool = True, strip_copy_tails: bool = True) -> str:
    out = s
    if strip_copy_tails:
        out = _COPY_TAIL_PATTERN.sub("", out)
    if strip_quotes:
        out = _strip_quoted_text(out)
    # Normalize whitespace and dangling punctuation.
    out = re.sub(r"\s{2,}", " ", out).strip()
    out = re.sub(r"\s+,", ",", out)
    out = re.sub(r",\s*,", ", ", out)
    return out.strip(" ,;.-")


def build_prompt(
    user_prompt: str,
    style: BannerStyle | None,
    language: Language,
    *,
    cinematic: bool = True,
    lively: bool = True,
    sanitize_user_prompt: bool = True,
    typography_free: bool = True,
) -> str:
    """Build a single FLUX.2-friendly banner prompt (NO on-image text).

    This version does NOT ask the model to reserve blank space for text.
    The image should be visually complete; text placement/rendering happens later.

    If style is None, the user prompt is used as the primary content with only
    basic banner constraints (format, typography-free rules, clean frame).
    """
    brief = user_prompt.strip()
    if sanitize_user_prompt:
        brief = _sanitize_user_prompt(brief)

    blocks: list[str] = []

    if style is None:
        # Raw mode: user controls the prompt, we only add essential constraints
        blocks.append(brief)
        blocks.append(BANNER_BASE)
        if typography_free:
            blocks.append(TYPOGRAPHY_FREE_RULES)
        blocks.append(CLEAN_FRAME_RULES)
        lang_hint = LANGUAGE_HINTS.get(language, "")
        if lang_hint:
            blocks.append(lang_hint)
        return "\n".join([b for b in blocks if b]).strip()

    # Styled mode: full prompt construction with style profile
    profile = STYLE_PROFILES[_canonical_style_key(style)]

    # 1) Subject-first brief
    blocks.append(f"User brief (subject + requirements): {brief}")

    # 2) Format & constraints
    blocks.append(BANNER_BASE)

    # 3) Style profile (strongly distinct)
    blocks.append(f"Style: {profile.name} ({profile.energy}).")
    blocks.append(profile.art_direction)
    blocks.append(f"Camera: {profile.camera}")
    blocks.append(f"Lighting: {profile.lighting}")
    blocks.append(f"Color grade: {profile.grade}")
    blocks.append(f"Texture: {profile.texture}")
    blocks.append(f"Composition: {profile.composition}")
    blocks.append(f"Graphic language: {profile.graphics}")

    # 4) Cinematic + liveliness glue
    if cinematic:
        blocks.append(CINEMATIC_GLUE)
    if lively:
        blocks.append(LIVELINESS_GLUE)

    # 5) Typography-free rules
    if typography_free:
        blocks.append(TYPOGRAPHY_FREE_RULES)

    # 6) Clean frame rules
    blocks.append(CLEAN_FRAME_RULES)

    # 7) Keep language parameter for compatibility, but do not use it to generate text.
    lang_hint = LANGUAGE_HINTS.get(language, "")
    if lang_hint:
        blocks.append(lang_hint)

    return "\n".join([b for b in blocks if b]).strip()


def build_edit_prompt(
    edit_request: str,
    language: Language,
    *,
    preserve: str = "identity, composition, camera perspective, and overall lighting",
    sanitize_request: bool = True,
    typography_free: bool = True,
) -> str:
    """Build a concise instruction for image editing workflows (image-to-image / multi-reference).

    Also enforces typography-free edits (no letters, no captions).
    """
    req = edit_request.strip()
    if sanitize_request:
        req = _sanitize_user_prompt(req)

    prompt = (
        f"Edit request: {req} "
        f"Preserve: {preserve}. "
        "Apply only the specified changes with seamless integration (matching shadows, reflections, texture, and scale). "
        "Keep the frame cinematic and ad-ready, with a complete full-bleed composition."
    )

    if typography_free:
        prompt += " " + TYPOGRAPHY_FREE_RULES

    # Compatibility only
    lang_hint = LANGUAGE_HINTS.get(language, "")
    if lang_hint:
        prompt += " " + lang_hint

    return re.sub(r"\s{2,}", " ", prompt).strip()
