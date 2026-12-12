import unittest
import tempfile
from pathlib import Path
import sys

ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))

from src.dubbing.transcriber import AudioTranscriber
from src.core.manifest import JobManifest


class TestTranscriber(unittest.TestCase):
    def test_create_manifest_from_video_structure(self):
        import subprocess

        with tempfile.TemporaryDirectory() as tmpdir:
            out_manifest = Path(tmpdir) / "test_manifest.json"
            video_path = ROOT_DIR / "data" / "input" / "why_algorithms.mp4"
            expected_name = "why_algorithms"
            if not video_path.exists():
                video_path = Path(tmpdir) / "sample_1080p.mp4"
                expected_name = "sample_1080p"
                subprocess.run(
                    [
                        "ffmpeg", "-y", "-f", "lavfi", "-i", "color=c=black:s=1920x1080:r=25:d=1",
                        "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo",
                        "-shortest", "-c:v", "libx264", "-c:a", "aac", str(video_path),
                    ],
                    check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                )

            manifest = AudioTranscriber.create_manifest_from_video(
                video_path=video_path,
                manifest_output_path=out_manifest,
                speaker="donolik_sari",
                transcribe=False,
            )

            self.assertTrue(out_manifest.exists())
            self.assertEqual(manifest.name, expected_name)
            self.assertEqual(manifest.speaker, "donolik_sari")
            self.assertIsNotNone(manifest.layout)
            self.assertEqual(manifest.layout["card_width"], 1306)
            self.assertEqual(manifest.layout["overlay_y"], 821)

            loaded = JobManifest.load(out_manifest)
            self.assertEqual(loaded.name, expected_name)


if __name__ == "__main__":
    unittest.main()
