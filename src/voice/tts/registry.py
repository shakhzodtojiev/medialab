"""
TTS engine registry: pick any registered model at any time, no code changes.

    from src.voice.tts import create_tts_engine
    eng = create_tts_engine()                                   # active engine from settings/env
    eng = create_tts_engine("elevenlabs", voice="farruh")       # explicit engine + voice alias
    eng = create_tts_engine("voicelab", voice="voice_...", model="lison")

Engine resolution:  explicit name > MEDIALAB_TTS_ENGINE > project/manifest `tts_engine`
                    > data/config/models.json `tts.engine` > "navoiy"
Voice resolution (cloud engines):  explicit voice > MEDIALAB_TTS_VOICE > project/manifest `tts_voice`
                    > speaker profile `voices[engine]` > engine settings `voice`
A voice may be an alias from `engines.<name>.voices` in models.json or a raw provider voice id.

New engines register with `register_engine(...)`; anything implementing the `TTSBackend`
contract (see src/voice/tts/base.py) can be plugged in.
"""

from __future__ import annotations

import os
import re
from pathlib import Path
from types import SimpleNamespace
from dataclasses import dataclass, field
from typing import Any, Callable, Dict, List, Optional

from src.core.model_settings import engine_settings, get_setting, set_setting


@dataclass
class EngineSpec:
    name: str
    kind: str  # "local" (runs on this machine, clones a reference WAV) | "cloud" (catalogue voices, credits)
    description: str
    factory: Callable[..., Any]
    needs_reference: bool = False
    requires: List[str] = field(default_factory=list)  # human-readable prerequisites


_REGISTRY: Dict[str, EngineSpec] = {}


def register_engine(spec: EngineSpec) -> None:
    _REGISTRY[spec.name] = spec


def navoiy_paths(model: Optional[str] = None) -> Dict[str, Optional[Path]]:
    """Navoiy weights from settings: `engines.navoiy.{checkpoint,base_model,emotions}`.

    `model` / `--tts-model` / MEDIALAB_TTS_MODEL picks another fine-tuned checkpoint (.pt).
    Relative paths are resolved against the project root. None = built-in default.
    """
    from src.core.model_settings import ROOT_DIR

    cfg = engine_settings("navoiy")

    def _p(v: Any) -> Optional[Path]:
        if not v:
            return None
        p = Path(str(v)).expanduser()
        return p if p.is_absolute() else ROOT_DIR / p

    ckpt = next((c for c in (model, os.environ.get("MEDIALAB_TTS_MODEL"), cfg.get("checkpoint"), cfg.get("model"))
                 if c and str(c).endswith((".pt", ".pth"))), None)  # a cloud model id is never a checkpoint
    return {
        "checkpoint_path": _p(ckpt),
        "base_model_dir": _p(cfg.get("base_model")),
        "emotions_file": _p(cfg.get("emotions")),
    }


def navoiy_variant(checkpoint: Optional[Path]) -> Optional[str]:
    """None for the stock emotion_600h_joint.pt, else the checkpoint's stem (keeps takes apart)."""
    if not checkpoint or Path(checkpoint).name == "emotion_600h_joint.pt":
        return None
    return Path(checkpoint).stem


def _navoiy_factory(model_id: Optional[str] = None, **opts: Any):
    from src.voice.tts.navoiy_engine import NavoiyTTSEngine

    paths = navoiy_paths(model_id)
    eng = NavoiyTTSEngine(**{k: v for k, v in paths.items() if v is not None}, **opts)
    eng.variant = navoiy_variant(paths["checkpoint_path"])
    return eng


def _elevenlabs_factory(voice_id: str, model_id: str, **opts: Any):
    from src.voice.tts.elevenlabs_engine import ElevenLabsTTSEngine

    return ElevenLabsTTSEngine(voice_id=voice_id, model_id=model_id, **opts)


def _voicelab_factory(voice_id: str, model_id: str, **opts: Any):
    from src.voice.tts.voicelab_engine import VoiceLabTTSEngine

    return VoiceLabTTSEngine(voice_id=voice_id, model_id=model_id, **opts)


register_engine(EngineSpec(
    name="navoiy", kind="local", needs_reference=True, factory=_navoiy_factory,
    description="Navoiy-TTS (CosyVoice2 0.5B) - offline, free, clones a speaker's reference WAV",
    requires=["pretrained_models/navoiy-tts + CosyVoice2-0.5B (scripts/download_models.py)"],
))
register_engine(EngineSpec(
    name="elevenlabs", kind="cloud", factory=_elevenlabs_factory,
    description="ElevenLabs eleven_v4 - cloud, fast, Uzbek library voices, credits per character",
    requires=["`elevenlabs` CLI signed in (elevenlabs auth login)"],
))
register_engine(EngineSpec(
    name="voicelab", kind="cloud", factory=_voicelab_factory,
    description="VoiceLab.uz lison-v2 - cloud, Uzbek-first voices, 1.5 credits per character",
    requires=["VOICELAB_API_KEY in .env"],
))


def list_engines() -> List[EngineSpec]:
    return list(_REGISTRY.values())


def get_spec(name: str) -> EngineSpec:
    key = (name or "").strip().lower()
    if key not in _REGISTRY:
        raise ValueError(f"Unknown TTS engine '{name}'. Available: {', '.join(sorted(_REGISTRY))}")
    return _REGISTRY[key]


def resolve_engine_name(explicit: Optional[str] = None, project_engine: Optional[str] = None) -> str:
    for cand in (explicit, os.environ.get("MEDIALAB_TTS_ENGINE"), project_engine, get_setting("tts.engine"), "navoiy"):
        if cand:
            return get_spec(cand).name
    return "navoiy"


def _speaker_voice(speaker: Optional[str], engine: str) -> Optional[str]:
    if not speaker:
        return None
    try:
        from src.voice.speaker_manager import SpeakerManager

        prof = SpeakerManager.get_speaker(speaker)
        return (getattr(prof, "voices", None) or {}).get(engine)
    except Exception:
        return None


def resolve_voice(engine: str, voice: Optional[str] = None, *, project_voice: Optional[str] = None,
                  speaker: Optional[str] = None) -> Optional[str]:
    """Provider voice id for a cloud engine (aliases resolved); None for local cloning engines."""
    spec = get_spec(engine)
    if spec.kind != "cloud":
        return None
    cfg = engine_settings(spec.name)
    aliases = {k.lower(): v for k, v in (cfg.get("voices") or {}).items()}
    chosen = (voice or os.environ.get("MEDIALAB_TTS_VOICE") or project_voice
              or _speaker_voice(speaker, spec.name) or cfg.get("voice"))
    if not chosen:
        raise ValueError(f"No voice configured for engine '{spec.name}' (set engines.{spec.name}.voice)")
    return aliases.get(str(chosen).lower(), str(chosen))


def voice_alias(engine: str, voice_id: Optional[str]) -> str:
    """Human name of a voice id (reverse alias lookup), for folder names and logs."""
    if not voice_id:
        return ""
    for k, v in (engine_settings(engine).get("voices") or {}).items():
        if v == voice_id:
            return k
    return voice_id


def create_tts_engine(name: Optional[str] = None, *, voice: Optional[str] = None, model: Optional[str] = None,
                      speaker: Optional[str] = None, project_engine: Optional[str] = None,
                      project_voice: Optional[str] = None, **opts: Any):
    """Instantiate the selected engine with its voice/model resolved from args, env and settings."""
    engine = resolve_engine_name(name, project_engine)
    spec = get_spec(engine)
    if spec.kind == "local":
        return spec.factory(model_id=model, **opts)
    cfg = engine_settings(engine)
    voice_id = resolve_voice(engine, voice, project_voice=project_voice, speaker=speaker)
    model_id = model or os.environ.get("MEDIALAB_TTS_MODEL") or cfg.get("model")
    params = {k: cfg[k] for k in ("max_takes", "char_budget") if k in cfg}
    if cfg.get("language"):
        params["language_code"] = cfg["language"]
    params.update(opts)
    return spec.factory(voice_id=voice_id, model_id=model_id, **params)


def resolve_identity(name: Optional[str] = None, voice: Optional[str] = None, *,
                     project_engine: Optional[str] = None, project_voice: Optional[str] = None,
                     speaker: Optional[str] = None) -> Any:
    """Lightweight stand-in (name, voice_id, variant) of the engine that *would* be created.

    Lets callers pick takes folders and cache keys without loading any model weights.
    """
    engine = resolve_engine_name(name, project_engine)
    kind = get_spec(engine).kind
    ident = SimpleNamespace(name=engine, kind=kind, voice_id=None, variant=None)
    if kind == "cloud":
        ident.voice_id = resolve_voice(engine, voice, project_voice=project_voice, speaker=speaker)
    elif engine == "navoiy":
        ident.variant = navoiy_variant(navoiy_paths()["checkpoint_path"])
    return ident


def engine_label(engine_obj: Any) -> str:
    """Stable identity of an engine instance + voice, e.g. 'navoiy', 'navoiy:my_ckpt' or 'elevenlabs:rustamjon'."""
    name = getattr(engine_obj, "name", None) or "navoiy"
    vid = getattr(engine_obj, "voice_id", None)
    if vid:
        return f"{name}:{voice_alias(name, vid)}"
    variant = getattr(engine_obj, "variant", None)
    return f"{name}:{variant}" if isinstance(variant, str) and variant else name


def takes_dirname(engine_obj: Any) -> str:
    """Audio sub-folder for an engine's takes: 'navoiy' (legacy layout) or 'tts_<engine>_<voice>'.

    Keeping each engine/voice in its own folder means switching models never overwrites or
    silently reuses another model's takes, and switching back reuses the old ones for free.
    """
    name = getattr(engine_obj, "name", None)
    if not name or name == "navoiy":
        variant = getattr(engine_obj, "variant", None)
        if isinstance(variant, str) and variant:  # another Navoiy checkpoint keeps its own takes
            return "navoiy_" + re.sub(r"[^a-z0-9]+", "_", variant.lower()).strip("_")
        return "navoiy"
    slug = re.sub(r"[^a-z0-9]+", "_", voice_alias(name, getattr(engine_obj, "voice_id", "")).lower()).strip("_")
    return f"tts_{name}_{slug}" if slug else f"tts_{name}"


def set_active_engine(name: str, voice: Optional[str] = None, model: Optional[str] = None) -> str:
    """Persist the default engine (and optionally its voice/model) in data/config/models.json."""
    spec = get_spec(name)
    set_setting("tts.engine", spec.name)
    if voice:
        set_setting(f"engines.{spec.name}.voice", voice)
    if model:
        set_setting(f"engines.{spec.name}.model", model)
    return spec.name


def add_voice_alias(engine: str, alias: str, voice_id: str) -> None:
    spec = get_spec(engine)
    set_setting(f"engines.{spec.name}.voices.{alias.lower()}", voice_id)


def describe_active(project_engine: Optional[str] = None, project_voice: Optional[str] = None) -> Dict[str, Any]:
    engine = resolve_engine_name(None, project_engine)
    spec = get_spec(engine)
    cfg = engine_settings(engine)
    out: Dict[str, Any] = {"engine": engine, "kind": spec.kind, "description": spec.description}
    if spec.kind == "cloud":
        vid = resolve_voice(engine, project_voice=project_voice)
        out.update({"voice": voice_alias(engine, vid), "voice_id": vid,
                    "model": os.environ.get("MEDIALAB_TTS_MODEL") or cfg.get("model")})
    return out
