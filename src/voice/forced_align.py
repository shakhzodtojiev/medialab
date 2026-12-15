"""
Exact word timing of a voiced take: forced alignment of the known Uzbek (Latin) text to the audio with the
multilingual MMS aligner (torchaudio `MMS_FA`, wav2vec2 CTC, CC-BY-NC 4.0 weights downloaded once, ~1.2 GB).

The text is known (we wrote it), so this is alignment, not recognition: every word gets the moment the voice
says it, within a frame or two (20 ms), even names and numbers the Uzbek ASR mishears. Used for captions that
follow the voice word by word (src/films/viral_voice.py).
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

_APOS = re.compile(r"[ʻʼ’‘`´]")


@dataclass
class Word:
    text: str  # the word as written (punctuation kept), for the caption
    start: float
    end: float


def _letters(word: str) -> str:
    """the aligner's alphabet: a-z and the apostrophe (o' g' ' of Uzbek Latin)"""
    w = _APOS.sub("'", word.lower())
    return re.sub(r"[^a-z']", "", w).strip("'") or ""


_bundle = None


def _model():
    global _bundle
    if _bundle is None:
        import torchaudio

        b = torchaudio.pipelines.MMS_FA
        _bundle = (b, b.get_model(with_star=False).eval(), b.get_tokenizer(), b.get_aligner())
    return _bundle


def align(wav: str | Path, text: str) -> list[Word]:
    """Words of `text` with their start/end (s) in `wav`; a dash joins the word before it."""
    import soundfile as sf
    import torch
    import torchaudio

    bundle, model, tokenizer, aligner = _model()
    audio, sr = sf.read(str(wav), dtype="float32", always_2d=True)
    x = torch.from_numpy(audio.mean(axis=1)).unsqueeze(0)
    if sr != bundle.sample_rate:
        x = torchaudio.functional.resample(x, sr, bundle.sample_rate)
    tokens = [t for t in text.split() if _letters(t)]
    with torch.inference_mode():
        emission, _ = model(x)
        spans = aligner(emission[0], tokenizer([_letters(t) for t in tokens]))
    sec = x.shape[1] / emission.shape[1] / bundle.sample_rate  # seconds per emission frame
    words = [Word(t, round(s[0].start * sec, 3), round(s[-1].end * sec, 3)) for t, s in zip(tokens, spans)]
    return _keep_dashes(text, words)


def _keep_dashes(text: str, words: list[Word]) -> list[Word]:
    """a dash between words ("ellik bir — oltmish") stays in the caption, after the word before it"""
    out, it = [], iter(words)
    for t in text.split():
        if _letters(t):
            out.append(next(it))
        elif out:
            out[-1] = Word(f"{out[-1].text} {t}", out[-1].start, out[-1].end)
    return out


if __name__ == "__main__":
    import sys

    for w in align(sys.argv[1], sys.argv[2]):
        print(f"{w.start:6.2f} {w.end:6.2f}  {w.text}")
