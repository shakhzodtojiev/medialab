"""Navoiy-TTS weights for the Apple GPU, once per computer: `uv run python -m src.voice.tts.navoiy_mlx_convert`.

Two environments share the work: this one has torch and reads the checkpoints, the MLX one has the package whose key and
shape rules turn them into `pretrained_models/navoiy-mlx/`. The language model is kept in float16, the rest in float32.
"""

import importlib.util
import json
import re
import subprocess
import sys
import tempfile
import types
from pathlib import Path


def read_checkpoints(raw: Path) -> None:
    import torch
    from safetensors.torch import save_file

    from src.voice.tts.navoiy_engine import PRETRAINED_DIR, unwrap_state_dict

    base = PRETRAINED_DIR / "CosyVoice2-0.5B"
    for name, file in (("llm", PRETRAINED_DIR / "navoiy-tts/emotion_600h_joint.pt"),
                       ("flow", base / "flow.pt"), ("hift", base / "hift.pt")):
        state = unwrap_state_dict(torch.load(file, map_location="cpu", weights_only=True, mmap=True))
        weights = {}
        for key, value in state.items():
            if hasattr(value, "shape"):
                half = name == "llm" and value.is_floating_point()
                weights[re.sub(r"^(module\.|model\.llm\.)", "", key)] = (value.half() if half else value).contiguous().clone()
        save_file(weights, str(raw / f"{name}.safetensors"))
        print(f"[MLX] read {name}: {len(weights)} weights", flush=True)


class _Tensor:
    """The package's rules call `.cpu().numpy()` on every weight."""

    def __init__(self, array):
        self.array = array

    def cpu(self):
        return self

    def numpy(self):
        return self.array


def write_model(raw: Path, out: Path) -> None:
    import numpy as np
    from safetensors.numpy import load_file, save_file

    package = Path(importlib.util.find_spec("mlx_audio").submodule_search_locations[0])
    spec = importlib.util.spec_from_file_location("rules", package / "tts/models/cosyvoice2/scripts/convert.py")
    rules = importlib.util.module_from_spec(spec)
    sys.modules.setdefault("torch", types.ModuleType("torch"))  # imported by the rules, not used by them
    spec.loader.exec_module(rules)

    def read(name):
        return {k: _Tensor(v) for k, v in load_file(str(raw / f"{name}.safetensors")).items()}

    speech, text = rules.convert_llm_weights(read("llm"))
    parts = {"llm": speech, "qwen2": text, "flow": rules.convert_flow_weights(read("flow")),
             "hift": rules.convert_hift_weights(read("hift"))}
    weights = {f"{part}.{k}": np.ascontiguousarray(v) for part, found in parts.items() for k, v in found.items()}
    out.mkdir(parents=True, exist_ok=True)
    (out / "config.json").write_text(json.dumps({"model_type": "cosyvoice2", "version": "0.5B", "sample_rate": 24000,
                                                 "mel_channels": 80, "speech_token_size": 6561}), encoding="utf-8")
    save_file(weights, str(out / "model.safetensors"))
    print(f"[MLX] wrote {len(weights)} weights to {out}", flush=True)


if __name__ == "__main__":
    if len(sys.argv) == 3:  # the second half, started below in the MLX environment
        write_model(Path(sys.argv[1]), Path(sys.argv[2]))
    else:
        from src.voice.tts.navoiy_mlx import MLX_MODEL, MLX_PYTHON

        with tempfile.TemporaryDirectory(prefix="navoiy_mlx_") as folder:
            read_checkpoints(Path(folder))
            subprocess.run([str(MLX_PYTHON), __file__, folder, str(MLX_MODEL)], check=True)
