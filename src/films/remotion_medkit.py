"""
MedKit: render any timed medialab storyboard with the Remotion template library in `studio/`.

The Python side stays the single source of truth for narration, voices (any TTS engine), QC,
timing and cue resolution. This module only *exports* a resolved storyboard (scene start/end in
seconds, every cue already turned into a scene-progress `at`) plus the mixed audio and the
into `studio/public/jobs/<name>/`, then drives `npx remotion render`. Pictograms are SVG components in
`studio/src/medkit/art/icons.tsx`; Python only checks that a storyboard names existing ones.

    ./medialab remotion export <resolved_storyboard.json> --audio <audio.wav | finished_video.mp4> [--name N]
    ./medialab remotion render <name> --project P --title T [--draft] [--frames A-B] [--scale 2] [--lambda]
                       [--audio-source <video>] [--cover cover.jpg]   # master: QA-gated via publish()
    ./medialab remotion lambda-deploy               # Remotion Lambda bundle (never uploads public/jobs/)
    ./medialab remotion thumbnail --video <film.mp4> [--variant question]   # its one cover <film>.jpg, embedded in it
Finished films go to ~/Downloads/medialab/<project>/<title>/ only; pending, rejected and draft renders live in
data/jobs/remotion/<name>/ (never in the Downloads folder, which is never cleaned or tidied).

Templates (studio/src/medkit/scenes): illustrated, grid, flowchart, comparison, timeline,
stat_chart, outro. A scene type without a template fails the export instead of rendering blank.
The picture always renders muted; the narration is muxed back with stream copy (bit-identical).
Recipe: docs/CLI_AND_WORKFLOWS.md Recipe 14.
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
ICONS_TSX = STUDIO_DIR / "src" / "medkit" / "art" / "icons.tsx"
COMPOSITION_ID = "MedExplainer"
from src.core.config import OUTPUT_DIR  # noqa: E402  finished media only: ~/Downloads/medialab
from src.core.media_utils import AAC  # noqa: E402
from src.core.projects import Project  # noqa: E402
WORK_ROOT = ROOT_DIR / "data" / "jobs" / "remotion"  # pending/rejected/draft renders, temp stills
MEDIA_EXTS = {".mp4", ".mov", ".m4v", ".jpg", ".jpeg", ".png", ".webp", ".m4a", ".mp3", ".wav"}
NEW_MARK = " (new)"  # beside an owner file that must not be overwritten
TRANSIENT_MARKERS = (".qa_pending", ".picture", ".REJECTED", ".cover_temp", ".render", ".tmp", ".part")

SUPPORTED_SCENES = ("illustrated", "grid", "flowchart", "comparison", "timeline", "stat_chart", "outro")
ACCENT_ORDER = ("primary", "gold", "success", "secondary")
DESIGN_SIZE = (1920, 1080)  # templates are laid out at 1080p; 4K = --scale 2


# Accent palette of the MedKit look; must match `T` in studio/src/medkit/theme.ts.
ACCENTS: Dict[str, Tuple[int, int, int]] = {
    "primary": (37, 99, 235),
    "secondary": (2, 132, 199),
    "gold": (217, 119, 6),
    "success": (5, 150, 105),
    "danger": (220, 38, 38),
}


def accent_rgb(theme_name: str = "corporate_clean") -> Dict[str, Tuple[int, int, int]]:
    """The MedKit accents (one look; `theme_name` kept for old callers)."""
    return dict(ACCENTS)


def icon_names() -> Tuple[str, ...]:
    """Pictogram names defined in studio/src/medkit/art/icons.tsx (`MED_ICONS` keys)."""
    return tuple(re.findall(r"^  ([a-z_0-9]+): \(", ICONS_TSX.read_text(encoding="utf-8"), flags=re.M))


def _check_icon(name: str) -> str:
    if name not in icon_names():
        raise ValueError(f"Unknown pictogram '{name}'. Known: {', '.join(sorted(icon_names()))}")
    return name


def _hex(rgb: Sequence[int]) -> str:
    return "#" + "".join(f"{int(c):02x}" for c in rgb[:3])


def _slug(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "", text.lower()) or hashlib.sha1(text.encode("utf-8")).hexdigest()[:8]


def _accent_items(items: Iterable[Dict[str, Any]], accents: Dict[str, Tuple[int, int, int]], theme_name: str) -> None:
    """Give each card/bullet an accent (explicit `color` wins, else the accent cycle); check its icon name."""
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
            _check_icon(str(item["icon"]))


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
            art["lab_icon"] = "microscope"
            art["lab_accent"] = _hex(acc["success"])
    if v.get("takeaway_icons"):
        for n in v["takeaway_icons"]:
            _check_icon(str(n))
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
    No `-shortest`: it would drop the final AAC packet. The sound may outlast the picture by part
    of a frame."""
    audio = Path(audio)
    copy = audio.suffix.lower() in (".m4a", ".aac", ".mp4")
    cmd = ["ffmpeg", "-v", "error", "-y", "-i", str(picture), "-i", str(audio),
           "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy"]
    cmd += ["-c:a", "copy"] if copy else [*AAC, "-b:a", "320k"]
    cmd += ["-movflags", "+faststart", str(output)]
    subprocess.run(cmd, check=True)
    return Path(output)


def job_props(name: str, project: Optional[Project] = None) -> Tuple[Path, Dict[str, Any]]:
    """The exported props.json and its content, with the project's script and branding: the clinic's end card closes the
    clinic's films only."""
    path = PUBLIC_DIR / "jobs" / name / "props.json"
    if not path.exists():
        raise FileNotFoundError(f"{path} not found: run `medialab remotion export` first")
    payload = json.loads(path.read_text(encoding="utf-8"))
    if project:
        payload.update(script=project.script, clinic=project.clinic)
        path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    return path, payload


def render_job(name: str, output: str | Path, scale: float = 2.0, draft: bool = False,
               concurrency: Optional[int] = None, frames: Optional[str] = None, timeout_ms: int = 120000,
               composition: str = COMPOSITION_ID, project: Optional[Project] = None) -> Path:
    """Render studio/public/jobs/<name>/props.json with the MedExplainer composition.

    The picture is rendered muted, then the job's exported audio is muxed in with stream copy, so the
    narration in the output is bit-identical to the source (Remotion never re-encodes it).
    scale 2 = 3840x2160 (master). draft = 1080p, fast x264 preset, never a master."""
    props, payload = job_props(name, project)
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
    """Scratch folder of a MedKit job: pending/rejected/draft renders and temp stills (never ~/Downloads/medialab)."""
    d = WORK_ROOT / name
    d.mkdir(parents=True, exist_ok=True)
    return d


def default_video_output(folder: Path) -> Path:
    """<folder>/<title>.mp4, the folder (Project.film_dir) being named by the title. An existing owner file is never
    overwritten: the new render is written beside it as `<title> (new).mp4` until the owner picks."""
    out = folder / f"{folder.name}.mp4"
    return folder / f"{folder.name}{NEW_MARK}.mp4" if out.exists() else out


def in_output_dir(path: str | Path, output_dir: Path = OUTPUT_DIR) -> bool:
    """True for ~/Downloads/medialab itself and its film folders."""
    p, d = Path(path).resolve(), Path(output_dir).resolve()
    return p == d or d in p.parents


def has_audio(path: str | Path) -> bool:
    res = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries", "stream=index",
                          "-of", "csv=p=0", str(path)], capture_output=True, text=True)
    return bool(res.stdout.strip())


# ───────────────────────────── cover (thumbnail) ─────────────────────────────
THUMB_COMPOSITION = "MedThumbnail"
THUMB_VARIANTS: Tuple[str, ...] = ("question", "solution", "recovery", "process")  # layouts; must match studio/src/medkit/Thumbnail.tsx
THUMB_FRAME = 59  # art draw-in and icon pops have settled (SceneClock durFrames = 50)
THUMB_MAX_BYTES = 2_000_000  # YouTube thumbnail upload limit


def render_thumbnail(output: str | Path, variant: str = "question", scale: float = 2.0, brand_name: Optional[str] = None,
                     tag: Optional[str] = None, quality: int = 92) -> Path:
    """Render the film's one cover with the Remotion MedThumbnail template.

    3840x2160 JPG, quality lowered until it is under YouTube's 2 MB limit. `variant` picks the layout:
    question (symptom question, default), solution (before -> after), recovery (recovery numbers)."""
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
    print(f"[MedKit] cover {jpg}: {im.size[0]}x{im.size[1]}, {jpg.stat().st_size / 1e6:.2f} MB")
    return jpg


def embed_cover(cover: str | Path, videos: Sequence[str | Path]) -> None:
    """Embed the cover into the film(s), stream copy only."""
    from src.media.video_builder import VideoBuilder

    for v in map(Path, videos):
        before = audio_packets_md5(v) if has_audio(v) else None
        VideoBuilder.embed_cover_art(v, cover)
        if before is not None and audio_packets_md5(v) != before:
            raise RuntimeError(f"audio changed while embedding the cover into {v}")
        print(f"[MedKit] cover embedded -> {v.name}")


def cover_path(film: str | Path) -> Path:
    """Each film's cover sits beside it with the same name (`<film>.jpg`)."""
    return Path(film).with_suffix(".jpg")


# ───────────────────────────── delivery gate ─────────────────────────────
def audio_packets_md5(path: str | Path) -> str:
    """MD5 of the first audio stream's compressed packets (stream copy, no decode)."""
    res = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-map", "0:a:0", "-c", "copy", "-f", "md5", "-"],
                         capture_output=True, text=True, check=True)
    return res.stdout.strip().split("=", 1)[-1]


def freeze_spans(path: str | Path, min_sec: float = 4.0, part: str = "scale=640:-2", noise: float = 0.001) -> List[Tuple[float, float]]:
    """Spans where the picture, or the `part` of it an ffmpeg filter cuts out, does not change at all for >= min_sec."""
    res = subprocess.run(["ffmpeg", "-v", "info", "-i", str(path), "-vf", f"{part},freezedetect=n={noise}:d={min_sec}",
                          "-an", "-f", "null", "-"], capture_output=True, text=True)
    starts = [float(m) for m in re.findall(r"freeze_start: ([\d.]+)", res.stderr)]
    ends = [float(m) for m in re.findall(r"freeze_end: ([\d.]+)", res.stderr)]
    return list(zip(starts, ends + [float("nan")] * (len(starts) - len(ends))))


def hd_colours(path: str | Path) -> bool:
    """Whether the video carries the HD colour table (bt709). Without it YouTube and phones guess and shift the colours."""
    res = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=color_space",
                          "-of", "csv=p=0", str(path)], capture_output=True, text=True)
    return res.stdout.strip() == "bt709"


def true_peak(path: str | Path) -> float:
    """The loudest point of the finished file's sound in dB of full scale, between the samples too; -inf without sound.
    Measured after the encode: a mix at -1 dB can still come out of the encoder with a click over 0."""
    res = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(path), "-map", "0:a:0?", "-af", "ebur128=peak=true:framelog=quiet",
                          "-f", "null", "-"], capture_output=True, text=True)
    peaks = re.findall(r"Peak:\s+(-?[\d.]+|-inf) dBFS", res.stderr)
    return float(peaks[-1]) if peaks else float("-inf")


def publish(pending: str | Path, final: str | Path, audio_source: Optional[str | Path] = None,
            cover: Optional[str | Path] = None, allow_freeze: bool = False) -> Dict[str, Any]:
    """QA a rendered `*.qa_pending.mp4`, then embed cover art and move it to `final`.

    Gates: (1) full-timeline flicker audit, (2) no frozen stretch >= 4 s (unless allow_freeze),
    (3) the HD colour table is written into the file, (4) if `audio_source` is given, the audio packets must be bit-identical to it (no re-voicing,
    no re-encode). On failure the file becomes `*.REJECTED.mp4` and nothing is written to `final`."""
    from src.qa.visual_qa import audit_overlay_video_all_frames

    pending, final = Path(pending), Path(final)
    report: Dict[str, Any] = {"pending": str(pending), "final": str(final)}
    qa = audit_overlay_video_all_frames(pending, [], None, border_px=None)
    report["flickers"] = qa.get("flickers", [])
    report["freezes"] = [] if allow_freeze else freeze_spans(pending)
    report["hd_colours"] = hd_colours(pending)
    if audio_source:
        report["audio_identical"] = audio_packets_md5(pending) == audio_packets_md5(audio_source)
    passed = not report["flickers"] and not report["freezes"] and report["hd_colours"] and report.get("audio_identical", True)
    report["passed"] = passed
    if not passed:
        rejected = pending.with_name(pending.name.replace(".qa_pending", "").replace(".mp4", ".REJECTED.mp4"))
        pending.replace(rejected)
        report["rejected"] = str(rejected)
        print(f"[MedKit] QA FAILED -> {rejected}: {report}")
        return report
    if cover and Path(cover).exists():
        from src.media.video_builder import VideoBuilder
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
                      region: str = LAMBDA_REGION, site: str = LAMBDA_SITE, max_lambdas: int = 9,
                      project: Optional[Project] = None) -> Path:
    """Render a job on Remotion Lambda (picture only), then mux the original audio locally (bit-exact).

    max_lambdas keeps the split under the account's concurrency limit (new AWS accounts: 10).
    Redeploy the site with deploy_lambda_site() after any template change."""
    _, payload = job_props(name, project)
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
