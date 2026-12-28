"""Navoiy-TTS on the Apple GPU: stands in for CosyVoice2Model inside NavoiyVoice2 (the default once it is installed;
MEDIALAB_TTS_DEVICE=cpu goes back to the processor).

MLX lives in an environment of its own (`MLX_PYTHON`), the weights in `MLX_MODEL`; docs/TTS_AND_VOICE_CLONING.md says
how both are made. Without them the engine stays on the CPU.
"""

from __future__ import annotations

import json
import os
import subprocess
import tempfile
from pathlib import Path
from typing import Any, Dict, Iterator

import numpy as np
import torch

ROOT = Path(__file__).resolve().parents[3]
MLX_PYTHON = Path(os.environ.get("MEDIALAB_MLX_PYTHON", ROOT / ".venv-mlx/bin/python"))
MLX_MODEL = Path(os.environ.get("MEDIALAB_MLX_MODEL", ROOT / "pretrained_models/navoiy-mlx"))


def available() -> bool:
    return MLX_PYTHON.exists() and (MLX_MODEL / "model.safetensors").exists()


class MlxModel:
    """`tts(**model_input)` as CosyVoice2Model has it, computed by the worker process."""

    def __init__(self, engine: Any):
        self.engine = engine  # its active_top_p and active_top_k are read for every chunk
        self.folder = tempfile.TemporaryDirectory(prefix="navoiy_mlx_")
        self.process = subprocess.Popen(
            [str(MLX_PYTHON), str(Path(__file__).with_name("navoiy_mlx_worker.py")), str(MLX_MODEL)],
            stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)
        self._answer()

    def _answer(self) -> Dict[str, Any]:
        for line in self.process.stdout:
            if line.startswith("@@"):
                return json.loads(line[2:])
        raise RuntimeError(f"the MLX worker stopped (exit code {self.process.wait()})")

    def tts(self, stream: bool = False, speed: float = 1.0, **given: Any) -> Iterator[Dict[str, torch.Tensor]]:
        none = torch.zeros(1, 0, dtype=torch.int32)
        source, target = Path(self.folder.name) / "in.npz", Path(self.folder.name) / "out.npy"
        np.savez(source, text=given["text"].numpy(), prompt_text=given.get("prompt_text", none).numpy(),
                 llm_token=given.get("llm_prompt_speech_token", none).numpy(),
                 flow_token=given["flow_prompt_speech_token"].numpy(),
                 feat=given["prompt_speech_feat"].numpy(), embedding=given["flow_embedding"].numpy())
        # The engine seeds torch before a take: drawn from it, the same seed gives the same take, a retry another one.
        job = {"input": str(source), "output": str(target), "seed": int(torch.randint(0, 2**31 - 1, (1,))),
               "top_p": self.engine.active_top_p, "top_k": self.engine.active_top_k, "speed": speed}
        self.process.stdin.write(json.dumps(job) + "\n")
        self.process.stdin.flush()
        answer = self._answer()
        if not answer["ok"]:
            raise RuntimeError(f"MLX: {answer['error']}")
        yield {"tts_speech": torch.from_numpy(np.load(target))}

    def close(self) -> None:
        if self.process.poll() is None:
            self.process.stdin.close()
            self.process.wait(timeout=30)
        self.folder.cleanup()
