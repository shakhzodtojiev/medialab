import sys
from pathlib import Path

# Add project root to sys.path
ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))

from src.config import (
    ROOT_DIR, DATA_DIR, INPUT_DIR, OUTPUT_DIR, AUDIO_DIR,
    STEMS_DIR, TTS_SEGMENTS_DIR, CLONED_DIR, MIXED_DIR, SUBTITLES_DIR
)
from src.tts_engine import TTSEngine
from src.subtitle_cards import SubtitleCardRenderer
from src.audio_mixer import AudioMixer

def test_project_structure():
    print("Checking directories...")
    for d in [DATA_DIR, INPUT_DIR, OUTPUT_DIR, AUDIO_DIR, STEMS_DIR, TTS_SEGMENTS_DIR, CLONED_DIR, MIXED_DIR, SUBTITLES_DIR]:
        assert d.exists(), f"Directory missing: {d}"
    print("All directories verified!")

def test_subtitle_card_render():
    print("Testing subtitle card rendering...")
    renderer = SubtitleCardRenderer()
    test_card = SUBTITLES_DIR / "test_card.png"
    renderer.render_card(["Test O'zbekcha", "Subtitr qatori"], test_card)
    assert test_card.exists(), "Test card was not created"
    test_card.unlink()
    print("Subtitle card rendering verified!")

def test_tts_engine_quick():
    print("Testing TTS generation...")
    tts = TTSEngine()
    test_audio = TTS_SEGMENTS_DIR / "test_tts.mp3"
    tts.generate_segment("Test ovoz tekshiruvi.", test_audio)
    assert test_audio.exists(), "TTS audio was not generated"
    test_audio.unlink()
    print("TTS generation verified!")

if __name__ == "__main__":
    print("Running project self-test...")
    test_project_structure()
    test_subtitle_card_render()
    test_tts_engine_quick()
    print("All tests passed successfully!")
