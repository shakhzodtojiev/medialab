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
VOICES_DIR = DATA_DIR / "voices"



def shown(path: Path) -> str:
    """a path as printed: relative to the repo, or ~/… for the Downloads folder"""
    p = Path(path)
    for base, label in ((ROOT_DIR, ""), (Path.home(), "~/")):
        if p.is_relative_to(base):
            return label + str(p.relative_to(base))
    return str(p)


DEFAULT_SPEAKER = "donolik_sari"

# Subtitle Card Design Specifications
CARD_WIDTH = 818
CARD_HEIGHT = 220
CARD_BORDER_THICKNESS = 16
CARD_BORDER_COLOR = (210, 203, 206, 255)  # Light grey
CARD_BG_COLOR = (33, 25, 26, 255)         # Dark grey/black
CARD_TEXT_COLOR = (255, 255, 255, 255)     # Crisp white
CARD_OVERLAY_X = 131
CARD_OVERLAY_Y = 972
