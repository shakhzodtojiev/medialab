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
from src.animation import (
    DESIGN_TEMPLATES,
    AnimationEngine,
    RemotionStudioBridge,
    StoryboardBuilder,
    SUPPORTED_THEMES,
    get_design,
    init_project_from_design,
    list_designs,
    resolve_theme_name,
    scaffold_design_files,
)
from src.animation.designs import DESIGNS_DIR, PREVIEWS_DIR
from src.animation.primitives import THEMES


class TestDesignTemplates(unittest.TestCase):
    EXPECTED_DESIGNS = (
        "tech_neon",
        "editorial_gold",
        "corporate_clean",
        "viral_kinetic",
        "apple_keynote",
        "emerald_heritage",
        "editorial_white",
        "brand_story",
        "crimson_collage",
    )

    def test_all_designs_registered_in_python_and_tsx(self):
        self.assertEqual(set(DESIGN_TEMPLATES.keys()), set(self.EXPECTED_DESIGNS))
        themes_ts = (ROOT_DIR / "studio" / "src" / "themes.ts").read_text(encoding="utf-8")
        for did in self.EXPECTED_DESIGNS:
            tpl = get_design(did)
            self.assertEqual(tpl.id, did)
            self.assertIn(did, SUPPORTED_THEMES)
            self.assertIn(did, THEMES)
            self.assertIn(f"{did}:", themes_ts)
            self.assertEqual(resolve_theme_name(did), did)

        self.assertIs(ml.list_designs, list_designs)
        self.assertIs(ml.DESIGN_TEMPLATES, DESIGN_TEMPLATES)

    def test_storyboard_builder_accepts_design_parameter(self):
        proj = (
            StoryboardBuilder("ux_demo", "UX Demo", design="corporate_clean")
            .add_title("s0", "Assalomu alaykum.", "UX DEMO", badge="DIZAYN")
            .add_outro("s1", "Xulosa.", "YAKUN", subtitle="Toza uslub")
            .build()
        )
        self.assertEqual(proj.theme, "corporate_clean")

    def test_starter_templates_and_previews_exist(self):
        for did in self.EXPECTED_DESIGNS:
            sb_json = DESIGNS_DIR / f"{did}.json"
            prev_mp4 = PREVIEWS_DIR / f"{did}.mp4"
            prev_jpg = PREVIEWS_DIR / f"{did}.jpg"
            prev_9x16_mp4 = PREVIEWS_DIR / f"{did}_9x16.mp4"
            prev_9x16_jpg = PREVIEWS_DIR / f"{did}_9x16.jpg"
            self.assertTrue(sb_json.exists(), f"Missing starter JSON: {sb_json}")
            self.assertTrue(prev_mp4.exists(), f"Missing 16:9 preview MP4: {prev_mp4}")
            self.assertTrue(prev_jpg.exists(), f"Missing 16:9 preview JPG: {prev_jpg}")
            self.assertTrue(prev_9x16_mp4.exists(), f"Missing 9:16 preview MP4: {prev_9x16_mp4}")
            self.assertTrue(prev_9x16_jpg.exists(), f"Missing 9:16 preview JPG: {prev_9x16_jpg}")
            self.assertGreater(prev_mp4.stat().st_size, 50_000)
            self.assertGreater(prev_9x16_mp4.stat().st_size, 50_000)
            data = json.loads(sb_json.read_text(encoding="utf-8"))
            self.assertEqual(data["theme"], did)
            self.assertIn("concept", {sc["scene_type"] for sc in data["scenes"]})

    def test_init_project_from_design_and_scaffold(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp = Path(tmpdir)
            written = scaffold_design_files(tmp / "scaff")
            self.assertEqual(set(written.keys()), set(self.EXPECTED_DESIGNS))

            custom_sb = tmp / "my_video" / "storyboard.json"
            out = init_project_from_design(
                "viral_kinetic",
                output_path=custom_sb,
                project_name="my_viral_clip",
                title="TEZKOR FAKTLAR",
            )
            self.assertEqual(out, custom_sb)
            payload = json.loads(out.read_text(encoding="utf-8"))
            self.assertEqual(payload["name"], "my_viral_clip")
            self.assertEqual(payload["theme"], "viral_kinetic")
            self.assertEqual(payload["title"], "TEZKOR FAKTLAR")

    def test_cli_designs_and_design_override(self):
        res = subprocess.run(
            [sys.executable, "-m", "src", "designs", "list"],
            capture_output=True,
            text=True,
            cwd=str(ROOT_DIR),
        )
        self.assertEqual(res.returncode, 0)
        for did in self.EXPECTED_DESIGNS:
            self.assertIn(did, res.stdout)

        with tempfile.TemporaryDirectory() as tmpdir:
            tmp = Path(tmpdir)
            sb_path = init_project_from_design("tech_neon", output_path=tmp / "sb.json", project_name="_test_override")
            with patch.object(RemotionStudioBridge, "prepare_timeline", return_value=(tmp / "t.json", {"name": "_test_override", "scenes": [], "words": []})), \
                 patch.object(RemotionStudioBridge, "render_remotion", return_value=tmp / "o.mp4"), \
                 patch.object(RemotionStudioBridge, "render_thumbnail_still", return_value=tmp / "o.jpg"), \
                 patch("src.animation.remotion_bridge.VideoBuilder.embed_cover_art"):
                # Verify --design / design= overrides theme cleanly without error
                import shutil
                try:
                    RemotionStudioBridge.build(sb_path, output_path=tmp / "o.mp4", design="apple_keynote", use_tts=False, use_whisper=False)
                finally:
                    shutil.rmtree(ROOT_DIR / "data" / "jobs" / "_test_override", ignore_errors=True)


if __name__ == "__main__":
    unittest.main()
