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
                                  "DubCover", "SubtitleCard"))
