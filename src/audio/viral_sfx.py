"""
Sound packs for the 10 viral templates (studio/src/viral). Every template gets its own sound character
for the same set of roles; Remotion (studio/src/viral/fx.tsx) places each role exactly on the animation
event it belongs to (word highlight, numeral slam, stamp, message in, clock tick, VS hit, phone ring…).

    uv run python -m src.audio.viral_sfx            # writes studio/public/sfx/viral/<template>/<role>.wav

All sounds are synthesised here (no third-party samples, no licences). 48 kHz stereo, 16-bit, peak -3 dBFS.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Callable, Dict

import numpy as np
import scipy.signal
import soundfile as sf

from src.audio.sfx import SFXGenerator as G

SR = 48000
ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "studio" / "public" / "sfx" / "viral"

ROLES = (
    "intro",  # first frame of the video
    "cut",  # every beat change
    "hi",  # a highlighted (*starred*) word lands
    "num",  # big numeral / mistake banner slams in
    "count",  # one tick of a counting number
    "land",  # the counted number lands
    "stamp",  # АФСОНА stamp
    "good",  # fact / correct / after
    "bad",  # error / wrong
    "msg",  # chat message in
    "typing",  # chat typing dots
    "tick",  # clock or timer tick
    "split",  # before/after divider sweeps
    "vs",  # VS badge
    "row",  # comparison row lands
    "result",  # quiz result
    "phone",  # clinic call card
    "sparkle",  # light accent
    "night",  # day turns to night
)

# ------------------------------------------------------------------ helpers


def _t(d: float) -> np.ndarray:
    return np.linspace(0.0, d, int(SR * d), endpoint=False, dtype=np.float32)


def _st(mono: np.ndarray, width: float = 0.0) -> np.ndarray:
    """mono -> stereo with a little Haas width"""
    d = int(0.004 * SR * width)
    left = mono
    right = np.concatenate([np.zeros(d, np.float32), mono[: len(mono) - d]]) if d else mono
    return np.stack([left, right], axis=1).astype(np.float32)


def _env(t: np.ndarray, attack: float, decay: float) -> np.ndarray:
    return np.minimum(1.0, t / max(attack, 1e-4)) * np.exp(-t / decay)


def _lp(x: np.ndarray, hz: float, order: int = 2) -> np.ndarray:
    return scipy.signal.sosfilt(scipy.signal.butter(order, hz, btype="low", fs=SR, output="sos"), x, axis=0)


def _hp(x: np.ndarray, hz: float, order: int = 2) -> np.ndarray:
    return scipy.signal.sosfilt(scipy.signal.butter(order, hz, btype="high", fs=SR, output="sos"), x, axis=0)


def _bp(x: np.ndarray, lo: float, hi: float) -> np.ndarray:
    return scipy.signal.sosfilt(scipy.signal.butter(2, [lo, hi], btype="band", fs=SR, output="sos"), x, axis=0)


def _norm(x: np.ndarray, peak: float = 0.707) -> np.ndarray:
    p = float(np.max(np.abs(x))) or 1.0
    return (x * (peak / p)).astype(np.float32)


def _pitch(x: np.ndarray, r: float) -> np.ndarray:
    """r > 1 = higher and shorter"""
    if abs(r - 1) < 1e-3:
        return x
    n = max(1, int(len(x) / r))
    return scipy.signal.resample(x, n, axis=0).astype(np.float32)


def _mix(*parts: tuple[np.ndarray, float, float]) -> np.ndarray:
    """(stereo, gain, offset_sec) ... -> one stereo clip"""
    n = max(int(off * SR) + len(x) for x, _, off in parts)
    out = np.zeros((n, 2), np.float32)
    for x, g, off in parts:
        o = int(off * SR)
        out[o : o + len(x)] += x * g
    return out


def _noise(n: int, seed: int) -> np.ndarray:
    return np.random.default_rng(seed).normal(0, 1, n).astype(np.float32)


# ------------------------------------------------------------------ new synths


def boom(f0: float = 52.0, d: float = 0.7) -> np.ndarray:
    """808-style sub hit with a click on top"""
    t = _t(d)
    f = f0 + 110 * np.exp(-t * 28)
    body = np.sin(2 * np.pi * np.cumsum(f) / SR) * _env(t, 0.002, d * 0.35)
    body = np.tanh(body * 1.8)
    click = _hp(_noise(len(t), 7), 1800) * _env(t, 0.0005, 0.006) * 0.5
    return _norm(_st(body + click))


def ping(f1: float = 1318.5, f2: float = 1760.0) -> np.ndarray:
    """two-note notification"""
    def note(f: float, d: float) -> np.ndarray:
        t = _t(d)
        return (np.sin(2 * np.pi * f * t) + 0.3 * np.sin(4 * np.pi * f * t)) * _env(t, 0.003, 0.09)
    a, b = note(f1, 0.16), note(f2, 0.3)
    out = np.zeros(int(0.42 * SR), np.float32)
    out[: len(a)] += a
    o = int(0.09 * SR)
    out[o : o + len(b)] += b
    return _norm(_st(out, 1))


def bubble(f0: float = 380.0, f1: float = 1250.0) -> np.ndarray:
    """water-drop pop"""
    t = _t(0.12)
    f = f0 + (f1 - f0) * (1 - np.exp(-t * 60))
    return _norm(_st(np.sin(2 * np.pi * np.cumsum(f) / SR) * _env(t, 0.002, 0.03)))


def ding(f: float = 1568.0, d: float = 1.0) -> np.ndarray:
    """bright bell (correct answer)"""
    t = _t(d)
    parts = [(1.0, 1.0, 0.45), (2.76, 0.45, 0.2), (5.4, 0.25, 0.08), (2.0, 0.3, 0.3)]
    x = sum(a * np.sin(2 * np.pi * f * m * t) * _env(t, 0.002, dec) for m, a, dec in parts)
    return _norm(G._add_room_tail(_st(x, 1), SR, 0.3))


def buzzer(f: float = 140.0, d: float = 0.45) -> np.ndarray:
    """game-show wrong answer"""
    t = _t(d)
    sq = np.sign(np.sin(2 * np.pi * f * t)) + 0.6 * np.sign(np.sin(2 * np.pi * f * 1.5 * t))
    trem = 0.75 + 0.25 * np.sin(2 * np.pi * 18 * t)
    x = _lp(sq * trem, 2400) * np.minimum(1, t / 0.01) * np.minimum(1, (d - t) / 0.06)
    return _norm(_st(x), 0.6)


def alarm(d: float = 0.7) -> np.ndarray:
    """two-tone warning"""
    t = _t(d)
    f = np.where((t * 6).astype(int) % 2 == 0, 880.0, 620.0)
    x = np.tanh(3 * np.sin(2 * np.pi * np.cumsum(f) / SR))
    x = _lp(x, 3500) * np.minimum(1, t / 0.01) * np.minimum(1, (d - t) / 0.08)
    return _norm(_st(x, 1), 0.6)


def laser(f0: float = 2600.0, f1: float = 180.0, d: float = 0.28) -> np.ndarray:
    """synth zap sweeping f0 -> f1"""
    t = _t(d)
    f = f1 + (f0 - f1) * np.exp(-t * (8 / d))
    ph = np.cumsum(f) / SR
    saw = 2 * (ph % 1) - 1
    return _norm(G._add_room_tail(_st(_lp(saw, 6000) * _env(t, 0.002, d * 0.5), 1), SR, 0.25))


def synth_whoosh(d: float = 0.45) -> np.ndarray:
    """filtered saw chord sweep (synthwave transition)"""
    t = _t(d)
    x = sum(2 * ((f * t) % 1) - 1 for f in (110, 165, 220.5, 277))
    cut = 300 + 5000 * np.sin(np.pi * t / d) ** 2
    y = np.zeros_like(x)
    for i in range(0, len(x), 512):  # block-wise moving low-pass
        sl = slice(i, i + 512)
        y[sl] = _lp(x[sl], float(cut[i]), 1)
    env = np.sin(np.pi * t / d) ** 1.4
    return _norm(G._add_room_tail(_st(y * env, 2), SR, 0.3))


def counter(f: float = 2100.0) -> np.ndarray:
    t = _t(0.03)
    return _norm(_st(np.sign(np.sin(2 * np.pi * f * t)) * _env(t, 0.001, 0.008)), 0.5)


def phone(d: float = 1.3) -> np.ndarray:
    """classic double ring"""
    t = _t(d)
    gate = (((t % 0.6) < 0.4)).astype(np.float32)
    ring = (np.sin(2 * np.pi * 440 * t) + np.sin(2 * np.pi * 480 * t)) * (0.6 + 0.4 * np.sign(np.sin(2 * np.pi * 20 * t)))
    x = _lp(ring, 3000) * _lp(gate, 60) * np.minimum(1, (d - t) / 0.05)
    return _norm(_st(x, 1), 0.55)


def clock_tick(low: bool = False) -> np.ndarray:
    t = _t(0.05)
    n = _bp(_noise(len(t), 3), 1800 if low else 3200, 4200 if low else 7000) * _env(t, 0.0005, 0.006)
    tone = np.sin(2 * np.pi * (900 if low else 1400) * t) * _env(t, 0.0005, 0.01) * 0.4
    return _norm(_st(n + tone), 0.5)


def vs_hit() -> np.ndarray:
    t = _t(1.1)
    metal = sum(a * np.sin(2 * np.pi * f * t) * _env(t, 0.001, dec) for f, a, dec in ((523, 1, 0.35), (1250, 0.6, 0.22), (2093, 0.4, 0.15), (3170, 0.25, 0.1)))
    crash = _hp(_noise(len(t), 11), 3000) * _env(t, 0.001, 0.25) * 0.5
    return _norm(_mix((boom(45, 0.9), 1.0, 0), (G._add_room_tail(_st(metal + crash, 2), SR, 0.35), 0.7, 0)))


def confetti() -> np.ndarray:
    rng = np.random.default_rng(5)
    parts = [(bubble(500 + 300 * rng.random(), 1500 + 900 * rng.random()), 0.5, 0.04 * i + 0.02 * rng.random()) for i in range(7)]
    return _norm(_mix((G.synthesize_shimmer(SR), 0.8, 0.05), *parts))


def reverse_swell(d: float = 0.7) -> np.ndarray:
    t = _t(d)
    x = _hp(_noise(len(t), 21), 400) * (t / d) ** 3
    return _norm(G._add_room_tail(_st(_lp(x, 7000), 2), SR, 0.3), 0.55)


def key_click() -> np.ndarray:
    t = _t(0.03)
    return _norm(_st(_bp(_noise(len(t), 13), 2500, 6000) * _env(t, 0.0003, 0.004)), 0.4)


def drone(d: float = 1.6) -> np.ndarray:
    """soft night pad"""
    t = _t(d)
    x = sum(np.sin(2 * np.pi * f * t + np.sin(2 * np.pi * 0.3 * t)) for f in (110, 164.8, 220))
    env = np.sin(np.pi * t / d) ** 2
    return _norm(G._add_room_tail(_st(x * env, 3), SR, 0.4), 0.45)


# ------------------------------------------------------------------ packs

S = G  # existing synths: whoosh pop impact chime tick riser sub_drop shimmer camera_shutter typewriter marker_swipe stamp glitch_blip page_flip

BASE: Dict[str, Callable[[], np.ndarray]] = {
    "intro": lambda: _mix((boom(48), 1, 0), (S.synthesize_shimmer(SR), 0.5, 0.02)),
    "cut": lambda: S.synthesize_whoosh(SR),
    "hi": lambda: _pitch(S.synthesize_pop(SR), 0.85),
    "num": lambda: _mix((boom(58, 0.6), 1, 0), (S.synthesize_impact(SR), 0.5, 0)),
    "count": lambda: S.synthesize_tick(SR),
    "land": lambda: S.synthesize_impact(SR),
    "stamp": lambda: S.synthesize_stamp(SR),
    "good": lambda: S.synthesize_chime(SR),
    "bad": lambda: buzzer(),
    "msg": lambda: ping(),
    "typing": lambda: key_click(),
    "tick": lambda: clock_tick(),
    "split": lambda: _mix((_pitch(S.synthesize_whoosh(SR), 0.7), 1, 0), (S.synthesize_shimmer(SR), 0.4, 0.2)),
    "vs": lambda: vs_hit(),
    "row": lambda: _mix((_pitch(S.synthesize_pop(SR), 0.7), 1, 0), (boom(70, 0.35), 0.5, 0)),
    "result": lambda: _mix((ding(), 1, 0), (confetti(), 0.6, 0.1)),
    "phone": lambda: phone(),
    "sparkle": lambda: S.synthesize_shimmer(SR),
    "night": lambda: drone(),
}

PACKS: Dict[str, Dict[str, Callable[[], np.ndarray]]] = {
    # 01 bold black/yellow: punchy pops and sub booms
    "savol": {"hi": lambda: _mix((_pitch(S.synthesize_pop(SR), 0.75), 1, 0), (boom(80, 0.25), 0.35, 0))},
    # 02 synthwave: lasers and filtered synth sweeps
    "top3": {
        "intro": lambda: _mix((laser(3200, 90, 0.6), 0.8, 0), (boom(45), 1, 0.05)),
        "cut": lambda: synth_whoosh(),
        "hi": lambda: laser(900, 2600, 0.14),
        "num": lambda: _mix((laser(2400, 60, 0.5), 0.7, 0), (boom(50, 0.8), 1, 0)),
        "good": lambda: _pitch(ding(1318.5), 1.0),
        "sparkle": lambda: laser(3000, 5000, 0.2),
    },
    # 03 paper: page flips, marker swipes, heavy rubber stamp
    "afsona": {
        "intro": lambda: _mix((S.synthesize_page_flip(SR), 1, 0), (_pitch(S.synthesize_stamp(SR), 0.85), 0.9, 0.12)),
        "cut": lambda: S.synthesize_page_flip(SR),
        "hi": lambda: S.synthesize_marker_swipe(SR),
        "stamp": lambda: _mix((_pitch(S.synthesize_stamp(SR), 0.8), 1, 0), (boom(60, 0.4), 0.6, 0)),
        "good": lambda: ding(1760),
        "bad": lambda: buzzer(120, 0.35),
    },
    # 04 shock numbers: glitch blips, digital counter
    "raqam": {
        "intro": lambda: _mix((S.synthesize_glitch_blip(SR), 1, 0), (S.synthesize_glitch_blip(SR), 0.8, 0.08), (boom(42, 0.9), 1, 0.1)),
        "cut": lambda: _mix((S.synthesize_glitch_blip(SR), 1, 0), (_pitch(S.synthesize_glitch_blip(SR), 1.5), 0.7, 0.05)),
        "hi": lambda: _pitch(S.synthesize_glitch_blip(SR), 1.3),
        "count": lambda: counter(),
        "land": lambda: _mix((boom(40, 1.0), 1, 0), (S.synthesize_impact(SR), 0.7, 0), (S.synthesize_glitch_blip(SR), 0.5, 0)),
        "good": lambda: S.synthesize_shimmer(SR),
    },
    # 05 before/after: soft sweeps, warm chimes
    "oldinKeyin": {
        "intro": lambda: _mix((reverse_swell(0.5), 0.8, 0), (boom(55, 0.6), 0.7, 0.45)),
        "cut": lambda: _pitch(S.synthesize_whoosh(SR), 0.8),
        "hi": lambda: _pitch(S.synthesize_pop(SR), 1.1),
        "good": lambda: _mix((S.synthesize_chime(SR), 1, 0), (S.synthesize_shimmer(SR), 0.5, 0.1)),
    },
    # 06 messenger: notification pings, bubbles, key clicks
    "chat": {
        "intro": lambda: ping(1046.5, 1568),
        "cut": lambda: bubble(300, 900),
        "hi": lambda: bubble(),
        "msg": lambda: ping(),
        "typing": lambda: key_click(),
    },
    # 07 a day: clock ticks, morning chime, night pad
    "kun": {
        "intro": lambda: _mix((S.synthesize_chime(SR), 1, 0), (S.synthesize_shimmer(SR), 0.6, 0.1)),
        "cut": lambda: _pitch(S.synthesize_whoosh(SR), 0.85),
        "hi": lambda: _pitch(S.synthesize_pop(SR), 1.25),
        "tick": lambda: clock_tick(),
        "night": lambda: drone(),
    },
    # 08 mistakes: alarm, slams, buzzer
    "xato": {
        "intro": lambda: _mix((alarm(), 0.8, 0), (boom(48, 0.7), 1, 0)),
        "cut": lambda: _mix((_pitch(S.synthesize_impact(SR), 1.2), 0.8, 0), (S.synthesize_camera_shutter(SR), 0.5, 0)),
        "hi": lambda: _pitch(S.synthesize_stamp(SR), 1.1),
        "num": lambda: _mix((S.synthesize_stamp(SR), 1, 0), (boom(50, 0.7), 1, 0), (buzzer(110, 0.3), 0.5, 0.1)),
        "bad": lambda: buzzer(110, 0.5),
    },
    # 09 versus: fighting-game hits
    "versus": {
        "intro": lambda: vs_hit(),
        "cut": lambda: _mix((S.synthesize_whoosh(SR), 1, 0), (_pitch(S.synthesize_impact(SR), 1.1), 0.6, 0.15)),
        "hi": lambda: _mix((_pitch(S.synthesize_pop(SR), 0.7), 1, 0), (boom(75, 0.25), 0.4, 0)),
        "good": lambda: ding(1568),
    },
    # 10 quiz show: dings, buzzers, ticks, confetti
    "test": {
        "intro": lambda: _mix((ding(1318.5), 0.9, 0), (ding(1760), 0.9, 0.12), (confetti(), 0.5, 0.2)),
        "cut": lambda: bubble(420, 1100),
        "hi": lambda: _pitch(S.synthesize_pop(SR), 1.3),
        "tick": lambda: clock_tick(low=True),
        "good": lambda: ding(),
        "result": lambda: _mix((S.synthesize_riser(SR), 0.6, 0), (ding(2093), 1, 0.6), (confetti(), 0.8, 0.65)),
    },
}


def build(out: Path = OUT) -> Dict[str, Dict[str, str]]:
    manifest: Dict[str, Dict[str, str]] = {}
    for tpl, over in PACKS.items():
        d = out / tpl
        d.mkdir(parents=True, exist_ok=True)
        manifest[tpl] = {}
        for role in ROLES:
            x = (over.get(role) or BASE[role])()
            x = _norm(np.clip(x, -1, 1), 0.707)  # -3 dBFS
            p = d / f"{role}.wav"
            sf.write(str(p), x, SR, subtype="PCM_16")
            manifest[tpl][role] = f"sfx/viral/{tpl}/{role}.wav"
    (out / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=1), encoding="utf-8")
    return manifest


if __name__ == "__main__":
    m = build()
    print(f"[viral_sfx] {sum(len(v) for v in m.values())} sounds -> {OUT}")
