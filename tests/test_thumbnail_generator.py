import os
import shutil
import unittest
from pathlib import Path
from PIL import Image

ROOT_DIR = Path(__file__).resolve().parent.parent

from src.thumbnail_generator import ThumbnailGenerator, PRESET_VARIANTS


class TestThumbnailGenerator(unittest.TestCase):
    def setUp(self):
        self.test_dir = ROOT_DIR / "data" / "input" / ".test_thumbs"
        self.test_dir.mkdir(parents=True, exist_ok=True)
        self.test_img_path = self.test_dir / "test_thumb_temp.jpg"
        # Create a mock 1280x720 image
        img = Image.new("RGB", (1280, 720), color=(200, 200, 200))
        img.save(self.test_img_path)
        self.out_thumb = self.test_dir / "test_thumb_out.jpg"

    def tearDown(self):
        if self.test_dir.exists():
            shutil.rmtree(self.test_dir, ignore_errors=True)

    def test_preset_variants_defined(self):
        self.assertIn("1", PRESET_VARIANTS)
        self.assertIn("2", PRESET_VARIANTS)
        self.assertIn("3", PRESET_VARIANTS)
        self.assertIn("4", PRESET_VARIANTS)
        for k, v in PRESET_VARIANTS.items():
            self.assertTrue(v["t1"])
            self.assertTrue(v["t2"])
            self.assertTrue(v["t3"])

    def test_render_uzbek_thumbnail(self):
        out = ThumbnailGenerator.render_uzbek_thumbnail(
            base_image_path=self.test_img_path,
            output_path=self.out_thumb,
            text1="TEST ALGORITM",
            text2="TEST ASOSCHISI",
            text3="TEST AL-XORAZMIY",
        )
        self.assertTrue(out.exists())
        res_img = Image.open(out)
        self.assertEqual(res_img.size, (1280, 720))

    def test_render_social_platforms(self):
        for plat, expected_size in [
            ("instagram", (1080, 1080)),
            ("reels", (1080, 1920)),
            ("feed", (1080, 1350)),
            ("youtube", (1280, 720)),
        ]:
            dest = self.test_dir / f"test_{plat}.jpg"
            out = ThumbnailGenerator.render_social_thumbnail(
                base_image_path=self.test_img_path,
                output_path=dest,
                platform=plat,
                text1="TEST 1",
                text2="TEST 2",
                text3="TEST 3",
            )
            self.assertTrue(out.exists())
            with Image.open(out) as img:
                self.assertEqual(img.size, expected_size)

    def test_extract_video_frame_and_best_frame(self):
        video_sample = ROOT_DIR / "data" / "input" / "why_algorithms.mp4"
        if not video_sample.exists():
            return
        frame_out = ROOT_DIR / "data" / "input" / "test_frame_extracted.jpg"
        best_p = ThumbnailGenerator.extract_best_frame(video_sample, output_path=frame_out)
        self.assertTrue(best_p.exists())
        with Image.open(best_p) as img:
            self.assertGreater(img.size[0], 0)
            self.assertGreater(img.size[1], 0)
        frame_out.unlink(missing_ok=True)


if __name__ == "__main__":
    unittest.main()
