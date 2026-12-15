"""
Exact word timing of a voiced take: ElevenLabs forced alignment of the known text to the audio
(`elevenlabs forced-alignment create`, the signed-in CLI; the clinic uses ElevenLabs only).

The text is known (we wrote it), so this is alignment, not recognition: every word gets the moment the voice
says it, within a frame or two, even names and numbers the Uzbek ASR mishears. The answer is kept beside the take
(`<take>.align.json`, tied to the text), so mixing again costs nothing. Used for captions that follow the voice
word by word (src/films/viral_voice.py).
"""

from __future__ import annotations

import json
import re
import subprocess
from dataclasses import dataclass
from pathlib import Path

_APOS = re.compile(r"[ʻʼ’‘`´]")


@dataclass
class Word:
    text: str  # the word as written (punctuation kept), for the caption
    start: float
    end: float


def _letters(word: str) -> str:
    return re.sub(r"[^\w']", "", _APOS.sub("'", word.lower())).strip("'")


def _request(wav: Path, text: str) -> list[dict]:
    res = subprocess.run(["elevenlabs", "forced-alignment", "create", "--file", str(wav), "--text", text, "--format", "json"],
                         capture_output=True, text=True, timeout=180)
    if res.returncode != 0:
        raise RuntimeError(f"ElevenLabs forced alignment failed: {res.stderr[:400]}")
    return [w for w in json.loads(res.stdout)["words"] if w["text"].strip()]


def align(wav: str | Path, text: str) -> list[Word]:
    """Words of `text` with their start/end (s) in `wav`; a dash joins the word before it."""
    wav = Path(wav)
    cache = wav.with_suffix(".align.json")
    words = None
    if cache.exists() and cache.stat().st_mtime >= wav.stat().st_mtime:
        d = json.loads(cache.read_text(encoding="utf-8"))
        words = d["words"] if d.get("text") == text else None
    if words is None:
        words = _request(wav, text)
        cache.write_text(json.dumps({"text": text, "words": words}, ensure_ascii=False, indent=1), encoding="utf-8")
    tokens = text.split()  # the caption shows our own spelling, one aligned word per written word
    if len(words) != len(tokens):
        raise RuntimeError(f"alignment words do not match the text of {wav.name}: {[w['text'] for w in words]}")
    return _keep_dashes([Word(t, round(float(w["start"]), 3), round(float(w["end"]), 3)) for t, w in zip(tokens, words)])


def _keep_dashes(words: list[Word]) -> list[Word]:
    """a dash between words ("ellik bir — oltmish") stays in the caption, after the word before it"""
    out: list[Word] = []
    for w in words:
        if _letters(w.text) or not out:
            out.append(w)
        else:
            out[-1] = Word(f"{out[-1].text} {w.text}", out[-1].start, out[-1].end)
    return out


if __name__ == "__main__":
    import sys

    for w in align(sys.argv[1], sys.argv[2]):
        print(f"{w.start:6.2f} {w.end:6.2f}  {w.text}")
