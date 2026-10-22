import os
from pathlib import Path

# Paths
ROOT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT_DIR / "data"
INPUT_DIR = DATA_DIR / "input"
OUTPUT_DIR = DATA_DIR / "output"
AUDIO_DIR = DATA_DIR / "audio"
STEMS_DIR = AUDIO_DIR / "stems"
TTS_SEGMENTS_DIR = AUDIO_DIR / "tts_segments"
CLONED_DIR = AUDIO_DIR / "cloned"
NAVOIY_DIR = AUDIO_DIR / "navoiy"
MIXED_DIR = AUDIO_DIR / "mixed"
SUBTITLES_DIR = DATA_DIR / "subtitle_cards"

# Default File Paths
DEFAULT_INPUT_VIDEO = INPUT_DIR / "video.MP4"
DEFAULT_OUTPUT_FULL = OUTPUT_DIR / "video_uzbek_full.mp4"
DEFAULT_OUTPUT_DUBBED = OUTPUT_DIR / "video_uzbek_dubbed.mp4"

# Subtitle Card Design Specifications
CARD_WIDTH = 818
CARD_HEIGHT = 220
CARD_BORDER_THICKNESS = 16
CARD_BORDER_COLOR = (210, 203, 206, 255)  # Light grey
CARD_BG_COLOR = (33, 25, 26, 255)         # Dark grey/black
CARD_TEXT_COLOR = (255, 255, 255, 255)     # Crisp white
CARD_OVERLAY_X = 131
CARD_OVERLAY_Y = 972
CARD_FONT_PATH = "/System/Library/Fonts/Supplemental/Arial Bold.ttf"

# Default TTS Voice & Speed Settings
DEFAULT_VOICE = "uz-UZ-SardorNeural"
DEFAULT_RATE = "+25%"

# Script Phrasing & Timings
SCRIPT_SEGMENTS = [
    {"start": 0.15, "end": 2.55, "text": "Uy oldingizmi — hech kimga aytmang.", "rate": "+25%"},
    {"start": 2.55, "end": 5.05, "text": "Ishga kirdingizmi — hech kimga aytmang.", "rate": "+25%"},
    {"start": 5.05, "end": 7.50, "text": "Lavozim oshdimi — hech kimga aytmang.", "rate": "+25%"},
    {"start": 7.55, "end": 9.61, "text": "Jimlik orzularni asraydi.", "rate": "+20%"},
    {"start": 9.95, "end": 12.25, "text": "Har bir qadamingizni oshkor qilmang.", "rate": "+25%"},
    {"start": 12.65, "end": 17.50, "text": "Ko'p orzular harakat kamligidan emas, noto'g'ri odamlarga erta aytilganidan barbod bo'ladi.", "rate": "+25%"},
    {"start": 18.00, "end": 21.29, "text": "Ba'zilar yuzingizga kuladi, ammo ich-ichidan hasad qiladi.", "rate": "+25%"},
    {"start": 22.20, "end": 26.16, "text": "Ular yuksalishingizni xohlaydi, faqat ulardan ustun bo'lmasangiz bas.", "rate": "+25%"},
    {"start": 26.20, "end": 28.07, "text": "Rejangizni asrang.", "rate": "+25%"},
    {"start": 28.05, "end": 30.23, "text": "Va unutmang: jimlik — bu kuch!", "rate": "+30%"}
]

# Phonetically tuned script for XTTS-v2 Turkish engine
XTTS_SCRIPT_SEGMENTS = [
    {"start": 0.15, "end": 2.55, "text": "Uy oldingizmi, hech kimga aytmang.", "rate": "+25%"},
    {"start": 2.55, "end": 5.05, "text": "Ishga kirdingizmi, hech kimga aytmang.", "rate": "+25%"},
    {"start": 5.05, "end": 7.50, "text": "Lavozim oshdimi, hech kimga aytmang.", "rate": "+25%"},
    {"start": 7.55, "end": 9.61, "text": "Jimlik orzularni asraydi.", "rate": "+20%"},
    {"start": 9.95, "end": 12.25, "text": "Har bir kadamingizni oshkor kilmang.", "rate": "+25%"},
    {"start": 12.65, "end": 17.50, "text": "Kop orzular harakat kamligidan emas, notogri odamlarga erta aytilganidan barbod boladi.", "rate": "+25%"},
    {"start": 18.00, "end": 21.29, "text": "Bazilar yuzingizga kuladi, ammo ich-ichidan hasad kiladi.", "rate": "+25%"},
    {"start": 22.20, "end": 26.16, "text": "Ular yuksalishingizni hohlaydi, fakat ulardan ustun bolmasangiz bas.", "rate": "+25%"},
    {"start": 26.20, "end": 28.07, "text": "Rejangizni asrang.", "rate": "+25%"},
    {"start": 28.05, "end": 30.23, "text": "Va unutmang: jimlik — bu kuch!", "rate": "+30%"}
]

# Subtitle Card Texts and Timings
SUBTITLE_CARDS_DATA = [
    (0.00, 1.25, ["Uy oldingizmi,"]),
    (1.25, 2.50, ["hech kimga aytmang."]),
    (2.50, 3.75, ["Ishga kirdingizmi,"]),
    (3.75, 5.00, ["hech kimga aytmang."]),
    (5.00, 6.25, ["Lavozim oshdimi,"]),
    (6.25, 7.50, ["hech kimga aytmang."]),
    (7.50, 9.85, ["Jimlik orzularni asraydi."]),
    (9.85, 12.55, ["Har bir qadamingizni", "oshkor qilmang."]),
    (12.55, 15.10, ["Ko'p orzular", "harakat kamligidan emas,"]),
    (15.10, 17.90, ["noto'g'ri odamlarga erta", "aytilganidan barbod bo'ladi."]),
    (17.90, 22.10, ["Ba'zilar yuzingizga kuladi,", "ammo ich-ichidan hasad qiladi."]),
    (22.10, 26.15, ["Ular yuksalishingizni xohlaydi,", "faqat ulardan ustun bo'lmasangiz bas."]),
    (26.15, 28.00, ["Rejangizni asrang."]),
    (28.00, 30.25, ["Va unutmang:", "jimlik — bu kuch!"])
]
