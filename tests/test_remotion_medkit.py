"""Remotion MedKit bridge: storyboard -> props, template coverage, bit-exact audio reuse, QA gate."""
import json
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import pytest

from src.films import remotion_medkit as mk

ROOT = Path(__file__).resolve().parent.parent
HAS_FFMPEG = shutil.which("ffmpeg") is not None


def _storyboard():
    return {
        "title": "Demo", "fps": 25, "theme": "corporate_clean", "transition_sec": 0.35,
        "scenes": [
            {"id": "a", "scene_type": "illustrated", "start": 0.35, "end": 5.0, "narration": "x",
             "visual": {"heading": "Ҳа", "art": {"name": "morcellation"},
                        "bullets": [{"icon": "laser", "title": "t1", "at": 0.2}, {"icon": "doctor", "title": "t2", "color": [220, 38, 38]}]}},
            {"id": "b", "scene_type": "comparison", "start": 5.0, "end": 9.0,
             "visual": {"left": {"facts": [{"icon": "blood_drop", "text": "k"}]}, "right": {"facts": []}}},
            {"id": "c", "scene_type": "outro", "start": 9.0, "end": 12.5,
             "visual": {"title": "T", "takeaways": ["a", "b"], "takeaway_icons": ["shield_check", "blood_drop"]}},
        ],
    }


class BuildPayloadTests(unittest.TestCase):
    def test_payload_shape_and_timing(self):
        p = mk.build_payload(_storyboard(), "demo", "jobs/demo/audio.m4a", 12.6)
        self.assertEqual((p["width"], p["height"], p["fps"]), (1920, 1080, 25))
        self.assertEqual(p["durationSec"], 12.6)  # audio longer than last scene wins
        self.assertEqual([s["type"] for s in p["scenes"]], ["illustrated", "comparison", "outro"])
        self.assertEqual(p["scenes"][0]["start"], 0.35)
        self.assertEqual(p["audio"], "jobs/demo/audio.m4a")

    def test_accents_and_icons_injected(self):
        p = mk.build_payload(_storyboard(), "demo", None)
        b0, b1 = p["scenes"][0]["visual"]["bullets"]
        self.assertEqual(b0["accent"], p["accents"]["primary"])  # cycle index 0
        self.assertEqual(b1["accent"], "#dc2626")  # explicit colour wins
        self.assertEqual(b0["icon"], "laser")
        self.assertNotIn("icon_src", b0)  # pictograms are SVG components now, no PNG files
        art = p["scenes"][0]["visual"]["art"]
        self.assertEqual((art["lab_icon"], art["lab_accent"]), ("microscope", p["accents"]["success"]))
        fact = p["scenes"][1]["visual"]["left"]["facts"][0]
        self.assertEqual(fact["icon"], "blood_drop")
        out = p["scenes"][2]["visual"]
        self.assertEqual(out["takeaway_icons"], ["shield_check", "blood_drop"])
        self.assertEqual(len(out["takeaway_accents"]), 2)

    def test_unknown_pictogram_fails_export(self):
        sb = _storyboard()
        sb["scenes"][0]["visual"]["bullets"][0]["icon"] = "no_such_icon"
        with self.assertRaises(ValueError):
            mk.build_payload(sb, "demo", None)

    def test_icon_library_is_svg_and_matches_theme(self):
        names = mk.icon_names()
        self.assertGreaterEqual(len(names), 30)
        self.assertIn("microscope", names)
        theme = (ROOT / "studio" / "src" / "medkit" / "theme.ts").read_text(encoding="utf-8")
        for key, rgb in mk.ACCENTS.items():
            self.assertIn(f'{key}: "{mk._hex(rgb)}"', theme)

    def test_source_storyboard_not_mutated(self):
        sb = _storyboard()
        mk.build_payload(sb, "demo", None)
        self.assertNotIn("accent", sb["scenes"][0]["visual"]["bullets"][0])

    def test_unsupported_type_raises(self):
        sb = _storyboard()
        sb["scenes"][1]["scene_type"] = "hologram"
        with self.assertRaisesRegex(ValueError, "no Remotion template"):
            mk.build_payload(sb, "demo", None)

    def test_untimed_scene_raises(self):
        sb = _storyboard()
        del sb["scenes"][0]["end"]
        with self.assertRaisesRegex(ValueError, "resolved"):
            mk.build_payload(sb, "demo", None)


class TemplateCoverageTests(unittest.TestCase):
    def test_every_supported_scene_has_a_template(self):
        src = (ROOT / "studio/src/medkit/scenes/templates.tsx").read_text(encoding="utf-8")
        block = src[src.index("export const TEMPLATES"):]
        keys = set(re.findall(r"^\s+(\w+):", block, re.M))
        self.assertEqual(keys, set(mk.SUPPORTED_SCENES))

    def test_hero_art_registry(self):
        src = (ROOT / "studio/src/medkit/art/heroes.tsx").read_text(encoding="utf-8")
        for name in ("anatomy", "prostate_section", "morcellation"):
            self.assertIn(f"{name}:", src)

    def test_fonts_have_uzbek_cyrillic(self):
        theme = (ROOT / "studio/src/medkit/theme.ts").read_text(encoding="utf-8")
        self.assertGreaterEqual(theme.count('"cyrillic-ext"'), 2)

    def test_composition_registered(self):
        root = (ROOT / "studio/src/Root.tsx").read_text(encoding="utf-8")
        self.assertIn(f'id="{mk.COMPOSITION_ID}"', root)

    def test_clinic_end_card_in_every_film(self):
        root = (ROOT / "studio/src/Root.tsx").read_text(encoding="utf-8")
        self.assertIn('id="ClinicCard"', root)
        for comp in ("studio/src/medkit/MedExplainer.tsx", "studio/src/docfilm/DocFilm.tsx"):
            src = (ROOT / comp).read_text(encoding="utf-8")
            self.assertIn("<ClinicEndCard", src)
            self.assertIn("filmFrames(", src)
        brand = (ROOT / "studio/src/medkit/brand.ts").read_text(encoding="utf-8")
        for fact in ("+998 99 504-03-03", "https://yangizamon.uz", "Бештут кўчаси, 7А", "+99899 504 03 03"):
            self.assertIn(fact, brand)

    def test_a_video_ends_with_the_last_thing_it_shows(self):
        """Shots are laid at rounded frames; a length rounded up left one empty frame at the end (2026-12-27)."""
        for comp in ("medkit/MedExplainer.tsx", "docfilm/DocFilm.tsx", "docfilm/DocShort.tsx"):
            src = (ROOT / "studio/src" / comp).read_text(encoding="utf-8")
            length = re.search(r"durationInFrames: (.+),", src).group(1)
            self.assertNotIn("Math.ceil", length, comp)
            self.assertIn("filmFrames(", length, comp)
        card = (ROOT / "studio/src/medkit/ClinicCard.tsx").read_text(encoding="utf-8")
        self.assertEqual(card.count("clinicSpan(filmSec, fps, timing)"), 2)  # the card itself and the film's length

    def test_clinic_music_bed_extends_with_crossfade(self):
        import tempfile
        import numpy as np
        import soundfile as sf
        from src.films import clinic_card as cc

        with tempfile.TemporaryDirectory() as d:
            src, out = Path(d) / "m.wav", Path(d) / "o.wav"
            sr = 8000
            tone = 0.3 * np.sin(2 * np.pi * 220 * np.arange(30 * sr) / sr).astype(np.float32)
            sf.write(str(src), np.stack([tone, tone], 1), sr)
            cc.extend_music(src, 70.0, out, cut_at=29.0, loop_from=5.0, xfade=2.0)
            data, sr2 = sf.read(str(out))
            self.assertEqual(sr2, sr)
            self.assertAlmostEqual(len(data) / sr, 70.0, places=2)
            self.assertGreater(np.abs(data[-sr:]).max(), 0.1)  # music still playing at the very end

    def test_render_job_takes_composition(self):
        import inspect
        sig = inspect.signature(mk.render_job)
        self.assertEqual(sig.parameters["composition"].default, mk.COMPOSITION_ID)


@unittest.skipUnless(HAS_FFMPEG, "ffmpeg required")
class AudioReuseTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.src = self.tmp / "src.mp4"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "color=c=white:s=160x90:r=25:d=2.03",
                        "-f", "lavfi", "-i", "sine=f=440:d=2.01", "-c:v", "libx264", "-c:a", "aac", "-b:a", "128k",
                        "-shortest", str(self.src)], check=True)
        self.pic = self.tmp / "pic.mp4"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "color=c=blue:s=160x90:r=25:d=2.04",
                        "-c:v", "libx264", str(self.pic)], check=True)

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_mux_keeps_audio_bit_identical(self):
        m4a = self.tmp / "audio.m4a"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(self.src), "-vn", "-map", "0:a:0", "-c:a", "copy", str(m4a)], check=True)
        out = mk.mux_audio(self.pic, m4a, self.tmp / "out.mp4")
        self.assertEqual(mk.audio_packets_md5(out), mk.audio_packets_md5(self.src))

    def test_export_job_extracts_audio_from_video(self):
        sb = self.tmp / "storyboard.json"
        story = _storyboard()
        story["scenes"] = story["scenes"][:1]
        story["scenes"][0]["visual"] = {"heading": "x"}
        story["scenes"][0]["end"] = 2.0
        sb.write_text(json.dumps(story), encoding="utf-8")
        with patch.object(mk, "PUBLIC_DIR", self.tmp / "public"):
            props = mk.export_job(sb, self.src, "unit")
            data = json.loads(props.read_text(encoding="utf-8"))
            self.assertEqual(data["audio"], "jobs/unit/audio.m4a")
            self.assertEqual(mk.audio_packets_md5(self.tmp / "public/jobs/unit/audio.m4a"), mk.audio_packets_md5(self.src))

    def test_publish_rejects_changed_audio(self):
        other = self.tmp / "other.mp4"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(self.pic), "-f", "lavfi", "-i", "sine=f=880:d=2",
                        "-c:v", "copy", "-c:a", "aac", str(other)], check=True)
        pending = self.tmp / "v.qa_pending.mp4"
        shutil.copy(other, pending)
        final = self.tmp / "v.mp4"
        rep = mk.publish(pending, final, audio_source=self.src, allow_freeze=True)
        self.assertFalse(rep["passed"])
        self.assertFalse(rep["audio_identical"])
        self.assertFalse(final.exists())
        self.assertTrue((self.tmp / "v.REJECTED.mp4").exists())


if __name__ == "__main__":
    unittest.main()


def test_thumbnail_variants_match_studio_template():
    tsx = (mk.STUDIO_DIR / "src" / "medkit" / "Thumbnail.tsx").read_text(encoding="utf-8")
    m = re.search(r"THUMB_VARIANTS: ThumbVariant\[\] = \[([^\]]+)\]", tsx)
    assert m, "THUMB_VARIANTS missing in Thumbnail.tsx"
    assert tuple(re.findall(r'"(\w+)"', m.group(1))) == mk.THUMB_VARIANTS


def test_render_thumbnail_rejects_unknown_variant(tmp_path):
    with pytest.raises(ValueError):
        mk.render_thumbnail(tmp_path / "cover.jpg", variant="nope")


def test_default_video_output_never_overwrites_owner_file(tmp_path):
    """A new master for a film the owner already has goes beside it as `<title> (new).mp4`."""
    folder = tmp_path / "prostataadenomasi" / "Простата аденомаси"
    first = mk.default_video_output(folder)
    assert first == folder / "Простата аденомаси.mp4"
    folder.mkdir(parents=True)
    first.write_bytes(b"owner film")
    second = mk.default_video_output(folder)
    assert second.name == "Простата аденомаси (new).mp4" and second.parent == folder
    assert mk.in_output_dir(folder, tmp_path) and not mk.in_output_dir(tmp_path.parent, tmp_path)


def medkit_command(monkeypatch, *argv):
    """Runs `medialab remotion …` without Remotion; returns the finished files it would write."""
    pytest.importorskip("scipy")  # the CLI imports every command module
    from src.cli import app

    made = []
    monkeypatch.setattr(mk, "render_job", lambda *a, **k: None)
    monkeypatch.setattr(mk, "publish", lambda pending, final, **k: made.append(Path(final)) or {"passed": True})
    monkeypatch.setattr(mk, "render_thumbnail", lambda output, **k: made.append(Path(output)) or Path(output))
    monkeypatch.setattr(mk, "embed_cover", lambda cover, videos: made.extend(map(Path, videos)))
    monkeypatch.setattr(mk, "WORK_ROOT", Path(tempfile.mkdtemp()))
    monkeypatch.setattr(sys, "argv", ["medialab", "remotion", *argv])
    app.main()
    return made


def test_a_master_lands_in_its_projects_folder(monkeypatch):
    out = mk.OUTPUT_DIR / "prostataadenomasi" / "Простата аденомаси" / "Простата аденомаси.mp4"
    assert medkit_command(monkeypatch, "render", "job", "--project", "prostataadenomasi", "--title", "Простата аденомаси") == [out]
    for missing in (["--title", "Простата аденомаси"], ["--project", "prostataadenomasi"],
                    ["--project", "prostataadenomasi", "--title", "Простата — лазер билан даволаш"]):
        with pytest.raises(SystemExit):
            medkit_command(monkeypatch, "render", "job", *missing)


@pytest.mark.parametrize("project,script,clinic", [("yangizamonurologiya", "latin", True), ("shakhzodtojiev", "latin", False)])
def test_the_clinics_end_card_closes_its_own_films_only(monkeypatch, tmp_path, project, script, clinic):
    from src.core.projects import get_project

    props = tmp_path / "jobs" / "job" / "props.json"
    props.parent.mkdir(parents=True)
    props.write_text('{"scenes": [], "durationSec": 1}', encoding="utf-8")
    monkeypatch.setattr(mk, "PUBLIC_DIR", tmp_path)
    drawn = []

    def remotion(cmd, **_kw):
        drawn.append(json.loads(Path(next(a.removeprefix("--props=") for a in cmd if a.startswith("--props="))).read_text(encoding="utf-8")))
        Path(next(a for a in cmd if a.endswith(".picture.mp4"))).write_bytes(b"")

    monkeypatch.setattr(mk.subprocess, "run", remotion)
    monkeypatch.setattr(mk, "_lambda_env", dict)
    for render in (mk.render_job, mk.render_job_lambda):
        render("job", tmp_path / "out.mp4", project=get_project(project))
    assert [(d["script"], d["clinic"]) for d in drawn] == [(script, clinic)] * 2


def test_a_cover_is_named_by_its_film(monkeypatch, tmp_path):
    film = tmp_path / "Простата.mp4"
    assert medkit_command(monkeypatch, "thumbnail", "--video", str(film)) == [film.with_suffix(".jpg"), film]
    with pytest.raises(SystemExit):
        medkit_command(monkeypatch, "thumbnail")
