"""A filmed person's own voice in a film: a shot with `live` lets the clip speak instead of the narrator.

The voice is taken out of the room's noise (Demucs, on this computer: nothing filmed is sent anywhere), cut to the
sentence and brought to the loudness of the narrator's takes. It is never altered: no other words, pitch or speed.
Everything lies in the job's `live/` folder: `<clip>.wav` (the whole clip cleaned, once) and `<shot id>.wav` (the take).
"""
from __future__ import annotations

import json
import subprocess
import tempfile
from pathlib import Path

RATE = 48000
ROOM = 0.12        # a little of the room stays (-18 dB): a voice cut out of its place sounds dead
LEVEL_DB = -18.5   # active RMS, as AudioMixer levels the narrator's takes
PEAK = 0.89
EDGE = (0.015, 0.05)  # seconds of fade at the cuts


def _ffmpeg(*args) -> None:
    subprocess.run(["ffmpeg", "-y", "-v", "error", *map(str, args)], check=True)


def clean(clip: Path, out: Path) -> Path:
    """The clip's voice without the room, 48 kHz mono, as long as the clip; made once per clip."""
    from src.audio.vocal_separator import VocalSeparator

    if out.exists() and out.stat().st_mtime >= clip.stat().st_mtime:
        return out
    out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        sound = Path(tmp) / "sound.wav"
        _ffmpeg("-i", clip, "-vn", "-ac", "2", "-ar", "44100", sound)
        room, voice = VocalSeparator.separate(sound, Path(tmp))
        _ffmpeg("-i", voice, "-i", room, "-filter_complex",
                f"[1:a]volume={ROOM}[room];[0:a][room]amix=inputs=2:duration=longest:normalize=0,highpass=f=80", "-ac", "1", "-ar", RATE, out)
    return out


def take(voice: Path, start: float, end: float, out: Path) -> float:
    """Seconds `start` to `end` of a cleaned clip as a take at the narrator's loudness; its length."""
    import numpy as np
    import soundfile as sf

    made = {"from": start, "to": end, "voice": voice.stat().st_mtime_ns}
    note = out.with_suffix(".json")
    if out.exists() and note.exists() and json.loads(note.read_text(encoding="utf-8")) == made:
        return round(float(sf.info(str(out)).duration), 3)
    data, sr = sf.read(str(voice), dtype="float32")
    if not 0 <= start < end <= len(data) / sr + 0.01:
        raise SystemExit(f"[live] {out.stem}: {start} to {end} s is not in {voice.stem} ({len(data) / sr:.1f} s)")
    x = data[int(start * sr):int(end * sr)].copy()
    said = x[np.abs(x) > 0.005]
    if len(said):
        x *= 10 ** (LEVEL_DB / 20) / float(np.sqrt(np.mean(said ** 2)))
        over = np.abs(x) > PEAK  # a shout is bent, not cut
        x[over] = np.sign(x[over]) * (PEAK + (1 - PEAK) * np.tanh((np.abs(x[over]) - PEAK) / (1 - PEAK)))
    a, b = (int(s * sr) for s in EDGE)
    x[:a] *= np.linspace(0, 1, a, dtype=np.float32)
    x[-b:] *= np.linspace(1, 0, b, dtype=np.float32)
    sf.write(str(out), x, sr)
    out.with_suffix(".align.json").unlink(missing_ok=True)  # the word times of another cut
    note.write_text(json.dumps(made), encoding="utf-8")
    return round(len(x) / sr, 3)
