"""
Model selection settings: which model fills each slot (TTS engine, its voice and model id).

Stored in `data/config/models.json` (no secrets: API keys stay in `.env` / the Keychain).
Every value can be overridden per call, per project or per shell:

    precedence:  explicit argument  >  environment variable  >  project/manifest field
                 >  data/config/models.json  >  built-in default

Two kinds of choices live here:
    * the TTS engine (+ voice/model inside it)           -> src/voice/tts/registry.py
    * every other model "slot" (STT, aligner, Uzbek ASR judge, stem separator, upscaler, inpainter)
      -> model_for(slot)

Environment variables:
    MEDIALAB_MODEL_<SLOT> model for a slot (e.g. MEDIALAB_MODEL_TRANSCRIBER=medium)
    MEDIALAB_TTS_ENGINE   engine name   (navoiy | elevenlabs | voicelab | ...)
    MEDIALAB_TTS_VOICE    voice alias or raw voice id for the active engine
    MEDIALAB_TTS_MODEL    model id inside the engine (eleven_v4, lison-v2, ...)
"""

from __future__ import annotations

import copy
import json
import os
from pathlib import Path
from typing import Any, Dict, Optional

ROOT_DIR = Path(__file__).resolve().parents[2]
SETTINGS_PATH = Path(os.environ.get("MEDIALAB_MODELS_CONFIG", ROOT_DIR / "data" / "config" / "models.json"))

DEFAULT_SETTINGS: Dict[str, Any] = {
    "tts": {"engine": "navoiy"},
    "engines": {
        "navoiy": {
            "device": "auto",
        },
        "elevenlabs": {
            "model": "eleven_v4",
            "language": "uz",
            "voice": "rustamjon",
            "max_takes": 3,
            "voices": {
                "rustamjon": "Mr8H1TFJYJ6b9qiOCDfH",
                "farruh": "9TwIsobDB8LwfbmaVTlt",
                "abror": "nXdUXfIGcAbTyJ2kC04t",
                "farrukh": "bDJQcOh7Vzvk2j8eRgfy",
                "mirzaev": "RaNVfTYq3HYeFPLng6XN",
                "davronbek": "agoC45V78njTIxYzwmSb",
                "george": "JBFqnCBsd6RMkjVDRZzb",
            },
        },
        "voicelab": {
            "model": "lison-v2",
            "language": "uz",
            "voice": "amir",
            "max_takes": 3,
            "voices": {
                "amir": "voice_8bae02c6-d078-4757-9d62-0fce6da23cf7",
                "jasur": "voice_ba303813-3023-48aa-a454-4b5705669d35",
                "farruh": "voice_nAjmViMRQm1qQxVuYSdHeuKk",
                "rustamjon": "voice_YnYt43kzEqI3JybidWOf4LNN",
            },
        },
    },
}


# Every replaceable model in the project ("slots"). Value = default model; override with
# `medialab models set <slot> <model>`, env MEDIALAB_MODEL_<SLOT>, or `--use-model slot=model`.
MODEL_SLOTS: Dict[str, Dict[str, Any]] = {
    "transcriber": {
        "default": "small",
        "description": "Source-language speech-to-text (openai-whisper size or checkpoint path)",
        "examples": ["tiny", "base", "small", "medium", "large-v3"],
    },
    "speaker_transcriber": {
        "default": "tiny",
        "description": "Auto-transcribes a new voice sample's prompt_text (openai-whisper)",
        "examples": ["tiny", "base", "small"],
    },
    "aligner": {
        "default": "base",
        "description": "Word timestamps + foreign-script leak check of TTS takes (openai-whisper)",
        "examples": ["tiny", "base", "small"],
    },
    "uzbek_asr": {
        "default": "auto",
        "description": "Uzbek intelligibility judge for every TTS take (HF Whisper id or local dir; auto = "
                       "pretrained_models/whisper-small-uzbek, else navai-uz/whisper-small-uzbek)",
        "examples": ["auto", "navai-uz/whisper-small-uzbek", "pretrained_models/whisper-small-uzbek"],
    },
    "separator": {
        "default": "htdemucs",
        "description": "Vocal / music stem separation (Demucs model name)",
        "examples": ["htdemucs", "htdemucs_ft", "mdx_extra"],
    },
    "upscaler": {
        "default": "realesr-animevideov3",
        "description": "Real-ESRGAN super-resolution model",
        "examples": ["realesr-animevideov3", "realesrgan-x4plus-anime", "realesrgan-x4plus"],
    },
    "inpaint": {
        "default": "JosephCatrambone/big-lama-torchscript:lama.pt",
        "description": "Watermark/text inpainting TorchScript (HF 'repo:file' or local .pt path)",
        "examples": ["JosephCatrambone/big-lama-torchscript:lama.pt", "/path/to/lama.pt"],
    },
}


def model_for(slot: str, explicit: Optional[str] = None) -> str:
    """Model for a slot: explicit > MEDIALAB_MODEL_<SLOT> > models.json `models.<slot>` > default."""
    if slot not in MODEL_SLOTS:
        raise ValueError(f"Unknown model slot '{slot}'. Slots: {', '.join(MODEL_SLOTS)}")
    for cand in (explicit, os.environ.get(f"MEDIALAB_MODEL_{slot.upper()}"), get_setting(f"models.{slot}")):
        if cand:
            return str(cand)
    return str(MODEL_SLOTS[slot]["default"])


def set_model(slot: str, model: Optional[str]) -> Path:
    """Persist a slot's model (None/'default' resets it to the built-in default)."""
    if slot not in MODEL_SLOTS:
        raise ValueError(f"Unknown model slot '{slot}'. Slots: {', '.join(MODEL_SLOTS)}")
    p = settings_path()
    user: Dict[str, Any] = json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}
    models = user.setdefault("models", {})
    if not model or model == "default":
        models.pop(slot, None)
        if not models:
            user.pop("models", None)
    else:
        models[slot] = model
    return save_settings(user)


def _deep_merge(base: Dict[str, Any], over: Dict[str, Any]) -> Dict[str, Any]:
    out = copy.deepcopy(base)
    for k, v in (over or {}).items():
        out[k] = _deep_merge(out[k], v) if isinstance(v, dict) and isinstance(out.get(k), dict) else v
    return out


def settings_path() -> Path:
    return Path(os.environ.get("MEDIALAB_MODELS_CONFIG", SETTINGS_PATH))


def load_settings() -> Dict[str, Any]:
    """Built-in defaults overlaid with data/config/models.json (if present)."""
    p = settings_path()
    user: Dict[str, Any] = {}
    if p.exists():
        try:
            user = json.loads(p.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            user = {}
    return _deep_merge(DEFAULT_SETTINGS, user)


def save_settings(data: Dict[str, Any]) -> Path:
    p = settings_path()
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return p


def get_setting(dotted: str, default: Any = None) -> Any:
    node: Any = load_settings()
    for part in dotted.split("."):
        if not isinstance(node, dict) or part not in node:
            return default
        node = node[part]
    return node


def set_setting(dotted: str, value: Any) -> Path:
    """Persist one value (only the user layer is written, defaults stay implicit)."""
    p = settings_path()
    user: Dict[str, Any] = {}
    if p.exists():
        try:
            user = json.loads(p.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            user = {}
    node = user
    parts = dotted.split(".")
    for part in parts[:-1]:
        node = node.setdefault(part, {})
    node[parts[-1]] = value
    return save_settings(user)


def engine_settings(engine: str) -> Dict[str, Any]:
    return dict(load_settings().get("engines", {}).get(engine, {}))


def load_dotenv(path: Optional[Path] = None) -> None:
    """Minimal .env reader (KEY=VALUE lines) so API keys need not be exported by hand."""
    p = path or ROOT_DIR / ".env"
    if not p.exists():
        return
    for line in p.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, val = line.split("=", 1)
        key = key.strip().removeprefix("export ").strip()
        val = val.strip().strip('"').strip("'")
        if key and key not in os.environ:
            os.environ[key] = val
