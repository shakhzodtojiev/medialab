"""
Exact word timing of a voiced take: ElevenLabs forced alignment of the known text to the audio
(`elevenlabs forced-alignment create`, the signed-in CLI; the clinic uses ElevenLabs only).

The text is known (we wrote it), so this is alignment, not recognition: every word gets the moment the voice
says it, within a frame or two, even names and numbers the Uzbek ASR mishears. The answer is kept beside the take
(`<take>.align.json`, tied to the text), so mixing again costs nothing. Used for captions that follow the voice
word by word (src/films/captions.py).

`align(..., local=True)` finds the times on this computer with the local Uzbek Whisper, to about a tenth of a second and
without credits: for a filmed person's own words (a shot with `live`), which never leave this computer, and for a long
video's subtitle file. Such an answer is marked, so a Short that uses the same take still asks for the exact one.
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


def align(wav: str | Path, text: str, local: bool = False) -> list[Word]:
    """Words of `text` with their start/end (s) in `wav`; a dash joins the word before it. `local`: found on this
    computer and never sent anywhere (an exact answer already there is taken as it is)."""
    wav = Path(wav)
    cache = wav.with_suffix(".align.json")
    words = None
    if cache.exists() and cache.stat().st_mtime >= wav.stat().st_mtime:
        d = json.loads(cache.read_text(encoding="utf-8"))
        words = d["words"] if d.get("text") == text and (local or not d.get("local")) else None
    if words is None:
        words = (_local if local else _request)(wav, text)
        cache.write_text(json.dumps({"text": text, "words": words, **({"local": True} if local else {})}, ensure_ascii=False, indent=1), encoding="utf-8")
    tokens = text.split()  # the caption shows our own spelling, one aligned word per written word
    if len(words) != len(tokens):
        raise RuntimeError(f"alignment words do not match the text of {wav.name}: {[w['text'] for w in words]}")
    return _keep_dashes([Word(t, round(float(w["start"]), 3), round(float(w["end"]), 3)) for t, w in zip(tokens, words)])


def _local(wav: Path, text: str) -> list[dict]:
    """The words' times without a service: the Uzbek Whisper is given the known text, and the attention of its decoder to
    the sound says where each word is (the way Whisper makes word times)."""
    import numpy as np
    import torch

    from src.voice.uzbek_asr import UzbekASR

    asr = UzbekASR()
    processor, model = asr._load()
    sound = asr._load_audio_16k(wav)
    sec = len(sound) / 16000
    if sec > 30:
        raise RuntimeError(f"{wav.name} is {sec:.0f} s long, the local word timing reads 30 s")
    tok = processor.tokenizer
    words = text.split()
    ids = [tok.encode(" " + w, add_special_tokens=False) for w in words]
    head = [model.config.decoder_start_token_id, *(i for _, i in tok.get_decoder_prompt_ids(language="uz", task="transcribe"))]
    given = torch.tensor([head + [i for w in ids for i in w] + [tok.eos_token_id]]).to(model.device)  # the recogniser may stand on the GPU
    feats = processor(sound, sampling_rate=16000, return_tensors="pt").input_features.to(model.device)
    with torch.inference_mode():
        seen = model(feats, decoder_input_ids=given, output_attentions=True).cross_attentions
    frames = max(1, min(1500, round(sec * 50)))  # 20 ms each
    heads = getattr(model.generation_config, "alignment_heads", None) or [[layer, h] for layer in range(len(seen) // 2, len(seen)) for h in range(seen[0].shape[1])]
    m = torch.stack([seen[layer][0, h, len(head) - 1:-1, :frames] for layer, h in heads]).cpu().numpy()  # the row that says the next token
    m = (m - m.mean(axis=1, keepdims=True)) / (m.std(axis=1, keepdims=True) + 1e-9)
    cost = -m.mean(axis=0)
    n, k = cost.shape
    best = np.full((n + 1, k + 1), np.inf)
    best[0, 0] = 0
    step = np.zeros((n + 1, k + 1), dtype=int)
    for j in range(1, k + 1):
        for i in range(1, n + 1):
            opts = (best[i - 1, j - 1], best[i - 1, j], best[i, j - 1])
            step[i, j] = int(np.argmin(opts))
            best[i, j] = cost[i - 1, j - 1] + opts[step[i, j]]
    first = [k] * (n + 1)
    i, j = n, k
    while i > 0 and j > 0:
        first[i - 1] = j - 1
        i, j = (i - 1, j - 1) if step[i, j] == 0 else (i - 1, j) if step[i, j] == 1 else (i, j - 1)
    out, at = [], 0
    for w, w_ids in zip(words, ids):
        a, b = first[at] * 0.02, (first[at + len(w_ids)] if at + len(w_ids) < n else k) * 0.02
        out.append({"text": w, "start": round(a, 3), "end": round(min(sec, max(b, a + 0.06)), 3)})
        at += len(w_ids)
    return out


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
