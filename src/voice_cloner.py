import os
import sys
from pathlib import Path

# Automatically accept Coqui CPML license
os.environ["COQUI_TOS_AGREED"] = "1"

import torch
import soundfile as sf
import torchaudio

# 1. Fix PyTorch 2.6+ weights_only=True default for Coqui TTS checkpoints
_orig_load = torch.load
def _patched_load(*args, **kwargs):
    kwargs["weights_only"] = False
    return _orig_load(*args, **kwargs)
torch.load = _patched_load

# 2. Fix torchaudio 2.11 torchcodec requirement using soundfile
def _patched_torchaudio_load(filepath, **kwargs):
    data, samplerate = sf.read(filepath)
    tensor = torch.from_numpy(data).float()
    if tensor.ndim == 1:
        tensor = tensor.unsqueeze(0)
    else:
        tensor = tensor.transpose(0, 1)
    return tensor, samplerate
torchaudio.load = _patched_torchaudio_load

from TTS.api import TTS

class XTTSVoiceCloner:
    """Clones voices using Coqui XTTS-v2 multilingual model."""

    def __init__(self, device: str = "cpu"):
        self.device = device
        print(f"[XTTSVoiceCloner] Loading XTTS-v2 on {device}...")
        self.tts = TTS("tts_models/multilingual/multi-dataset/xtts_v2").to(device)

    def clone_to_file(
        self,
        text: str,
        speaker_wav: str | Path,
        output_path: str | Path,
        language: str = "tr"
    ) -> Path:
        out = Path(output_path)
        out.parent.mkdir(parents=True, exist_ok=True)
        print(f"[XTTSVoiceCloner] Synthesizing ({language}): '{text}'")
        self.tts.tts_to_file(
            text=text,
            speaker_wav=str(speaker_wav),
            language=language,
            file_path=str(out)
        )
        print(f"[XTTSVoiceCloner] Cloned audio saved to: {out}")
        return out

    def generate_all_segments(
        self,
        segments_data: list,
        speaker_wav: str | Path,
        out_dir: str | Path,
        language: str = "tr"
    ) -> list[tuple[float, Path]]:
        target_dir = Path(out_dir)
        target_dir.mkdir(parents=True, exist_ok=True)
        results = []
        for i, item in enumerate(segments_data):
            out_file = target_dir / f"cloned_seg_{i}.wav"
            self.clone_to_file(
                text=item["text"],
                speaker_wav=speaker_wav,
                output_path=out_file,
                language=language
            )
            results.append((item["start"], out_file))
        return results
