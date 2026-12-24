"""The sound pack: every sound the Remotion side plays exists in the pack, and every style's music can be fetched."""
import json
import re
import wave

import numpy as np
import pytest

from src.audio import keynote_sfx as sfx
from src.films import kit
from src.remotion.styles import load_styles


def test_the_pack_goes_where_remotion_reads_it_and_has_every_sound():
    ts = (sfx.ROOT / "studio/src/docfilm/sound.tsx").read_text(encoding="utf-8")
    played = set(re.findall(r"(\w+): [\d.]+", re.search(r"VOLUME = \{(.*?)\} as const", ts, re.S).group(1)))
    assert played == set(sfx.ROLE_FILE)
    folder = re.search(r"staticFile\(`([\w/]+)/\$\{h\.s\}\.wav`\)", ts).group(1)
    assert sfx.OUT == sfx.ROOT / "studio" / "public" / folder


def test_every_style_has_music_from_the_list():
    ids = {int(re.search(r"mixkit_(\d+)\.mp3", kit.style_music(st["name"])).group(1)) for st in load_styles()}
    assert ids <= set(sfx.MUSIC) and sfx.style_tracks() == sorted(ids)


def _wav(path, loud_at: float, sec: float = 1.2, rate: int = 48000):
    """A quiet tone with one loud moment."""
    n = int(sec * rate)
    t = np.arange(n) / rate
    x = np.sin(2 * np.pi * 220 * t) * (0.05 + 0.8 * np.exp(-(((t - loud_at) / 0.06) ** 2)))
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes((x * 32000).astype("<i2").tobytes())
    return path


def test_the_loudest_moment_of_a_sound_is_measured(tmp_path):
    assert sfx.peak_at(_wav(tmp_path / "swell.wav", 0.8)) == pytest.approx(0.8, abs=0.04)
    assert sfx.peak_at(_wav(tmp_path / "hit.wav", 0.02)) <= 0.05


def test_a_sound_is_loudest_when_its_picture_lands():
    """Every role's loudest moment is on record, the record is true to the files, and the Remotion side starts by it."""
    peaks = json.loads((sfx.OUT / "SOURCES.json").read_text(encoding="utf-8"))["peak"]
    assert set(peaks) == set(sfx.ROLE_FILE)
    for role, at in peaks.items():
        f = sfx.OUT / f"{role}.wav"
        if f.exists():  # the sounds themselves are not in the repo
            assert at == pytest.approx(sfx.peak_at(f), abs=0.02), role
    ts = (sfx.ROOT / "studio/src/docfilm/sound.tsx").read_text(encoding="utf-8")
    assert "sfx/keynote/SOURCES.json" in ts and "PACK.peak" in ts
