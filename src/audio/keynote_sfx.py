"""
Keynote sound pack for the viral Shorts (studio/src/viral, look "keynote" + vfx): real recorded sounds from Mixkit
(free Mixkit Sound Effects licence: commercial use, no attribution, no resale of the sounds as such), one per role,
trimmed, faded and levelled to a -3 dBFS peak. Remotion places every role on its animation event (fx.tsx).

    uv run python -m src.audio.keynote_sfx              # pack -> studio/public/sfx/viral/keynote/<role>.wav
    uv run python -m src.audio.keynote_sfx --audition   # every candidate -> data/output/sfx_audition/index.html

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

ROOT = Path(__file__).resolve().parents[2]
CACHE = ROOT / "data" / "cache" / "mixkit"
OUT = ROOT / "studio" / "public" / "sfx" / "viral" / "keynote"
AUDITION = ROOT / "data" / "output" / "sfx_audition"
URL = "https://assets.mixkit.co/active_storage/sfx/{id}/{id}.wav"

# role -> (Uzbek label for the audition page, max seconds, Mixkit candidate ids; the first is used)
CANDIDATES: dict[str, tuple[str, float, list[int]]] = {
    "intro": ("Бошланиш (ҳук) — riser", 2.5, [790, 2633, 2638]),
    "paper": ("Йиртилган қоғоз ўтиши", 0.9, [2380, 1530, 2384, 1105]),
    "zoom": ("Зум ўтиши", 1.0, [2608, 2627, 772]),
    "whip": ("Свайп (whip) ўтиши", 1.0, [1490, 1492, 3115]),
    "mask": ("Доира маска ўтиши", 0.9, [166, 175, 1489]),
    "hi": ("Калит сўз чиқиши (pop)", 0.5, [3005, 2358, 2356]),
    "marker": ("Маркер чизилиши", 1.0, [2998, 2369, 3194]),
    "land": ("Катта рақам / ҳалқа / VS (зарб)", 2.0, [2903, 498, 2609]),
    "count": ("Рақам санаши (тик)", 0.25, [2585, 1117, 2568]),
    "sticker": ("Стикер", 0.6, [2925, 3069, 2357]),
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
ROLE_FILE: dict[str, str] = {
    "intro": "intro", "cut": "mask", "hi": "hi", "num": "land", "count": "count", "land": "land", "stamp": "bad",
    "good": "good", "bad": "bad", "msg": "msg", "typing": "typing", "tick": "tap", "split": "slide", "vs": "land",
    "row": "tap", "result": "good", "phone": "phone", "sparkle": "sparkle", "night": "sparkle",
    "paper": "paper", "zoom": "zoom", "whip": "whip", "mask": "mask", "marker": "marker", "sticker": "sticker",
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


def build_pack() -> None:
    chosen = {r: prepare(ids[0], sec, CACHE / "pack" / f"{r}.wav") for r, (_, sec, ids) in CANDIDATES.items()}
    OUT.mkdir(parents=True, exist_ok=True)
    for role, src in ROLE_FILE.items():
        shutil.copyfile(chosen[src], OUT / f"{role}.wav")
    (OUT / "SOURCES.json").write_text(json.dumps(
        {"licence": "Mixkit Sound Effects Free License (https://mixkit.co/license/)",
         "roles": {r: {"mixkit_id": ids[0], "url": URL.format(id=ids[0])} for r, (_, _, ids) in CANDIDATES.items()},
         "play": ROLE_FILE}, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"[keynote_sfx] {len(ROLE_FILE)} roles -> {OUT}")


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
    page = f"""<!DOCTYPE html><html lang="uz"><head><meta charset="utf-8"><title>Товушлар — танлов</title>
<style>body{{font-family:-apple-system,Inter,sans-serif;background:#000;color:#f5f5f7;max-width:980px;margin:40px auto;padding:0 20px}}
h1{{font-weight:700;letter-spacing:-.02em}}h2{{font-size:18px;font-weight:600;margin:28px 0 10px;color:#ebebf5cc}}
.row{{display:flex;gap:12px;flex-wrap:wrap}}.c{{background:#1c1c1e;border-radius:18px;padding:14px 16px;display:flex;flex-direction:column;gap:8px;min-width:280px}}
.c.on{{box-shadow:0 0 0 2px #0a84ff}}small{{color:#8e8e93}}audio{{width:260px}}</style></head><body>
<h1>Шортслар учун товушлар</h1><p>Ҳар бир эффект учун 2–4 вариант. Кўк рамкадагиси ҳозир видеоларда. Ёққанини ҳарф билан айтинг
(масалан: «қоғоз — B, маркер — C»). Манба: Mixkit (бепул тижорий лицензия).</p>
{"".join(rows)}</body></html>"""
    (AUDITION / "index.html").write_text(page, encoding="utf-8")
    print(f"[keynote_sfx] audition -> {AUDITION / 'index.html'}")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--audition", action="store_true", help="also build the audition page with every candidate")
    a = ap.parse_args()
    build_pack()
    if a.audition:
        build_audition()


if __name__ == "__main__":
    main()
