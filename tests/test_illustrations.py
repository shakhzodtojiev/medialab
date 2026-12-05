"""Animated medical pictograms and hero illustrations render at any size and moment."""

from src.animation.illustrations import HEROES, ICONS, render_hero, render_icon
from src.animation.primitives import THEMES


def test_every_icon_renders_and_animates():
    th = THEMES["corporate_clean"]
    assert len(ICONS) >= 30
    for name in ICONS:
        a = render_icon(name, 96, 1.0, 0.0, th)
        b = render_icon(name, 96, 1.0, 0.37, th)
        assert a.size == (96, 96) and a.mode == "RGBA"
        assert a.getbbox() is not None
        assert b is not None
    assert render_icon("no_such_icon", 96, 1.0, 0.0, th) is None


def test_heroes_render_across_scene_progress():
    th = THEMES["corporate_clean"]
    params = {"anatomy": {"growth_from": 0.0, "growth": 1.0, "labels": {"bladder": "Қовуқ", "prostate": "Простата"}},
              "morcellation": {"labels": {"tissue": "Ажратилган тўқима", "tool": "Майдалагич", "lab": "2–3 ҳафта"}},
              "prostate_section": {"mode": "turp"}}
    for name in HEROES:
        for prog in (0.0, 0.3, 0.7, 1.0):
            img = render_hero(name, 240, prog, prog * 5, th, params.get(name))
            assert img.size == (240, 240)
    # the enlarged prostate is bigger than the healthy one: more prostate-coloured pixels
    small = render_hero("anatomy", 200, 1.0, 0.0, th, {"growth": 0.0})
    big = render_hero("anatomy", 200, 1.0, 0.0, th, {"growth": 1.0})

    def reddish(im):
        return sum(1 for r, g, b, a in im.getdata() if a > 200 and r > 190 and 80 < g < 140 and b < 120)

    assert reddish(big) > reddish(small) * 1.5


def test_hard_word_lexicon_flags_known_failures(tmp_path, monkeypatch):
    import json

    import src.tts_lexicon as lx

    lex = tmp_path / "lex.json"
    lex.write_text(json.dumps({"words": {
        "kateteri": {"fail_rate": 0.89, "attempts": 27, "heard": ["kateri"], "suggestion": "naycha"},
        "siydik": {"fail_rate": 0.15, "attempts": 134, "heard": [], "suggestion": ""},
    }}), encoding="utf-8")
    monkeypatch.setattr(lx, "load_lexicon", lambda path=str(lex): json.loads(lex.read_text())["words"])
    hits = lx.find_hard_words("So'ng siydik kateteri qo'yiladi.")
    assert [h.word for h in hits] == ["kateteri"]  # 'siydik' is below the 40 % fail threshold
    assert hits[0].suggestion == "naycha"


def test_draft_mode_renders_1080p(tmp_path, monkeypatch):
    import numpy as np
    import soundfile as sf

    from src.animation.engine import AnimationEngine, AnimationProject, AnimationScene

    monkeypatch.setenv("MEDIALAB_DRAFT", "1")
    wav = tmp_path / "a.wav"
    sf.write(str(wav), np.zeros(24000, dtype=np.float32), 24000)
    proj = AnimationProject(name="d", title="d", scenes=[AnimationScene(
        id="s", scene_type="illustrated", narration="x", visual={"heading": "H", "art": {"name": "anatomy"}},
        start=0.0, end=1.0)], resolution="4k")
    out = AnimationEngine.render_video(proj, audio_path=wav, output_path=tmp_path / "o.mp4", total_duration=0.4)
    import subprocess

    wh = subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                                  "stream=width,height", "-of", "csv=p=0", str(out)], text=True).strip()
    assert wh == "1920,1080"
