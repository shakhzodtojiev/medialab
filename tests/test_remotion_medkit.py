"""Remotion MedKit bridge: storyboard -> props, template coverage, bit-exact audio reuse, QA gate."""
import json
import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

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
            self.assertIn("withClinicSec(", src)
        brand = (ROOT / "studio/src/medkit/brand.ts").read_text(encoding="utf-8")
        for fact in ("+998 99 504-03-03", "https://yangizamon.uz", "Бештут кўчаси, 7А", "+99899 504 03 03"):
            self.assertIn(fact, brand)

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
    import re
    from src.films import remotion_medkit as mk

    tsx = (mk.STUDIO_DIR / "src" / "medkit" / "Thumbnail.tsx").read_text(encoding="utf-8")
    m = re.search(r"THUMB_VARIANTS: ThumbVariant\[\] = \[([^\]]+)\]", tsx)
    assert m, "THUMB_VARIANTS missing in Thumbnail.tsx"
    assert tuple(re.findall(r'"(\w+)"', m.group(1))) == mk.THUMB_VARIANTS


def test_render_thumbnail_rejects_unknown_variant(tmp_path):
    import pytest
    from src.films import remotion_medkit as mk

    with pytest.raises(ValueError):
        mk.render_thumbnail(tmp_path / "cover.jpg", variant="nope")


def test_clean_output_dir_keeps_only_finished_media(tmp_path):
    """One folder per film: loose finished files move into data/output/<title>/."""
    from src.films import remotion_medkit as mk

    keep = ["Film — HoLEP.mp4", "Film — HoLEP.jpg", "thumbnail.jpg", "Film — HoLEP.txt"]
    drop = [".DS_Store", "Film.qa_pending.mp4", "Film.picture.mp4", "Film.REJECTED.mp4",
            "Film.cover_temp.mp4", "audio.tmp.m4a", "notes.txt"]
    for n in keep + drop:
        (tmp_path / n).write_bytes(b"x")
    (tmp_path / "empty").mkdir()
    old = tmp_path / "Old film"
    (old / "scratch").mkdir(parents=True)
    (old / "Old film.mp4").write_bytes(b"x")
    (old / ".DS_Store").write_bytes(b"x")
    (old / "Old film.txt").write_bytes(b"x")
    (old / "notes.txt").write_bytes(b"x")
    (old / "Инстаграм").mkdir()
    (old / "Инстаграм" / "Old film.mp4").write_bytes(b"x")
    (old / "Инстаграм" / ".DS_Store").write_bytes(b"x")
    mk.clean_output_dir(tmp_path)
    assert sorted(p.name for p in tmp_path.iterdir()) == ["Film — HoLEP", "Old film", "thumbnail"]
    assert sorted(p.name for p in (tmp_path / "Film — HoLEP").iterdir()) == sorted(keep[:2] + keep[3:])
    assert sorted(p.name for p in old.iterdir()) == ["Old film.mp4", "Old film.txt", "Инстаграм"]
    assert [p.name for p in (old / "Инстаграм").iterdir()] == ["Old film.mp4"]


def test_clean_output_dir_keeps_the_text_of_a_decomposed_title(tmp_path):
    """macOS may store a title decomposed (й = и + ˘): its <title>.txt is still the film's own text."""
    import unicodedata

    from src.films import remotion_medkit as mk

    title = "Эски ва замонавий усуллар — Ўзбекистон"
    film = tmp_path / unicodedata.normalize("NFC", title)
    film.mkdir()
    (film / f"{unicodedata.normalize('NFC', title)}.mp4").write_bytes(b"x")
    (film / f"{unicodedata.normalize('NFD', title)}.txt").write_bytes(b"x")
    mk.clean_output_dir(tmp_path)
    assert len(list(film.iterdir())) == 2


def test_default_video_output_never_overwrites_owner_file(tmp_path):
    from src.films import remotion_medkit as mk

    first = mk.default_video_output("job", "Prostata — HoLEP", tmp_path)
    assert first == tmp_path / "Prostata — HoLEP" / "Prostata — HoLEP.mp4"
    first.parent.mkdir()
    first.write_bytes(b"x")
    second = mk.default_video_output("job", "Prostata — HoLEP", tmp_path)
    assert second == first.parent / "Prostata — HoLEP (new).mp4"
    assert mk.film_stem(second.name) == "Prostata — HoLEP"
    assert mk.default_video_output("job", None, tmp_path).name == "job.mp4"
    assert mk.in_output_dir(first.parent, tmp_path) and not mk.in_output_dir(tmp_path.parent, tmp_path)
