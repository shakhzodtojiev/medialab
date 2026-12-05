"""
UI/UX Design Template Registry for Medialab Motion Graphics.
Provides named design presets combining color tokens, backdrop geometry,
card surface styles, typography pairings, motion spring dynamics,
starter storyboards, and fast Remotion preview clip rendering.
"""

from __future__ import annotations

import json
import shutil
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any, Dict, List, Optional

from src.animation.engine import AnimationProject
from src.animation.toolkit import StoryboardBuilder
from src.config import DEFAULT_SPEAKER, ROOT_DIR

DESIGNS_DIR = ROOT_DIR / "templates" / "designs"
PREVIEWS_DIR = DESIGNS_DIR / "previews"


@dataclass(frozen=True)
class DesignTemplate:
    """Complete UI/UX visual & motion preset for explainer animations."""

    id: str
    label: str
    category: str
    description: str
    best_for: str
    backdrop_pattern: str
    card_style: str
    heading_font: str
    motion_feel: str
    sample_title: str
    sample_badge: str
    sfx_preset: str = "documentary_warm"
    default_object: str = "mind"

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


DESIGN_TEMPLATES: Dict[str, DesignTemplate] = {
    "tech_neon": DesignTemplate(
        id="tech_neon",
        label="Tech & AI Neon",
        category="Tech / AI / Software",
        description="Dark cyber-glass cards, cyan-violet glow, blueprint grid, crisp monospace telemetry.",
        best_for="IT, sun'iy intellekt, dasturlash, algoritmlar va texnologiya videolari",
        backdrop_pattern="grid",
        card_style="glass",
        heading_font="SF Pro / System Sans",
        motion_feel="Snappy (damping 17, stiffness 145)",
        sample_title="SUN'IY INTELLEKT ARXITEKTURASI",
        sample_badge="TECH & AI",
        sfx_preset="cyber_hud",
        default_object="mind",
    ),
    "editorial_gold": DesignTemplate(
        id="editorial_gold",
        label="Editorial Gold",
        category="Documentary / History",
        description="Warm espresso charcoal, antique gold borders, subtle dot matrix, serif headlines.",
        best_for="Tarixiy hujjatli filmlar, biografiyalar, falsafa va tahliliy esselar",
        backdrop_pattern="dots",
        card_style="bordered",
        heading_font="Editorial Serif",
        motion_feel="Measured Documentary (damping 24, stiffness 100)",
        sample_title="TARIXNI O'ZGARTIRGAN KASHFIYOT",
        sample_badge="HUJJATLI TAHLIL",
        sfx_preset="documentary_warm",
        default_object="time",
    ),
    "corporate_clean": DesignTemplate(
        id="corporate_clean",
        label="Corporate Clean Light",
        category="Business / Finance / SaaS",
        description="Crisp white light-mode canvas, elevated cards with soft shadow, royal blue & emerald accents.",
        best_for="Biznes hisobotlar, moliya, statistika, B2B taqdimotlar va startaplar",
        backdrop_pattern="dots",
        card_style="elevated",
        heading_font="SF Pro / System Sans",
        motion_feel="Executive Smooth (damping 22, stiffness 120)",
        sample_title="BOZOR O'SISHI VA KO'RSATKICHLAR",
        sample_badge="MOLIYAVIY HISOBOT",
        sfx_preset="editorial_minimal",
        default_object="money",
    ),
    "viral_kinetic": DesignTemplate(
        id="viral_kinetic",
        label="Viral Kinetic",
        category="Shorts / Reels / High-Contrast",
        description="Pitch-black canvas, thick amber/coral borders, diagonal energy lines, punchy fast springs.",
        best_for="YouTube Shorts, Instagram Reels, TikTok va tezkor faktlar",
        backdrop_pattern="diagonal",
        card_style="bordered",
        heading_font="Bold Geometric Sans",
        motion_feel="Punchy Kinetic (damping 14, stiffness 175)",
        sample_title="3 TA MUHIM FAKT",
        sample_badge="TEZKOR SHARH",
        sfx_preset="viral_punch",
        default_object="rocket_launch",
    ),
    "apple_keynote": DesignTemplate(
        id="apple_keynote",
        label="Apple Keynote Glass",
        category="Minimalist / Product Launch",
        description="Clean slate gradient without grid clutter, frosted glass cards, 28px rounded corners.",
        best_for="Mahsulot taqdimoti, UX sharhlar, minimalistik darslar",
        backdrop_pattern="clean",
        card_style="glass",
        heading_font="SF Pro / System Sans",
        motion_feel="Silky Keynote (damping 26, stiffness 95)",
        sample_title="YANGI AVLOD DIZAYN TIZIMI",
        sample_badge="KEYNOTE",
        sfx_preset="editorial_minimal",
        default_object="idea",
    ),
    "emerald_heritage": DesignTemplate(
        id="emerald_heritage",
        label="Emerald Heritage",
        category="History / Culture / Knowledge",
        description="Deep jewel emerald, brass gold accents, subtle diamond lattice, serif headlines.",
        best_for="Ilmiy meros, madaniyat, ma'rifiy va falsafiy hikoyalar",
        backdrop_pattern="diamond",
        card_style="bordered",
        heading_font="Editorial Serif",
        motion_feel="Refined Classic (damping 22, stiffness 105)",
        sample_title="ILM VA MA'RIFAT YO'LI",
        sample_badge="ILMIY MEROS",
        sfx_preset="documentary_warm",
        default_object="success",
    ),
    "editorial_white": DesignTemplate(
        id="editorial_white",
        label="Editorial Studio White",
        category="Psychology / Branding / Editorial",
        description="Studio paper-white radial backdrop, diagonal geometric chevron, 3D corner stars, italic serif typography, heavy-shadow rounded cards.",
        best_for="Brending, psixologiya, dizayn tahlili, vizual esselar va Reels/Shorts",
        backdrop_pattern="chevron",
        card_style="elevated",
        heading_font="Editorial Italic Serif",
        motion_feel="Crisp Editorial (damping 22, stiffness 125)",
        sample_title="Dizayn bu Sukutdagi Til",
        sample_badge="VIZUAL PSIXOLOGIYA",
        sfx_preset="editorial_minimal",
        default_object="mind",
    ),
    "brand_story": DesignTemplate(
        id="brand_story",
        label="Brand Story Noir",
        category="Case Study / Documentary / Agency",
        description="Dark woven canvas, 4-corner Swiss agency stamp HUD, tight-tracked grotesk typography, International Orange highlight blocks.",
        best_for="Brend keys-stadiylar, biznes tarixi, marketing hujjatli videolar va agency reels",
        backdrop_pattern="weave",
        card_style="solid",
        heading_font="Tight Swiss Grotesk",
        motion_feel="Punchy Editorial (damping 20, stiffness 155)",
        sample_title="Yiliga $5 Milliard Daromad",
        sample_badge="CASE STUDY",
        sfx_preset="brand_cinema",
        default_object="strategy",
    ),
    "crimson_collage": DesignTemplate(
        id="crimson_collage",
        label="Crimson Kinetic Collage",
        category="Creator / Short-Form / Marketing",
        description="Warm ivory paper canvas, sweeping dark ribbon arc, red pushpin paper cards, barcode & 4K metadata strip, signal crimson kinetic typography.",
        best_for="Qisqa Reels/Shorts roliklar, marketing fikrlar, kontent strategiya va kollaj uslubidagi tushuntirish videolari",
        backdrop_pattern="pinboard",
        card_style="elevated",
        heading_font="Tight Kinetic Swiss Sans",
        motion_feel="Snappy Collage (damping 18, stiffness 185)",
        sample_title="Asosiy Qoida Strategiya",
        sample_badge="STRATEGIYA",
        sfx_preset="collage_studio",
        default_object="idea",
    ),
}

LEGACY_THEMES = ("midnight", "obsidian", "emerald", "crimson")
ALL_DESIGN_NAMES = tuple(DESIGN_TEMPLATES.keys()) + LEGACY_THEMES


def list_designs() -> List[DesignTemplate]:
    """Return all registered UI/UX design templates."""
    return list(DESIGN_TEMPLATES.values())


def get_design(name: str) -> DesignTemplate:
    """Resolve a design template by ID (case-insensitive)."""
    key = (name or "").strip().lower()
    if key in DESIGN_TEMPLATES:
        return DESIGN_TEMPLATES[key]
    available = ", ".join(DESIGN_TEMPLATES.keys())
    raise KeyError(f"Design template '{name}' topilmadi. Mavjud shablonlar: {available}")


def resolve_theme_name(design_or_theme: Optional[str]) -> str:
    """Validate and return a theme/design identifier supported by TSX & Python."""
    key = (design_or_theme or "midnight").strip().lower()
    if key in DESIGN_TEMPLATES or key in LEGACY_THEMES:
        return key
    available = ", ".join(ALL_DESIGN_NAMES)
    raise ValueError(f"Unsupported design/theme {design_or_theme!r}. Available: {available}")


_DESIGN_SCRIPTS: Dict[str, Dict[str, Any]] = {
    "tech_neon": {
        "title_narration": "Sun'iy intellekt va zamonaviy kod arxitekturasi qanday ishlaydi?",
        "concept_object": "mind",
        "concept_badge": "AI VA NEYRON TIZIM",
        "concept_title": "Inson Aqli va Mashina Tafakkuri",
        "concept_subtitle": "Algoritmlar fikrlash jarayonini tezlashtiradi.",
        "concept_bullets": ["Neyron Tarmoq", "Tezkor Tahlil", "Avtomatlashtirish"],
        "concept_narration": "Inson aqli yaratgan neyron tarmoqlar murakkab masalalarni bir necha soniyada yechadi.",
        "stat_narration": "Yangi texnologiya samaradorlik va hisoblash aniqligini bir necha barobar oshiradi.",
        "bars": [("Aniqlik", 98, "%"), ("Tezlik", 94, "%"), ("Sifat", 96, "%")],
        "metric": ("TEZLIK", 10, "", "x"),
        "feature_kind": "code",
        "outro_narration": "Kelajak texnologiyasi bugundan boshlanadi.",
        "takeaways": ["4K Neon HUD", "Sinxron Kod", "Cyber SFX"],
    },
    "editorial_gold": {
        "title_narration": "Tarix sahifalarini o'zgartirgan buyuk ilmiy kashfiyotlarga nazar solamiz.",
        "concept_object": "time",
        "concept_badge": "TARIX VA VAQT",
        "concept_title": "Asrlar Osha Saqlangan Bilim",
        "concept_subtitle": "O'tmish tajribasi kelajak poydevoridir.",
        "concept_bullets": ["Al-Xorazmiy", "Ilmiy Meros", "Tafakkur"],
        "concept_narration": "Vaqt o'tishi bilan har bir kashfiyot butun insoniyat taraqqiyotiga xizmat qildi.",
        "stat_narration": "Ming yildan ortiq vaqt mobaynida bu bilimlar zamonaviy fan asosiga aylandi.",
        "bars": [("Ilmiy Ta'sir", 95, "%"), ("Qamrov", 90, "%"), ("Barqarorlik", 99, "%")],
        "metric": ("DAVOMIYLIK", 1200, "", "+"),
        "feature_kind": "timeline",
        "outro_narration": "Tarixni anglagan avlod kelajakni ishonch bilan quradi.",
        "takeaways": ["Hujjatli Uslub", "Warm Documentary", "Tarixiy Tahlil"],
    },
    "corporate_clean": {
        "title_narration": "Biznes ko'rsatkichlari va moliyaviy o'sishni aniq tahlil qilamiz.",
        "concept_object": "money",
        "concept_badge": "MOLIYA VA DAROMAD",
        "concept_title": "Barqaror Daromad Modeli",
        "concept_subtitle": "Har bir qaror raqamlarga asoslanadi.",
        "concept_bullets": ["Sof Foyda", "Bozor Ulushi", "Sarmoya"],
        "concept_narration": "To'g'ri moliyaviy boshqaruv kompaniya daromadi va qiymatini izchil oshiradi.",
        "stat_narration": "Yillik natijalar barcha asosiy yo'nalishlarda barqaror o'sishni ko'rsatmoqda.",
        "bars": [("Daromad", 92, "%"), ("Marja", 84, "%"), ("Mijozlar", 95, "%")],
        "metric": ("O'SISH", 46, "+", "%"),
        "feature_kind": "grid",
        "outro_narration": "Shaffof tahlil va to'g'ri strategiya yuqori natija beradi.",
        "takeaways": ["Toza Jadval", "Aniq Grafik", "Biznes Uslub"],
    },
    "viral_kinetic": {
        "title_narration": "Ko'pchilik e'tibordan chetda qoldiradigan uchta muhim fakt.",
        "concept_object": "rocket_launch",
        "concept_badge": "TEZKOR START",
        "concept_title": "Birinchi Sekunddan E'tibor",
        "concept_subtitle": "Tez ritm va aniq urg'u tomoshabinni ushlab qoladi.",
        "concept_bullets": ["Kuchli Kirish", "Dinamik Kadr", "Sof Natija"],
        "concept_narration": "Tezkor start va aniq fokus oddiy g'oyani katta muvaffaqiyatga olib chiqadi.",
        "stat_narration": "To'g'ri tuzilgan video tomosha davomiyligini ikki barobarga oshiradi.",
        "bars": [("Ushlab qolish", 91, "%"), ("Ulashish", 86, "%"), ("Tezlik", 97, "%")],
        "metric": ("DIQQAT", 3, "", "x"),
        "feature_kind": "compare",
        "outro_narration": "Har bir soniyadan unumli foydalaning va sifatli kontent yarating.",
        "takeaways": ["Reels / Shorts", "Balansli SFX", "Tez Ritm"],
    },
    "apple_keynote": {
        "title_narration": "Soddalik va mukammal muhandislik uyg'unlashgan yangi dizayn tizimi.",
        "concept_object": "idea",
        "concept_badge": "DIZAYN FALSAFASI",
        "concept_title": "Ortiqchasiz Sof G'oya",
        "concept_subtitle": "Har bir detal foydalanuvchi qulayligi uchun yaratilgan.",
        "concept_bullets": ["Yengil Glass", "Tabiiy Harakat", "Silliq Ritm"],
        "concept_narration": "Chiroyli g'oya oddiy va tushunarli shaklda taqdim etilganda yanada kuchli ta'sir qiladi.",
        "stat_narration": "Yangi arxitektura ishlash tezligi va ko'rish qulayligini sezilarli yaxshilaydi.",
        "bars": [("Silliqlik", 99, "%"), ("Ishonchlilik", 95, "%"), ("Tejamkorlik", 92, "%")],
        "metric": ("KADR", 60, "", "fps"),
        "feature_kind": "grid",
        "outro_narration": "Minimalizm bu oddiy ko'rinish emas, bu aniqlik va sifatdir.",
        "takeaways": ["Apple Keynote", "Sof Shisha", "Editorial Ovoz"],
    },
    "emerald_heritage": {
        "title_narration": "Ilm va ma'rifat yo'lida qo'yilgan qadamlar asrlar davomida samara beradi.",
        "concept_object": "success",
        "concept_badge": "ILMIY YUTUQ",
        "concept_title": "Bilim va Mukammallik",
        "concept_subtitle": "Haqiqiy yutuq sabr va izlanishdan tug'iladi.",
        "concept_bullets": ["Izlanish", "Tajriba", "Yuksalish"],
        "concept_narration": "Har bir buyuk muvaffaqiyat ortida chuqur bilim va tinimsiz izlanish turadi.",
        "stat_narration": "Ilmiy yondashuv ta'lim sifati va natijadorlikni barqaror yuksaltiradi.",
        "bars": [("Tadqiqot", 94, "%"), ("Amaliyot", 89, "%"), ("Natija", 96, "%")],
        "metric": ("SIFAT", 98, "", "%"),
        "feature_kind": "timeline",
        "outro_narration": "Ilm nurini qadrlagan jamiyat har doim taraqqiyot sari boradi.",
        "takeaways": ["Zumrad Palitra", "Meros Uslubi", "Issiq Ovoz"],
    },
    "editorial_white": {
        "title_narration": "Dizayn bu so'zsiz muloqot va inson psixologiyasiga nozik ta'siridir.",
        "concept_object": "mind",
        "concept_badge": "VIZUAL PSIXOLOGIYA",
        "concept_title": "Inson Aqli Va Idrok",
        "concept_subtitle": "Ko'z avval shaklni, keyin esa ma'noni o'qiydi.",
        "concept_bullets": ["Vizual Tartib", "Diqqat Markazi", "Estetika"],
        "concept_narration": "Inson aqli tartibli va kontrastli tasvirlarni bir necha millisekundda anglab oladi.",
        "stat_narration": "Psixologik tadqiqotlar yaxshi dizayn esda qolish darajasini oshirishini ko'rsatadi.",
        "bars": [("Esda qolish", 93, "%"), ("Ishonch", 91, "%"), ("Aniqlik", 96, "%")],
        "metric": ("IDROK", 85, "+", "%"),
        "feature_kind": "compare",
        "outro_narration": "To'g'ri tanlangan uslub tomoshabin ongida chuqur taassurot qoldiradi.",
        "takeaways": ["Oq Studiya", "Yumshoq Soya", "Minimal SFX"],
    },
    "brand_story": {
        "title_narration": "Oddiy brenddan milliard dollarlik gigantga aylanish strategiyasi.",
        "concept_object": "strategy",
        "concept_badge": "BREND STRATEGIYASI",
        "concept_title": "Bozorda O'z O'rnini Topish",
        "concept_subtitle": "Aniq maqsad va kuchli hikoya brendni ajratib turadi.",
        "concept_bullets": ["Pozitsiya", "Tarix", "Sotuv Tizimi"],
        "concept_narration": "To'g'ri strategiya brendni oddiy mahsulotdan global madaniy hodisaga aylantiradi.",
        "stat_narration": "Keys-stadiy raqamlari tizimli marketing sarmoyasi qanday qaytishini isbotlaydi.",
        "bars": [("Brend Qiymati", 95, "%"), ("Sadoqat", 89, "%"), ("O'sish", 92, "%")],
        "metric": ("DAROMAD", 5, "$", "B"),
        "feature_kind": "compare",
        "outro_narration": "Kuchli brend hikoyasi mijozlar ishonchini uzoq yillarga mustahkamlaydi.",
        "takeaways": ["Noir Agency", "To'q Sariq Urg'u", "Cinema SFX"],
    },
    "crimson_collage": {
        "title_narration": "Kontent yaratishda asosiy qoida — tasodif emas, balki aniq strategiyadir.",
        "concept_object": "idea",
        "concept_badge": "G'OYA VA KONTENT",
        "concept_title": "Kuchli G'oya — Yarim Natija",
        "concept_subtitle": "Tomoshabin avval g'oyani, keyin vizual shaklini his qiladi.",
        "concept_bullets": ["Kuchli Hook", "Aniq G'oya", "Toza Montaj"],
        "concept_narration": "Yangi g'oya va vizual kollaj tomoshabin diqqatini darhol o'ziga tortadi.",
        "stat_narration": "Strategik kontent qamrovi va saqlash ko'rsatkichini sezilarli oshiradi.",
        "bars": [("Qamrov", 96, "%"), ("Saqlash", 89, "%"), ("Faollik", 93, "%")],
        "metric": ("O'SISH", 4, "", "x"),
        "feature_kind": "audience_concept",
        "outro_narration": "G'oya, auditoriya va strategiyani birlashtiring — natija uzoq kuttirmaydi.",
        "takeaways": ["Qog'oz Kollaj", "Pushpin Kartalar", "Kamera & Marker SFX"],
    },
}


def build_starter_project(
    design_name: str,
    project_name: Optional[str] = None,
    title: Optional[str] = None,
    speaker: str = DEFAULT_SPEAKER,
    resolution: str = "1080p",
) -> AnimationProject:
    """Construct a showcase-ready, voice-ready starter AnimationProject with semantic objects."""
    tpl = get_design(design_name)
    slug = (project_name or f"demo_{tpl.id}").strip().replace(" ", "_").lower()
    proj_title = title or tpl.sample_title
    script = _DESIGN_SCRIPTS.get(tpl.id, _DESIGN_SCRIPTS["brand_story"])

    sb = StoryboardBuilder(
        name=slug,
        title=proj_title,
        speaker=speaker,
        theme=tpl.id,
        fps=30,
        resolution=resolution,
    )
    sb.add_title(
        scene_id="s0_title",
        narration=script["title_narration"],
        title=proj_title,
        subtitle=tpl.best_for,
        badge=tpl.sample_badge,
        metrics=[
            {"label": "USLUB", "value": tpl.label},
            {"label": "SFX", "value": tpl.sfx_preset.upper()},
            {"label": "FON", "value": tpl.backdrop_pattern.upper()},
        ],
        emotion="warm",
        min_duration=2.4,
    )
    sb.add_concept(
        scene_id="s1_concept",
        narration=script["concept_narration"],
        concept_object=script["concept_object"],
        title=script["concept_title"],
        subtitle=script["concept_subtitle"],
        bullets=script["concept_bullets"],
        badge=script["concept_badge"],
        emotion="excited",
        min_duration=3.0,
    )
    m_lbl, m_val, m_pre, m_suf = script["metric"]
    sb.add_stat_chart(
        scene_id="s2_stats",
        narration=script["stat_narration"],
        heading="Samaradorlik ko'rsatkichlari",
        badge="STATISTIKA",
        bars=[{"label": l, "value": v, "suffix": s} for l, v, s in script["bars"]],
        metrics=[{"label": m_lbl, "value": m_val, "prefix": m_pre, "suffix": m_suf}],
        insight=f"{tpl.label} shabloni ma'lumotlarni ravshan ajratib ko'rsatadi",
        emotion="excited",
        min_duration=2.6,
    )

    fkind = script["feature_kind"]
    if fkind == "code":
        sb.add_code_demo(
            scene_id="s3_feature",
            narration="Kod va avtomatik tahlil jarayoni real vaqtda ishlaydi.",
            heading="Aqlli Algoritm Pipeline",
            lines=[
                {"code": "model = load_neural_engine('uzbek-v2')", "highlight": False},
                {"code": "signals = model.analyze(speech_segments)", "highlight": True},
                {"code": "render_motion(signals, sfx='cyber_hud')", "highlight": False},
            ],
            filename="pipeline.py",
            output="100% Sinxron Render Tayyor",
            takeaways=["48kHz SFX", "Frame-Locked"],
            min_duration=2.6,
        )
    elif fkind == "timeline":
        sb.add_timeline(
            scene_id="s3_feature",
            narration="Har bir bosqich o'z vaqtida aniq ketma-ketlik bilan amalga oshadi.",
            heading="Taraqqiyot Bosqichlari",
            milestones=[
                {"year": "01", "title": "G'oya", "desc": "Asosiy savol va tadqiqot"},
                {"year": "02", "title": "Tizim", "desc": "Nazariya va metod yaratilishi"},
                {"year": "03", "title": "Natija", "desc": "Jahon miqyosidagi e'tirof"},
            ],
            min_duration=2.6,
        )
    elif fkind == "grid":
        sb.add_grid(
            scene_id="s3_feature",
            narration="Tizimli yondashuv uchta asosiy ustunga tayanadi.",
            heading="Asosiy Afzalliklar",
            items=[
                {"tag": "01", "title": "Tezkorlik", "desc": "Avtomatik sinxron montaj"},
                {"tag": "02", "title": "Aniqlik", "desc": "Toza grafika va raqamlar"},
                {"tag": "03", "title": "Sifat", "desc": "4K eksport va studio ovoz"},
            ],
            min_duration=2.6,
        )
    elif fkind == "audience_concept":
        sb.add_concept(
            scene_id="s3_feature",
            narration="Auditoriyasiz kontent shunchaki shovqin, auditoriya bilan esa kuchli qiymatdir.",
            concept_object="audience",
            title="Auditoriya — Asosiy Qiymat",
            subtitle="Har bir kadr tomoshabin uchun qiymat yaratishi kerak.",
            bullets=["Diqqat", "Ta'sir", "Daromad"],
            badge="AUDITORIYA VA QIYMAT",
            min_duration=2.6,
        )
    else:
        sb.add_comparison(
            scene_id="s3_feature",
            narration="Eski yondashuv va yangi tizimli dizayn o'rtasidagi farqni taqqoslaymiz.",
            heading="An'anaviy usul va Yangi tizim",
            badge="TAQQOSLASH",
            left={
                "title": "Eski yondashuv",
                "symbol": "01",
                "bullets": ["Tarqoq ranglar", "Sekin montaj", "Obyektlarsiz matn"],
            },
            right={
                "title": tpl.label,
                "symbol": "02",
                "bullets": ["Yagona UI/UX tizim", "Vektor obyektlar", "Sinxron SFX ovoz"],
            },
            callout={"label": "AFZALLIK", "value": "3x tezroq natija"},
            emotion="warm",
            min_duration=2.6,
        )

    sb.add_outro(
        scene_id="s4_outro",
        narration=script["outro_narration"],
        title=proj_title,
        subtitle=f"{tpl.label} · Tayyor dizayn va ovoz shabloni",
        takeaways=script["takeaways"],
        badge="XULOSA",
        pause_after=0.35,
        min_duration=2.2,
    )
    return sb.build()


def scaffold_design_files(dest_dir: Optional[Path] = None) -> Dict[str, Path]:
    """Write starter JSON storyboards for all 6 design templates into templates/designs/."""
    target = Path(dest_dir) if dest_dir else DESIGNS_DIR
    target.mkdir(parents=True, exist_ok=True)
    written: Dict[str, Path] = {}
    for design_id in DESIGN_TEMPLATES:
        proj = build_starter_project(design_id)
        out_path = target / f"{design_id}.json"
        proj.save(out_path)
        written[design_id] = out_path
    return written


def init_project_from_design(
    design_name: str,
    output_path: Optional[str | Path] = None,
    project_name: Optional[str] = None,
    title: Optional[str] = None,
    speaker: str = DEFAULT_SPEAKER,
    resolution: str = "1080p",
    video_format: Optional[str] = None,
) -> Path:
    """Create a new editable storyboard.json initialized from a named design template."""
    from src.platforms import resolve_platform

    tpl = get_design(design_name)
    slug = (project_name or f"{tpl.id}_project").strip().replace(" ", "_").lower()
    dest = (
        Path(output_path)
        if output_path
        else (ROOT_DIR / "data" / "jobs" / slug / "storyboard.json")
    )
    eff_res = resolution
    if video_format is not None:
        plat = resolve_platform(video_format)
        eff_res = "4k" if (plat.allow_4k and resolution.lower() in ("4k", "2160p")) else plat.resolution_preset
    proj = build_starter_project(
        design_name=tpl.id,
        project_name=slug,
        title=title,
        speaker=speaker,
        resolution=eff_res,
    )
    return proj.save(dest)


def precache_design_tts(
    design_ids: Optional[Sequence[str]] = None,
    *,
    use_whisper: bool = False,
) -> int:
    """Synthesize and cache any missing design preview TTS segments in one shared model session."""
    import tempfile
    from src.animation.remotion_bridge import RemotionStudioBridge, TTS_CACHE_DIR
    from src.animation.word_aligner import WordAligner
    from src.audio_engine import AudioEngine
    from src.media_utils import release_torch_memory
    from src.speaker_manager import SpeakerManager
    from src.uzbek_normalizer import UzbekNormalizer

    from src.animation.remotion_bridge import active_tts_label

    ids = list(design_ids) if design_ids else list(DESIGN_TEMPLATES.keys())
    TTS_CACHE_DIR.mkdir(parents=True, exist_ok=True)
    tts_label = active_tts_label()
    missing = []
    for did in ids:
        proj = build_starter_project(design_name=did, project_name=f"_precache_{did}")
        scenes = [proj.scenes[0], proj.scenes[1], proj.scenes[2], proj.scenes[-1]]
        for sc in scenes:
            clean_text = UzbekNormalizer.normalize(sc.narration)
            cap_text = str(sc.visual.get("caption_text") or sc.narration)
            key = RemotionStudioBridge._tts_cache_key(
                clean_text, cap_text, proj.speaker, sc.emotion, sc.speed, sc.seed, tts_label
            )
            c_wav = TTS_CACHE_DIR / f"{key}.wav"
            c_meta = TTS_CACHE_DIR / f"{key}.json"
            if not (c_wav.exists() and c_meta.exists()):
                missing.append((proj.speaker, sc, clean_text, cap_text, c_wav, c_meta))

    if not missing:
        return 0

    synthesized = 0
    cloner = AudioEngine.get_tts_engine()
    try:
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp_root = Path(tmpdir)
            for idx, (spk_id, sc, clean_text, cap_text, c_wav, c_meta) in enumerate(missing):
                if c_wav.exists() and c_meta.exists():
                    continue
                spk = SpeakerManager.get_speaker(spk_id)
                tmp_wav = tmp_root / f"seg_{idx:03d}.wav"
                _, words, _, speech_dur = cloner.synthesize_with_qc(
                    text=clean_text,
                    speaker_wav=spk.resolved_audio_path,
                    output_path=tmp_wav,
                    caption_text=cap_text,
                    segment_start=0.0,
                    emotion=sc.emotion,
                    speed=sc.speed,
                    seed=sc.seed,
                    prompt_text=spk.prompt_text,
                    overwrite=True,
                    use_whisper=use_whisper,
                    seeds=RemotionStudioBridge.QC_SEEDS,
                )
                shutil.copy2(tmp_wav, c_wav)
                c_meta.write_text(
                    json.dumps(
                        {
                            "duration": float(speech_dur),
                            "words": [
                                {"word": w.word, "relStart": round(w.start, 3), "relEnd": round(w.end, 3)}
                                for w in words
                            ],
                        },
                        ensure_ascii=False,
                    ),
                    encoding="utf-8",
                )
                synthesized += 1
    finally:
        WordAligner.unload()
        AudioEngine.unload_tts_engine()
        release_torch_memory()
    return synthesized


def render_design_preview(
    design_name: str,
    *,
    video_format: str = "youtube",
    output_dir: Optional[Path] = None,
    fps: int = 30,
    use_tts: bool = False,
    music_path: Optional[str | Path] = None,
    show_captions: bool = False,
) -> Dict[str, Path]:
    """Render a short preview MP4 + thumbnail JPEG for a design template inside templates/designs/previews/."""
    from src.animation.remotion_bridge import RemotionStudioBridge, STUDIO_DIR
    from src.platforms import resolve_platform
    from src.video_builder import VideoBuilder

    tpl = get_design(design_name)
    out_dir = Path(output_dir) if output_dir else PREVIEWS_DIR
    out_dir.mkdir(parents=True, exist_ok=True)

    proj = build_starter_project(design_name=tpl.id, project_name=f"_preview_{tpl.id}")
    proj.fps = fps
    # Keep preview showcase focused: Title + Semantic Object + StatChart + Outro
    proj.scenes = [proj.scenes[0], proj.scenes[1], proj.scenes[2], proj.scenes[-1]]
    if not use_tts:
        for sc in proj.scenes:
            sc.min_duration = 2.2
            sc.pause_after = 0.2
            sc.narration = "Vizual dizayn namunasi."

    job_dir = ROOT_DIR / "data" / "jobs" / proj.name
    job_dir.mkdir(parents=True, exist_ok=True)
    audio_rel = f"audio/{proj.name}_master.wav"
    studio_audio = STUDIO_DIR / "public" / audio_rel
    job_timeline = job_dir / "timeline.json"

    plat = resolve_platform(video_format)
    suffix = plat.preview_suffix
    out_mp4 = out_dir / f"{tpl.id}{suffix}.mp4"
    out_jpg = out_dir / f"{tpl.id}{suffix}.jpg"
    comp_id = plat.composition_id
    thumb_comp_id = plat.thumbnail_composition_id

    try:
        _, payload = RemotionStudioBridge.prepare_timeline(
            project=proj,
            use_tts=use_tts,
            use_whisper=False,
            timeline_output_path=job_timeline,
            studio_audio_path=studio_audio,
            audio_public_rel=audio_rel,
            sfx_preset=tpl.sfx_preset,
            music_path=music_path,
        )
        props_file = job_dir / "remotion_props.json"
        with open(props_file, "w", encoding="utf-8") as f:
            json.dump({"timeline": payload, "showCaptions": bool(show_captions)}, f, ensure_ascii=False, indent=2)

        RemotionStudioBridge.render_remotion(
            composition_id=comp_id,
            output_path=out_mp4,
            scale=0.5,  # Exact integer 960x540 (16:9) / 540x960 (9:16) fast preview
            crf=18,
            props_file=props_file,
        )
        RemotionStudioBridge.render_thumbnail_still(
            output_path=out_jpg,
            composition_id=thumb_comp_id,
            props_file=props_file,
        )
        VideoBuilder.embed_cover_art(out_mp4, out_jpg)
    finally:
        studio_audio.unlink(missing_ok=True)
        shutil.rmtree(job_dir, ignore_errors=True)

    return {"video": out_mp4, "thumbnail": out_jpg}
