import unittest
import tempfile
from pathlib import Path
import sys

ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))

from src.core.manifest import JobManifest, SpeechSegment, SubtitleCard


class TestJobManifest(unittest.TestCase):
    def test_default_config_manifest(self):
        m = JobManifest.from_default_config()
        self.assertEqual(m.name, "default_short")
        self.assertEqual(m.speaker, "donolik_sari")
        self.assertEqual(len(m.speech_segments), 12)
        self.assertEqual(len(m.subtitle_cards), 17)
        self.assertEqual(m.subtitle_cards[0].start, 0.0)
        self.assertEqual(m.subtitle_cards[-1].end, 999.0)

    def test_save_and_load(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            file_path = Path(tmpdir) / "test_manifest.json"
            original = JobManifest(
                name="custom_video",
                input_video="data/input/why_algorithms.mp4",
                speaker="donolik_sari",
                default_emotion="calm",
                clean_watermark=True,
                speech_segments=[
                    SpeechSegment(start=1.0, end=4.0, text="Sinov qatori.", source_text="Test sentence.")
                ],
                subtitle_cards=[
                    SubtitleCard(start=0.0, end=4.0, lines=["Sinov", "qatori."])
                ]
            )
            original.save(file_path)
            self.assertTrue(file_path.exists())

            loaded = JobManifest.load(file_path)
            self.assertEqual(loaded.name, "custom_video")
            self.assertEqual(loaded.speaker, "donolik_sari")
            self.assertEqual(len(loaded.speech_segments), 1)
            self.assertEqual(loaded.speech_segments[0].source_text, "Test sentence.")
            self.assertEqual(loaded.subtitle_cards[0].lines, ["Sinov", "qatori."])

    def test_auto_generate_subtitle_cards(self):
        m = JobManifest(
            name="auto_test",
            input_video="data/input/why_algorithms.mp4",
            speech_segments=[
                SpeechSegment(0.0, 3.5, "Jimlik orzularni asraydi, hech kimga aytmang."),
                SpeechSegment(3.8, 8.0, "Ba'zilar yuzingizga kuladi, ammo qalbida hasad saqlaydi.")
            ]
        )
        cards = m.auto_generate_subtitle_cards(max_chars_per_line=24)
        self.assertGreaterEqual(len(cards), 2)
        # Card 0 must start at 0.00
        self.assertEqual(cards[0].start, 0.0)
        # Final card must end at 999.00
        self.assertEqual(cards[-1].end, 999.0)
        # Check text content exists
        self.assertTrue(len(cards[0].lines) > 0)


if __name__ == "__main__":
    unittest.main()
