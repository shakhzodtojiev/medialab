"""
MedKit: render any timed Medialab storyboard with the Remotion template library in `studio/`.

The Python side stays the single source of truth for narration, voices (any TTS engine), QC,
timing and cue resolution. This module only *exports* a resolved storyboard (scene start/end in
seconds, every cue already turned into a scene-progress `at`) plus the mixed audio and the
pictogram PNGs it needs into `studio/public/jobs/<name>/`, then drives `npx remotion render`.

    ./medialab remotion export <resolved_storyboard.json> --audio <audio.wav | finished_video.mp4> [--name N]
    ./medialab remotion icons                       # whole pictogram library, every accent colour
    ./medialab remotion render <name> [--title T | --output out.mp4] [--draft] [--frames A-B] [--scale 2] [--lambda]
                       [--audio-source <video>] [--cover thumbnail.jpg]   # master: QA-gated via publish()
    ./medialab remotion lambda-deploy               # Remotion Lambda bundle (never uploads public/jobs/)
    ./medialab remotion thumbnail [--variant savol]   # the one cover -> data/output/thumbnail.jpg, embedded in the film
Finished files go to data/output/ only (render default: data/output/<title>.mp4); pending, rejected and
draft renders live in data/jobs/remotion/<name>/, and data/output is cleaned of anything that is not finished media.

Templates (studio/src/medkit/scenes): illustrated, grid, flowchart, comparison, timeline,
stat_chart, outro. A scene type without a template fails the export instead of rendering blank.
The picture always renders muted; the narration is muxed back with stream copy (bit-identical).
Rules: PROJECT_RULES §14. Recipe: docs/CLI_AND_WORKFLOWS.md Recipe 22.
"""

from __future__ import annotations

import hashlib
import json
import re
import shutil
import subprocess
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple

ROOT_DIR = Path(__file__).resolve().parents[2]
STUDIO_DIR = ROOT_DIR / "studio"
PUBLIC_DIR = STUDIO_DIR / "public"
ICON_LIB_DIR = PUBLIC_DIR / "medkit" / "icons"
COMPOSITION_ID = "MedExplainer"
OUTPUT_DIR = ROOT_DIR / "data" / "output"        # finished media only (Rule 5)
WORK_ROOT = ROOT_DIR / "data" / "jobs" / "remotion"  # pending/rejected/draft renders, temp stills
MEDIA_EXTS = {".mp4", ".mov", ".m4v", ".jpg", ".jpeg", ".png", ".webp", ".m4a", ".mp3", ".wav"}
# owner 2026-12-10: each film's YouTube text and its to-do list sit beside it in data/output
# owner 2026-12-11: every film lives in its own folder named after it: data/output/<title>/<title>.mp4 (+ .jpg, texts)
COMPANION_SUFFIXES = (" — Ютуб.txt", " — текшириш.txt", " — YouTube.txt", " — tekshirish.txt")  # Cyrillic since 2026-12-11
TRANSIENT_MARKERS = (".qa_pending", ".picture", ".REJECTED", ".cover_temp", ".render", ".tmp", ".part")

SUPPORTED_SCENES = ("illustrated", "grid", "flowchart", "comparison", "timeline", "stat_chart", "outro")
ACCENT_ORDER = ("primary", "gold", "success", "secondary")
ICON_PX = 384
DESIGN_SIZE = (1920, 1080)  # templates are laid out at 1080p; 4K = --scale 2


def _theme(name: str = "corporate_clean"):
    from src.animation.primitives import THEMES

    return THEMES.get(name) or THEMES["corporate_clean"]


def accent_rgb(theme_name: str = "corporate_clean") -> Dict[str, Tuple[int, int, int]]:
    t = _theme(theme_name)
    return {
        "primary": tuple(t.accent_primary),
        "secondary": tuple(t.accent_secondary),
        "gold": tuple(t.accent_gold),
        "success": tuple(t.accent_success),
        "danger": tuple(t.accent_danger),
    }


def _hex(rgb: Sequence[int]) -> str:
    return "#" + "".join(f"{int(c):02x}" for c in rgb[:3])


def _slug(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "", text.lower()) or hashlib.sha1(text.encode("utf-8")).hexdigest()[:8]


def icon_filename(name: str, rgb: Sequence[int], label: str = "") -> str:
    tail = f"_{hashlib.sha1(label.encode('utf-8')).hexdigest()[:8]}" if label else ""
    return f"{name}_{_hex(rgb)[1:]}{tail}.png"


def render_icon_png(name: str, rgb: Sequence[int], label: str = "", out_dir: Path = ICON_LIB_DIR,
                    theme_name: str = "corporate_clean", size: int = ICON_PX) -> Path:
    """Rasterise one Python pictogram (fully revealed state) to a transparent PNG, cached by name/colour/label."""
    from src.animation.illustrations import ICONS, render_icon

    if name not in ICONS:
        raise ValueError(f"Unknown pictogram '{name}'. Known: {', '.join(sorted(ICONS))}")
    out = Path(out_dir) / icon_filename(name, rgb, label)
    if out.exists():
        return out
    out.parent.mkdir(parents=True, exist_ok=True)
    img = render_icon(name, size, 1.0, 0.0, _theme(theme_name), color=tuple(int(c) for c in rgb[:3]), label=label)
    img.save(out)
    return out


def export_icon_library(theme_name: str = "corporate_clean") -> List[Path]:
    """Every pictogram in every accent colour (for new storyboards and Remotion Studio browsing)."""
    from src.animation.illustrations import ICONS

    paths = [render_icon_png(n, rgb, theme_name=theme_name) for n in sorted(ICONS) for rgb in accent_rgb(theme_name).values()]
    index = {n: {k: f"medkit/icons/{icon_filename(n, rgb)}" for k, rgb in accent_rgb(theme_name).items()} for n in sorted(ICONS)}
    (ICON_LIB_DIR / "index.json").write_text(json.dumps(index, ensure_ascii=False, indent=2), encoding="utf-8")
    return paths


def _accent_items(items: Iterable[Dict[str, Any]], accents: Dict[str, Tuple[int, int, int]], theme_name: str) -> None:
    """Give each card/bullet an accent (explicit `color` wins, else the Python renderer's cycle) and an icon PNG."""
    for i, item in enumerate(items):
        if not isinstance(item, dict):
            continue
        if item.get("color"):
            rgb = tuple(int(c) for c in item["color"][:3])
            item["accent"] = _hex(rgb)
        else:
            key = ACCENT_ORDER[i % len(ACCENT_ORDER)]
            rgb = accents[key]
            item["accent"] = _hex(rgb)
        if item.get("icon"):
            label = str(item.get("icon_label", ""))
            item["icon_src"] = f"medkit/icons/{render_icon_png(str(item['icon']), rgb, label, theme_name=theme_name).name}"


def _prepare_visual(scene_type: str, visual: Dict[str, Any], theme_name: str) -> Dict[str, Any]:
    acc = accent_rgb(theme_name)
    v = json.loads(json.dumps(visual))  # deep copy, JSON-safe
    for key in ("bullets", "items", "nodes", "milestones", "bars"):
        if isinstance(v.get(key), list):
            _accent_items(v[key], acc, theme_name)
    for side in ("left", "right"):
        if isinstance(v.get(side), dict) and isinstance(v[side].get("facts"), list):
            _accent_items(v[side]["facts"], acc, theme_name)
    art_holders = [v] + [v[s] for s in ("left", "right") if isinstance(v.get(s), dict)]
    for holder in art_holders:
        art = holder.get("art")
        if isinstance(art, dict) and art.get("name") == "morcellation":
            art["lab_icon_src"] = f"medkit/icons/{render_icon_png('microscope', acc['success'], theme_name=theme_name).name}"
    if v.get("takeaway_icons"):
        v["takeaway_srcs"] = [
            f"medkit/icons/{render_icon_png(str(n), acc[ACCENT_ORDER[i % 4]], theme_name=theme_name).name}"
            for i, n in enumerate(v["takeaway_icons"])
        ]
        v["takeaway_accents"] = [_hex(acc[ACCENT_ORDER[i % 4]]) for i in range(len(v["takeaway_icons"]))]
    return v


def build_payload(storyboard: Dict[str, Any], name: str, audio_rel: Optional[str],
                  duration_sec: Optional[float] = None) -> Dict[str, Any]:
    """Resolved storyboard -> MedExplainer props. Raises if a scene is untimed or has no template."""
    theme_name = str(storyboard.get("theme", "corporate_clean"))
    scenes = []
    for sc in storyboard.get("scenes", []):
        st = str(sc.get("scene_type"))
        if st not in SUPPORTED_SCENES:
            raise ValueError(f"Scene '{sc.get('id')}' has type '{st}' with no Remotion template "
                             f"(supported: {', '.join(SUPPORTED_SCENES)})")
        if sc.get("start") is None or sc.get("end") is None:
            raise ValueError(f"Scene '{sc.get('id')}' has no start/end: export a *resolved* storyboard "
                             "(job_dir/storyboard.json written by prepare_audio_and_timeline)")
        scenes.append({
            "id": sc["id"],
            "type": st,
            "start": float(sc["start"]),
            "end": float(sc["end"]),
            "narration": sc.get("narration", ""),
            "visual": _prepare_visual(st, sc.get("visual", {}), theme_name),
        })
    end = max([s["end"] for s in scenes] + [float(duration_sec or 0.0)])
    acc = accent_rgb(theme_name)
    return {
        "name": name,
        "title": storyboard.get("title", name),
        "theme": theme_name,
        "fps": int(storyboard.get("fps", 25)),
        "width": DESIGN_SIZE[0],
        "height": DESIGN_SIZE[1],
        "durationSec": round(end, 3),
        "transitionSec": float(storyboard.get("transition_sec", 0.35)),
        "audio": audio_rel,
        "accents": {k: _hex(v) for k, v in acc.items()},
        "scenes": scenes,
    }


VIDEO_SUFFIXES = (".mp4", ".mov", ".m4v", ".mkv", ".webm")


def _media_duration(path: Path) -> float:
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
                         capture_output=True, text=True, check=True).stdout.strip()
    return float(out)


def export_job(storyboard_path: str | Path, audio_path: Optional[str | Path] = None, name: Optional[str] = None) -> Path:
    """Copy a resolved storyboard + its mixed audio into studio/public/jobs/<name>/ as MedExplainer props."""
    sb_path = Path(storyboard_path)
    sb = json.loads(sb_path.read_text(encoding="utf-8"))
    name = name or _slug(str(sb.get("name", sb_path.parent.name)))
    job_dir = PUBLIC_DIR / "jobs" / name
    job_dir.mkdir(parents=True, exist_ok=True)
    audio_rel, dur = None, None
    if audio_path:
        audio_path = Path(audio_path)
        if not audio_path.exists():
            raise FileNotFoundError(f"audio source not found: {audio_path}")
        # Write to a temp name first: the previous audio is replaced only once the new one exists.
        if audio_path.suffix.lower() in VIDEO_SUFFIXES:
            # Reuse the narration of a finished video bit-exactly (stream copy, no re-voicing, no re-encode)
            dst = job_dir / "audio.m4a"
            tmp = job_dir / "audio.tmp.m4a"
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(audio_path), "-vn", "-map", "0:a:0", "-c:a", "copy",
                            str(tmp)], check=True)
        else:
            dst = job_dir / ("audio" + audio_path.suffix.lower())
            tmp = job_dir / ("audio.tmp" + audio_path.suffix.lower())
            shutil.copyfile(audio_path, tmp)
        for old in job_dir.glob("audio.*"):
            if old != tmp:
                old.unlink()
        tmp.replace(dst)
        audio_rel = f"jobs/{name}/{dst.name}"
        dur = _media_duration(dst)
    payload = build_payload(sb, name, audio_rel, dur)
    out = job_dir / "props.json"
    out.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"[MedKit] exported '{name}': {len(payload['scenes'])} scenes, {payload['durationSec']:.2f}s -> {out}")
    return out


def mux_audio(picture: str | Path, audio: str | Path, output: str | Path) -> Path:
    """Put the original narration under a rendered picture without touching it.

    AAC/M4A is stream-copied packet for packet (bit-identical to the source video's track).
    No `-shortest`: the picture is ceil(duration*fps) frames, so it is never shorter than the
    audio, and -shortest would drop the final AAC packet."""
    audio = Path(audio)
    copy = audio.suffix.lower() in (".m4a", ".aac", ".mp4")
    cmd = ["ffmpeg", "-v", "error", "-y", "-i", str(picture), "-i", str(audio),
           "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy"]
    cmd += ["-c:a", "copy"] if copy else ["-c:a", "aac", "-b:a", "320k"]
    cmd += ["-movflags", "+faststart", str(output)]
    subprocess.run(cmd, check=True)
    return Path(output)


def render_job(name: str, output: str | Path, scale: float = 2.0, draft: bool = False,
               concurrency: Optional[int] = None, frames: Optional[str] = None, timeout_ms: int = 120000,
               composition: str = COMPOSITION_ID) -> Path:
    """Render studio/public/jobs/<name>/props.json with the MedExplainer composition.

    The picture is rendered muted, then the job's exported audio is muxed in with stream copy, so the
    narration in the output is bit-identical to the source (Remotion never re-encodes it).
    scale 2 = 3840x2160 (master). draft = 1080p, fast x264 preset, never a master."""
    props = PUBLIC_DIR / "jobs" / name / "props.json"
    if not props.exists():
        raise FileNotFoundError(f"{props} not found: run `medialab remotion export` first")
    payload = json.loads(props.read_text(encoding="utf-8"))
    out = Path(output).resolve()
    out.parent.mkdir(parents=True, exist_ok=True)
    silent = out.with_name(out.stem + ".picture.mp4")
    cmd = ["npx", "remotion", "render", "src/index.ts", composition, str(silent), "--muted",
           f"--props={props}", f"--timeout={timeout_ms}", f"--scale={1 if draft else scale}"]
    if draft:
        cmd += ["--crf=23", "--x264-preset=veryfast"]
    else:
        cmd += ["--crf=16", "--x264-preset=slow"]
    if concurrency:
        cmd.append(f"--concurrency={concurrency}")
    if frames:
        cmd.append(f"--frames={frames}")
    print("[MedKit] " + " ".join(cmd))
    subprocess.run(cmd, cwd=STUDIO_DIR, check=True)
    audio = payload.get("audio")
    if audio and not frames:
        mux_audio(silent, PUBLIC_DIR / audio, out)
        silent.unlink()
    else:
        silent.replace(out)
    print(f"[MedKit] rendered {out}")
    return out


# ───────────────────────────── where files go ─────────────────────────────
def work_dir(name: str) -> Path:
    """Scratch folder of a MedKit job: pending/rejected/draft renders and temp stills (never data/output)."""
    d = WORK_ROOT / name
    d.mkdir(parents=True, exist_ok=True)
    return d


def film_stem(name: str) -> str:
    """The film a data/output file belongs to: "<title> — YouTube.txt", "<title>.jpg", "<title> (yangi).mp4" -> "<title>"."""
    for suf in COMPANION_SUFFIXES:
        if name.endswith(suf):
            return name[: -len(suf)]
    stem = Path(name).stem
    return stem[: -len(" (yangi)")] if stem.endswith(" (yangi)") else stem


def film_dir(title: str, output_dir: Path = OUTPUT_DIR) -> Path:
    """data/output/<title>/: the film, its cover and its texts together (owner 2026-12-11)."""
    return Path(output_dir) / title.strip().replace("/", "-")


def default_video_output(name: str, title: Optional[str] = None, output_dir: Path = OUTPUT_DIR) -> Path:
    """Finished film path: data/output/<title>/<title>.mp4. An existing owner file is never overwritten: the new
    render is written beside it as `<title> (yangi).mp4` until the owner picks (Rule 5)."""
    stem = (title or name).strip().replace("/", "-")
    folder = film_dir(stem, output_dir)
    out = folder / f"{stem}.mp4"
    if out.exists():
        out = folder / f"{stem} (yangi).mp4"
    return out


def in_output_dir(path: str | Path, output_dir: Path = OUTPUT_DIR) -> bool:
    """True for data/output itself and its film folders."""
    p, d = Path(path).resolve(), Path(output_dir).resolve()
    return p == d or d in p.parents


def _junk(item: Path) -> bool:
    transient = any(m in item.name for m in TRANSIENT_MARKERS)
    return item.name.startswith(".") or transient or (item.suffix.lower() not in MEDIA_EXTS and not item.name.endswith(COMPANION_SUFFIXES))


def clean_output_dir(output_dir: Path = OUTPUT_DIR) -> List[Path]:
    """Keep data/output as one folder per film (owner 2026-12-11): a loose finished file moves into
    data/output/<title>/ (its cover and "<title> — YouTube.txt" / "— tekshirish.txt" with it). Drops hidden files
    (.DS_Store), other non-media files, sub-folders inside a film folder, empty folders and transient renders
    (*.qa_pending, *.picture, *.REJECTED, *.cover_temp, *.render, *.tmp). Never deletes a finished film."""
    removed: List[Path] = []
    d = Path(output_dir)
    if not d.is_dir():
        return removed
    for item in sorted(d.iterdir()):
        if item.is_dir():
            for sub in item.iterdir():
                if sub.is_dir():
                    shutil.rmtree(sub, ignore_errors=True)
                elif _junk(sub):
                    sub.unlink(missing_ok=True)
                else:
                    continue
                removed.append(sub)
            if not any(item.iterdir()):
                item.rmdir()
                removed.append(item)
        elif _junk(item):
            item.unlink(missing_ok=True)
            removed.append(item)
        else:
            folder = film_dir(film_stem(item.name), d)
            folder.mkdir(exist_ok=True)
            dst = folder / item.name
            if dst.exists():
                dst = folder / f"{Path(item.name).stem} (yangi){item.suffix}"
            item.replace(dst)
    if removed:
        print(f"[MedKit] data/output cleaned: {[r.name for r in removed]}")
    return removed


def has_audio(path: str | Path) -> bool:
    res = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries", "stream=index",
                          "-of", "csv=p=0", str(path)], capture_output=True, text=True)
    return bool(res.stdout.strip())


def finished_films(output_dir: Path = OUTPUT_DIR) -> List[Path]:
    """Finished films in data/output and its film folders: MP4s with sound (silent picture tracks are not films)."""
    return sorted(p for p in [*Path(output_dir).glob("*.mp4"), *Path(output_dir).glob("*/*.mp4")]
                  if not any(m in p.name for m in TRANSIENT_MARKERS) and has_audio(p))


# ───────────────────────────── cover (thumbnail) ─────────────────────────────
THUMB_COMPOSITION = "MedThumbnail"
THUMB_VARIANTS: Tuple[str, ...] = ("savol", "yechim", "tiklanish", "jarayon")  # layouts; must match studio/src/medkit/Thumbnail.tsx
THUMB_FRAME = 59  # art draw-in and icon pops have settled (SceneClock durFrames = 50)
THUMB_MAX_BYTES = 2_000_000  # YouTube thumbnail upload limit


def render_thumbnail(output: str | Path = OUTPUT_DIR / "thumbnail.jpg", variant: str = "savol", scale: float = 2.0, brand_name: Optional[str] = None,
                     tag: Optional[str] = None, quality: int = 92) -> Path:
    """Render the film's one cover with the Remotion MedThumbnail template (PROJECT_RULES 8.6).

    3840x2160 JPG, quality lowered until it is under YouTube's 2 MB limit. `variant` picks the layout:
    savol (symptom question, default), yechim (before -> after), tiklanish (recovery numbers)."""
    from PIL import Image

    if variant not in THUMB_VARIANTS:
        raise ValueError(f"unknown thumbnail variant {variant!r}; known: {THUMB_VARIANTS}")
    jpg = Path(output).resolve()
    jpg.parent.mkdir(parents=True, exist_ok=True)
    props: Dict[str, Any] = {"variant": variant}
    if brand_name:
        props["brandName"] = brand_name
    if tag:
        props["localTag"] = tag
    png = work_dir("thumbnail") / f"{jpg.stem}.render.png"
    cmd = ["npx", "remotion", "still", "src/index.ts", THUMB_COMPOSITION, str(png), f"--frame={THUMB_FRAME}",
           f"--scale={scale}", f"--props={json.dumps(props, ensure_ascii=False)}", "--timeout=60000"]
    print("[MedKit] " + " ".join(cmd))
    subprocess.run(cmd, cwd=STUDIO_DIR, check=True)
    im = Image.open(png).convert("RGB")
    q = quality
    while True:
        im.save(jpg, quality=q, optimize=True, subsampling=0)
        if jpg.stat().st_size <= THUMB_MAX_BYTES or q <= 70:
            break
        q -= 4
    png.unlink()
    if in_output_dir(jpg.parent):
        clean_output_dir()
    print(f"[MedKit] cover {jpg}: {im.size[0]}x{im.size[1]}, {jpg.stat().st_size / 1e6:.2f} MB")
    return jpg


def embed_cover(cover: str | Path, videos: Optional[Sequence[str | Path]] = None) -> List[Path]:
    """Embed the cover into the film(s) (Rule 8.3), stream copy only. Default target: the one finished film
    in data/output; with several films, name them explicitly (returns [] and prints a hint)."""
    from src.video_builder import VideoBuilder

    targets = [Path(v) for v in videos] if videos else finished_films()
    if not videos and len(targets) != 1:
        print(f"[MedKit] cover not embedded: {len(targets)} films in data/output, pass --video")
        return []
    for v in targets:
        before = audio_packets_md5(v) if has_audio(v) else None
        VideoBuilder.embed_cover_art(v, cover)
        if before is not None and audio_packets_md5(v) != before:
            raise RuntimeError(f"audio changed while embedding the cover into {v}")
        print(f"[MedKit] cover embedded -> {v.name}")
    clean_output_dir()
    return targets


def cover_path(film: str | Path) -> Path:
    """Each film's cover sits beside it with the same name (`<film>.jpg`), so several films in data/output
    never share or overwrite one `thumbnail.jpg` (owner, 2026-12-07)."""
    return Path(film).with_suffix(".jpg")


# ───────────────────────────── delivery gate ─────────────────────────────
def audio_packets_md5(path: str | Path) -> str:
    """MD5 of the first audio stream's compressed packets (stream copy, no decode)."""
    res = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-map", "0:a:0", "-c", "copy", "-f", "md5", "-"],
                         capture_output=True, text=True, check=True)
    return res.stdout.strip().split("=", 1)[-1]


def freeze_spans(path: str | Path, min_sec: float = 4.0) -> List[Tuple[float, float]]:
    """Spans where the picture does not change at all for >= min_sec (dead, frozen-looking stretches)."""
    res = subprocess.run(["ffmpeg", "-v", "info", "-i", str(path), "-vf", f"scale=640:-2,freezedetect=n=0.001:d={min_sec}",
                          "-an", "-f", "null", "-"], capture_output=True, text=True)
    starts = [float(m) for m in re.findall(r"freeze_start: ([\d.]+)", res.stderr)]
    ends = [float(m) for m in re.findall(r"freeze_end: ([\d.]+)", res.stderr)]
    return list(zip(starts, ends + [float("nan")] * (len(starts) - len(ends))))


def publish(pending: str | Path, final: str | Path, audio_source: Optional[str | Path] = None,
            cover: Optional[str | Path] = None, allow_freeze: bool = False) -> Dict[str, Any]:
    """PROJECT_RULES 13.4 + 14: QA a rendered `*.qa_pending.mp4`, then embed cover art and move it to `final`.

    Gates: (1) full-timeline flicker audit, (2) no frozen stretch >= 4 s (unless allow_freeze),
    (3) if `audio_source` is given, the audio packets must be bit-identical to it (no re-voicing,
    no re-encode). On failure the file becomes `*.REJECTED.mp4` and nothing is written to `final`."""
    from src.visual_qa import audit_overlay_video_all_frames

    pending, final = Path(pending), Path(final)
    report: Dict[str, Any] = {"pending": str(pending), "final": str(final)}
    qa = audit_overlay_video_all_frames(pending, [], None, border_px=None)
    report["flickers"] = qa.get("flickers", [])
    report["freezes"] = [] if allow_freeze else freeze_spans(pending)
    if audio_source:
        report["audio_identical"] = audio_packets_md5(pending) == audio_packets_md5(audio_source)
    passed = not report["flickers"] and not report["freezes"] and report.get("audio_identical", True)
    report["passed"] = passed
    if not passed:
        rejected = pending.with_name(pending.name.replace(".qa_pending", "").replace(".mp4", ".REJECTED.mp4"))
        pending.replace(rejected)
        report["rejected"] = str(rejected)
        print(f"[MedKit] QA FAILED -> {rejected}: {report}")
        return report
    if cover and Path(cover).exists():
        from src.video_builder import VideoBuilder
        VideoBuilder.embed_cover_art(pending, cover)
    pending.replace(final)
    print(f"[MedKit] QA passed -> {final}")
    return report


# ───────────────────────────── Remotion Lambda (AWS) ─────────────────────────────
LAMBDA_REGION = "eu-central-1"
LAMBDA_SITE = "medialab-medkit"


def _lambda_env() -> Dict[str, str]:
    """`aws login` stores a login session in ~/.aws/config, which Remotion's pre-check misses; naming
    the profile lets the AWS SDK use it. Static keys in the environment still work as usual."""
    import os
    env = dict(os.environ)
    if not env.get("AWS_ACCESS_KEY_ID") and not env.get("REMOTION_AWS_ACCESS_KEY_ID"):
        env.setdefault("AWS_PROFILE", "default")
    return env


def deploy_lambda_site(region: str = LAMBDA_REGION, site: str = LAMBDA_SITE) -> None:
    """Upload the studio bundle to S3. Site files are publicly readable, so `public/jobs/` (narration
    audio, props) is left out: Lambda renders the picture only and the audio is muxed locally."""
    import tempfile
    with tempfile.TemporaryDirectory() as tmp:
        pub = Path(tmp) / "public"
        shutil.copytree(PUBLIC_DIR, pub, ignore=shutil.ignore_patterns("jobs"))
        subprocess.run(["npx", "remotion", "lambda", "sites", "create", "src/index.ts", f"--site-name={site}",
                        f"--region={region}", f"--public-dir={pub}"], cwd=STUDIO_DIR, env=_lambda_env(), check=True)


def render_job_lambda(name: str, output: str | Path, scale: float = 2.0, frames_per_lambda: Optional[int] = None,
                      region: str = LAMBDA_REGION, site: str = LAMBDA_SITE, max_lambdas: int = 9) -> Path:
    """Render a job on Remotion Lambda (picture only), then mux the original audio locally (bit-exact).

    max_lambdas keeps the split under the account's concurrency limit (new AWS accounts: 10).
    Redeploy the site with deploy_lambda_site() after any template change."""
    props_path = PUBLIC_DIR / "jobs" / name / "props.json"
    payload = json.loads(props_path.read_text(encoding="utf-8"))
    audio = payload.get("audio")
    payload["audio"] = None  # audio never leaves this machine
    total = int(round(payload["durationSec"] * payload.get("fps", 25)))
    fpl = frames_per_lambda or max(20, -(-total // max_lambdas))
    out = Path(output).resolve()
    out.parent.mkdir(parents=True, exist_ok=True)
    silent = out.with_name(out.stem + ".picture.mp4")
    import tempfile
    with tempfile.TemporaryDirectory() as tmp:
        lp = Path(tmp) / "props.json"
        lp.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")
        cmd = ["npx", "remotion", "lambda", "render", site, COMPOSITION_ID, str(silent), f"--region={region}",
               f"--props={lp}", f"--scale={scale}", f"--frames-per-lambda={fpl}", "--muted", "--crf=16",
               "--timeout=180000"]
        print("[MedKit/Lambda] " + " ".join(cmd))
        subprocess.run(cmd, cwd=STUDIO_DIR, env=_lambda_env(), check=True)
    if audio:
        mux_audio(silent, PUBLIC_DIR / audio, out)
        silent.unlink()
    else:
        silent.replace(out)
    print(f"[MedKit/Lambda] rendered {out}")
    return out
