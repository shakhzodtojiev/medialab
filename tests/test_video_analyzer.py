import unittest
from pathlib import Path
import sys

ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))

from src.media.video_analyzer import VideoAnalyzer, VideoMetadata


class TestVideoAnalyzer(unittest.TestCase):
    def test_probe(self):
        import subprocess
        import tempfile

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
            self.assertEqual((meta.width, meta.height, meta.aspect_ratio), (1920, 1080, "16:9"))
            self.assertFalse(meta.is_vertical)
            self.assertAlmostEqual(meta.duration, 1.0, delta=0.3)
            self.assertEqual(meta.fps, 25.0)

    def test_frame_times(self):
        """A phone takes its pictures unevenly: here everything after the tenth comes 1/75 s late."""
        import subprocess
        import tempfile

        with tempfile.TemporaryDirectory() as tmpdir:
            sample = Path(tmpdir) / "phone.mp4"
            subprocess.run(
                [
                    "ffmpeg", "-y", "-f", "lavfi", "-i", "testsrc=s=64x64:r=30:d=1",
                    "-vf", "settb=1/600,setpts='N*20+if(gte(N,10),8,0)'", "-fps_mode", "passthrough",
                    "-enc_time_base", "1:600", "-video_track_timescale", "600", "-c:v", "libx264", "-bf", "2", str(sample),
                ],
                check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            )
            times = VideoAnalyzer.frame_times(sample)
        self.assertEqual(len(times), 30)
        for n, t in enumerate(times):
            self.assertAlmostEqual(t, n / 30 + (8 / 600 if n >= 10 else 0), delta=0.0005)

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
