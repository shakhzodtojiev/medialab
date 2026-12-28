"""The Apple GPU stand-in: the worker's sampling rules and the talk between the engine and the worker process."""

import sys
import types

import numpy as np
import pytest
import torch

from src.voice.tts import navoiy_mlx
from src.voice.tts.navoiy_mlx_worker import sample

GIVEN = {"text": torch.ones(1, 3, dtype=torch.int32), "flow_prompt_speech_token": torch.ones(1, 4, dtype=torch.int32),
         "prompt_speech_feat": torch.zeros(1, 8, 80), "flow_embedding": torch.zeros(1, 192)}


def test_sampling_keeps_only_the_nucleus():
    logp = np.log(np.array([0.5, 0.3, 0.15, 0.05]))
    rng = np.random.default_rng(1)
    assert {sample(logp, [], 0.7, 18, rng) for _ in range(200)} == {0, 1}
    assert {sample(logp, [], 0.99, 1, rng) for _ in range(50)} == {0}


def test_a_stuck_token_is_barred():
    logp = np.log(np.array([0.97, 0.02, 0.01]))
    rng = np.random.default_rng(1)
    assert sample(logp, [0] * 9, 0.7, 18, rng) == 0  # a long vowel is allowed
    assert sample(logp, [0] * 10, 0.7, 18, rng) != 0
    assert sample(logp, [0, 0, 0, 1] * 5, 0.7, 18, rng) != 0


@pytest.fixture
def worker(tmp_path, monkeypatch):
    def start(body):
        script = tmp_path / "navoiy_mlx_worker.py"
        script.write_text("import json, sys\nimport numpy as np\nprint('noise')\nprint('@@{\"ready\": true}', flush=True)\n"
                          "for line in sys.stdin:\n    job = json.loads(line)\n" + body, encoding="utf-8")
        monkeypatch.setattr(navoiy_mlx, "MLX_PYTHON", sys.executable)
        monkeypatch.setattr(navoiy_mlx, "__file__", str(tmp_path / "navoiy_mlx.py"))
        return navoiy_mlx.MlxModel(types.SimpleNamespace(active_top_p=0.7, active_top_k=18))
    return start


def test_same_seed_same_take_and_a_retry_differs(worker):
    model = worker("    np.save(job['output'], np.full((1, 5), job['seed'] % 9973, dtype=np.float32))\n"
                   "    print('@@' + json.dumps({'ok': True}), flush=True)\n")
    torch.manual_seed(7)
    first, retry = (next(model.tts(**GIVEN))["tts_speech"] for _ in range(2))
    torch.manual_seed(7)
    again = next(model.tts(**GIVEN))["tts_speech"]
    model.close()
    assert first.shape == (1, 5) and torch.equal(first, again) and not torch.equal(first, retry)


def test_a_failed_chunk_and_a_dead_worker_are_errors(worker):
    model = worker("    print('@@' + json.dumps({'ok': False, 'error': 'no memory'}), flush=True)\n    break\n")
    with pytest.raises(RuntimeError, match="no memory"):
        next(model.tts(**GIVEN))
    with pytest.raises((RuntimeError, BrokenPipeError)):
        next(model.tts(**GIVEN))


def test_the_engine_accepts_the_device(monkeypatch):
    from src.voice.tts.navoiy_engine import resolve_tts_device

    monkeypatch.setenv("MEDIALAB_TTS_DEVICE", "mlx")
    assert resolve_tts_device() == "mlx"


def test_the_gpu_is_taken_by_itself_once_installed(monkeypatch):
    from src.voice.tts import navoiy_engine, navoiy_mlx

    monkeypatch.delenv("MEDIALAB_TTS_DEVICE", raising=False)
    monkeypatch.setattr(navoiy_engine.torch.cuda, "is_available", lambda: False)
    for installed, stock, device in ((True, True, "mlx"), (True, False, "cpu"), (False, True, "cpu")):
        monkeypatch.setattr(navoiy_mlx, "available", lambda: installed)
        assert navoiy_engine.resolve_tts_device(stock) == device
