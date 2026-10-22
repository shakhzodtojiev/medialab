import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))

from src.voice_cloner import XTTSVoiceCloner
from src.config import STEMS_DIR, CLONED_DIR

def test_cloner_import():
    print("Initializing XTTS Voice Cloner...")
    cloner = XTTSVoiceCloner(device="cpu")
    assert cloner.tts is not None, "XTTS model failed to load"
    print("XTTS-v2 loaded successfully!")

if __name__ == "__main__":
    test_cloner_import()
