"""Guard: Remotion makes every picture; Python never draws or animates one.

Python may still *process* real media (decode, analyse, crop, resize, encode, inpaint, upscale);
it may not create design: no PIL drawing or fonts, no OpenCV drawing, no MoviePy / matplotlib,
no ffmpeg text, transitions or generated graphics.
"""
import re
from pathlib import Path

SRC = Path(__file__).resolve().parent.parent / "src"

FORBIDDEN = {
    r"\bImageDraw\b": "PIL drawing",
    r"\bImageFont\b": "PIL text",
    r"\bcv2\.(putText|rectangle|circle|line|ellipse|polylines|fillPoly|arrowedLine)\b": "OpenCV drawing",
    r"\bmoviepy\b": "MoviePy",
    r"\bmatplotlib\b": "matplotlib",
    r"drawtext=|drawbox=|(?<![\w])subtitles=|xfade=transition|zoompan=": "ffmpeg drawing / transitions",
}


def test_python_sources_never_draw():
    hits = []
    for py in sorted(SRC.rglob("*.py")):
        text = py.read_text(encoding="utf-8")
        for pat, what in FORBIDDEN.items():
            for m in re.finditer(pat, text):
                line = text.count("\n", 0, m.start()) + 1
                hits.append(f"{py.relative_to(SRC.parent)}:{line}: {what} ({m.group(0)})")
    assert not hits, "Python must not draw; move this to a Remotion composition:\n" + "\n".join(hits)


def test_every_picture_has_a_remotion_composition():
    root = (SRC.parent / "studio" / "src" / "Root.tsx").read_text(encoding="utf-8")
    ids = re.findall(r'id="(\w+)"', root)
    assert sorted(ids) == sorted(("DocFilm", "DocShort", "DocCover", "DocShortCover", "MedExplainer", "ClinicCard", "MedThumbnail", "MedIcons",
                                  "DubCover", "DubLabel", "SubtitleCard"))


def test_no_still_script_leaves_its_bundle_behind():
    """`bundle()` alone leaves up to 1 GB in the temporary folder at every run: the scripts take tempBundle(), which removes it."""
    scripts = SRC.parent / "studio" / "scripts"
    direct = [f.name for f in sorted(scripts.glob("*.[cm]js")) if f.name != "temp-bundle.cjs" and re.search(r"(?<!\w)bundle\(", f.read_text(encoding="utf-8"))]
    assert not direct, f"use tempBundle() of studio/scripts/temp-bundle.cjs: {direct}"
    assert 'process.on("exit"' in (scripts / "temp-bundle.cjs").read_text(encoding="utf-8")
