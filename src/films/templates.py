"""Style templates: one sample video of every style, so the owner can watch them and name the style for a video.

    uv run python -m src.films.templates build [--only lumen,neon] [--kind youtube|shorts]   # render the samples
    uv run python -m src.films.templates index                                              # rewrite README + metadata

templates/
  README.md                       every style by its unique name (studio/styles.json), with its sample
  youtube/sampler.json            the sample film (16 shots of the kidney-stone film), rendered in every DocFilm style
  youtube/<style>/<style>.mp4     long YouTube film sample, 1920x1080, silent voice, the channel score under it
  youtube/<style>/<style>.jpg     its YouTube cover
  youtube/<style>/shorts/<style>.mp4   the vertical Short a film in this style makes (1080x1920)
  youtube/<style>/<style>.json    metadata: name, label, use, look, best for, sizes, duration, how to ask for it
  shorts/<style>/<style>.mp4      viral Short sample (the style's worked example, studio/src/viral/samples.ts), 1080x1920
  shorts/<style>/<style>.jpg      its cover
  shorts/<style>/<style>.json     metadata

The videos are local (gitignored, rebuilt by `build`); the covers, metadata and README are committed.
Samples are silent (no voice credits): timing is estimated from the narration, the procedural score plays under it.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import shutil
import subprocess
from pathlib import Path

from src.films.docfilm import RENDER_FLAGS, ROOT, STUDIO, Job, qa, reel, timing
from src.remotion.styles import load_styles

TEMPLATES = ROOT / "templates"
SAMPLER = TEMPLATES / "youtube" / "sampler.json"
KIND_DIR = {"docfilm": "youtube", "viral": "shorts"}


def _probe(path: Path) -> dict:
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height,r_frame_rate:format=duration",
                          "-of", "json", str(path)], capture_output=True, text=True, check=True).stdout
    j = json.loads(out)
    st, fmt = j["streams"][0], j["format"]
    num, den = (int(x) for x in st["r_frame_rate"].split("/"))
    return {"size": f"{st['width']}x{st['height']}", "fps": round(num / den), "durationSec": round(float(fmt["duration"]), 1)}


def _score(path: Path, sec: float, seed: int) -> Path:
    """The channel's procedural score (copyright-free) for `sec` seconds, -20 LUFS."""
    from src.audio.audio_score import AmbientScoreGenerator

    raw = path.with_suffix(".raw.wav")
    AmbientScoreGenerator.generate(sec + 0.5, raw, seed=seed)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(raw), "-af", "loudnorm=I=-20:TP=-2", "-ar", "48000", str(path)], check=True)
    raw.unlink()
    return path


def _with_score(video: Path, dst: Path, seed: int) -> Path:
    """Video + the score, video stream copied."""
    sec = _probe(video)["durationSec"]
    wav = _score(video.with_suffix(".score.wav"), sec, seed)
    dst.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(video), "-i", str(wav), "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy",
                    "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", str(dst)], check=True)
    wav.unlink()
    return dst


def _jpg(png: Path, jpg: Path) -> None:
    jpg.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(png), "-q:v", "3", str(jpg)], check=True)
    png.unlink()


def build_youtube(style: dict) -> dict:
    """The sampler film in one DocFilm style: film, cover and the film's vertical Short."""
    name = style["name"]
    job_name = f"template_{name}"
    jd = ROOT / "data" / "jobs" / job_name
    jd.mkdir(parents=True, exist_ok=True)
    data = json.loads(SAMPLER.read_text(encoding="utf-8"))
    data.update({"name": job_name, "style": name})
    (jd / "shots.json").write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    job = Job(job_name)
    props = timing(job)
    props["clinic"] = False  # the clinic end card is the same in every style: the sample ends on the clinicCall line
    job.props.write_text(json.dumps(props, ensure_ascii=False, indent=1), encoding="utf-8")
    out = TEMPLATES / "youtube" / name
    out.mkdir(parents=True, exist_ok=True)
    job.work.mkdir(parents=True, exist_ok=True)
    pfile = json.dumps({"propsFile": job.props_rel})
    # film
    silent = job.work / "film.silent.mp4"
    subprocess.run(["npx", "remotion", "render", "src/index.ts", "DocFilm", str(silent), f"--props={pfile}", *RENDER_FLAGS, "--crf=19"],
                   cwd=STUDIO, check=True)
    if not qa(silent):
        raise SystemExit(f"[templates] {name}: QA failed (flicker/freeze) -> {silent.relative_to(ROOT)}")
    _with_score(silent, out / f"{name}.mp4", seed=42)
    # cover (horizontal) at the art's k
    k = float(data["cover"].get("art", {}).get("k", 0.9))
    png = job.work / "cover.png"
    subprocess.run(["npx", "remotion", "still", "src/index.ts", "DocCover", str(png), f"--frame={round(k * 99)}", f"--props={pfile}",
                    "--timeout=90000"], cwd=STUDIO, check=True)
    _jpg(png, out / f"{name}.jpg")
    # the vertical Short of a film in this style (silent: estimated timing, captions follow it)
    rv = reel(job, final=False, silent=True)
    _with_score(rv, out / "shorts" / f"{name}.mp4", seed=49)
    for leftover in (job.work, job.public, jd):  # nothing of the sample stays outside templates/
        shutil.rmtree(leftover, ignore_errors=True)
    return write_meta(style)


def build_shorts(style: dict) -> dict:
    """The viral template's worked example (samples.ts) as a vertical Short + its cover."""
    name = style["name"]
    out = TEMPLATES / "shorts" / name
    out.mkdir(parents=True, exist_ok=True)
    work = ROOT / "data" / "jobs" / "remotion" / f"template_{name}"
    work.mkdir(parents=True, exist_ok=True)
    raw = work / "reel.mp4"
    subprocess.run(["npx", "remotion", "render", "src/index.ts", style["compositions"]["reel"], str(raw), *RENDER_FLAGS, "--crf=19"],
                   cwd=STUDIO, check=True)
    if not qa(raw):
        raise SystemExit(f"[templates] {name}: QA failed (flicker/freeze) -> {raw.relative_to(ROOT)}")
    has_audio = bool(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries", "stream=index", "-of", "csv=p=0", str(raw)],
                                    capture_output=True, text=True).stdout.strip())
    dst = out / f"{name}.mp4"
    if has_audio:
        raw.replace(dst)
    else:
        _with_score(raw, dst, seed=7)
    png = work / "cover.png"
    subprocess.run(["npx", "remotion", "still", "src/index.ts", style["compositions"]["reelcover"], str(png), "--timeout=90000"], cwd=STUDIO, check=True)
    _jpg(png, out / f"{name}.jpg")
    shutil.rmtree(work, ignore_errors=True)
    return write_meta(style)


def real_examples(name: str, system: str) -> list[str]:
    """Titles of finished videos in this style (projects/ registry): the films' shots.json (no style = golden) or the
    Shorts' specs. They are in ~/Downloads/medialab/<title>/ (films) and ~/Downloads/medialab/shorts/<title>/ (Shorts)."""
    reg = ROOT / "projects"
    found = []
    specs = sorted((reg / "shorts").glob("*.json")) if system == "viral" else sorted(reg.glob("*/shots.json"))
    for f in specs:
        try:
            d = json.loads(f.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        if d.get("style", "golden" if system == "docfilm" else None) == name:
            found.append(d.get("title") or f.stem)
    return found


def write_meta(style: dict) -> dict:
    name, kind = style["name"], KIND_DIR[style["system"]]
    d = TEMPLATES / kind / name
    video = d / f"{name}.mp4"
    meta = {
        "name": name,
        "kind": "YouTube film (long, horizontal)" if kind == "youtube" else "Short (vertical, 45-60 s)",
        "system": style["system"],
        "label": style["label"],
        "use": style["use"],
        "look": style["look"],
        "bestFor": style.get("bestFor", []),
        "ask": f'"{name} uslubida qilamiz"',
        "spec": f'"style": "{name}" in ' + ("shots.json (DocFilm)" if kind == "youtube" else "the viral spec (studio/public/viral/<name>.json)"),
        "files": {"video": f"{name}.mp4", "cover": f"{name}.jpg", **({"short": f"shorts/{name}.mp4"} if kind == "youtube" else {})},
        "realVideos": real_examples(name, style["system"]),
        "sample": "templates/youtube/sampler.json (16 shots of the kidney-stone film, Latin)" if kind == "youtube"
        else "studio/src/viral/samples.ts (the style's worked example, Cyrillic)",
    }
    if video.exists():
        meta["video"] = _probe(video)
        meta["rendered"] = dt.date.fromtimestamp(video.stat().st_mtime).isoformat()
        if kind == "youtube" and (d / "shorts" / f"{name}.mp4").exists():
            meta["short"] = _probe(d / "shorts" / f"{name}.mp4")
    d.mkdir(parents=True, exist_ok=True)
    (d / f"{name}.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return meta


def index() -> Path:
    """templates/README.md from studio/styles.json and the metadata of every sample."""
    styles = load_styles()
    rows = {"youtube": [], "shorts": []}
    for st in styles:
        kind = KIND_DIR[st["system"]]
        meta = write_meta(st)
        v = meta.get("video", {})
        dur = f"{v['durationSec']:.0f} s" if v else "not rendered"
        link = f"[{st['name']}]({kind}/{st['name']}/{st['name']}.mp4)"
        cover = f"![{st['name']}]({kind}/{st['name']}/{st['name']}.jpg)" if (TEMPLATES / kind / st["name"] / f"{st['name']}.jpg").exists() else ""
        real = "<br>".join(meta["realVideos"]) or "—"
        rows[kind].append(f"| **{st['name']}** | {link} | {st['label']} | {', '.join(st.get('bestFor', []))} | {dur} | {real} | {cover} |")
    head = "| name | sample | what | best for | length | finished videos in this style | cover |\n|---|---|---|---|---|---|---|"
    text = f"""# Style templates

One sample video of every style. Watch them, then name the style for a new video by its **unique name**
("lumen uslubida qilamiz"). The same names are in `studio/styles.json` and `./medialab styles <name>`.
Styles are chosen per video, by topic, on both channels (never one fixed style per channel).

## YouTube films (long, 1920x1080)

The same sample film (`youtube/sampler.json`, 16 shots of the kidney-stone film) in every DocFilm style, so the looks
can be compared side by side. Each folder also holds the film's vertical Short (`shorts/<name>.mp4`) and the
metadata (`<name>.json`). Finished videos in a style are in `~/Downloads/medialab/<title>/`. In a film: `"style": "<name>"` in shots.json (no style = golden).

{head}
{chr(10).join(rows["youtube"])}

## Shorts (vertical, 1080x1920)

Each viral style's worked example (`studio/src/viral/samples.ts`); the published Short in that style is in
`~/Downloads/medialab/shorts/<title>/`. In a Short: `"style": "<name>"` in the spec.

{head}
{chr(10).join(rows["shorts"])}

## Rebuild

```bash
uv run python -m src.films.templates build                 # every sample (videos are local, gitignored)
uv run python -m src.films.templates build --only atlas    # one style
uv run python -m src.films.templates index                 # this README + the metadata
```

Samples are silent (no voice credits): timing is estimated from the narration and the channel score plays under it.
A new style gets its sample here the day it is added.
"""
    readme = TEMPLATES / "README.md"
    readme.write_text(text, encoding="utf-8")
    print(f"[templates] {readme}: {len(rows['youtube'])} YouTube + {len(rows['shorts'])} Shorts styles")
    return readme


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["build", "index"])
    ap.add_argument("--only", default="", help="comma-separated style names")
    ap.add_argument("--kind", choices=["youtube", "shorts"], default=None)
    a = ap.parse_args()
    if a.cmd == "build":
        only = {x.strip() for x in a.only.split(",") if x.strip()}
        for st in load_styles():
            kind = KIND_DIR[st["system"]]
            if (only and st["name"] not in only) or (a.kind and kind != a.kind):
                continue
            print(f"[templates] ── {st['name']} ({kind})")
            (build_youtube if kind == "youtube" else build_shorts)(st)
    index()


if __name__ == "__main__":
    main()
