"""Sound pack of the DocFilm kit, for Shorts and long videos alike: real recorded sounds from Mixkit (free Mixkit Sound
Effects licence: commercial use, no attribution, no redistribution of the sounds as such, so the files are git-ignored),
one per role, trimmed, faded and levelled to a -3 dBFS peak. Remotion plays them on the scenes' `cues`
(studio/src/docfilm/sound.tsx).

    uv run python -m src.audio.keynote_sfx               # the pack -> studio/public/sfx/keynote/<role>.wav
    uv run python -m src.audio.keynote_sfx --music       # and every style's track -> studio/public/music/mixkit_<id>.mp3
    uv run python -m src.audio.keynote_sfx --music 175   # and this track
    uv run python -m src.audio.keynote_sfx --audition    # every candidate -> data/jobs/sfx_audition/index.html

Background music comes from Mixkit too (Stock Music Free License: YouTube, social media and ads, no attribution). Each
style has its own track (STYLE_MUSIC in sound.tsx); a video can choose another of MUSIC: "music": "music/mixkit_<id>.mp3".

The owner picks by ear: the first id in CANDIDATES[role] is the one used; reorder to change it.
Downloads are cached in data/cache/mixkit/.
"""

from __future__ import annotations

import argparse
import html
import json
import re
import shutil
import subprocess
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
CACHE = ROOT / "data" / "cache" / "mixkit"
OUT = ROOT / "studio" / "public" / "sfx" / "keynote"
AUDITION = ROOT / "data" / "jobs" / "sfx_audition"
URL = "https://assets.mixkit.co/active_storage/sfx/{id}/{id}.wav"
MUSIC_URL = "https://assets.mixkit.co/music/{id}/{id}.mp3"
MUSIC_DIR = ROOT / "studio" / "public" / "music"

# background music candidates: id -> (title, mood in Uzbek)
MUSIC: dict[int, tuple[str, str]] = {
    175: ("Digital Clouds", "тинч, замонавий, енгил бит"),
    480: ("Curiosity", "қизиқиш уйғотади (афсоналар, викторина)"),
    440: ("Infinity", "технологик, ишончли (усуллар солиштирилади)"),
    160: ("Minimal Emotion", "жиддий, минимал (хатолар)"),
    173: ("Better Times are Coming", "умидли, илҳомли (МИЛЕП)"),
    443: ("Serene View", "жуда тинч, илиқ (бемор сўрайди)"),
    33: ("Motivating Mornings", "енгил корпоратив, позитив"),
    31: ("Dreaming Big", "кўтаринки, илҳомли"),
    127: ("Valley Sunset", "эмбиент, юмшоқ фон"),
    726: ("Uplifting Bass", "замонавий бас, ритмли"),
}

# role -> (Uzbek label for the audition page, max seconds, Mixkit candidate ids; the first is used)
CANDIDATES: dict[str, tuple[str, float, list[int]]] = {
    "paper": ("Йиртилган қоғоз ўтиши", 0.9, [1530, 2380, 2384, 1105]),
    "zoom": ("Зум ўтиши", 1.0, [2608, 2627, 772]),
    "whip": ("Свайп (whip) ўтиши", 1.0, [1490, 1492, 3115]),
    "mask": ("Доира маска ўтиши", 0.9, [166, 175, 1489]),
    "hi": ("Калит сўз чиқиши (pop)", 0.5, [3005, 2358, 2356]),
    "marker": ("Маркер чизилиши", 1.0, [2998, 2369, 3194]),
    "land": ("Катта рақам / ҳалқа / VS (зарб)", 2.0, [2903, 498, 2609]),
    "count": ("Рақам санаши (тик)", 0.25, [2585, 1117, 2568]),
    "tap": ("Тугма / таймер / қатор (tap)", 0.4, [2580, 2573, 1120]),
    "good": ("Тўғри жавоб / ҳақиқат", 1.5, [2870, 2867, 952]),
    "bad": ("Афсона чизилади / хато", 1.0, [2569, 946]),
    "msg": ("Чат хабари", 0.6, [2357, 2356]),
    "typing": ("Чатда ёзяпти…", 2.0, [1393, 1397]),
    "slide": ("Слайдер", 1.2, [3120, 1533, 1527]),
    "phone": ("Қўнғироқ саҳнаси", 2.5, [1359, 1350, 2344]),
    "sparkle": ("Ёруғлик / объект чиқиши", 1.5, [3083, 871, 2586]),
}

# every role the template plays -> the pack sound it uses
# (the phone button only taps softly: the owner did not like a ringing phone at the end, 2026-12-15)
ROLE_FILE: dict[str, str] = {
    "cut": "mask", "hi": "hi", "num": "land", "count": "count", "land": "land", "stamp": "bad",
    "good": "good", "bad": "bad", "msg": "msg", "typing": "typing", "tick": "tap", "split": "slide", "vs": "land",
    "row": "tap", "result": "good", "phone": "tap", "sparkle": "sparkle", "night": "sparkle",
    "paper": "paper", "zoom": "zoom", "whip": "whip", "mask": "mask", "marker": "marker",
    "tap": "tap", "slide": "slide",
}


def _fetch(i: int) -> Path:
    CACHE.mkdir(parents=True, exist_ok=True)
    f = CACHE / f"{i}.wav"
    if not f.exists() or f.stat().st_size < 1000:
        subprocess.run(["curl", "-sfL", "-m", "60", "-A", "Mozilla/5.0", "-o", str(f), URL.format(id=i)], check=True)
    return f


def _peak_db(f: Path) -> float:
    r = subprocess.run(["ffmpeg", "-v", "info", "-i", str(f), "-af", "volumedetect", "-f", "null", "-"], capture_output=True, text=True).stderr
    return float(re.search(r"max_volume: (-?[\d.]+) dB", r).group(1))


def peak_at(f: Path) -> float:
    """Seconds from the start of a sound to its loudest moment: a swell starts that much before the picture it belongs to.
    Of several equally loud moments (the notes of a chat message) the first counts."""
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(f), "-ac", "1", "-ar", "48000", "-f", "f32le", "-"], capture_output=True, check=True).stdout
    x = np.frombuffer(raw, np.float32)
    step, win = 480, 2400  # a 50 ms window every 10 ms
    level = np.array([np.sqrt(np.mean(x[i:i + win] ** 2)) for i in range(0, max(1, len(x) - win), step)])
    first = int(np.argmax(level >= level.max() * 0.89))  # within 1 dB of the loudest
    return round((first * step + win / 2) / 48000 if first else 0.0, 2)


def prepare(i: int, max_sec: float, out: Path) -> Path:
    """leading silence off, cut to max_sec with a short fade, 48 kHz stereo, peak -3 dBFS"""
    out.parent.mkdir(parents=True, exist_ok=True)
    tmp = out.with_suffix(".tmp.wav")
    af = f"silenceremove=start_periods=1:start_threshold=-45dB,atrim=0:{max_sec},afade=t=out:st={max(0.0, max_sec - 0.12)}:d=0.12"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(_fetch(i)), "-af", af, "-ar", "48000", "-ac", "2", str(tmp)], check=True)
    gain = -3.0 - _peak_db(tmp)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(tmp), "-af", f"volume={gain:.2f}dB", "-c:a", "pcm_s16le", str(out)], check=True)
    tmp.unlink()
    return out


def fetch_music(i: int) -> Path:
    """the full track (256 kbps MP3) into studio/public/music/, as the template plays it (looped under the video)"""
    CACHE.mkdir(parents=True, exist_ok=True)
    src = CACHE / f"music_{i}.mp3"
    if not src.exists() or src.stat().st_size < 10000:
        subprocess.run(["curl", "-sfL", "-m", "120", "-A", "Mozilla/5.0", "-o", str(src), MUSIC_URL.format(id=i)], check=True)
    MUSIC_DIR.mkdir(parents=True, exist_ok=True)
    out = MUSIC_DIR / f"mixkit_{i}.mp3"
    shutil.copyfile(src, out)
    return out


def style_tracks() -> list[int]:
    """The Mixkit ids of the styles' own tracks."""
    from src.films import kit
    from src.remotion.styles import load_styles

    return sorted({int(re.search(r"mixkit_(\d+)", kit.style_music(st["name"])).group(1)) for st in load_styles()})


def build_pack() -> None:
    chosen = {r: prepare(ids[0], sec, CACHE / "pack" / f"{r}.wav") for r, (_, sec, ids) in CANDIDATES.items()}
    OUT.mkdir(parents=True, exist_ok=True)
    for role, src in ROLE_FILE.items():
        shutil.copyfile(chosen[src], OUT / f"{role}.wav")
    write_sources()
    print(f"[keynote_sfx] {len(ROLE_FILE)} roles -> {OUT}")


def write_sources() -> Path:
    """Where every sound comes from, which file each role plays, and when it is loudest (sound.tsx starts it by that)."""
    out = OUT / "SOURCES.json"
    out.write_text(json.dumps(
        {"licence": "Mixkit Sound Effects Free License (https://mixkit.co/license/)",
         "roles": {r: {"mixkit_id": ids[0], "url": URL.format(id=ids[0])} for r, (_, _, ids) in CANDIDATES.items()},
         "play": ROLE_FILE, "peak": {r: peak_at(OUT / f"{r}.wav") for r in ROLE_FILE}}, ensure_ascii=False, indent=1), encoding="utf-8")
    return out


def build_audition() -> None:
    """a page with every candidate per role (the used one first) to pick by ear"""
    AUDITION.mkdir(parents=True, exist_ok=True)
    rows = []
    for role, (label, sec, ids) in CANDIDATES.items():
        cells = []
        for n, i in enumerate(ids):
            wav = prepare(i, sec, CACHE / "audition" / f"{role}_{i}.wav")
            mp3 = AUDITION / f"{role}_{i}.mp3"
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(wav), "-b:a", "192k", str(mp3)], check=True)
            tag = "ҳозир ишлатиляпти" if n == 0 else f"вариант {n + 1}"
            cells.append(f'<div class="c{" on" if n == 0 else ""}"><b>{chr(65 + n)}</b> <small>{tag} · #{i}</small>'
                         f'<audio controls preload="none" src="{mp3.name}"></audio></div>')
        rows.append(f'<section><h2>{html.escape(label)}</h2><div class="row">{"".join(cells)}</div></section>')
    music = []
    for n, (i, (title, mood)) in enumerate(MUSIC.items()):
        mp3 = AUDITION / f"music_{i}.mp3"
        # the first 40 s, as a Short would use it, with a short fade
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(fetch_music(i)), "-t", "40", "-af", "afade=t=out:st=37:d=3", "-b:a", "192k", str(mp3)], check=True)
        music.append(f'<div class="c"><b>M{n + 1}</b> <small>{html.escape(title)} · #{i}</small><small>{html.escape(mood)}</small>'
                     f'<audio controls preload="none" src="{mp3.name}"></audio></div>')
    rows.append('<section><h2>Фон мусиқаси (биринчи 40 сония)</h2><div class="row">' + "".join(music) + "</div></section>")
    page = f"""<!DOCTYPE html><html lang="uz"><head><meta charset="utf-8"><title>Товушлар — танлов</title>
<style>body{{font-family:-apple-system,Inter,sans-serif;background:#000;color:#f5f5f7;max-width:980px;margin:40px auto;padding:0 20px}}
h1{{font-weight:700;letter-spacing:-.02em}}h2{{font-size:18px;font-weight:600;margin:28px 0 10px;color:#ebebf5cc}}
.row{{display:flex;gap:12px;flex-wrap:wrap}}.c{{background:#1c1c1e;border-radius:18px;padding:14px 16px;display:flex;flex-direction:column;gap:8px;min-width:280px}}
.c.on{{box-shadow:0 0 0 2px #0a84ff}}small{{color:#8e8e93}}audio{{width:260px}}</style></head><body>
<h1>Шортслар учун товушлар ва мусиқа</h1><p>Ҳар бир эффект учун 2–4 вариант. Кўк рамкадагиси ҳозир видеоларда. Ёққанини ҳарф билан айтинг
(масалан: «қоғоз — B, маркер — C»). Пастда фон мусиқаси: ҳар бир видеога мосини M рақами билан айтинг. Манба: Mixkit (бепул тижорий лицензия).</p>
{"".join(rows)}</body></html>"""
    (AUDITION / "index.html").write_text(page, encoding="utf-8")
    print(f"[keynote_sfx] audition -> {AUDITION / 'index.html'}")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--audition", action="store_true", help="also build the audition page with every candidate")
    ap.add_argument("--music", type=int, nargs="*", help="Mixkit music ids to put into studio/public/music/; none = every style's track")
    a = ap.parse_args()
    for i in a.music or ([] if a.music is None else style_tracks()):
        print(f"[keynote_sfx] music -> {fetch_music(i)}")
    build_pack()
    if a.audition:
        build_audition()


if __name__ == "__main__":
    main()
