import unittest
from pathlib import Path
import sys

ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))

from src.media.video_analyzer import VideoAnalyzer, VideoMetadata


class TestVideoAnalyzer(unittest.TestCase):
    def test_probe_default_video(self):
        import subprocess
        import tempfile

        video_path = ROOT_DIR / "data" / "input" / "why_algorithms.mp4"
        if video_path.exists():
            meta = VideoAnalyzer.probe(video_path)
            self.assertEqual(meta.width, 1920)
            self.assertEqual(meta.height, 1080)
            self.assertEqual(meta.aspect_ratio, "16:9")
            self.assertFalse(meta.is_vertical)
            self.assertAlmostEqual(meta.duration, 188.0, delta=1.0)
            self.assertEqual(meta.fps, 25.0)
        else:
            with tempfile.TemporaryDirectory() as tmpdir:
                sample = Path(tmpdir) / "sample_1080p.mp4"
                subprocess.run(
                    [
                        "ffmpeg", "-y", "-f", "lavfi", "-i", "color=c=black:s=1920x1080:r=25:d=1",
                        "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo",
                        "-shortest", "-c:v", "libx264", "-c:a", "aac", str(sample),
                    ],
                    check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                )
                meta = VideoAnalyzer.probe(sample)
                self.assertEqual(meta.width, 1920)
                self.assertEqual(meta.height, 1080)
                self.assertEqual(meta.aspect_ratio, "16:9")
                self.assertFalse(meta.is_vertical)
                self.assertAlmostEqual(meta.duration, 1.0, delta=0.3)
                self.assertEqual(meta.fps, 25.0)

    def test_calculate_layout_vertical(self):
        meta = VideoMetadata(
            width=1080,
            height=1920,
            duration=30.0,
            fps=30.0,
            aspect_ratio="9:16",
            is_vertical=True
        )
        layout = VideoAnalyzer.calculate_layout(meta)

        self.assertEqual(layout.card_width, 818)
        self.assertEqual(layout.card_height, 220)
        self.assertEqual(layout.overlay_x, 131)
        self.assertEqual(layout.overlay_y, 972)
        self.assertEqual(layout.border_thickness, 16)

    def test_calculate_layout_horizontal(self):
        meta = VideoMetadata(
            width=1920,
            height=1080,
            duration=60.0,
            fps=30.0,
            aspect_ratio="16:9",
            is_vertical=False
        )
        layout = VideoAnalyzer.calculate_layout(meta)

        self.assertGreater(layout.card_width, 1000)
        self.assertEqual(layout.card_height, 160)
        # Positioned in lower-third
        self.assertGreater(layout.overlay_y, 700)


if __name__ == "__main__":
    unittest.main()
