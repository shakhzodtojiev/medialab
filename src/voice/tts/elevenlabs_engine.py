#!/usr/bin/env python3
"""
ElevenLabs cloud TTS (default model `eleven_v4`, the one that speaks Uzbek).

* Uses the signed-in `elevenlabs` CLI (`elevenlabs auth login`; credential in the macOS
  Keychain), so no API key lives in the repo.
* The Uzbek quality loop (best-of-N, Uzbek-ASR judge, even tempo, credit reserve, `.qc.json`)
  comes from `CloudTTSEngine`; this module only renders one take.
* `previous_text` / `next_text` give the model the neighbouring sentences for natural prosody.
"""

from __future__ import annotations

import re
import subprocess
from pathlib import Path
from typing import Optional

from src.voice.tts.base import CloudTTSEngine, CreditBudgetExceeded, _sentence_breaks, _unlicensed_gaps  # noqa: F401

DEFAULT_VOICE = "9TwIsobDB8LwfbmaVTlt"  # library voice "Farruh" (Uzbek male, the films' voice)
DEFAULT_MODEL = "eleven_v4"
SEEDS = CloudTTSEngine.SEEDS
READ_AS_WORDS = ("TUR",)  # abbreviations said as words: in capitals the model spells them out ("te-u-er")


def _as_said(text: Optional[str]) -> Optional[str]:
    """What the model is sent: such an abbreviation in small letters, with a capital at the start of a sentence."""
    def small(m: re.Match) -> str:
        first = not m.string[:m.start()].strip() or m.string[:m.start()].rstrip()[-1] in ".?!"
        return m[0].capitalize() if first else m[0].lower()

    return text and re.sub(rf"\b(?:{'|'.join(READ_AS_WORDS)})\b", small, text)


class ElevenLabsTTSEngine(CloudTTSEngine):
    name = "elevenlabs"
    supports_context = True

    def __init__(self, voice_id: str = DEFAULT_VOICE, model_id: str = DEFAULT_MODEL, language_code: str = "uz",
                 max_takes: int = 3, char_budget: Optional[int] = None, sample_rate: int = 44100, **_ignored):
        super().__init__(voice_id=voice_id, model_id=model_id, language_code=language_code, max_takes=max_takes,
                         char_budget=char_budget, sample_rate=sample_rate, credits_per_char=1.0)

    def _render(self, text: str, output_path: Path, *, attempt: int, seed: Optional[int],
                previous_text: Optional[str], next_text: Optional[str], speed: Optional[float]) -> None:
        text, previous_text, next_text = _as_said(text), _as_said(previous_text), _as_said(next_text)
        cmd = ["elevenlabs", "text-to-speech", "convert", "--voice-id", self.voice_id, "--text", text,
               "--model-id", self.model_id, "--language-code", self.language_code,
               "--output-format", "mp3_44100_128", "--format", "raw",
               "--intent", "Generate Uzbek narration for an educational video"]
        # eleven_v4 rejects `seed` (HTTP 400 "param: seed"); its sampling differs per request anyway,
        # so each retry is a fresh take. Older models accept a seed for reproducibility.
        if seed is not None and not self.model_id.startswith("eleven_v4"):
            cmd += ["--seed", str(int(seed))]
        if previous_text:
            cmd += ["--previous-text", previous_text]
        if next_text:
            cmd += ["--next-text", next_text]
        if speed:
            cmd += ["--voice-settings.speed", f"{float(speed):.3f}"]
        res = subprocess.run(cmd, capture_output=True, timeout=180)
        if res.returncode != 0 or len(res.stdout) < 1000:
            raise RuntimeError(f"ElevenLabs TTS failed: {res.stderr.decode('utf-8', 'replace')[:400]}")
        mp3 = output_path.with_suffix(".mp3")
        mp3.write_bytes(res.stdout)
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(mp3), "-ac", "1", "-ar", str(self.sample_rate),
                        str(output_path)], check=True)
        mp3.unlink(missing_ok=True)

    @staticmethod
    def credits_left() -> Optional[int]:
        """Remaining characters on the signed-in account (None if the CLI cannot tell)."""
        import json

        res = subprocess.run(["elevenlabs", "user", "subscription", "get", "--format", "json"],
                             capture_output=True, text=True, timeout=60)
        try:
            d = json.loads(res.stdout)
            return int(d["character_limit"]) - int(d["character_count"])
        except (ValueError, KeyError, TypeError):
            return None
