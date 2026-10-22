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

# Script Phrasing & Timings (100% faithful translation and millisecond-accurate sync)
SCRIPT_SEGMENTS = [
    {"start": 0.00, "end": 2.45, "text": "Uy oldingizmi, hech kimga aytmang.", "rate": "+10%"},
    {"start": 2.55, "end": 4.95, "text": "Yangi ishga kirdingizmi, hech kimga aytmang.", "rate": "+10%"},
    {"start": 5.05, "end": 7.30, "text": "Lavozimingiz oshdimi, hech kimga aytmang.", "rate": "+10%"},
    {"start": 7.40, "end": 8.95, "text": "Jimlik orzularni asraydi.", "rate": "+5%"},
    {"start": 9.05, "end": 10.65, "text": "Har bir narsaga ham tomoshabin shart emas.", "rate": "+15%"},
    {"start": 10.75, "end": 15.25, "text": "Ko'p orzular harakat yetishmaganidan emas, balki noto'g'ri odamlarga erta aytilganidan barbod bo'ladi.", "rate": "+15%"},
    {"start": 15.35, "end": 19.15, "text": "Ba'zilar yuzingizga kuladi, ammo qalbida hasad o'sadi.", "rate": "+5%"},
    {"start": 19.25, "end": 22.85, "text": "Ular muvaffaqiyatingizni xohlaydi, faqat o'zlaridan ustun bo'lmasangiz bas.", "rate": "+10%"},
    {"start": 23.00, "end": 24.65, "text": "Rejalaringizni asrang.", "rate": "+5%"},
    {"start": 24.75, "end": 26.45, "text": "Halovatingizni asrang.", "rate": "+5%"},
    {"start": 26.55, "end": 29.80, "text": "Va unutmang: jimlik — bu kuch!", "rate": "+10%"}
]

# Subtitle Card Texts and Timings (15 synchronized cards mapping exactly to visual scenes)
SUBTITLE_CARDS_DATA = [
    (0.00, 1.25, ["Uy oldingizmi,"]),
    (1.25, 2.45, ["hech kimga aytmang."]),
    (2.55, 3.75, ["Yangi ishga kirdingizmi,"]),
    (3.75, 4.95, ["hech kimga aytmang."]),
    (5.05, 6.15, ["Lavozimingiz oshdimi,"]),
    (6.15, 7.30, ["hech kimga aytmang."]),
    (7.40, 8.95, ["Jimlik orzularni asraydi."]),
    (9.05, 10.65, ["Har bir narsaga ham", "tomoshabin shart emas."]),
    (10.75, 12.80, ["Ko'p orzular", "harakat yetishmaganidan emas,"]),
    (12.80, 15.25, ["noto'g'ri odamlarga erta", "aytilganidan barbod bo'ladi."]),
    (15.35, 19.15, ["Ba'zilar yuzingizga kuladi,", "ammo qalbida hasad o'sadi."]),
    (19.25, 22.85, ["Ular muvaffaqiyatingizni xohlaydi,", "faqat ulardan ustun bo'lmasangiz bas."]),
    (23.00, 24.65, ["Rejalaringizni asrang."]),
    (24.75, 26.45, ["Halovatingizni asrang."]),
    (26.55, 30.15, ["Va unutmang:", "jimlik — bu kuch!"])
]
