import sys
from pathlib import Path

# Add project root to sys.path
ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))

from src.core.config import (
    ROOT_DIR, DATA_DIR, OUTPUT_DIR, VOICES_DIR
)
from src.voice.tts import NavoiyTTSEngine, TTSEngine
from src.remotion import subtitles

def test_project_structure():
    print("Checking directories...")
    for d in [DATA_DIR, OUTPUT_DIR, VOICES_DIR]:  # data/input is made when a video is downloaded
        assert d.exists(), f"Directory missing: {d}"
    print("All directories verified!")

def test_subtitle_cards_are_remotion_stills(tmp_path, monkeypatch):
    """Plates go to Remotion's SubtitleCard as one batch: blank base first, then one per card."""
    seen = []
    monkeypatch.setattr(subtitles.bridge, "stills", lambda jobs: seen.extend(jobs) or [Path(j["output"]) for j in jobs])
    layout = {"card_width": 900, "card_height": 240, "border_thickness": 12, "base_font_size": 50}
    paths = subtitles.render_cards([(0.0, 1.0, ["Салом", "дунё"]), (1.0, 2.0, ["Иккинчи"])], tmp_path, layout=layout)
    assert [p.name for p in paths] == ["blank_card.png", "card_0.png", "card_1.png"]
    assert {j["composition"] for j in seen} == {"SubtitleCard"}
    assert seen[0]["props"]["lines"] == [] and seen[1]["props"]["lines"] == ["Салом", "дунё"]
    assert (seen[1]["props"]["width"], seen[1]["props"]["height"], seen[1]["props"]["baseFont"]) == (900, 240, 50)


def test_tts_engine_import():
    print("Testing TTS engine classes...")
    assert TTSEngine is NavoiyTTSEngine
    print("TTS engine verified!")

def test_four_voice_profiles_registered():
    from src.voice.speaker_manager import SpeakerManager
    speakers = SpeakerManager.list_speakers()
    assert len(speakers) == 4, f"Expected 4 voice profiles, found {len(speakers)}"
    ids = {s.id for s in speakers}
    assert ids == {"donolik_sari", "najot_nur", "nurli_media", "afzal_rafiqov"}
    for sp in speakers:
        assert sp.exists(), f"Voice audio missing for {sp.id}: {sp.resolved_audio_path}"

if __name__ == "__main__":
    print("Running project self-test...")
    test_project_structure()
    test_tts_engine_import()
    print("All tests passed successfully!")
