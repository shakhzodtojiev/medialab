"""Templates: every style once as a long YouTube video and once as a Short, so the owner can watch them and name a style.

    uv run python -m src.films.templates build [--only lumen,neon] [--kind youtube|shorts]   # render the samples
    uv run python -m src.films.templates index                                               # rewrite templates/README.md

templates/
  README.md                     every style with its story and both samples
  youtube/<style>/<style>.json  the worked example of a long video (1920x1080): a complete shots.json with its sources
  shorts/<style>/<style>.json   the worked example of a Short (1080x1920), the same story told short
  …/<style>.mp4, <style>.jpg    the sample made from it and its cover

A new video starts as a copy of the example in its style and format. The videos are local (git-ignored, rebuilt by
`build`); specs, covers and README are committed. Samples have no voice (no credits): the captions and scenes run on the
estimated timing, the style's music and sounds play.
"""
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
from pathlib import Path

from src.films import docfilm as df
from src.films import kit
from src.remotion.styles import FORMATS, load_styles

TEMPLATES = df.ROOT / "templates"


def spec(kind: str, style: str) -> dict:
    return json.loads((TEMPLATES / kind / style / f"{style}.json").read_text(encoding="utf-8"))


def job(kind: str, style: str) -> df.Job:
    """The example as a job of its own (data/jobs/template_<kind>_<style>), the same way a real video is made from it."""
    name = f"template_{kind}_{style}"
    d = df.ROOT / "data" / "jobs" / name
    d.mkdir(parents=True, exist_ok=True)
    (d / "shots.json").write_text(json.dumps({**spec(kind, style), "name": name}, ensure_ascii=False, indent=1), encoding="utf-8")
    return df.Job(name)


def embed(video: Path, jpg: Path) -> None:
    """The cover as the file's own picture: Finder and players show it."""
    from src.media.video_builder import VideoBuilder

    VideoBuilder.embed_cover_art(video, jpg)


def build(kind: str, style: str) -> Path:
    """The example, checked, rendered at 1080p behind the same QA as a real video, with its cover beside it."""
    j, out = job(kind, style), TEMPLATES / kind / style
    try:
        if not df.check(j):
            raise SystemExit(f"[templates] {kind}/{style}: fix its spec first")
        video, jpg = out / f"{style}.mp4", out / f"{style}.jpg"
        df.cover_jpg(j.main, jpg)
        shutil.move(df.render(j.main), video)
        embed(video, jpg)
    finally:  # nothing of a sample stays outside templates/, but a rejected render stays to be looked at
        rejected = any(j.work.rglob("*.REJECTED.mp4"))
        for leftover in (j.public, j.dir) if rejected else (j.work, j.public, j.dir):
            shutil.rmtree(leftover, ignore_errors=True)
    print(f"[templates] {df.shown(video)}")
    return video


def _length(video: Path) -> str:
    if not video.exists():
        return "not rendered"
    sec = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(video)],
                               capture_output=True, text=True, check=True).stdout)
    return f"{int(sec) // 60}:{int(sec) % 60:02d}"


def _examples() -> dict[str, list[str]]:
    """Every scene of the kit -> the templates that use it."""
    seen: dict[str, list[str]] = {k: [] for k in sorted(kit.scenes())}
    for kind in FORMATS:
        for st in load_styles():
            for s in spec(kind, st["name"])["shots"]:
                if s["kind"] in seen and st["name"] not in seen[s["kind"]]:
                    seen[s["kind"]].append(st["name"])
    return seen


def index() -> Path:
    """templates/README.md from studio/styles.json and the specs."""
    rows, covers = [], []
    for st in load_styles():
        n = st["name"]
        cells = [f"[{f['what']}]({kind}/{n}/{n}.mp4) {_length(TEMPLATES / kind / n / f'{n}.mp4')}" for kind, f in FORMATS.items()]
        rows.append(f"| **{n}** | {st['use']} | {spec('youtube', n)['title']} | {' | '.join(cells)} | {', '.join(st['bestFor'])} |")
        covers.append(f"| **{n}** | ![{n}](youtube/{n}/{n}.jpg) | ![{n}](shorts/{n}/{n}.jpg) | {st['look']} |")
    scenes = "\n".join(f"| `{k}` | {', '.join(v[:4])} |" for k, v in _examples().items() if v)
    text = f"""# Templates

Two kinds of video, two folders that never mix: `youtube/` holds the long videos (1920x1080), `shorts/` the Shorts
(1080x1920). The same {len(rows)} styles are in both. Watch them, then name the style for a new video by its **unique name**
("make it in the dusk style"): chosen per video, by its topic, in every project.

The covers and the specs are in git, the sample videos are not: their links work on the computer where `build` (below)
made them.

| style | what it is for | its story | long | short | best for |
|---|---|---|---|---|---|
{chr(10).join(rows)}

## A new video from a template

Each folder holds the sample (`<style>.mp4`, local), its cover (`<style>.jpg`) and `<style>.json`: the complete spec it is
made from, with real facts and their sources. Copy that JSON to `data/jobs/<job>/shots.json`, give it the job's name, the
project and the new story; `./medialab styles <style>` prints the commands. Every scene: `studio/src/docfilm/SCENES.md`.

Where to see a scene in use:

| scene | templates |
|---|---|
{scenes}

## Covers and looks

| style | long | short | look |
|---|---|---|---|
{chr(10).join(covers)}

## Rebuild

```bash
uv run python -m src.films.templates build                              # every sample, both formats
uv run python -m src.films.templates build --only atlas --kind shorts   # one of them
uv run python -m src.films.templates index                              # this page
```

Samples have no voice (no credits): the timing is estimated from the narration, the style's own music and sounds play.
A new style gets both of its templates the day it is added (`tests/test_templates.py`).
"""
    readme = TEMPLATES / "README.md"
    readme.write_text(text, encoding="utf-8")
    print(f"[templates] {df.shown(readme)}: {len(rows)} styles, each long and short")
    return readme


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["build", "index"])
    ap.add_argument("--only", default="", help="comma-separated style names")
    ap.add_argument("--kind", choices=list(FORMATS), default=None)
    a = ap.parse_args()
    if a.cmd == "build":
        names = [df.style_name(x.strip()) for x in a.only.split(",") if x.strip()] or [st["name"] for st in load_styles()]
        failed = []
        for kind in [a.kind] if a.kind else FORMATS:
            for name in names:
                try:
                    build(kind, name)
                except (SystemExit, subprocess.CalledProcessError) as e:  # the others are built all the same
                    print(f"[templates] {kind}/{name}: {e}")
                    failed.append(f"{kind}/{name}")
        index()
        if failed:
            raise SystemExit(f"[templates] not built: {', '.join(failed)}")
        return
    index()


if __name__ == "__main__":
    main()
