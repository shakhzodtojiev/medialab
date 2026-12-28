#!/usr/bin/env python3
"""
Navoiy-TTS Engine with CosyVoice2 Runtime.
Specialized for authentic Uzbek speech synthesis and voice cloning.
Supports emotion modulation and aggressive text normalization.
"""

from __future__ import annotations

import json
import logging
import math
import os
import subprocess
import random
import re
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

os.environ["TOKENIZERS_PARALLELISM"] = "false"

import soundfile as sf
import torch
import torchaudio

# Fix torchaudio 2.11+ torchcodec requirement by routing through soundfile
def _patched_torchaudio_load(filepath, **kwargs):
    data, samplerate = sf.read(filepath)
    tensor = torch.from_numpy(data).float()
    if tensor.ndim == 1:
        tensor = tensor.unsqueeze(0)
    else:
        tensor = tensor.transpose(0, 1)
    return tensor, samplerate
torchaudio.load = _patched_torchaudio_load

def _patched_torchaudio_save(filepath, src, sample_rate, **kwargs):
    if isinstance(src, torch.Tensor):
        src_np = src.detach().cpu().squeeze().numpy()
        if src_np.ndim > 1:
            src_np = src_np.T
    else:
        src_np = src
    sf.write(str(filepath), src_np, sample_rate)
torchaudio.save = _patched_torchaudio_save

# Configure paths
ROOT_DIR = Path(__file__).resolve().parents[3]
COSYVOICE_DIR = ROOT_DIR / "CosyVoice"
NAVOIY_DIR = ROOT_DIR / "navoiy-tts"
PRETRAINED_DIR = ROOT_DIR / "pretrained_models"

# Add submodules to Python path
if str(COSYVOICE_DIR) not in sys.path:
    sys.path.insert(0, str(COSYVOICE_DIR))
if str(COSYVOICE_DIR / "third_party" / "Matcha-TTS") not in sys.path:
    sys.path.insert(0, str(COSYVOICE_DIR / "third_party" / "Matcha-TTS"))
if str(NAVOIY_DIR) not in sys.path:
    sys.path.insert(0, str(NAVOIY_DIR))

from hyperpyyaml import load_hyperpyyaml
try:
    from cosyvoice.cli.cosyvoice import CosyVoice2
    from cosyvoice.cli.frontend import CosyVoiceFrontEnd
    from cosyvoice.cli.model import CosyVoice2Model
    _COSYVOICE_IMPORT_ERROR: Optional[Exception] = None
except ImportError as _exc:  # Allows non-TTS tools & lightweight CI to import medialab cleanly
    CosyVoice2 = object  # type: ignore[assignment,misc]
    CosyVoiceFrontEnd = None  # type: ignore[assignment]
    CosyVoice2Model = None  # type: ignore[assignment]
    _COSYVOICE_IMPORT_ERROR = _exc
from src.voice.spoken_words import as_spoken
from src.voice.tts.base import tempo_factor
from src.voice.uzbek_normalizer import normalize


_EMOTION_ALIASES: Dict[str, str] = {
    "neutral": "calm",
    "serious": "calm",
    "authoritative": "calm",
    "focused": "calm",
    "documentary": "calm",
    "curious": "surprised",
    "hook": "surprised",
    "wonder": "surprised",
    "energetic": "happy",
    "dynamic": "happy",
    "enthusiastic": "happy",
    "inspiring": "warm",
    "storytelling": "warm",
    "narrative": "warm",
    "friendly": "warm",
}

_ZERO_SHOT_MODES = {"zero_shot", "natural", "clone"}


def sampling_for_stability(stability: float) -> Tuple[float, int]:
    """Map emotion stability (0.25..0.55) to razor-sharp Uzbek nucleus sampling (top_p, top_k)."""
    s = max(0.20, min(0.60, float(stability)))
    # Higher stability tightens diction on calm/warm delivery; slightly wider nucleus keeps
    # curious/excited pitch lively while staying strictly within clean Uzbek phoneme mass.
    t = (0.55 - s) / 0.30
    t = max(0.0, min(1.0, t))
    top_p = round(0.68 + t * 0.07, 3)   # 0.68 (calm) -> 0.75 (excited/surprised)
    top_k = int(round(16 + t * 4))      # 16 (calm)   -> 20 (excited/surprised)
    return top_p, top_k


def apply_stutter_guard(
    weighted_scores: torch.Tensor,
    decoded_tokens: List[int],
    max_consec: int = 10,
    win_size: int = 20,
    max_win_repeats: int = 14,
) -> torch.Tensor:
    """Prevent infinite frozen/oscillating speech-token loops without breaking sustained vowels.

    Natural sustained vowels/sonorants repeat 2-5 frames at 25 Hz (80-200 ms). Penalizing
    short repeats forces glottal drops inside words; this guard only blocks true stuck loops.
    """
    n = len(decoded_tokens)
    if n == 0:
        return weighted_scores

    if n >= max_consec:
        last_tok = decoded_tokens[-1]
        if all(tok == last_tok for tok in decoded_tokens[-max_consec:]):
            weighted_scores[last_tok] = -float("inf")

    if n >= max_win_repeats:
        recent = decoded_tokens[-win_size:]
        counts: Dict[int, int] = {}
        for tok in recent:
            counts[tok] = counts.get(tok, 0) + 1
        for tok, count in counts.items():
            if count >= max_win_repeats:
                weighted_scores[tok] = -float("inf")
    return weighted_scores


def prepare_prosody_text(text: str) -> str:
    """Normalize Uzbek text while preserving expressive punctuation for prosody."""
    normalized = normalize(text, mode="infer")
    # Convert literary em-dash/en-dash pauses into comma phrasing CosyVoice respects cleanly
    normalized = re.sub(r"\s+[—–]\s+", ", ", normalized)
    normalized = re.sub(r"\s+([,.!?])", r"\1", normalized)
    normalized = re.sub(r"\s{2,}", " ", normalized).strip()
    return normalized


def split_prosody_chunks(text: str, max_chars: int = 85) -> List[str]:
    """Split Uzbek narration on natural sentence boundaries and balanced comma clauses."""
    cleaned = text.strip()
    if not cleaned:
        return []

    sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+", cleaned) if s.strip()]
    chunks: List[str] = []
    for sent in sentences:
        if len(sent) <= max_chars:
            chunks.append(sent)
            continue

        # Break long multi-clause sentences at commas while keeping >= 3-word phrases intact
        parts = [p.strip() for p in re.split(r"(?<=,)\s+", sent) if p.strip()]
        buf = ""
        for part in parts:
            candidate = f"{buf} {part}".strip() if buf else part
            if len(candidate) <= max_chars or len(buf.split()) < 3:
                buf = candidate
            else:
                chunks.append(buf)
                buf = part
        if buf:
            # Avoid leaving an orphaned 1-2 word tail chunk when possible
            if chunks and len(buf.split()) < 3 and (len(chunks[-1]) + len(buf) + 1) <= int(max_chars * 1.25):
                chunks[-1] = f"{chunks[-1]} {buf}".strip()
            else:
                chunks.append(buf)
    return chunks or [cleaned]


def _trim_chunk_silence(wav: torch.Tensor, sample_rate: int, rms_threshold: float) -> torch.Tensor:
    """Trim leading/trailing dead air & stray breath clicks via 20ms sliding RMS."""
    mono = wav.abs().mean(dim=0) if wav.shape[0] > 1 else wav[0]
    win = max(1, int(sample_rate * 0.02))
    step = max(1, int(sample_rate * 0.01))
    if mono.numel() <= win * 3:
        return wav

    peak = float(mono.max().item())
    if peak <= 1e-4:
        return wav
    eff_thr = min(rms_threshold, peak * 0.08)
    frames = mono.unfold(0, win, step)
    rms = torch.sqrt((frames ** 2).mean(dim=1) + 1e-12)
    active = rms > eff_thr

    # Require >= 2 adjacent active windows (~30 ms) so isolated boundary clicks still trim cleanly
    n_frames = int(active.numel())
    runs = [i for i in range(max(0, n_frames - 1)) if bool(active[i]) and bool(active[i + 1])]
    if not runs:
        runs = [i for i in range(n_frames) if bool(active[i])]
    if not runs:
        return wav

    pad_head = int(sample_rate * 0.018)
    pad_tail = int(sample_rate * 0.025)
    start = max(0, runs[0] * step - pad_head)
    end = min(wav.shape[-1], (runs[-1] + 2) * step + win + pad_tail)
    if end - start < int(sample_rate * 0.04):
        return wav
    return wav[:, start:end]


def polish_speech_chunk(
    audio: torch.Tensor,
    sample_rate: int = 24000,
    fade_ms: float = 10.0,
    trim_silence: bool = True,
    rms_threshold: float = 0.010,
) -> torch.Tensor:
    """Trim edge silence, remove DC offset, apply cosine fades, and guard against clipping."""
    wav = audio.detach().cpu().float()
    if wav.ndim == 1:
        wav = wav.unsqueeze(0)

    wav = wav - wav.mean(dim=-1, keepdim=True)
    if trim_silence and wav.shape[-1] > 0:
        wav = _trim_chunk_silence(wav, sample_rate=sample_rate, rms_threshold=rms_threshold)

    peak = float(wav.abs().max().item())
    if peak > 0.92:
        wav = wav * (0.92 / peak)

    fade_samples = min(int(sample_rate * (fade_ms / 1000.0)), wav.shape[-1] // 6)
    if fade_samples > 1:
        t = torch.linspace(0.0, math.pi / 2.0, fade_samples, dtype=wav.dtype)
        fade_in = torch.sin(t) ** 2
        fade_out = torch.cos(t) ** 2
        wav[:, :fade_samples] = wav[:, :fade_samples] * fade_in
        wav[:, -fade_samples:] = wav[:, -fade_samples:] * fade_out
    return wav


def _chunk_pause_seconds(chunk_text: str, base_pause: float) -> float:
    """Vary inter-chunk breath timing naturally by punctuation cue."""
    stripped = chunk_text.strip()
    if stripped.endswith(("?", "!")):
        return base_pause + 0.05
    if stripped.endswith(","):
        return max(0.06, base_pause * 0.55)
    return base_pause


ZERO_SHOT_TAIL = " ... Ha."  # sacrificial short sentence: absorbs zero-shot early-EOS truncation


def cut_sacrificial_tail(audio: torch.Tensor, sample_rate: int = 24000, keep_after_sec: float = 0.10) -> Tuple[torch.Tensor, bool]:
    """Remove the sacrificial tail sentence appended in zero-shot mode.

    The real sentence ends, a sentence pause follows, then the short tail. Cut inside the
    last pause (keeping `keep_after_sec` of natural decay) so the real last word and its
    falling cadence survive even when the model stops early. Returns (audio, cut_done).
    """
    wav = audio if audio.ndim == 2 else audio.unsqueeze(0)
    x = wav.mean(dim=0).float()
    hop = int(sample_rate * 0.01)
    n = x.shape[-1] // hop
    if n < 20:
        return wav, False
    rms = x[: n * hop].reshape(n, hop).pow(2).mean(dim=1).sqrt()
    active = rms > max(0.006, 0.05 * float(rms.max()))
    # sounding runs [start, end) in 10 ms frames; dips under 60 ms stay inside a run
    # ("Ha" is often a breath "h", a 10 ms dip, then a loud "a": one sound, not two)
    runs: List[List[int]] = []
    for i in torch.nonzero(active).flatten().tolist():
        if runs and i - runs[-1][1] < 6:
            runs[-1][1] = i + 1
        else:
            runs.append([i, i + 1])
    keep = int(keep_after_sec * 100)
    if len(runs) < 2 or runs[-1][1] - runs[-1][0] > 60:  # the tail "Ha." is short (<~0.6 s)
        return wav, False
    tail_start = runs.pop()[0]
    # A tail can also come out as two sounds (breath + "Ha"); the first would stay as a lone blip after the real
    # last word, heard as a break. It stands nearer to the tail than to the sentence; a short sound nearer to the
    # sentence is its last syllable («yoq-ibdi») and stays.
    for _ in range(2):
        if len(runs) < 2:
            break
        frag, before = runs[-1], runs[-2]
        pause = frag[0] - before[1]
        if frag[1] - frag[0] > 25 or pause < max(18, tail_start - frag[1]) or before[1] < 50:
            break
        tail_start = runs.pop()[0]
    # Measured on real takes: a sentence pause before the tail is 0.5-1.3 s, a stop inside a word 0.1-0.2 s. With
    # no pause the model ended before the tail, and what stands last is the sentence itself.
    if tail_start - runs[-1][1] < 24:
        return wav, False
    cut_frame = min(runs[-1][1] + keep, tail_start)
    cut = cut_frame * hop
    out = wav[:, :cut].clone()
    fade = min(int(sample_rate * 0.03), out.shape[-1] // 4)
    if fade > 1:
        out[:, -fade:] *= torch.linspace(1.0, 0.0, fade, dtype=out.dtype)
    return out, True


CUT_OFF_RETRIES = 2  # extra renders of a chunk the model ended mid-word


def ends_abruptly(audio: torch.Tensor, sample_rate: int = 24000, tail_ms: float = 20.0, ratio: float = 0.08) -> bool:
    """True when a chunk still sounds in its last `tail_ms` (the model stopped mid-word).

    A natural ending decays to under ~2-5 % of the chunk's peak level; a cut-off one ends at
    15-40 % of it, which is heard as a break even after the short polish fade.
    """
    x = (audio if audio.ndim == 2 else audio.unsqueeze(0)).mean(dim=0).float()
    hop = int(sample_rate * 0.01)
    n = x.shape[-1] // hop
    if n < 20:
        return False
    rms = x[: n * hop].reshape(n, hop).pow(2).mean(dim=1).sqrt()
    tail = x[-max(1, int(sample_rate * tail_ms / 1000.0)):].pow(2).mean().sqrt()
    return float(tail) > ratio * float(rms.max())


def stitch_speech_chunks(
    chunks: List[torch.Tensor],
    sample_rate: int = 24000,
    pause_sec: float = 0.16,
    chunk_texts: Optional[List[str]] = None,
) -> torch.Tensor:
    """Concatenate polished sentence chunks with punctuation-aware breath pauses."""
    valid_pairs: List[Tuple[torch.Tensor, str]] = []
    for i, chunk in enumerate(chunks):
        if chunk.numel() > 0:
            c_text = chunk_texts[i] if (chunk_texts and i < len(chunk_texts)) else ""
            valid_pairs.append((polish_speech_chunk(chunk, sample_rate=sample_rate), c_text))

    if not valid_pairs:
        raise RuntimeError("No non-empty speech chunks to stitch.")
    if len(valid_pairs) == 1:
        return valid_pairs[0][0]

    joined: List[torch.Tensor] = []
    for idx, (chunk, _) in enumerate(valid_pairs):
        if idx > 0:
            prev_text = valid_pairs[idx - 1][1]
            p_sec = _chunk_pause_seconds(prev_text, pause_sec) if prev_text else pause_sec
            pause_samples = max(0, int(round(sample_rate * p_sec)))
            if pause_samples > 0:
                joined.append(torch.zeros((chunk.shape[0], pause_samples), dtype=chunk.dtype))
        joined.append(chunk)
    return torch.cat(joined, dim=1)


def unwrap_state_dict(value: Any) -> Any:
    """Recursively extracts the inner state dict from checkpoint containers."""
    if not isinstance(value, dict):
        return value
    for key in ("state_dict", "model", "llm"):
        nested = value.get(key)
        if isinstance(nested, dict):
            return unwrap_state_dict(nested)
    return value


class NavoiyVoice2(CosyVoice2):
    """
    Subclass of CosyVoice2 customized for Navoiy-TTS.
    Directly attaches Navoiy-TTS weights into the LLM without requiring
    the original Chinese/English llm.pt file.
    Runs seamlessly on CPU and Apple Silicon MPS.
    """

    def __init__(
        self,
        base_model_dir: str | Path,
        checkpoint_path: str | Path,
        device: Optional[str] = None,
    ):
        if _COSYVOICE_IMPORT_ERROR is not None:
            raise RuntimeError(
                "CosyVoice2 runtime is not installed/available under CosyVoice/. "
                f"Original import error: {_COSYVOICE_IMPORT_ERROR}"
            ) from _COSYVOICE_IMPORT_ERROR
        base_dir = Path(base_model_dir).resolve()
        ckpt_path = Path(checkpoint_path).resolve()
        self.model_dir = str(base_dir)
        self.fp16 = False

        hyper_yaml_path = base_dir / "cosyvoice2.yaml"
        if not hyper_yaml_path.exists():
            raise FileNotFoundError(f"{hyper_yaml_path} not found!")

        on_gpu = device == "mlx"  # Apple GPU: another process computes, no weights are loaded here
        overrides = {"qwen_pretrain_path": str(base_dir / "CosyVoice-BlankEN")}
        if on_gpu:
            overrides.update(llm=None, flow=None, hift=None)
        with open(hyper_yaml_path, "r", encoding="utf-8") as f:
            configs = load_hyperpyyaml(f, overrides=overrides)

        spk2info_path = base_dir / "spk2info.pt"
        self.frontend = CosyVoiceFrontEnd(
            configs["get_tokenizer"],
            configs["feat_extractor"],
            str(base_dir / "campplus.onnx"),
            str(base_dir / "speech_tokenizer_v2.onnx"),
            str(spk2info_path) if spk2info_path.exists() else "",
            configs["allowed_special"],
        )
        self.sample_rate = configs["sample_rate"]
        self.active_top_p: float = 0.71
        self.active_top_k: int = 18
        if on_gpu:
            from src.voice.tts.navoiy_mlx import MlxModel

            self.device = torch.device("cpu")
            self.model = MlxModel(self)
            self._install_speaker_feature_cache()
            print("[NavoiyVoice2] Model ready on the Apple GPU (MLX).")
            return

        # Optimize CPU threading for Apple Silicon M2
        if hasattr(torch, "set_num_threads"):
            torch.set_num_threads(8)

        # Determine compute device
        if device is None:
            self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        else:
            self.device = torch.device(device)

        logging.info(f"[NavoiyVoice2] Initializing model on {self.device}...")
        self.model = CosyVoice2Model(
            configs["llm"], configs["flow"], configs["hift"], fp16=False
        )
        # CosyVoice2Model picks cuda/cpu by itself; inputs must follow the modules' device
        self.model.device = self.device

        # 1. Load Flow model
        flow_path = base_dir / "flow.pt"
        self.model.flow.load_state_dict(
            torch.load(flow_path, map_location=self.device, weights_only=False, mmap=True),
            strict=True,
        )
        self.model.flow.to(self.device).eval()

        # 2. Load HiFT vocoder
        hift_path = base_dir / "hift.pt"
        hift_dict = {
            k.replace("generator.", ""): v
            for k, v in torch.load(
                hift_path, map_location=self.device, weights_only=False, mmap=True
            ).items()
        }
        self.model.hift.load_state_dict(hift_dict, strict=True)
        self.model.hift.to(self.device).eval()

        # 3. Load Navoiy LLM checkpoint
        print(f"[NavoiyVoice2] Loading Navoiy-TTS weights: {ckpt_path.name}")
        state = torch.load(ckpt_path, map_location="cpu", weights_only=False, mmap=True)
        state = unwrap_state_dict(state)
        incompatible = self.model.llm.load_state_dict(state, strict=False)
        if incompatible.missing_keys:
            logging.warning(
                f"[NavoiyVoice2] {len(incompatible.missing_keys)} missing checkpoint keys"
            )
        if incompatible.unexpected_keys:
            logging.warning(
                f"[NavoiyVoice2] {len(incompatible.unexpected_keys)} unexpected checkpoint keys"
            )
        self.model.llm.to(self.device).eval()
        # Guard against frozen/oscillating stutter loops while letting natural sustained vowels flow seamlessly
        from cosyvoice.utils.common import nucleus_sampling

        engine_ref = self

        def robust_sampling(weighted_scores, decoded_tokens, sampling):
            apply_stutter_guard(weighted_scores, decoded_tokens)
            return nucleus_sampling(
                weighted_scores,
                top_p=engine_ref.active_top_p,
                top_k=engine_ref.active_top_k,
            )

        self.model.llm.sampling = robust_sampling
        self._install_speaker_feature_cache()
        print("[NavoiyVoice2] Model ready with stability-calibrated sampling & speaker cache.")

    def _install_speaker_feature_cache(self, max_entries: int = 8) -> None:
        """Cache extracted ONNX/Mel speaker features per (wav_path, mtime) to save ~1s/chunk."""
        fe = getattr(self, "frontend", None)
        if fe is None:
            return

        cache: Dict[Tuple[str, str, float], Any] = {}

        def _clone_cached(val: Any) -> Any:
            if isinstance(val, tuple):
                return tuple(t.clone() if isinstance(t, torch.Tensor) else t for t in val)
            return val.clone() if isinstance(val, torch.Tensor) else val

        def _make_cached(kind: str, orig_fn):
            def _wrapped(prompt_wav: str, *args, **kwargs):
                p = Path(prompt_wav).resolve()
                try:
                    mtime = p.stat().st_mtime
                except OSError:
                    mtime = 0.0
                key = (kind, str(p), mtime)
                val = cache.get(key)
                if val is None:
                    if len(cache) >= max_entries * 3:
                        cache.clear()
                    val = orig_fn(prompt_wav, *args, **kwargs)
                    cache[key] = _clone_cached(val)
                return _clone_cached(val)

            return _wrapped

        fe._extract_speech_token = _make_cached("token", fe._extract_speech_token)
        fe._extract_speech_feat = _make_cached("feat", fe._extract_speech_feat)
        fe._extract_spk_embedding = _make_cached("emb", fe._extract_spk_embedding)
        self._speaker_feature_cache = cache


def _persistent_misses(takes: List[Dict[str, Any]]) -> set:
    """Words the Uzbek ASR reported missing in every freshly synthesised take (none if no fresh take)."""
    fresh = [set(t.get("missing_words") or []) for t in takes if t.get("seed") is not None]
    return set.intersection(*fresh) if fresh else set()


def resolve_tts_device(stock: bool = True) -> str:
    """TTS compute device: MEDIALAB_TTS_DEVICE (cpu|mlx|mps|cuda) or the best available one: CUDA, the Apple GPU through
    MLX once it is installed (its weights are the stock checkpoint's only), the processor."""
    want = os.environ.get("MEDIALAB_TTS_DEVICE", "auto").strip().lower()
    if want in ("cpu", "mlx", "mps", "cuda"):
        return want
    if torch.cuda.is_available():
        return "cuda"
    from src.voice.tts import navoiy_mlx

    return "mlx" if stock and navoiy_mlx.available() else "cpu"


class NavoiyTTSEngine:
    """High-level wrapper for Navoiy-TTS voice synthesis and cloning (registered TTS engine "navoiy")."""

    name = "navoiy"
    kind = "local"
    voice_id = None  # clones the speaker's reference WAV instead of a catalogue voice
    variant: Optional[str] = None  # set by the registry when a non-stock checkpoint is loaded

    def close(self) -> None:
        pass

    QC_SEEDS = [1986, 2024, 42, 100, 777, 314, 555]
    # Second wave, only used when no take in QC_SEEDS is fully clean (hard loanwords such as
    # "rezektoskop"/"kateter" where the outcome depends on sampling, not on spelling).
    QC_ESCALATION_SEEDS = [2718, 1618, 4242, 8080, 1234, 9001, 31337]
    # Penalty margin within which speaker similarity decides between takes (voice match)
    SIMILARITY_BAND = 1.0

    def __init__(
        self,
        base_model_dir: Optional[str | Path] = None,
        checkpoint_path: Optional[str | Path] = None,
        emotions_file: Optional[str | Path] = None,
        seed: int = 2026,
    ):
        base_dir = (
            Path(base_model_dir)
            if base_model_dir
            else PRETRAINED_DIR / "CosyVoice2-0.5B"
        )
        ckpt_path = (
            Path(checkpoint_path)
            if checkpoint_path
            else PRETRAINED_DIR / "navoiy-tts" / "emotion_600h_joint.pt"
        )
        emo_path = (
            Path(emotions_file)
            if emotions_file
            else NAVOIY_DIR / "emotions_40h.json"
        )

        self.emotions, self.emotion_lookup = self._load_emotions(emo_path)
        self.seed = seed
        self._set_seed(seed)

        self.device = resolve_tts_device(stock=checkpoint_path is None)
        self.model = NavoiyVoice2(
            base_model_dir=base_dir,
            checkpoint_path=ckpt_path,
            device=self.device,
        )

    def _set_seed(self, seed: int):
        random.seed(seed)
        torch.manual_seed(seed)
        if torch.cuda.is_available():
            torch.cuda.manual_seed_all(seed)

    @staticmethod
    def _load_emotions(path: Path) -> Tuple[List[dict], Dict[str, dict]]:
        if not path.exists():
            return [], {}
        entries = json.loads(path.read_text(encoding="utf-8"))
        lookup: Dict[str, dict] = {}
        for entry in entries:
            lookup[entry["uz"].lower()] = entry
            for tag in entry["tag"].replace("[", " ").replace("]", " ").split():
                lookup[tag.lower()] = entry
        return entries, lookup

    def get_emotion_spec(self, emotion: str) -> Tuple[str, float, str]:
        """Resolve an emotion preset or alias into (instruct_with_eop, stability, canonical_key)."""
        raw = (emotion or "calm").strip()
        key = raw.lower().strip("[]")
        if "<|endofprompt|>" in raw or len(key.split()) > 3:
            instruct = raw if raw.endswith("<|endofprompt|>") else f"{raw}<|endofprompt|>"
            return instruct, 0.42, "custom"

        canonical = _EMOTION_ALIASES.get(key, key)
        entry = self.emotion_lookup.get(canonical) or self.emotion_lookup.get(key)
        if entry:
            stability = float(entry.get("stability", 0.45))
            # Slightly soften stability for curious hooks so pitch remains controlled yet inquiring
            if key in ("curious", "hook", "wonder"):
                stability = 0.34
            return entry["instruct"].strip() + "<|endofprompt|>", stability, canonical

        return (
            "Speak in a calm, steady, neutral voice with even pacing and relaxed intonation.<|endofprompt|>",
            0.55,
            "calm",
        )

    def synthesize(
        self,
        text: str,
        speaker_wav: str | Path,
        output_path: str | Path,
        emotion: str = "calm",
        speed: float = 1.0,
        seed: Optional[int] = None,
        prompt_text: Optional[str] = None,
        mode: str = "auto",
        inter_sentence_pause: float = 0.16,
    ) -> Path:
        out_file = Path(output_path)
        out_file.parent.mkdir(parents=True, exist_ok=True)

        eff_seed = seed if seed is not None else self.seed
        self._set_seed(eff_seed)

        # A voice with a match profile (data/voices/<id>/match.json) is rendered at the real
        # speaker's pace and gets the reference's tone balance (src/voice/voice_match.py)
        from src.voice import voice_match

        match = voice_match.load(speaker_wav)
        render_speed = speed * float(match.get("render_speed", 1.0)) if match and match.get("match_pace") else speed

        norm_text = as_spoken(prepare_prosody_text(text))
        text_chunks = split_prosody_chunks(norm_text)
        resolved_wav = str(Path(speaker_wav).resolve())

        emo_key = (emotion or "calm").lower().strip("[]")
        use_zero_shot = bool(
            prompt_text
            and prompt_text.strip()
            and (mode == "zero_shot" or emo_key in _ZERO_SHOT_MODES)
        )

        if use_zero_shot:
            norm_prompt = prepare_prosody_text(prompt_text)
            top_p, top_k = sampling_for_stability(0.45)
            label = "zero_shot"
        else:
            instruction, stability, canonical = self.get_emotion_spec(emotion)
            top_p, top_k = sampling_for_stability(stability)
            label = f"{emotion}->{canonical}, top_p={top_p}, top_k={top_k}"

        if hasattr(self.model, "active_top_p"):
            self.model.active_top_p = top_p
            self.model.active_top_k = top_k

        sentence_audios: List[torch.Tensor] = []
        with torch.inference_mode():
            print(f"[NavoiyTTS] Synthesizing ({label}, chunks={len(text_chunks)}): '{norm_text}'")
            for chunk_text in text_chunks:
                ends_sentence = chunk_text.rstrip().endswith((".", "!", "?", "…"))
                chunk_audio: Optional[torch.Tensor] = None
                for attempt in range(1 + CUT_OFF_RETRIES):
                    sub_chunks: List[torch.Tensor] = []
                    if use_zero_shot:
                        iterator = self.model.inference_zero_shot(
                            # Sacrificial tail only after a sentence end: on a comma chunk it would
                            # turn the rising mid-sentence cadence into a falling final one.
                            tts_text=chunk_text.rstrip() + (ZERO_SHOT_TAIL if ends_sentence else ""),
                            prompt_text=norm_prompt,
                            prompt_wav=resolved_wav,
                            stream=False,
                            speed=render_speed,
                            text_frontend=False,
                        )
                    else:
                        iterator = self.model.inference_instruct2(
                            tts_text=chunk_text,
                            instruct_text=instruction,
                            prompt_wav=resolved_wav,
                            stream=False,
                            speed=render_speed,
                            text_frontend=False,
                        )
                    for result in iterator:
                        sub_chunks.append(result["tts_speech"].detach().cpu())
                    if not sub_chunks:
                        break
                    chunk_audio = torch.cat(sub_chunks, dim=1)
                    if use_zero_shot and ends_sentence:
                        chunk_audio, _ = cut_sacrificial_tail(chunk_audio, sample_rate=self.model.sample_rate)
                    # The model sometimes stops mid-word: the chunk ends while still sounding and
                    # the word is heard cut off. Render that chunk again (the seed stays fixed, so
                    # this is reproducible); keep the last try if every one is cut off.
                    if not ends_abruptly(chunk_audio, sample_rate=self.model.sample_rate) or attempt == CUT_OFF_RETRIES:
                        break
                    print(f"[NavoiyTTS] Chunk cut off mid-word, rendering again ({attempt + 1}/{CUT_OFF_RETRIES}): "
                          f"'{chunk_text[:40]}'")
                if chunk_audio is not None:
                    sentence_audios.append(chunk_audio)

        if not sentence_audios:
            raise RuntimeError("Navoiy model produced no audio.")

        audio = stitch_speech_chunks(
            sentence_audios,
            sample_rate=self.model.sample_rate,
            pause_sec=inter_sentence_pause,
            chunk_texts=text_chunks,
        )
        torchaudio.save(str(out_file), audio, self.model.sample_rate)
        if match:
            voice_match.apply_to_file(out_file, match)
        duration = audio.shape[-1] / self.model.sample_rate
        print(f"[NavoiyTTS] Output: {out_file.name} ({duration:.2f}s"
              + (", voice match" + (f": speed x{match.get('render_speed', 1.0)}" if match.get("match_pace") else "") if match else "") + ")")
        return out_file

    def synthesize_with_qc(
        self,
        text: str,
        speaker_wav: str | Path,
        output_path: str | Path,
        *,
        caption_text: Optional[str] = None,
        segment_start: float = 0.0,
        emotion: str = "calm",
        speed: float = 1.0,
        seed: Optional[int] = None,
        prompt_text: Optional[str] = None,
        overwrite: bool = False,
        use_whisper: bool = True,
        min_gap_sec: float = 0.45,
        seeds: Optional[List[int]] = None,
        slot_sec: Optional[float] = None,
        max_attempts: Optional[int] = None,
        use_uzbek_asr: Optional[bool] = None,
        target_cer: float = 0.05,
        escalate: bool = True,
        target_rate: Optional[float] = None,
        rate_tolerance: float = 0.04,
        accept_after: Optional[int] = None,
        escalate_above: Optional[float] = None,
    ) -> Tuple[Path, List[Any], str, float]:
        """Best-of-N Uzbek synthesis: every take is scored, the cleanest one is kept.

        Per take: hard silence gaps (>= min_gap_sec), unnatural mid-phrase pauses not licensed
        by punctuation, foreign-script leaks (Whisper), overflow past the scene slot, and -
        when the Uzbek ASR model is available - CER/missing words against the script. Synthesis
        stops early on a take that is clean on every axis; otherwise the lowest-penalty take
        wins (never simply the last one tried). A `<name>.qc.json` report is written beside it.

        Even tempo: with `target_rate` (syllables/s of actual speech; default from the
        MEDIALAB_TARGET_SYL_RATE env var) a chosen take whose articulation rate is more than
        `rate_tolerance` off is time-stretched (pitch-preserving, at most 1.2 times) towards that
        pace and kept only if it scores no worse. A line under 1.2 s keeps its own pace.
        """
        import json as _json
        import shutil

        from src.voice.word_aligner import WordAligner

        # Fewer takes (env-tunable): accept a near-clean take after `accept_after` new takes and run
        # the 7-seed escalation wave only when the best of the first wave is clearly bad.
        if accept_after is None:
            accept_after = int(os.environ.get("MEDIALAB_QC_ACCEPT_AFTER", "3"))
        if escalate_above is None:
            escalate_above = float(os.environ.get("MEDIALAB_QC_ESCALATE_ABOVE", "4.0"))

        def _good_enough(t: Dict[str, Any]) -> bool:
            pauses = t.get("unnatural_pauses") or []
            return (
                not t.get("internal_gaps")
                and not t.get("orphan_fragments")
                and not t.get("missing_words")
                and t.get("foreign_leak") is None
                and (t.get("overflow_sec") or 0.0) <= 0.10
                and (t.get("cer") is None or t["cer"] <= 0.03)
                and len(pauses) <= 1
                and sum(d for _, d in pauses) <= 0.40
            )
        from src.audio.audio_mixer import AudioMixer
        from src.voice.uzbek_asr import DEFAULT_LOCAL_MODEL, UzbekASR, articulation_rate, find_unnatural_pauses

        out_file = Path(output_path)
        try:  # flag words known to fail before spending takes on them
            from src.voice.tts_lexicon import warn_hard_words

            warn_hard_words(text, f"{out_file.name}: ")
        except Exception:
            pass
        pool = list(seeds or self.QC_SEEDS)
        candidate_seeds = ([int(seed)] if seed is not None else []) + [s for s in pool if s != seed]
        if not candidate_seeds:
            candidate_seeds = [self.seed]
        if max_attempts:
            candidate_seeds = candidate_seeds[: max(1, int(max_attempts))]
        elif escalate and seeds is None:
            # Escalation seeds are appended; the early "clean" exit means they only run when needed
            candidate_seeds += [s for s in self.QC_ESCALATION_SEEDS if s not in candidate_seeds]

        if use_uzbek_asr is None:
            use_uzbek_asr = bool(
                use_whisper
                and os.environ.get("MEDIALAB_UZ_ASR", "1") != "0"
                and (DEFAULT_LOCAL_MODEL / "model.safetensors").exists()
            )
        asr = UzbekASR() if use_uzbek_asr else None

        from src.voice import voice_match

        match = voice_match.load(speaker_wav)
        embedder = voice_match.SpeakerEmbedder if match and voice_match.SpeakerEmbedder.available() else None
        # With a match profile every line gets at least two fresh takes, and among equally
        # intelligible takes (penalty within SIMILARITY_BAND of the best) the one that sounds
        # most like the real speaker (CAM++ similarity to the reference) is kept.
        min_new_takes = 2 if embedder else 1
        if match and match.get("match_pace") and float(match.get("render_speed", 1.0)) < 1.0:
            # pauses are rendered longer too (and capped by voice_match.limit_pauses): judge gaps on that scale
            min_gap_sec = min_gap_sec / float(match["render_speed"])

        cap_text = caption_text if caption_text is not None else text
        norm_text = prepare_prosody_text(text)
        takes: List[Dict[str, Any]] = []
        clean_found = False
        reuse_existing = (not overwrite) and out_file.exists()
        report_path = out_file.with_suffix(".qc.json")
        prev_takes: List[Dict[str, Any]] = []
        prev_chosen: Tuple[Optional[int], Optional[float]] = (None, None)
        if reuse_existing and report_path.exists():
            # Same seed + same text = same audio: never re-render seeds an earlier run already scored
            try:
                prev = _json.loads(report_path.read_text(encoding="utf-8"))
                if prev.get("text") == text:
                    prev_chosen = (prev.get("chosen_seed"), prev.get("chosen_speed"))
                    if prev_chosen[0] is None:
                        # Older reports lost the seed of a re-used take: recover it from the history
                        # entry with the same chosen penalty/transcript (seed + speed reproduce it).
                        cands = [
                            t for t in prev.get("takes", [])
                            if t.get("seed") is not None
                            and t.get("penalty") == prev.get("chosen_penalty")
                        ]
                        if cands:
                            prev_chosen = (cands[0]["seed"], cands[0].get("speed"))
                    prev_takes = [t for t in prev.get("takes", []) if t.get("seed") is not None]
                    tried = {t.get("seed") for t in prev_takes}
                    head, rest = candidate_seeds[:1], [s for s in candidate_seeds[1:] if s not in tried]
                    candidate_seeds = head + rest
            except (OSError, ValueError):
                pass

        def _score(cand: Path, take_seed: Optional[int], take_speed: Optional[float]) -> Dict[str, Any]:
            raw_data, sr = sf.read(str(cand))
            if raw_data.ndim > 1:
                raw_data = raw_data.mean(axis=1)
            trimmed = AudioMixer.trim_silence(raw_data, sr)
            speech_dur = len(trimmed) / float(sr)
            gaps = AudioMixer.find_internal_gaps(trimmed, sr, min_gap_sec=min_gap_sec)
            orphans = AudioMixer.find_orphan_fragments(trimmed, sr)
            odd_pauses = find_unnatural_pauses(trimmed, sr, text)
            overflow = max(0.0, speech_dur - float(slot_sec)) if slot_sec else 0.0

            t0 = round(segment_start, 3)
            words, transcript = WordAligner.align_segment(
                cand,
                canonical_text=cap_text,
                segment_start=t0,
                segment_end=t0 + speech_dur,
                use_whisper=use_whisper,
            )
            foreign_ok, foreign_msg = (True, "OK")
            if use_whisper and transcript:
                foreign_ok, foreign_msg = WordAligner.check_uzbek_qc(transcript, expected_text=norm_text)

            cer = None
            missing: List[str] = []
            uz_transcript = ""
            if asr is not None:
                sc = asr.score(trimmed, text, sr=sr)
                cer, missing, uz_transcript = sc.cer, sc.missing_words, sc.transcript
                # Vanilla Whisper often writes Uzbek in Cyrillic or garbage scripts, so its
                # "foreign script" flag is only trusted when the Uzbek ASR corroborates it
                # (a real non-Uzbek phoneme leak shows up there as extra words / high CER).
                from src.voice.uzbek_asr import error_rates as _er

                alien_extra = [
                    w for w in sc.extra_words
                    if not any(_er(m, w)[0] <= 0.34 for m in sc.missing_words)  # not a mis-hearing
                ]
                if not foreign_ok and cer <= target_cer and not alien_extra:
                    foreign_ok, foreign_msg = True, f"ignored (uncorroborated): {foreign_msg}"

            penalty = (
                (cer or 0.0) * 100.0
                + 4.0 * len(missing)
                + 25.0 * len(gaps)
                + 25.0 * len(orphans)
                + 8.0 * sum(p.dur_sec / 0.3 for p in odd_pauses)
                + (0.0 if foreign_ok else 40.0)
                + 30.0 * overflow
            )
            take = {
                "path": cand,
                "seed": take_seed,
                "speed": take_speed,
                "penalty": round(penalty, 2),
                "cer": cer,
                "missing_words": missing,
                "uz_transcript": uz_transcript,
                "whisper_transcript": transcript,
                "internal_gaps": [list(map(float, g)) for g in gaps] if gaps else [],
                "orphan_fragments": [list(map(float, o)) for o in orphans],
                "unnatural_pauses": [[p.at_sec, p.dur_sec] for p in odd_pauses],
                "foreign_leak": None if foreign_ok else foreign_msg,
                "speech_dur": round(speech_dur, 3),
                "overflow_sec": round(overflow, 3),
                "words": words,
            }
            take["syl_rate"] = round(articulation_rate(trimmed, sr, text), 3)
            if embedder is not None:
                take["similarity"] = round(embedder.similarity(trimmed, speaker_wav, sr=sr), 4)
            take["clean"] = (
                not gaps
                and not orphans
                and not odd_pauses
                and foreign_ok
                and overflow <= 0.10
                and (cer is None or (cer <= target_cer and not missing))
            )
            return take

        try:
            for attempt_idx, try_seed in enumerate(candidate_seeds):
                if attempt_idx == 0 and reuse_existing:
                    cand = out_file.with_name(out_file.stem + f".take{attempt_idx}.wav")
                    shutil.copy2(out_file, cand)
                    take_seed: Optional[int] = None  # existing take, seed unknown
                else:
                    cand = out_file.with_name(out_file.stem + f".take{attempt_idx}.wav")
                    self.synthesize(
                        text=text,
                        speaker_wav=speaker_wav,
                        output_path=cand,
                        emotion=emotion,
                        speed=speed,
                        seed=try_seed,
                        prompt_text=prompt_text,
                    )
                    take_seed = try_seed

                take = _score(cand, take_seed, speed if take_seed is not None else prev_chosen[1])
                takes.append(take)
                clean = take["clean"]
                gaps, odd_pauses, overflow = take["internal_gaps"], take["unnatural_pauses"], take["overflow_sec"]
                cer, missing, foreign_ok = take["cer"], take["missing_words"], take["foreign_leak"] is None
                penalty = take["penalty"]
                print(
                    f"[NavoiyTTS] QC take {attempt_idx} ({out_file.name}, seed={take_seed}): "
                    f"penalty={penalty:.1f} cer={cer} missing={missing} gaps={len(gaps)} "
                    f"fragments={len(take['orphan_fragments'])} "
                    f"odd_pauses={len(odd_pauses)} overflow={overflow:.2f}s foreign_ok={foreign_ok}"
                    + (f" sim={take['similarity']}" if "similarity" in take else "")
                    + (" -> CLEAN" if clean else "")
                )
                if clean:
                    clean_found = True
                    if sum(1 for t in takes if t["seed"] is not None) >= min_new_takes or take_seed is None:
                        break
                    continue
                if clean_found and sum(1 for t in takes if t["seed"] is not None) >= min_new_takes:
                    break  # a clean take exists and the voice-match comparison has its second take
                # Speed: a take that is only a hair from clean (no lost words, a one-phoneme slip,
                # at most one short extra breath) is accepted once the first wave has been tried,
                # instead of burning the whole escalation wave on it.
                n_new = sum(1 for t in takes if t["seed"] is not None)
                best_so_far = min(takes, key=lambda t: t["penalty"])
                if n_new >= accept_after and _good_enough(best_so_far):
                    print(f"[NavoiyTTS] QC: accepting near-clean take for {out_file.name} "
                          f"(penalty={best_so_far['penalty']}) after {n_new} takes")
                    break
                # A word the Uzbek ASR misses in EVERY take is not fixed by another seed: it is the
                # ASR's own limit (e.g. it hears "bo'ladi" as "bo'ldi") or the model's steady
                # pronunciation. Judge the best take without those words instead of burning the
                # escalation wave on them (measured: 14+ takes, ~35 min, and take 0 won anyway).
                persistent = _persistent_misses(takes)
                if n_new >= accept_after and persistent and _good_enough(
                    {**best_so_far, "missing_words": [w for w in best_so_far["missing_words"] if w not in persistent]}
                ):
                    print(f"[NavoiyTTS] QC: {sorted(persistent)} missed in all {n_new} takes (ASR limit or steady "
                          f"pronunciation; another seed won't change it): accepting best take for {out_file.name} "
                          f"(penalty={best_so_far['penalty']}). Listen to those words.")
                    break
                if (
                    attempt_idx + 1 == len(self.QC_SEEDS)
                    and best_so_far["penalty"] <= escalate_above
                    and escalate and seeds is None and not max_attempts
                ):
                    print(f"[NavoiyTTS] QC: best penalty {best_so_far['penalty']} <= {escalate_above}: "
                          f"skipping the escalation wave for {out_file.name}")
                    break

            best = min(takes, key=lambda t: t["penalty"])
            if embedder is not None:
                close = [t for t in takes if t["penalty"] <= best["penalty"] + self.SIMILARITY_BAND and "similarity" in t]
                if close:
                    closest = max(close, key=lambda t: t["similarity"])
                    if closest is not best:
                        print(f"[NavoiyTTS] Voice match: seed {closest['seed']} (sim {closest['similarity']}) over "
                              f"seed {best['seed']} (sim {best.get('similarity')}), penalty {closest['penalty']} vs {best['penalty']}")
                    best = closest

            if target_rate is None and match and match.get("match_pace") and match.get("syl_rate"):
                target_rate = float(match["syl_rate"])  # the real speaker's own pace
            if target_rate is None and os.environ.get("MEDIALAB_TARGET_SYL_RATE"):
                target_rate = float(os.environ["MEDIALAB_TARGET_SYL_RATE"])
            rate = best.get("syl_rate") or 0.0
            if abs(1.0 / tempo_factor(rate, target_rate, best["speech_dur"]) - 1.0) > rate_tolerance:
                src_seed = best["seed"] if best["seed"] is not None else prev_chosen[0]
                src_speed = float(best.get("speed") or (prev_chosen[1] if best["seed"] is None else None) or speed)
                # Full correction first; if it hurts intelligibility, a half step still evens the pace
                for step, frac in enumerate((1.0, 0.5)):
                    factor = tempo_factor(rate, target_rate, best["speech_dur"], frac)
                    cand = out_file.with_name(out_file.stem + f".tempo{step}.wav")
                    # Pitch-preserving WSOLA stretch of the chosen take itself. Re-rendering with the
                    # model's `speed` was measured to change the sampled tokens (new mispronunciations)
                    # and to move the pace far less than asked, so the exact approved audio is reused.
                    new_speed = src_speed * factor
                    subprocess.run(
                        ["ffmpeg", "-y", "-v", "error", "-i", str(best["path"]),
                         "-af", f"atempo={factor:.4f}", str(cand)],
                        check=True,
                    )
                    tempo_take = _score(cand, src_seed, round(new_speed, 4))
                    takes.append(tempo_take)
                    ok = (
                        tempo_take["penalty"] <= best["penalty"] + 1.0
                        and abs(tempo_take["syl_rate"] / target_rate - 1.0) < abs(rate / target_rate - 1.0)
                    )
                    print(
                        f"[NavoiyTTS] Tempo {out_file.name} (step {frac:g}): {rate:.2f} -> "
                        f"{tempo_take['syl_rate']:.2f} syl/s (target {target_rate:.2f}, speed {new_speed:.3f}), "
                        f"penalty {best['penalty']} -> {tempo_take['penalty']} -> {'KEPT' if ok else 'rejected'}"
                    )
                    if ok:
                        best = tempo_take
                        break

            shutil.copy2(best["path"], out_file)
            if not clean_found:
                print(
                    f"[NavoiyTTS] QC: no fully clean take for {out_file.name} after {len(takes)} attempts; "
                    f"kept best (seed={best['seed']}, penalty={best['penalty']})."
                )
            report = {
                "text": text,
                # A re-used take keeps the seed/speed it was rendered with (needed to re-render it)
                "chosen_seed": best["seed"] if best["seed"] is not None else prev_chosen[0],
                "chosen_penalty": best["penalty"],
                "chosen_speed": best.get("speed") if best["seed"] is not None else prev_chosen[1],
                "syl_rate": best.get("syl_rate"),
                "takes": prev_takes + [
                    {k: v for k, v in t.items() if k not in ("path", "words")}
                    for t in takes
                    if not (t["seed"] is None and prev_takes)  # re-scored existing take: history already has it
                ],
            }
            report_path.write_text(
                _json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8"
            )
        finally:
            for t in takes:
                Path(t["path"]).unlink(missing_ok=True)

        transcript = best["uz_transcript"] or best["whisper_transcript"]
        return out_file, best["words"], transcript, best["speech_dur"]

    def generate_all_segments(
        self,
        segments_data: list,
        speaker_wav: str | Path,
        out_dir: str | Path,
        emotion: str = "calm",
        speed: float = 1.0,
        overwrite: bool = False,
        prompt_text: Optional[str] = None,
        qc_check: bool = True,
        use_whisper: bool = True,
    ) -> List[Tuple[float, float, Path]]:
        target_dir = Path(out_dir)
        target_dir.mkdir(parents=True, exist_ok=True)
        results = []
        for i, item in enumerate(segments_data):
            seg_text = str(item.get("text", "")).strip()
            if not seg_text:
                print(f"[NavoiyTTS] Warning: Skipping empty segment {i}.")
                continue
            out_file = target_dir / f"navoiy_seg_{i}.wav"
            seg_speed = float(item.get("speed", speed))
            seg_seed = item.get("seed", None)
            seg_emotion = item.get("emotion", emotion)

            if qc_check:
                self.synthesize_with_qc(
                    text=seg_text,
                    speaker_wav=speaker_wav,
                    output_path=out_file,
                    segment_start=float(item.get("start", 0.0)),
                    slot_sec=(
                        float(item["end"]) - float(item["start"])
                        if item.get("end") is not None and float(item["end"]) > float(item.get("start", 0.0))
                        else None
                    ),
                    emotion=seg_emotion,
                    speed=seg_speed,
                    seed=seg_seed,
                    prompt_text=prompt_text,
                    overwrite=overwrite,
                    use_whisper=use_whisper,
                )
            elif not out_file.exists() or overwrite:
                self.synthesize(
                    text=seg_text,
                    speaker_wav=speaker_wav,
                    output_path=out_file,
                    emotion=seg_emotion,
                    speed=seg_speed,
                    seed=seg_seed,
                    prompt_text=prompt_text,
                )
            else:
                print(f"[NavoiyTTS] Using existing clean segment: {out_file.name}")
            results.append((item["start"], item["end"], out_file))
        return results
