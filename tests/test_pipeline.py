import sys
from pathlib import Path

# Add project root to sys.path
ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))

from src.config import (
    ROOT_DIR, DATA_DIR, INPUT_DIR, OUTPUT_DIR, AUDIO_DIR,
    STEMS_DIR, NAVOIY_DIR, MIXED_DIR, SUBTITLES_DIR, VOICES_DIR
)
from src.tts import NavoiyTTSEngine, TTSEngine
from src.subtitle_cards import SubtitleCardRenderer
from src.audio_mixer import AudioMixer
from src.ai_inpaint import AIWatermarkRemover

def test_project_structure():
    print("Checking directories...")
    for d in [DATA_DIR, INPUT_DIR, OUTPUT_DIR, AUDIO_DIR, STEMS_DIR, NAVOIY_DIR, MIXED_DIR, SUBTITLES_DIR, VOICES_DIR]:
        assert d.exists(), f"Directory missing: {d}"
    print("All directories verified!")

def test_subtitle_card_render():
    print("Testing subtitle card rendering...")
    renderer = SubtitleCardRenderer()
    test_card = SUBTITLES_DIR / "test_card.png"
    renderer.render_card(["Test O'zbekcha", "Subtitr qatori"], test_card)
    assert test_card.exists(), "Test card was not created"
    test_card.unlink()

    # Test blank base card rendering
    test_blank = SUBTITLES_DIR / "test_blank_card.png"
    renderer.render_card([], test_blank)
    assert test_blank.exists(), "Blank base card was not created"
    test_blank.unlink()
    print("Subtitle card rendering verified!")

def test_tts_engine_import():
    print("Testing TTS engine classes...")
    assert TTSEngine is NavoiyTTSEngine
    print("TTS engine verified!")

def test_three_voice_profiles_registered():
    from src.speaker_manager import SpeakerManager
    speakers = SpeakerManager.list_speakers()
    assert len(speakers) == 3, f"Expected 3 voice profiles, found {len(speakers)}"
    ids = {s.id for s in speakers}
    assert ids == {"donolik_sari", "najot_nur", "nurli_media"}
    for sp in speakers:
        assert sp.exists(), f"Voice audio missing for {sp.id}: {sp.resolved_audio_path}"

if __name__ == "__main__":
    print("Running project self-test...")
    test_project_structure()
    test_subtitle_card_render()
    test_tts_engine_import()
    print("All tests passed successfully!")
