"""
Curated UI/UX Sound Effect (SFX) Templates & Reusable Packs for Medialab.
Maps each motion animation style to matching acoustic textures, builds reusable
48kHz WAV packs inside `templates/sfx/`, and supports user custom WAV overrides.
"""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple

from src.animation.sfx import SFXCue, SFXGenerator
from src.config import ROOT_DIR

SFX_TEMPLATES_DIR = ROOT_DIR / "templates" / "sfx"
CORE_SFX_PACK_DIR = SFX_TEMPLATES_DIR / "core_pack"

SFX_DESCRIPTIONS: Dict[str, str] = {
    "whoosh": "Stereo Doppler sahna almashinuvi / obyekt uchishi",
    "pop": "Yumshoq UI karta va tugma ochilishi",
    "impact": "Kuchli urg'u va X-slash zarbasi",
    "sub_drop": "Chuqur kino 808 sub-bass kirish zarbasi",
    "riser": "Kadr kesilishidan oldingi kuchayuvchi tension ko'tarilishi",
    "chime": "Sof harmonik xulosa / formula ochilishi",
    "shimmer": "Yulduzsimon / golografik yorqin ochilish",
    "tick": "Mexanik klik va jadval/kod qatorlari",
    "camera_shutter": "DSLR kamera shtorkasi (kollaj / rasm chiqishi)",
    "typewriter": "Yozuv mashinkasi / klaviatura zarbasi (matn harflari)",
    "marker_swipe": "Qog'oz ustidan marker chizish tovushi (highlight)",
    "stamp": "Qalin studio pechat / urg'u bloki tushishi",
    "glitch_blip": "Kiberpunk / AI HUD raqamli signal",
    "page_flip": "Qalin qog'oz / eslatma varag'i ag'darilishi",
}


@dataclass(frozen=True)
class SFXTemplate:
    id: str
    label: str
    category: str
    description: str
    best_for: str
    gain_scale: float = 1.0
    kind_map: Dict[str, str] = field(default_factory=dict)
    demo_cues: Tuple[Tuple[str, float, float, float], ...] = ()

    def resolve_kind(self, raw_kind: str) -> str:
        mapped = self.kind_map.get(raw_kind, raw_kind)
        return mapped if mapped in SFXGenerator.SUPPORTED_KINDS else raw_kind


SFX_TEMPLATES: Dict[str, SFXTemplate] = {
    "collage_studio": SFXTemplate(
        id="collage_studio",
        label="Crimson Collage & Paper",
        category="Creator / Pinterest Collage / Reels",
        description="Kamera bosishi, marker chizishi, pechat zarbasi va qog'oz varaqlash effektlari to'plami.",
        best_for="crimson_collage, marketing roliklar, eslatma kartalari va Instagram Reels",
        gain_scale=0.96,
        kind_map={
            "sub_drop": "stamp",
            "pop": "camera_shutter",
            "impact": "stamp",
            "whoosh": "marker_swipe",
            "tick": "typewriter",
            "chime": "page_flip",
        },
        demo_cues=(
            ("stamp", 0.05, 0.72, 0.0),
            ("typewriter", 0.45, 0.50, -0.2),
            ("typewriter", 0.56, 0.50, 0.0),
            ("typewriter", 0.67, 0.52, 0.2),
            ("camera_shutter", 1.05, 0.68, -0.3),
            ("marker_swipe", 1.55, 0.66, 0.0),
            ("page_flip", 2.05, 0.62, 0.25),
            ("shimmer", 2.45, 0.55, 0.0),
        ),
    ),
    "brand_cinema": SFXTemplate(
        id="brand_cinema",
        label="Brand Story Noir Cinema",
        category="Case Study / Agency / Documentary",
        description="Chuqur sub-drop, pechat urg'usi, kuchli riser va tez whoosh lar — biznes tarixi va keys-stadiylar uchun.",
        best_for="brand_story, biznes keys-stadiylar, brend hujjatli videolar",
        gain_scale=1.08,
        kind_map={
            "tick": "typewriter",
            "chime": "stamp",
        },
        demo_cues=(
            ("sub_drop", 0.05, 0.80, 0.0),
            ("stamp", 0.75, 0.68, 0.0),
            ("typewriter", 1.25, 0.48, -0.25),
            ("riser", 1.55, 0.58, 0.0),
            ("whoosh", 2.18, 0.75, 0.0),
            ("impact", 2.38, 0.76, 0.0),
        ),
    ),
    "editorial_minimal": SFXTemplate(
        id="editorial_minimal",
        label="Editorial Studio Minimal",
        category="Psychology / Minimalist / Corporate",
        description="Muloyim qog'oz varaqlash, yumshoq pop, yozuv kliklari va toza chime akkordlari.",
        best_for="editorial_white, corporate_clean, apple_keynote va psixologik esselar",
        gain_scale=0.82,
        kind_map={
            "sub_drop": "page_flip",
            "impact": "stamp",
            "whoosh": "page_flip",
            "tick": "typewriter",
        },
        demo_cues=(
            ("page_flip", 0.05, 0.62, 0.0),
            ("typewriter", 0.55, 0.45, -0.15),
            ("pop", 1.05, 0.55, 0.25),
            ("chime", 1.65, 0.58, 0.0),
            ("shimmer", 2.25, 0.52, 0.0),
        ),
    ),
    "cyber_hud": SFXTemplate(
        id="cyber_hud",
        label="Tech & AI Cyber HUD",
        category="IT / AI / Software HUD",
        description="Raqamli glitch signal, mexanik kod kliki, futuristik shimmer va tezkor Doppler whoosh.",
        best_for="tech_neon, sun'iy intellekt, kod darsliklar va texnologik tahlillar",
        gain_scale=0.98,
        kind_map={
            "pop": "glitch_blip",
            "tick": "typewriter",
        },
        demo_cues=(
            ("sub_drop", 0.05, 0.68, 0.0),
            ("glitch_blip", 0.55, 0.64, -0.35),
            ("glitch_blip", 0.80, 0.64, 0.35),
            ("typewriter", 1.20, 0.48, 0.0),
            ("riser", 1.50, 0.55, 0.0),
            ("whoosh", 2.15, 0.70, 0.0),
            ("shimmer", 2.40, 0.62, 0.0),
        ),
    ),
    "documentary_warm": SFXTemplate(
        id="documentary_warm",
        label="Documentary & Heritage Warm",
        category="History / Philosophy / Storytelling",
        description="Issiq simfonik sub-drop, chime, varaq ochilishi va tarixiy shimmer ohanglari.",
        best_for="editorial_gold, emerald_heritage, tarix va ma'rifiy hujjatli hikoyalar",
        gain_scale=0.90,
        kind_map={
            "pop": "page_flip",
            "tick": "typewriter",
        },
        demo_cues=(
            ("sub_drop", 0.05, 0.70, 0.0),
            ("page_flip", 0.65, 0.58, -0.2),
            ("chime", 1.20, 0.64, 0.0),
            ("whoosh", 1.85, 0.60, 0.15),
            ("shimmer", 2.30, 0.62, 0.0),
        ),
    ),
    "viral_punch": SFXTemplate(
        id="viral_punch",
        label="Viral Shorts & Reels Punch",
        category="Shorts / Reels / High Retention",
        description="Diqqatni darhol ushlab oladigan baland sub-drop, zarba va tezkor swipe effektlari.",
        best_for="viral_kinetic, YouTube Shorts, dinamik Reels va tezkor faktlar",
        gain_scale=1.12,
        kind_map={},
        demo_cues=(
            ("sub_drop", 0.04, 0.85, 0.0),
            ("pop", 0.45, 0.72, -0.4),
            ("pop", 0.68, 0.72, 0.4),
            ("whoosh", 1.05, 0.78, 0.0),
            ("impact", 1.28, 0.85, 0.0),
            ("riser", 1.65, 0.62, 0.0),
            ("shimmer", 2.30, 0.68, 0.0),
        ),
    ),
    "silent": SFXTemplate(
        id="silent",
        label="Silent (Zero SFX)",
        category="Pure Voice / Clean Audio",
        description="Hech qanday sound effect qo'shmaydi — faqat nutq va fon ovozi qoladi.",
        best_for="Faqat toza nutq yoki asl video audio saqlanishi kerak bo'lgan loyihalar",
        gain_scale=0.0,
        kind_map={},
        demo_cues=(),
    ),
}

DEFAULT_SFX_BY_DESIGN: Dict[str, str] = {
    "crimson_collage": "collage_studio",
    "brand_story": "brand_cinema",
    "editorial_white": "editorial_minimal",
    "corporate_clean": "editorial_minimal",
    "apple_keynote": "editorial_minimal",
    "tech_neon": "cyber_hud",
    "editorial_gold": "documentary_warm",
    "emerald_heritage": "documentary_warm",
    "viral_kinetic": "viral_punch",
    "midnight": "documentary_warm",
    "obsidian": "brand_cinema",
    "emerald": "documentary_warm",
    "crimson": "viral_punch",
}


def list_sfx_templates() -> List[SFXTemplate]:
    """Return all registered SFX effect templates."""
    return list(SFX_TEMPLATES.values())


def get_sfx_template(name: str) -> SFXTemplate:
    """Resolve an SFX template by ID (case-insensitive)."""
    key = (name or "").strip().lower()
    if key in ("none", "off", "no_sfx", "disabled"):
        key = "silent"
    if key in SFX_TEMPLATES:
        return SFX_TEMPLATES[key]
    avail = ", ".join(SFX_TEMPLATES.keys())
    raise KeyError(f"SFX template '{name}' topilmadi. Mavjud shablonlar: {avail}")


def resolve_sfx_template(
    sfx_preset: Optional[str] = None,
    design_name: Optional[str] = None,
) -> Optional[SFXTemplate]:
    """Resolve explicit sfx_preset or auto-match the ideal SFX template for a design."""
    if sfx_preset is not None and str(sfx_preset).strip():
        return get_sfx_template(str(sfx_preset))
    if design_name:
        key = design_name.strip().lower()
        if key in DEFAULT_SFX_BY_DESIGN:
            return SFX_TEMPLATES[DEFAULT_SFX_BY_DESIGN[key]]
    return None


def apply_sfx_template(
    cues: Sequence[SFXCue],
    template: SFXTemplate,
) -> List[SFXCue]:
    """Transform SFXCues using template sound substitutions and gain scaling."""
    if template.gain_scale <= 0.0:
        return []
    out: List[SFXCue] = []
    for cue in cues:
        mapped_kind = template.resolve_kind(cue.kind)
        scaled_gain = max(0.05, min(1.0, round(cue.gain * template.gain_scale, 3)))
        out.append(
            SFXCue(
                kind=mapped_kind,
                time_sec=cue.time_sec,
                gain=scaled_gain,
                pan=cue.pan,
            )
        )
    return out


def render_sfx_demo(
    template_or_kind: str,
    output_path: str | Path,
    *,
    sample_rate: int = 48000,
    custom_dir: str | Path | None = None,
) -> Path:
    """Render a short 48kHz stereo audition WAV for any single SFX kind or SFX template."""
    key = (template_or_kind or "").strip().lower()
    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)

    if key in SFXGenerator.SUPPORTED_KINDS:
        cues = [SFXCue(kind=key, time_sec=0.05, gain=0.85, pan=0.0)]
        return SFXGenerator.assemble_sfx_track(cues, 1.35, out, sample_rate=sample_rate, custom_dir=custom_dir)

    tpl = get_sfx_template(key)
    cues = [
        SFXCue(kind=kind, time_sec=t, gain=g, pan=pan)
        for kind, t, g, pan in tpl.demo_cues
    ]
    return SFXGenerator.assemble_sfx_track(cues, 3.2, out, sample_rate=sample_rate, custom_dir=custom_dir)


def scaffold_sfx_templates(base_dir: Optional[Path] = None, sample_rate: int = 48000) -> Dict[str, object]:
    """Export all 14 isolated SFX WAV files, template JSON configs, and demo mixes in templates/sfx/."""
    root = Path(base_dir) if base_dir else SFX_TEMPLATES_DIR
    core_dir = root / "core_pack"
    wav_pack = SFXGenerator.export_pack(core_dir, sample_rate=sample_rate)

    templates_meta = {}
    for tpl in SFX_TEMPLATES.values():
        tdir = root / tpl.id
        tdir.mkdir(parents=True, exist_ok=True)
        cfg = {
            "id": tpl.id,
            "label": tpl.label,
            "category": tpl.category,
            "description": tpl.description,
            "best_for": tpl.best_for,
            "gain_scale": tpl.gain_scale,
            "kind_map": tpl.kind_map,
            "paired_designs": [d for d, s in DEFAULT_SFX_BY_DESIGN.items() if s == tpl.id],
            "custom_wav_folder": str(tdir),
        }
        (tdir / "template.json").write_text(json.dumps(cfg, ensure_ascii=False, indent=2), encoding="utf-8")
        if tpl.demo_cues:
            render_sfx_demo(tpl.id, tdir / "demo_mix.wav", sample_rate=sample_rate, custom_dir=tdir)
        templates_meta[tpl.id] = cfg

    catalog = {
        "core_pack_dir": str(core_dir),
        "sounds": {k: {"file": str(v), "description": SFX_DESCRIPTIONS.get(k, "")} for k, v in wav_pack.items()},
        "templates": templates_meta,
        "design_defaults": DEFAULT_SFX_BY_DESIGN,
    }
    catalog_path = root / "catalog.json"
    catalog_path.write_text(json.dumps(catalog, ensure_ascii=False, indent=2), encoding="utf-8")
    return {"catalog": catalog_path, "core_pack": wav_pack, "templates": templates_meta}
