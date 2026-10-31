#!/usr/bin/env python3
"""
Navoiy-TTS Engine with CosyVoice2 Runtime.
Specialized for authentic Uzbek speech synthesis and voice cloning.
Supports emotion modulation and aggressive text normalization.
"""

from __future__ import annotations

import json
import logging
import os
import random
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
ROOT_DIR = Path(__file__).resolve().parent.parent.parent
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
from cosyvoice.cli.cosyvoice import CosyVoice2
from cosyvoice.cli.frontend import CosyVoiceFrontEnd
from cosyvoice.cli.model import CosyVoice2Model
from src.uzbek_normalizer import UzbekNormalizer, normalize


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
        base_dir = Path(base_model_dir).resolve()
        ckpt_path = Path(checkpoint_path).resolve()
        self.model_dir = str(base_dir)
        self.fp16 = False

        hyper_yaml_path = base_dir / "cosyvoice2.yaml"
        if not hyper_yaml_path.exists():
            raise FileNotFoundError(f"{hyper_yaml_path} not found!")

        with open(hyper_yaml_path, "r", encoding="utf-8") as f:
            configs = load_hyperpyyaml(
                f,
                overrides={"qwen_pretrain_path": str(base_dir / "CosyVoice-BlankEN")},
            )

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
        # Enforce safe nucleus sampling with multi-token repetition penalty to eliminate ras_sampling foreign language hallucinations & repetition stutters
        from cosyvoice.utils.common import nucleus_sampling

        def robust_sampling(weighted_scores, decoded_tokens, sampling):
            if len(decoded_tokens) > 0:
                recent = decoded_tokens[-15:]
                counts = {}
                for tok in recent:
                    counts[tok] = counts.get(tok, 0) + 1
                for tok, count in counts.items():
                    if count >= 2:
                        weighted_scores[tok] -= 2.0 * count
                    if count >= 3:
                        weighted_scores[tok] = -float("inf")
            return nucleus_sampling(weighted_scores, top_p=0.8, top_k=25)

        self.model.llm.sampling = robust_sampling
        print("[NavoiyVoice2] Model ready with robust anti-stutter nucleus sampling.")


class NavoiyTTSEngine:
    """High-level wrapper for Navoiy-TTS voice synthesis and cloning."""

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

        self.model = NavoiyVoice2(
            base_model_dir=base_dir,
            checkpoint_path=ckpt_path,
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

    def get_instruction(self, emotion: str) -> str:
        entry = self.emotion_lookup.get(emotion.lower().strip("[]"))
        if entry:
            return entry["instruct"].strip() + "<|endofprompt|>"
        return "Speak in a calm, steady, neutral voice with even pacing and relaxed intonation.<|endofprompt|>"

    def synthesize(
        self,
        text: str,
        speaker_wav: str | Path,
        output_path: str | Path,
        emotion: str = "calm",
        speed: float = 1.0,
        seed: Optional[int] = None,
        prompt_text: Optional[str] = None,
    ) -> Path:
        out_file = Path(output_path)
        out_file.parent.mkdir(parents=True, exist_ok=True)

        # Set seed for reproducible generation
        eff_seed = seed if seed is not None else self.seed
        self._set_seed(eff_seed)

        # Normalize Uzbek text (numbers to words, Cyrillic -> Latin, etc.)
        norm_text = normalize(text, mode="infer")

        chunks = []
        with torch.inference_mode():
            # Navoiy-TTS (emotion_600h_joint.pt) is specifically instruction-tuned.
            # Official inference (see navoiy-tts/inference.py) uses inference_instruct2.
            instruction = self.get_instruction(emotion)
            print(f"[NavoiyTTS] Synthesizing ({emotion} via instruct2): '{norm_text}'")
            for result in self.model.inference_instruct2(
                tts_text=norm_text,
                instruct_text=instruction,
                prompt_wav=str(Path(speaker_wav).resolve()),
                stream=False,
                speed=speed,
                text_frontend=True,
            ):
                chunks.append(result["tts_speech"].detach().cpu())

        if not chunks:
            raise RuntimeError("Navoiy model produced no audio.")

        audio = torch.cat(chunks, dim=1)
        # Save output WAV at 24kHz
        torchaudio.save(str(out_file), audio, self.model.sample_rate)
        duration = audio.shape[-1] / self.model.sample_rate
        print(f"[NavoiyTTS] Output: {out_file.name} ({duration:.2f}s)")
        return out_file

    def generate_all_segments(
        self,
        segments_data: list,
        speaker_wav: str | Path,
        out_dir: str | Path,
        emotion: str = "calm",
        speed: float = 1.0,
        overwrite: bool = False,
    ) -> List[Tuple[float, float, Path]]:
        target_dir = Path(out_dir)
        target_dir.mkdir(parents=True, exist_ok=True)
        results = []
        for i, item in enumerate(segments_data):
            out_file = target_dir / f"navoiy_seg_{i}.wav"
            seg_speed = float(item.get("speed", speed))
            seg_seed = item.get("seed", None)

            if not out_file.exists() or overwrite:
                self.synthesize(
                    text=item["text"],
                    speaker_wav=speaker_wav,
                    output_path=out_file,
                    emotion=emotion,
                    speed=seg_speed,
                    seed=seg_seed,
                )
            else:
                print(f"[NavoiyTTS] Using existing clean segment: {out_file.name}")
            results.append((item["start"], item["end"], out_file))
        return results
