import unittest
from pathlib import Path
import sys

ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))

from src.navoiy_engine import NavoiyTTSEngine, unwrap_state_dict
from uztts.normalize import normalize


class TestNavoiyEngine(unittest.TestCase):
    def test_text_normalization(self):
        text = "Soat 14:30 da 2-qavatga keldik."
        norm = normalize(text, mode="infer")
        self.assertIn("o'n to'rt o'ttiz", norm)
        self.assertIn("ikkinchi qavat", norm)

    def test_apostrophe_canonicalization(self):
        text = "oʻzbekiston va gʻalaba"
        norm = normalize(text, mode="infer")
        self.assertIn("o'zbekiston", norm)
        self.assertIn("g'alaba", norm)

    def test_unwrap_state_dict(self):
        nested = {"model": {"llm": {"weight": 123}}}
        unwrapped = unwrap_state_dict(nested)
        self.assertEqual(unwrapped, {"weight": 123})

    def test_emotion_lookup(self):
        emotions_file = ROOT_DIR / "navoiy-tts" / "emotions_40h.json"
        entries, lookup = NavoiyTTSEngine._load_emotions(emotions_file)
        self.assertGreater(len(entries), 0)
        self.assertIn("calm", lookup)
        self.assertIn("xotirjam", lookup)
        self.assertIn("happy", lookup)
        self.assertIn("warm", lookup)


if __name__ == "__main__":
    unittest.main()
