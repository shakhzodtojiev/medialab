"""Navoiy-TTS on the Apple GPU: the worker process (runs in the MLX environment, not in the kit's).

One JSON line in, one line out: {"input": npz, "output": npy, "seed", "top_p", "top_k", "speed"} -> `@@{"ok": true}`.
The npz holds what CosyVoice2's own frontend made, so the text, the reference voice and every later step (tail cut,
stitching, judging) are the same as on the CPU; only the language model, the flow and the vocoder run here.
"""

import json
import sys
import types

import numpy as np

MAX_CONSECUTIVE, WINDOW, MAX_IN_WINDOW = 10, 20, 14  # as apply_stutter_guard in navoiy_engine.py


def sample(logp: np.ndarray, decoded: list, top_p: float, top_k: int, rng: np.random.Generator) -> int:
    """Nucleus sampling behind the stutter guard: the same rules as the CPU engine's `robust_sampling`."""
    logp = logp.astype(np.float64).copy()
    if len(decoded) >= MAX_CONSECUTIVE and len(set(decoded[-MAX_CONSECUTIVE:])) == 1:
        logp[decoded[-1]] = -np.inf
    if len(decoded) >= MAX_IN_WINDOW:
        tokens, counts = np.unique(decoded[-WINDOW:], return_counts=True)
        logp[tokens[counts >= MAX_IN_WINDOW]] = -np.inf
    prob = np.exp(logp - logp.max())
    prob /= prob.sum()
    order = np.argsort(-prob, kind="stable")[:top_k]
    kept = int((np.cumsum(prob[order]) < top_p).sum()) + 1
    order = order[:kept]
    return int(rng.choice(order, p=prob[order] / prob[order].sum()))


def main(model_dir: str) -> None:
    # The package imports its weight converter, which needs torch; speaking does not.
    converter = types.ModuleType("convert")
    converter.convert_from_source = None
    sys.modules["mlx_audio.tts.models.cosyvoice2.scripts.convert"] = converter
    import mlx.core as mx
    from mlx_audio.tts.models.cosyvoice2.cosyvoice2 import load_cosyvoice2

    model = load_cosyvoice2(model_dir)
    mx.eval(model.parameters())
    print('@@{"ready": true}', flush=True)

    def length(a):
        return mx.array([a.shape[1]], dtype=mx.int32)

    for line in sys.stdin:
        job = json.loads(line)
        try:
            data = np.load(job["input"])
            ids = {k: mx.array(data[k].astype(np.int32)) for k in ("text", "prompt_text", "llm_token", "flow_token")}
            feat, emb = mx.array(data["feat"].astype(np.float32)), mx.array(data["embedding"].astype(np.float32))
            rng = np.random.default_rng(job["seed"])
            mx.random.seed(job["seed"])
            model.llm.sampling = lambda logp, decoded, _k: sample(
                np.array(logp.astype(mx.float32)), decoded, job["top_p"], job["top_k"], rng)
            tokens = list(model.generate_tokens(
                ids["text"], length(ids["text"]), ids["prompt_text"], length(ids["prompt_text"]),
                ids["llm_token"], length(ids["llm_token"])))
            speech = mx.array([tokens], dtype=mx.int32)
            mel, _ = model.tokens_to_mel(speech, length(speech), ids["flow_token"], length(ids["flow_token"]),
                                         feat, length(feat), emb, n_timesteps=10)
            if job["speed"] != 1.0:  # as CosyVoice2Model.token2wav: the picture of the sound is stretched in time
                old = np.array(mel.astype(mx.float32))
                at = np.clip((np.arange(int(old.shape[2] / job["speed"])) + 0.5) * old.shape[2]
                             / int(old.shape[2] / job["speed"]) - 0.5, 0, old.shape[2] - 1)
                low = np.floor(at).astype(int)
                high = np.minimum(low + 1, old.shape[2] - 1)
                mel = mx.array((old[..., low] * (1 - (at - low)) + old[..., high] * (at - low)).astype(np.float32))
            audio = np.array(model.mel_to_audio(mel).astype(mx.float32)).reshape(1, -1)
            np.save(job["output"], audio)
            mx.clear_cache()
            print("@@" + json.dumps({"ok": True, "tokens": len(tokens)}), flush=True)
        except Exception as error:  # the engine decides what to do with it
            print("@@" + json.dumps({"ok": False, "error": f"{type(error).__name__}: {error}"}), flush=True)


if __name__ == "__main__":
    main(sys.argv[1])
