import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np
import soundfile as sf

ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))

import medialab as ml
from src.animation import (
    DEFAULT_SFX_BY_DESIGN,
    DESIGN_TEMPLATES,
    SFX_TEMPLATES,
    SFXGenerator,
    choreograph_timeline_sfx,
    get_sfx_template,
    list_sfx_templates,
    render_sfx_demo,
    resolve_sfx_template,
)
from src.animation.sfx_templates import CORE_SFX_PACK_DIR, SFX_TEMPLATES_DIR


class TestSFXTemplates(unittest.TestCase):
    EXPECTED_KINDS = (
        "whoosh",
        "pop",
        "impact",
        "chime",
        "tick",
        "riser",
        "sub_drop",
        "shimmer",
        "camera_shutter",
        "typewriter",
        "marker_swipe",
        "stamp",
        "glitch_blip",
        "page_flip",
    )

    EXPECTED_TEMPLATES = (
        "collage_studio",
        "brand_cinema",
        "editorial_minimal",
        "cyber_hud",
        "documentary_warm",
        "viral_punch",
        "silent",
    )

    def test_all_14_sound_effects_and_custom_wav_override(self):
        self.assertEqual(set(SFXGenerator.SUPPORTED_KINDS), set(self.EXPECTED_KINDS))
        bank = SFXGenerator.build_bank(sample_rate=48000)
        for kind in self.EXPECTED_KINDS:
            clip = bank[kind]
            self.assertEqual(clip.ndim, 2)
            self.assertEqual(clip.shape[1], 2)
            self.assertGreater(np.max(np.abs(clip)), 0.05)

        # Verify custom WAV pack override cleanly replaces synthesized sound
        with tempfile.TemporaryDirectory() as tmp:
            custom_dir = Path(tmp)
            sine = np.sin(2.0 * np.pi * 440.0 * np.linspace(0, 0.25, 12000, endpoint=False)).astype(np.float32) * 0.5
            sf.write(str(custom_dir / "camera_shutter.wav"), sine, 48000, subtype="PCM_16")
            bank_override = SFXGenerator.build_bank(sample_rate=48000, custom_dir=custom_dir)
            self.assertEqual(len(bank_override["camera_shutter"]), 12000)

    def test_sfx_templates_paired_to_all_designs(self):
        self.assertEqual(set(SFX_TEMPLATES.keys()), set(self.EXPECTED_TEMPLATES))
        self.assertEqual(len(list_sfx_templates()), len(self.EXPECTED_TEMPLATES))
        for design_id in DESIGN_TEMPLATES:
            tpl = resolve_sfx_template(design_name=design_id)
            self.assertIsNotNone(tpl)
            self.assertIn(tpl.id, SFX_TEMPLATES)

        self.assertEqual(DEFAULT_SFX_BY_DESIGN["crimson_collage"], "collage_studio")
        self.assertEqual(DEFAULT_SFX_BY_DESIGN["brand_story"], "brand_cinema")
        self.assertEqual(get_sfx_template("none").id, "silent")
        self.assertIs(ml.SFX_TEMPLATES, SFX_TEMPLATES)

    def test_choreography_applies_sfx_template_mapping_and_silent_mode(self):
        sample_entries = [
            {
                "id": "s0",
                "sceneType": "title",
                "startFrame": 0,
                "durationFrames": 90,
                "visual": {"metrics": [{"label": "A", "value": "1"}]},
            },
            {
                "id": "s1",
                "sceneType": "outro",
                "startFrame": 90,
                "durationFrames": 90,
                "visual": {"takeaways": ["Tez"]},
            },
        ]
        collage_cues = choreograph_timeline_sfx(
            sample_entries,
            fps=30,
            total_duration_sec=6.0,
            design_name="crimson_collage",
        )
        kinds = {c.kind for c in collage_cues}
        # crimson_collage -> collage_studio swaps sub_drop->stamp, pop->camera_shutter, whoosh->marker_swipe
        self.assertIn("stamp", kinds)
        self.assertIn("camera_shutter", kinds)
        self.assertIn("marker_swipe", kinds)

        silent_cues = choreograph_timeline_sfx(
            sample_entries,
            fps=30,
            total_duration_sec=6.0,
            sfx_preset="silent",
        )
        self.assertEqual(silent_cues, [])

    def test_templates_sfx_scaffold_assets_exist_and_are_valid(self):
        catalog_path = SFX_TEMPLATES_DIR / "catalog.json"
        self.assertTrue(catalog_path.exists(), f"Missing SFX catalog: {catalog_path}")
        catalog = json.loads(catalog_path.read_text(encoding="utf-8"))
        for kind in self.EXPECTED_KINDS:
            wav_p = CORE_SFX_PACK_DIR / f"{kind}.wav"
            self.assertTrue(wav_p.exists(), f"Missing core SFX WAV: {wav_p}")
            info = sf.info(str(wav_p))
            self.assertEqual(info.samplerate, 48000)
            self.assertEqual(info.channels, 2)

        for tid in self.EXPECTED_TEMPLATES:
            tjson = SFX_TEMPLATES_DIR / tid / "template.json"
            self.assertTrue(tjson.exists(), f"Missing SFX template config: {tjson}")
            if tid != "silent":
                demo = SFX_TEMPLATES_DIR / tid / "demo_mix.wav"
                self.assertTrue(demo.exists(), f"Missing SFX demo WAV: {demo}")
                self.assertGreater(sf.info(str(demo)).duration, 2.5)
        self.assertEqual(set(catalog["templates"].keys()), set(self.EXPECTED_TEMPLATES))

    def test_cli_sfx_list_and_render_demo(self):
        proc = subprocess.run(
            [sys.executable, "-m", "src.cli", "sfx", "list"],
            cwd=str(ROOT_DIR),
            capture_output=True,
            text=True,
        )
        self.assertEqual(proc.returncode, 0, msg=proc.stderr)
        for tid in ("collage_studio", "brand_cinema", "camera_shutter", "marker_swipe"):
            self.assertIn(tid, proc.stdout)

        with tempfile.TemporaryDirectory() as tmp:
            out_wav = render_sfx_demo("camera_shutter", Path(tmp) / "shutter.wav")
            self.assertTrue(out_wav.exists())
            self.assertEqual(sf.info(str(out_wav)).samplerate, 48000)


if __name__ == "__main__":
    unittest.main()
