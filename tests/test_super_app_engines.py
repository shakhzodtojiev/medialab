import tempfile
import unittest
from pathlib import Path
from PIL import Image

ROOT_DIR = Path(__file__).resolve().parent.parent

from src import sdk as ml


class TestSuperAppEngines(unittest.TestCase):
    def setUp(self):
        self.temp_dir = Path(tempfile.mkdtemp(prefix="medialab_test_engines_"))

    def tearDown(self):
        import shutil
        if self.temp_dir.exists():
            shutil.rmtree(self.temp_dir)

    def test_sdk_exports(self):
        self.assertEqual(ml.__version__, "3.0.0")
        self.assertTrue(hasattr(ml, "video"))
        self.assertTrue(hasattr(ml, "audio"))
        self.assertTrue(hasattr(ml, "image"))
        self.assertTrue(hasattr(ml, "linguistics"))
        self.assertTrue(hasattr(ml, "voices"))
        self.assertTrue(callable(ml.dub))
        self.assertTrue(callable(ml.status))

    def test_linguistics_normalize(self):
        text = "1986-yil 15-mayda 25 ta algoritm va shanba kuni aytgan gaplari."
        norm = ml.linguistics.normalize(text)
        self.assertIn("ming to'qqiz yuz sakson oltinchi", norm)
        tts_fmt = ml.linguistics.apply_orthoepy(norm)
        self.assertIn("shamba", tts_fmt)
        self.assertIn("aytkan", tts_fmt)

    def test_linguistics_export_srt_and_vtt(self):
        from src.core.manifest import SpeechSegment
        segs = [
            SpeechSegment(start=1.0, end=3.5, text="Salom dunyo!"),
            SpeechSegment(start=4.0, end=6.2, text="Bu ikkinchi qator."),
        ]
        srt_file = self.temp_dir / "test.srt"
        vtt_file = self.temp_dir / "test.vtt"

        ml.linguistics.export_srt(segs, srt_file)
        ml.linguistics.export_vtt(segs, vtt_file)

        self.assertTrue(srt_file.exists())
        self.assertTrue(vtt_file.exists())
        srt_content = srt_file.read_text()
        vtt_content = vtt_file.read_text()
        self.assertIn("00:00:01,000 --> 00:00:03,500", srt_content)
        self.assertIn("WEBVTT", vtt_content)
        self.assertIn("00:00:01.000 --> 00:00:03.500", vtt_content)

        # Ensure millisecond carry-over near whole second never outputs ",1000"
        from src.voice.linguistics_engine import _format_timestamp
        self.assertEqual(_format_timestamp(1.9999), "00:00:02,000")

    def test_video_engine_typing_and_vectorized_trim_silence(self):
        import typing
        import numpy as np
        from src.audio.audio_mixer import AudioMixer

        hints = typing.get_type_hints(ml.video.extract_candidates)
        self.assertIn("return", hints)

        sr = 24000
        sig = np.zeros(sr * 2, dtype=np.float32)
        sig[sr // 2 : sr + sr // 2] = 0.25 * np.sin(2.0 * np.pi * 220.0 * np.linspace(0, 1, sr))
        trimmed = AudioMixer.trim_silence(sig, sr)
        self.assertLess(len(trimmed), len(sig))
        self.assertGreater(len(trimmed), int(sr * 0.9))

    def test_image_crop_and_optimize(self):
        # Create a mock 1200x800 image
        mock_img = Image.new("RGB", (1200, 800), color=(100, 150, 200))
        img_path = self.temp_dir / "mock_img.jpg"
        mock_img.save(img_path)

        # 1:1 crop
        cropped_1x1 = self.temp_dir / "cropped_1x1.jpg"
        ml.image.crop_social(img_path, cropped_1x1, aspect_ratio="1:1")
        self.assertTrue(cropped_1x1.exists())
        with Image.open(cropped_1x1) as img:
            self.assertEqual(img.size, (800, 800))

        # Optimize
        optimized = self.temp_dir / "optimized.webp"
        ml.image.optimize(img_path, optimized, max_width=600, quality=80)
        self.assertTrue(optimized.exists())
        with Image.open(optimized) as img:
            self.assertEqual(img.size[0], 600)

    def test_cli_subcommands_dispatch(self):
        import subprocess
        import sys

        # Test video --help
        res = subprocess.run(
            [sys.executable, "-m", "src", "video", "--help"],
            capture_output=True,
            text=True,
            cwd=str(ROOT_DIR),
        )
        self.assertEqual(res.returncode, 0)
        self.assertIn("extract-audio", res.stdout)

        # Test subtitles --help
        res = subprocess.run(
            [sys.executable, "-m", "src", "subtitles", "--help"],
            capture_output=True,
            text=True,
            cwd=str(ROOT_DIR),
        )
        self.assertEqual(res.returncode, 0)
        self.assertIn("export-srt", res.stdout)

    def test_video_derived_thumbnail(self):
        video_sample = ROOT_DIR / "data" / "input" / "why_algorithms.mp4"
        if not video_sample.exists():
            return
        out_thumb = self.temp_dir / "vid_thumb_reels.jpg"
        ml.image.thumbnail_from_video(
            video_path=video_sample,
            output_path=out_thumb,
            platform="reels",
            variant="1",
        )
        self.assertTrue(out_thumb.exists())
        with Image.open(out_thumb) as img:
            self.assertEqual(img.size, (1080, 1920))

    def test_image_upscale_ai(self):
        realesr_bin = ROOT_DIR / "pretrained_models" / "realesrgan" / "realesrgan-ncnn-vulkan"
        if not realesr_bin.exists():
            self.skipTest("Real-ESRGAN binary not installed")

        # Create a tiny 64x64 test image
        mock_img = Image.new("RGB", (64, 64), color=(200, 100, 50))
        img_path = self.temp_dir / "tiny_sample.jpg"
        mock_img.save(img_path)

        out_upscaled = self.temp_dir / "tiny_sample_2x.jpg"
        ml.image.upscale_ai(img_path, out_upscaled, scale=2, model_name="realesr-animevideov3")
        self.assertTrue(out_upscaled.exists())
        with Image.open(out_upscaled) as img:
            self.assertEqual(img.size, (128, 128))


if __name__ == "__main__":
    unittest.main()
