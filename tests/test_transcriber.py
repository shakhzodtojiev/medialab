import unittest
import tempfile
from pathlib import Path
import sys

ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))

from src.transcriber import AudioTranscriber
from src.manifest import JobManifest


class TestTranscriber(unittest.TestCase):
    def test_create_manifest_from_video_structure(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            out_manifest = Path(tmpdir) / "test_manifest.json"
            video_path = ROOT_DIR / "data" / "input" / "why_algorithms.mp4"

            manifest = AudioTranscriber.create_manifest_from_video(
                video_path=video_path,
                manifest_output_path=out_manifest,
                speaker="donolik_sari",
                transcribe=False,
            )

            self.assertTrue(out_manifest.exists())
            self.assertEqual(manifest.name, "why_algorithms")
            self.assertEqual(manifest.speaker, "donolik_sari")
            self.assertIsNotNone(manifest.layout)
            self.assertEqual(manifest.layout["card_width"], 1306)
            self.assertEqual(manifest.layout["overlay_y"], 821)

            loaded = JobManifest.load(out_manifest)
            self.assertEqual(loaded.name, "why_algorithms")


if __name__ == "__main__":
    unittest.main()
