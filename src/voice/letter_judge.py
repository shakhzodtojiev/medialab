"""
What was really said, letter by letter.

The Whisper judge (`uzbek_asr`) knows the language and writes the official spelling whatever vowel it heard. This one
is a CTC model (`sarahai/uzbek-stt-3`, wav2vec2, Apache-2.0): it decides letters mostly from the sound, so it writes
"informetika" when that slip was made. In well-known loanwords it still leans to the spelling: a clear "algaritm" (first
formants of an a) came out as "algoritm" (2026-12-28), so both readings of a loanword have to count as right.
The text is known, so the better question is asked too: how well does it fit the sound (`fit`)? The idea of scoring
a known text is from ahmadjon-orifjonov/uzbek-speech-eval (MIT); o'/o and g'/g are its weak pair, the ear decides them.
The same question about one letter (`faint`): is the sound better explained with the r of "buyruqlarga" or without it?
"""

from __future__ import annotations

import re
from pathlib import Path
from typing import List, Tuple

import numpy as np

from src.voice.uzbek_asr import UzbekASR, error_rates, judge_device, normalize_for_scoring

MODEL = "sarahai/uzbek-stt-3"
REVISION = "66cbabb0941da64678170c1d0addc044f84c3d99"


def letter_errors(text: str, said: str) -> float:
    """Share of wrong letters; word borders are not judged, the model joins and splits words freely."""
    wanted, got = (re.sub(r"\s", "", normalize_for_scoring(t)) for t in (text, said))
    return error_rates(wanted, got)[0]


def without(text: str, letter: str) -> List[Tuple[str, str]]:
    """(word, the whole text with this one `letter` of the word left out), for each of them; a doubled one goes as a pair."""
    return [(text[text.rfind(" ", 0, m.start()) + 1:].split(" ")[0], text[:m.start()] + text[m.end():])
            for m in re.finditer(f"{letter}+", text)]


class LetterJudge:
    _loaded = None

    def _load(self):
        if LetterJudge._loaded is None:
            from transformers import Wav2Vec2ForCTC, Wav2Vec2Processor

            LetterJudge._loaded = (Wav2Vec2Processor.from_pretrained(MODEL, revision=REVISION),
                                   Wav2Vec2ForCTC.from_pretrained(MODEL, revision=REVISION).eval().to(judge_device()))
        return LetterJudge._loaded

    def _letters(self, audio: str | Path | np.ndarray, sr: int | None = None):
        import torch

        processor, model = self._load()
        sound = np.pad(UzbekASR._load_audio_16k(audio, sr), 3200)
        with torch.inference_mode():
            values = processor(sound, sampling_rate=16000, return_tensors="pt").input_values
            return model(values.to(model.device)).logits.cpu().log_softmax(-1)

    def heard(self, audio: str | Path | np.ndarray, sr: int | None = None) -> str:
        processor, _ = self._load()
        return processor.batch_decode(self._letters(audio, sr).argmax(-1))[0].replace("[UNK]", "'")

    def faint(self, audio: str | Path | np.ndarray, text: str, sr: int | None = None, letter: str = "r",
              below: float = 2.0) -> List[Tuple[str, float]]:
        """The words of `text` whose `letter` is hardly heard, each with how much better (log) the sound fits the text with
        it than without. A clear r has 5 to 9, in human recordings and in good takes alike; under 0 it is swallowed."""
        import torch

        wanted = normalize_for_scoring(text)
        rest = without(wanted, letter)
        if not rest:
            return []
        processor, _ = self._load()
        logp = self._letters(audio, sr)[0]
        ids = [processor.tokenizer(t).input_ids for t in (wanted, *(t for _w, t in rest))]
        lengths = torch.tensor([len(i) for i in ids])
        loss = torch.nn.functional.ctc_loss(
            logp[:, None].expand(-1, len(ids), -1), torch.cat([torch.tensor(i) for i in ids]),
            torch.full((len(ids),), logp.shape[0]), lengths, blank=processor.tokenizer.pad_token_id, reduction="none")
        gain = [round(float(one - loss[0]), 1) for one in loss[1:]]
        return [(word, g) for (word, _t), g in zip(rest, gain) if g < below]

    def compare(self, audio: str | Path | np.ndarray, text: str, sr: int | None = None) -> Tuple[str, float, float]:
        """(letters heard, their error rate against `text`, fit of `text`: log-probability per letter, nearer 0 = better)."""
        import torch

        processor, _ = self._load()
        logp = self._letters(audio, sr)
        said = processor.batch_decode(logp.argmax(-1))[0].replace("[UNK]", "'")
        letters = processor.tokenizer(normalize_for_scoring(text)).input_ids
        loss = torch.nn.functional.ctc_loss(
            logp.transpose(0, 1), torch.tensor([letters]), torch.tensor([logp.shape[1]]), torch.tensor([len(letters)]),
            blank=processor.tokenizer.pad_token_id, reduction="sum")
        return said, letter_errors(text, said), -float(loss) / max(1, len(letters))
