import os
from pathlib import Path

# Paths
ROOT_DIR = Path(__file__).resolve().parents[2]
DATA_DIR = ROOT_DIR / "data"
INPUT_DIR = DATA_DIR / "input"
# Finished videos go straight to ONE folder in Downloads, one sub-folder per project (owner, 2026-12-16);
# MEDIALAB_OUTPUT_DIR points it elsewhere (the tests use a temp folder).
OUTPUT_DIR = Path(os.environ.get("MEDIALAB_OUTPUT_DIR") or Path.home() / "Downloads" / "medialab").expanduser()
AUDIO_DIR = DATA_DIR / "audio"
STEMS_DIR = AUDIO_DIR / "stems"
NAVOIY_DIR = AUDIO_DIR / "navoiy"
MIXED_DIR = AUDIO_DIR / "mixed"
SUBTITLES_DIR = DATA_DIR / "subtitle_cards"
VOICES_DIR = DATA_DIR / "voices"



def shown(path: Path) -> str:
    """a path as printed: relative to the repo, or ~/… for the Downloads folder"""
    p = Path(path)
    for base, label in ((ROOT_DIR, ""), (Path.home(), "~/")):
        if p.is_relative_to(base):
            return label + str(p.relative_to(base))
    return str(p)


# Default File Paths
DEFAULT_INPUT_VIDEO = INPUT_DIR / "why_algorithms.mp4"
DEFAULT_CLEAN_VIDEO = INPUT_DIR / "why_algorithms_clean.mp4"
DEFAULT_SPEAKER = "donolik_sari"
WATERMARK_INPAINT_BBOX = (165, 115, 915, 235)

# Subtitle Card Design Specifications
CARD_WIDTH = 818
CARD_HEIGHT = 220
CARD_BORDER_THICKNESS = 16
CARD_BORDER_COLOR = (210, 203, 206, 255)  # Light grey
CARD_BG_COLOR = (33, 25, 26, 255)         # Dark grey/black
CARD_TEXT_COLOR = (255, 255, 255, 255)     # Crisp white
CARD_OVERLAY_X = 131
CARD_OVERLAY_Y = 972

# Default TTS Synthesis Settings (Navoiy-TTS CosyVoice2)
DEFAULT_SPEED = 1.0

# Script Phrasing & Timings (Pronunciation-optimized phrasing, uniform tempo, rhythmic cadence, zero choppy cuts, verified seeds)
SCRIPT_SEGMENTS = [
    {"start": 0.12, "end": 2.52, "text": "uy oldingizmi, hech kimga aytmang.", "speed": DEFAULT_SPEED, "seed": 1986},
    {"start": 2.74, "end": 5.23, "text": "ishga kirdingizmi, hech kimga aytmang.", "speed": DEFAULT_SPEED, "seed": 1986},
    {"start": 5.45, "end": 7.76, "text": "mansabingiz oshdimi, hech kimga aytmang.", "speed": DEFAULT_SPEED, "seed": 1986},
    {"start": 7.98, "end": 10.06, "text": "jimlik orzularni asraydi.", "speed": DEFAULT_SPEED, "seed": 1986},
    {"start": 10.28, "end": 12.91, "text": "har bir ishga tomoshabin shart emas.", "speed": DEFAULT_SPEED, "seed": 1986},
    {"start": 13.13, "end": 15.57, "text": "ko'p orzular harakat kamligidan emas,", "speed": DEFAULT_SPEED, "seed": 1986},
    {"start": 15.79, "end": 18.80, "text": "noto'g'ri odamga aytilganidan barbod bo'ladi.", "speed": DEFAULT_SPEED, "seed": 2026},
    {"start": 19.02, "end": 23.23, "text": "ba'zilar yuzingizga kuladi, ammo qalbida hasad saqlaydi.", "speed": DEFAULT_SPEED, "seed": 1986},
    {"start": 23.45, "end": 28.10, "text": "ular muvaffaqiyatingizni istaydi, faqat o'zlaridan o'zmasangiz bas.", "speed": DEFAULT_SPEED, "seed": 2026},
    {"start": 28.32, "end": 29.57, "text": "rejalaringizni asrang,", "speed": DEFAULT_SPEED, "seed": 1986},
    {"start": 29.79, "end": 31.46, "text": "halovatingizni asrang.", "speed": DEFAULT_SPEED, "seed": 1986},
    {"start": 31.68, "end": 33.92, "text": "va unutmang, jimlik bu kuch.", "speed": DEFAULT_SPEED, "seed": 1986}
]

# Subtitle Card Texts and Timings (Continuous static cards with zero animation and zero blinking gaps)
SUBTITLE_CARDS_DATA = [
    (0.00, 1.18, ["Uy oldingizmi,"]),
    (1.18, 2.74, ["hech kimga aytmang."]),
    (2.74, 3.88, ["Ishga kirdingizmi,"]),
    (3.88, 5.45, ["hech kimga aytmang."]),
    (5.45, 6.63, ["Mansabingiz oshdimi,"]),
    (6.63, 7.98, ["hech kimga aytmang."]),
    (7.98, 10.28, ["Jimlik orzularni asraydi."]),
    (10.28, 13.13, ["Har bir ishga", "tomoshabin shart emas."]),
    (13.13, 15.79, ["Ko'p orzular", "harakat kamligidan emas,"]),
    (15.79, 19.02, ["noto'g'ri odamga", "aytilganidan barbod bo'ladi."]),
    (19.02, 20.86, ["Ba'zilar yuzingizga kuladi,"]),
    (20.86, 23.45, ["ammo qalbida", "hasad saqlaydi."]),
    (23.45, 25.90, ["Ular muvaffaqiyatingizni istaydi,"]),
    (25.90, 28.32, ["faqat o'zlaridan", "o'zmasangiz bas."]),
    (28.32, 29.79, ["Rejalaringizni asrang,"]),
    (29.79, 31.68, ["halovatingizni asrang."]),
    (31.68, 999.0, ["Va unutmang,", "jimlik bu kuch."])
]
