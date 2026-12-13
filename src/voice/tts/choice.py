"""
Per-video voice choice: which TTS engine (method) and which voice read one video.

Every video spec (DocFilm `shots.json`, viral `studio/public/viral/<name>.json`) may carry a `tts` block:

    "tts": {"engine": "elevenlabs", "voice": "farruh"}            # cloud catalogue voice (alias or raw id)
    "tts": {"engine": "voicelab",   "voice": "amir"}
    "tts": {"engine": "navoiy",     "speaker": "nurli_media"}      # offline, clones a speaker's reference WAV
    "tts": {"engine": "navoiy",     "speaker": "nurli_media", "model": "path/to/finetune.pt"}

Resolution:  command-line flag > the spec's `tts` block > the older `voice` key (an ElevenLabs voice id)
             > the video kind's default (DocFilm: ElevenLabs Farruh).
Voice aliases are the `engines.<engine>.voices` names in data/config/models.json (`./medialab models`).

Each engine + voice keeps its takes in its own folder (`folder`), so switching the voice of a video never
overwrites or silently reuses another voice's takes, and switching back reuses the old ones for free.
ElevenLabs keeps the folder names the films already use (`elevenlabs_farruh`, `elevenlabs_<id[:8]>`).
Nothing here loads a model or spends a credit: `make_engine()` and `synthesize()` do that, when voicing.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, Optional

FARRUH = "9TwIsobDB8LwfbmaVTlt"  # ElevenLabs "Farruh - Confident", the documentaries' voice
KEYS = ("engine", "voice", "model", "speaker")


def _slug(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", str(s).lower()).strip("_")


def choice_block(spec: Dict[str, Any], default: Optional[Dict[str, Any]] = None,
                 **overrides: Optional[str]) -> Dict[str, Any]:
    """The effective {engine, voice, model, speaker} of a video spec, flags applied.

    A flag that names another engine than the spec's drops the spec's voice/model/speaker, because
    those belong to the spec's engine (an ElevenLabs voice id means nothing to VoiceLab).
    """
    block = {k: v for k, v in dict(spec.get("tts") or {}).items() if k in KEYS and v}
    if not block.get("engine") and spec.get("voice"):  # older specs: `voice` = ElevenLabs voice id
        block = {"engine": "elevenlabs", "voice": spec["voice"], **{k: v for k, v in block.items() if k != "voice"}}
    if not block.get("engine"):
        block = {**dict(default or {}), **block}
    flags = {k: v for k, v in overrides.items() if k in KEYS and v}
    if flags.get("engine") and flags["engine"].strip().lower() != str(block.get("engine", "")).lower():
        block = {"engine": flags["engine"]}
    block.update(flags)
    if not block.get("engine"):
        raise ValueError("no TTS engine chosen: set `tts.engine` in the spec or pass --engine")
    return block


@dataclass
class VoiceChoice:
    engine: str
    kind: str                      # "cloud" | "local"
    voice_id: Optional[str]        # provider voice id (cloud engines)
    voice: Optional[str]           # human name of the voice (alias) for logs
    model: Optional[str]
    speaker: Optional[str]         # speaker profile id (local cloning engines)
    folder: str                    # takes sub-folder name

    @classmethod
    def from_spec(cls, spec: Dict[str, Any], default: Optional[Dict[str, Any]] = None,
                  **overrides: Optional[str]) -> "VoiceChoice":
        from src.voice.tts.registry import get_spec, navoiy_paths, navoiy_variant, resolve_voice, voice_alias

        b = choice_block(spec, default, **overrides)
        sp = get_spec(b["engine"])
        model = b.get("model")
        if sp.kind == "cloud":
            vid = resolve_voice(sp.name, b.get("voice"))
            alias = voice_alias(sp.name, vid)
            if sp.name == "elevenlabs":  # the films' existing take folders
                folder = "elevenlabs_farruh" if vid == FARRUH else f"elevenlabs_{vid[:8]}"
            else:
                folder = f"tts_{sp.name}_{_slug(alias) or _slug(vid)}"
            return cls(sp.name, "cloud", vid, alias, model, None, folder)
        speaker = b.get("speaker")
        if not speaker:
            raise ValueError(f"engine '{sp.name}' clones a speaker: set `tts.speaker` (list: ./medialab voices list)")
        folder = f"{sp.name}_{_slug(speaker)}"
        variant = navoiy_variant(navoiy_paths(model)["checkpoint_path"]) if sp.name == "navoiy" else None
        if variant:
            folder += f"_{_slug(variant)}"
        return cls(sp.name, "local", None, None, model, speaker, folder)

    # ---------------------------------------------------------------- display
    def label(self) -> str:
        who = self.voice or self.speaker or ""
        return f"{self.engine}:{who}" + (f" ({self.model})" if self.model else "")

    def block(self) -> Dict[str, str]:
        """What to save in a spec's `tts` to pin this choice."""
        out = {"engine": self.engine}
        if self.kind == "cloud":
            out["voice"] = self.voice or self.voice_id or ""
        else:
            out["speaker"] = self.speaker or ""
        if self.model:
            out["model"] = self.model
        return out

    # ---------------------------------------------------------------- voicing
    def credits_left(self) -> Optional[int]:
        """Account balance where the provider reports one (ElevenLabs); None = unknown or free."""
        if self.engine == "elevenlabs":
            from src.voice.tts.elevenlabs_engine import ElevenLabsTTSEngine

            return ElevenLabsTTSEngine.credits_left()
        return None

    def make_engine(self, max_takes: int = 1, char_budget: Optional[int] = None):
        from src.voice.tts.registry import create_tts_engine

        if self.kind == "cloud":
            return create_tts_engine(self.engine, voice=self.voice_id, model=self.model,
                                     max_takes=max_takes, char_budget=char_budget)
        return create_tts_engine(self.engine, model=self.model)

    def cost(self, eng: Any, text: str) -> int:
        """Credits one line costs on this engine (0 for local engines)."""
        if self.kind != "cloud":
            return 0
        f = getattr(eng, "_cost", None)
        return int(f(text)) if f else len(text)

    def reference(self) -> tuple[Optional[Path], str]:
        """(reference WAV, its transcript) of the speaker, for local cloning engines."""
        if self.kind == "cloud":
            return None, ""
        from src.voice.speaker_manager import SpeakerManager

        prof = SpeakerManager.get_speaker(self.speaker)
        return prof.resolved_audio_path, prof.prompt_text or ""

    def synthesize(self, eng: Any, text: str, out: Path, *, previous_text: Optional[str] = None,
                   next_text: Optional[str] = None, ref: tuple[Optional[Path], str] = (None, "")) -> None:
        """One QC'd take. Cloud engines get the neighbour sentences; local ones the speaker reference."""
        if self.kind == "cloud":
            eng.synthesize_with_qc(text, None, out, overwrite=True, previous_text=previous_text, next_text=next_text)
        else:
            wav, prompt = ref
            eng.synthesize_with_qc(text, str(wav), out, overwrite=True, prompt_text=prompt or None)

    def take_ok(self, out: Path, text: str) -> bool:
        """An existing take of exactly this text by this engine and voice."""
        from src.voice.tts.base import take_matches

        return out.exists() and take_matches(out.with_suffix(".qc.json"), text, self.engine, self.voice_id)
