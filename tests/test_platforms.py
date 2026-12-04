import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))

import medialab as ml
from src.animation import AnimationEngine, RemotionStudioBridge, init_project_from_design, render_design_preview
from src.platforms import (
    FORMAT_CHOICES,
    PLATFORM_SPECS,
    detect_platform_from_dimensions,
    resolve_platform,
)


class TestYouTubeAndInstagramPlatforms(unittest.TestCase):
    def test_canonical_platform_specs_and_aliases(self):
        yt = resolve_platform("youtube")
        self.assertEqual((yt.width, yt.height), (1920, 1080))
        self.assertEqual(yt.composition_id, "ViralExplainer16x9")
        self.assertEqual(yt.thumbnail_composition_id, "ViralThumbnail4K")
        self.assertEqual(yt.scaled_dimensions("4k"), (3840, 2160))

        for alias in ("instagram", "reels", "shorts", "9:16", "ig"):
            ig = resolve_platform(alias)
            self.assertEqual(ig.id, "instagram")
            self.assertEqual((ig.width, ig.height), (1080, 1920))
            self.assertEqual(ig.composition_id, "ViralShorts9x16")
            self.assertEqual(ig.thumbnail_composition_id, "ViralThumbnail9x16")
            self.assertEqual(ig.scaled_dimensions("4k"), (2160, 3840))

        feed = resolve_platform("feed")
        self.assertEqual((feed.width, feed.height), (1080, 1350))
        self.assertEqual(feed.composition_id, "InstagramFeed4x5")
        self.assertEqual(feed.thumbnail_composition_id, "ViralThumbnail4x5")

        sq = resolve_platform("square")
        self.assertEqual((sq.width, sq.height), (1080, 1080))
        self.assertEqual(sq.composition_id, "InstagramSquare1x1")
        self.assertEqual(sq.thumbnail_composition_id, "ViralThumbnail1x1")

        self.assertIs(ml.PLATFORM_SPECS, PLATFORM_SPECS)
        self.assertIs(ml.resolve_platform, resolve_platform)

    def test_detect_platform_from_dimensions(self):
        self.assertEqual(detect_platform_from_dimensions(1920, 1080).id, "youtube")
        self.assertEqual(detect_platform_from_dimensions(3840, 2160).id, "youtube")
        self.assertEqual(detect_platform_from_dimensions(1080, 1920).id, "instagram")
        self.assertEqual(detect_platform_from_dimensions(720, 1280).id, "instagram")
        self.assertEqual(detect_platform_from_dimensions(1080, 1350).id, "feed")
        self.assertEqual(detect_platform_from_dimensions(1080, 1080).id, "square")

    def test_engine_resolution_presets_include_youtube_and_instagram(self):
        self.assertEqual(AnimationEngine.resolve_dimensions("youtube"), (1920, 1080))
        self.assertEqual(AnimationEngine.resolve_dimensions("instagram"), (1080, 1920))
        self.assertEqual(AnimationEngine.resolve_dimensions("feed"), (1080, 1350))
        self.assertEqual(AnimationEngine.resolve_dimensions("square"), (1080, 1080))
        self.assertEqual(AnimationEngine.resolve_dimensions("4k_vertical"), (2160, 3840))

    def test_remotion_root_registers_all_youtube_and_instagram_compositions(self):
        root_tsx = (ROOT_DIR / "studio" / "src" / "Root.tsx").read_text(encoding="utf-8")
        for comp_id in (
            "ViralExplainer16x9",
            "ViralShorts9x16",
            "InstagramFeed4x5",
            "InstagramSquare1x1",
            "ViralThumbnail4K",
            "ViralThumbnail9x16",
            "ViralThumbnail4x5",
            "ViralThumbnail1x1",
        ):
            self.assertIn(comp_id, root_tsx)

    def test_init_project_with_format_and_preview_composition_dispatch(self):
        with tempfile.TemporaryDirectory() as tmp:
            sb_ig = Path(tmp) / "ig.json"
            init_project_from_design("brand_story", output_path=sb_ig, video_format="instagram")
            data_ig = json.loads(sb_ig.read_text(encoding="utf-8"))
            self.assertEqual(data_ig["resolution"], "reels")

            sb_feed = Path(tmp) / "feed.json"
            init_project_from_design("crimson_collage", output_path=sb_feed, video_format="feed")
            data_feed = json.loads(sb_feed.read_text(encoding="utf-8"))
            self.assertEqual(data_feed["resolution"], "feed")

            rendered_calls = []

            def fake_render_video(composition_id, output_path, **kwargs):
                Path(output_path).write_bytes(b"fake_mp4")
                rendered_calls.append(("video", composition_id, Path(output_path).name))
                return Path(output_path)

            def fake_render_still(output_path, composition_id, **kwargs):
                Path(output_path).write_bytes(b"fake_jpg")
                rendered_calls.append(("still", composition_id, Path(output_path).name))
                return Path(output_path)

            with (
                patch.object(RemotionStudioBridge, "render_remotion", side_effect=fake_render_video),
                patch.object(RemotionStudioBridge, "render_thumbnail_still", side_effect=fake_render_still),
                patch("src.video_builder.VideoBuilder.embed_cover_art"),
            ):
                render_design_preview("crimson_collage", video_format="instagram", output_dir=Path(tmp))
                render_design_preview("crimson_collage", video_format="feed", output_dir=Path(tmp))
                render_design_preview("crimson_collage", video_format="square", output_dir=Path(tmp))

            self.assertIn(("video", "ViralShorts9x16", "crimson_collage_9x16.mp4"), rendered_calls)
            self.assertIn(("still", "ViralThumbnail9x16", "crimson_collage_9x16.jpg"), rendered_calls)
            self.assertIn(("video", "InstagramFeed4x5", "crimson_collage_4x5.mp4"), rendered_calls)
            self.assertIn(("still", "ViralThumbnail4x5", "crimson_collage_4x5.jpg"), rendered_calls)
            self.assertIn(("video", "InstagramSquare1x1", "crimson_collage_1x1.mp4"), rendered_calls)
            self.assertIn(("still", "ViralThumbnail1x1", "crimson_collage_1x1.jpg"), rendered_calls)

    def test_cli_formats_command(self):
        proc = subprocess.run(
            [sys.executable, "-m", "src.cli", "formats"],
            cwd=str(ROOT_DIR),
            capture_output=True,
            text=True,
        )
        self.assertEqual(proc.returncode, 0, msg=proc.stderr)
        for token in ("youtube", "instagram", "feed", "square", "1920x1080", "1080x1920", "1080x1350", "1080x1080"):
            self.assertIn(token, proc.stdout)
        self.assertEqual(set(FORMAT_CHOICES), {"youtube", "instagram", "reels", "shorts", "feed", "square"})


if __name__ == "__main__":
    unittest.main()
