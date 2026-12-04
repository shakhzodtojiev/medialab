"""
Semantic Visual Object & Concept Engine for Medialab.
Maps spoken Uzbek & English concepts (e.g., "inson aqli", "g'oya", "daromad",
"strategiya", "auditoriya", "vaqt", "muammo") to bespoke animated 2D vector
SVG objects, default badges, and synchronized SFX cue patterns.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple


@dataclass(frozen=True)
class SemanticObjectSpec:
    id: str
    label: str
    badge: str
    description: str
    animation_style: str
    keywords: Tuple[str, ...]
    pattern: str
    # Sequence of (kind, normalized progress p in [0,1], gain, pan)
    sfx_pattern: Tuple[Tuple[str, float, float, float], ...]


SEMANTIC_OBJECTS: Dict[str, SemanticObjectSpec] = {
    "mind": SemanticObjectSpec(
        id="mind",
        label="Inson Aqli / Miya va Tafakkur",
        badge="INSON AQLI VA TAFAKKUR",
        description="Ikki yarimsharli inson miyasi konturi, yonuvchi neyron tugunlari va tarqaluvchi impuls halqalari.",
        animation_style="Chiziq chizilishi (stroke-draw) + neyron sinaps impulsi + yengil nafas pulsatsiyasi",
        keywords=("inson aqli", "aql", "miya", "tafakkur", "ong", "intellekt", "fikr", "psixologiya", "diqqat", "brain", "mind"),
        pattern=r"\b(?:inson\s+aql\w*|aql\w*|miya\w*|tafakkur\w*|ong\w*|intellekt\w*|fikrla\w*|psixologiya\w*|diqqat\w*|brain\w*|mind\w*|neuro\w*|cognit\w*)",
        sfx_pattern=(("shimmer", 0.06, 0.50, 0.0), ("tick", 0.30, 0.28, -0.35), ("tick", 0.52, 0.28, 0.35), ("chime", 0.72, 0.44, 0.0)),
    ),
    "idea": SemanticObjectSpec(
        id="idea",
        label="G'oya va Kashfiyot",
        badge="YANGI G'OYA VA ILHOM",
        description="Yonuvchi filamentli 2D lampochka va atrofga tarqaladigan radial nur chiziqlari.",
        animation_style="Lampochka chizilishi -> filament yonishi -> 8 ta nur sakrab chiqishi",
        keywords=("g'oya", "ilhom", "kashfiyot", "ijod", "kreativ", "lampochka", "yechim", "idea", "creative"),
        pattern=r"\b(?:g['’`]?oya\w*|ilhom\w*|kashfiyot\w*|ijod\w*|kreativ\w*|lampochk\w*|yechim\w*|idea\w*|creativ\w*|insight\w*|innovat\w*)",
        sfx_pattern=(("pop", 0.08, 0.48, 0.0), ("chime", 0.38, 0.56, 0.0), ("shimmer", 0.65, 0.45, 0.0)),
    ),
    "money": SemanticObjectSpec(
        id="money",
        label="Pul, Daromad va Moliya",
        badge="MOLIYA VA DAROMAD",
        description="Qavat-qavat banknotlar / tanga steki va yuqoriga ko'tariluvchi qiymat strelkasi.",
        animation_style="Qavatlar ketma-ket tushishi + o'suvchi dollar/qiymat nuri",
        keywords=("pul", "daromad", "foyda", "savdo", "boylik", "investitsiya", "byudjet", "sarmoya", "narx", "money", "revenue", "profit"),
        pattern=r"\b(?:pul\w*|daromad\w*|foyda\w*|savdo\w*|boylik\w*|investitsiya\w*|byudjet\w*|sarmoya\w*|tijorat\w*|biznes\w*|money|revenue|profit|income|wealth)",
        sfx_pattern=(("sub_drop", 0.05, 0.58, 0.0), ("tick", 0.28, 0.32, -0.3), ("tick", 0.44, 0.34, 0.3), ("shimmer", 0.68, 0.48, 0.0)),
    ),
    "growth": SemanticObjectSpec(
        id="growth",
        label="O'sish va Rivojlanish",
        badge="O'SISH VA DINAMIKA",
        description="Ko'tariluvchi 4 ustun va yuqoriga uchuvchi eksponentsial o'sish chizig'i.",
        animation_style="Bar ustunlar ko'tarilishi -> egri chiziq chizilishi -> cho'qqi yulduzchasi",
        keywords=("o'sish", "rivojlanish", "ko'tarilish", "natija", "tezlik", "progress", "samaradorlik", "growth", "scale"),
        pattern=r"\b(?:o['’`]?sish\w*|o['’`]?smoq\w*|rivoj\w*|ko['’`]?taril\w*|natija\w*|samarador\w*|tezlashtir\w*|progress\w*|growth\w*|scale\w*|boost\w*|momentum)",
        sfx_pattern=(("pop", 0.08, 0.42, -0.35), ("riser", 0.22, 0.42, 0.0), ("shimmer", 0.72, 0.54, 0.3)),
    ),
    "strategy": SemanticObjectSpec(
        id="strategy",
        label="Strategiya va Maqsad",
        badge="STRATEGIYA VA FOKUS",
        description="Koncentrik nishon halqalari va markazga aniq uriluvchi strategik o'q.",
        animation_style="Halqalar ochilishi -> o'q markazga uchib qadalishi -> zarba to'lqini",
        keywords=("strategiya", "maqsad", "reja", "nishon", "fokus", "tizim", "usul", "qoida", "strategy", "target", "goal"),
        pattern=r"\b(?:strategiya\w*|strategik\w*|maqsad\w*|reja\w*|nishon\w*|fokus\w*|tizim\w*|usul\w*|qoida\w*|strategy\w*|target\w*|goal\w*|focus\w*|plan\w*)",
        sfx_pattern=(("whoosh", 0.14, 0.52, -0.25), ("stamp", 0.45, 0.65, 0.0), ("chime", 0.68, 0.42, 0.0)),
    ),
    "audience": SemanticObjectSpec(
        id="audience",
        label="Auditoriya va Odamlar",
        badge="AUDITORIYA VA JAMIYAT",
        description="Markaziy yaratuvchi tugun va unga bog'lanuvchi 6 ta ijtimoiy tarmoq ishtirokchilari.",
        animation_style="Markazdan tarmoq chiziqlari taralishi + atrofdagi odam tugunlari ochilishi",
        keywords=("auditoriya", "odamlar", "mijoz", "obunachi", "tomoshabin", "jamiyat", "jamoa", "xalq", "audience", "users", "community"),
        pattern=r"\b(?:auditoriya\w*|odam\w*|insonlar\w*|mijoz\w*|obunachi\w*|tomoshabin\w*|jamiyat\w*|jamoa\w*|foydalanuvchi\w*|audience|people|users|community|followers)",
        sfx_pattern=(("pop", 0.10, 0.44, 0.0), ("pop", 0.30, 0.40, -0.45), ("pop", 0.46, 0.40, 0.45), ("chime", 0.70, 0.44, 0.0)),
    ),
    "time": SemanticObjectSpec(
        id="time",
        label="Vaqt va Tezkorlik",
        badge="VAQT VA TEZKORLIK",
        description="Minimalistik soat siferblati, aylanuvchi strelkalar va tashqi taymer yoyi.",
        animation_style="Siferblat ochilishi -> strelkalar aylanishi -> taymer yoyi to'lishi",
        keywords=("vaqt", "soat", "kelajak", "muddat", "soniya", "daqiqa", "tezkor", "bugun", "time", "clock", "future"),
        pattern=r"\b(?:vaqt\w*|soat\w*|kelajak\w*|muddat\w*|soniya\w*|daqiqa\w*|tezkor\w*|bugun\w*|time\w*|clock\w*|future\w*|speed\w*|fast)",
        sfx_pattern=(("tick", 0.12, 0.34, 0.0), ("tick", 0.35, 0.34, 0.0), ("tick", 0.58, 0.34, 0.0), ("chime", 0.78, 0.40, 0.0)),
    ),
    "problem": SemanticObjectSpec(
        id="problem",
        label="Muammo, Xato va Shovqin",
        badge="MUAMMO VA XAVF",
        description="Ogohlantirish uchburchagi, keskin X chiziq va buzilgan shovqin to'lqinlari.",
        animation_style="Uchburchak zarbasi + mikro-titranish + qizil X chizilishi",
        keywords=("muammo", "xato", "shovqin", "xavf", "to'siq", "yo'qotish", "zarar", "kamchilik", "qiyin", "problem", "noise", "error"),
        pattern=r"\b(?:muammo\w*|xato\w*|shovqin\w*|xavf\w*|to['’`]?siq\w*|yo['’`]?qot\w*|zarar\w*|kamchilik\w*|barbod\w*|problem\w*|noise|error|mistake|fail\w*)",
        sfx_pattern=(("impact", 0.12, 0.62, 0.0), ("whoosh", 0.42, 0.46, -0.3)),
    ),
    "success": SemanticObjectSpec(
        id="success",
        label="Muvaffaqiyat va Sifat",
        badge="MUVAFFAQIYAT VA YUTUQ",
        description="Studio kubok / yulduzcha emblema va aylanib turuvchi g'alaba uchqunlari.",
        animation_style="Emblema ko'tarilishi + chetdan nur va uchqunlar porlashi",
        keywords=("muvaffaqiyat", "g'alaba", "yutuq", "chempion", "sifat", "mukammal", "ajoyib", "kuchli", "success", "win"),
        pattern=r"\b(?:muvaffaqiyat\w*|g['’`]?alaba\w*|yutuq\w*|chempion\w*|sifat\w*|mukammal\w*|kuchli\w*|success\w*|victory|winner|champion)",
        sfx_pattern=(("sub_drop", 0.06, 0.50, 0.0), ("chime", 0.32, 0.52, 0.0), ("shimmer", 0.60, 0.55, 0.0)),
    ),
    "camera_media": SemanticObjectSpec(
        id="camera_media",
        label="Video, Kontent va Media",
        badge="KONTENT VA MEDIA",
        description="Kino obyektivi / vizir burchaklari, miltillovchi REC indikatori va kadr ramkasi.",
        animation_style="Kadr burchaklari qisqarishi -> obyektiv aylanishi -> kamera shtorkasi",
        keywords=("video", "kontent", "kamera", "montaj", "surat", "kanal", "reels", "youtube", "instagram", "vlog", "content"),
        pattern=r"\b(?:video\w*|kontent\w*|kamera\w*|montaj\w*|surat\w*|kanal\w*|reels|youtube|instagram|content|media|film\w*|edit\w*)",
        sfx_pattern=(("camera_shutter", 0.14, 0.58, 0.0), ("typewriter", 0.45, 0.34, -0.2), ("camera_shutter", 0.72, 0.48, 0.25)),
    ),
    "security": SemanticObjectSpec(
        id="security",
        label="Himoya, Sir va Ishonch",
        badge="HIMOYA VA SIR",
        description="Geometrik qalqon va yopiluvchi qulf halqasi.",
        animation_style="Qalqon ochilishi -> qulf yopilishi -> pechat tasdiqlanishi",
        keywords=("xavfsizlik", "himoya", "sir", "ishonch", "qulf", "asrash", "saqlash", "jimlik", "security", "secret", "trust"),
        pattern=r"\b(?:xavfsiz\w*|himoya\w*|sir\w*|ishonch\w*|qulf\w*|asra\w*|saqla\w*|jimlik\w*|security|secret|trust|protect\w*|safe)",
        sfx_pattern=(("tick", 0.14, 0.35, 0.0), ("stamp", 0.44, 0.60, 0.0), ("shimmer", 0.70, 0.42, 0.0)),
    ),
    "rocket_launch": SemanticObjectSpec(
        id="rocket_launch",
        label="Start va Tezkor Parvoz",
        badge="TEZKOR START",
        description="Geometrik raketa korpusi va pastdan chiqadigan impuls olov chiziqlari.",
        animation_style="Tebranish -> yuqoriga parvoz -> trayektoriya izi",
        keywords=("start", "boshlash", "parvoz", "raketa", "sakrash", "ilg'or", "launch", "rocket", "startup"),
        pattern=r"\b(?:start\w*|boshla\w*|parvoz\w*|raketa\w*|sakrash\w*|loyiha\w*|launch\w*|rocket\w*|breakthrough)",
        sfx_pattern=(("riser", 0.08, 0.48, 0.0), ("sub_drop", 0.56, 0.64, 0.0), ("whoosh", 0.68, 0.52, 0.0)),
    ),
}

_COMPILED_PATTERNS: Dict[str, re.Pattern[str]] = {
    obj_id: re.compile(spec.pattern, re.IGNORECASE)
    for obj_id, spec in SEMANTIC_OBJECTS.items()
}


def list_semantic_objects() -> List[SemanticObjectSpec]:
    """Return all registered semantic visual objects."""
    return list(SEMANTIC_OBJECTS.values())


def get_semantic_object(object_id: str) -> SemanticObjectSpec:
    """Resolve a semantic visual object ID cleanly."""
    key = (object_id or "").strip().lower()
    if key in SEMANTIC_OBJECTS:
        return SEMANTIC_OBJECTS[key]
    avail = ", ".join(SEMANTIC_OBJECTS.keys())
    raise KeyError(f"Semantic object '{object_id}' topilmadi. Mavjudlari: {avail}")


def detect_semantic_object(text: str) -> Optional[SemanticObjectSpec]:
    """
    Analyze spoken Uzbek or English text and return the strongest matching
    semantic visual object (e.g. 'inson aqli' -> mind, 'g'oya' -> idea).
    Returns None when no clear object matches.
    """
    cleaned = (text or "").strip()
    if not cleaned:
        return None

    best_id: Optional[str] = None
    best_score = 0
    for obj_id, regex in _COMPILED_PATTERNS.items():
        matches = regex.findall(cleaned)
        if not matches:
            continue
        # Score combines distinct hit count + longest stem specificity
        score = len(matches) * 10 + max(len(m) for m in matches)
        if score > best_score:
            best_score = score
            best_id = obj_id

    return SEMANTIC_OBJECTS[best_id] if best_id else None
