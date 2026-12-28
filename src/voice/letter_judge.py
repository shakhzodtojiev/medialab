"""
What was really said, letter by letter.

The Whisper judge (`uzbek_asr`) knows the language and writes the official spelling whatever vowel it heard. This one
is a CTC model (`sarahai/uzbek-stt-3`, wav2vec2, Apache-2.0): it decides letters mostly from the sound, so it writes
"informetika" when that slip was made. In well-known loanwords it still leans to the spelling: a clear "algaritm" (first
formants of an a) came out as "algoritm" (2026-12-28), so both readings of a loanword have to count as right.
The text is known, so the better question is asked too: how well does it fit the sound (`fit`)? The idea of scoring
a known text is from ahmadjon-orifjonov/uzbek-speech-eval (MIT); o'/o and g'/g are its weak pair, the ear decides them.
"""

from __future__ import annotations

import re
from pathlib import Path
from typing import Tuple

import numpy as np

from src.voice.uzbek_asr import UzbekASR, error_rates, judge_device, normalize_for_scoring

MODEL = "sarahai/uzbek-stt-3"
REVISION = "66cbabb0941da64678170c1d0addc044f84c3d99"


def letter_errors(text: str, said: str) -> float:
    """Share of wrong letters; word borders are not judged, the model joins and splits words freely."""
    wanted, got = (re.sub(r"\s", "", normalize_for_scoring(t)) for t in (text, said))
    return error_rates(wanted, got)[0]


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
