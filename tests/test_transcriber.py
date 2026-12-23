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
            video_path = Path(tmpdir) / "sample_1080p.mp4"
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
                project="shakhzodtojiev",
                title="Jimlik kuchi",
            )

            self.assertTrue(out_manifest.exists())
            self.assertEqual(manifest.name, "sample_1080p")
            self.assertEqual(manifest.speaker, "donolik_sari")
            self.assertIsNotNone(manifest.layout)
            self.assertEqual(manifest.layout["card_width"], 1306)
            self.assertEqual(manifest.layout["overlay_y"], 821)

            loaded = JobManifest.load(out_manifest)
            self.assertEqual((loaded.name, loaded.project, loaded.title), ("sample_1080p", "shakhzodtojiev", "Jimlik kuchi"))


if __name__ == "__main__":
    unittest.main()
