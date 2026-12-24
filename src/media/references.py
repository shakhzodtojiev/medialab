"""Style references: pictures and clips the owner likes (Pinterest and elsewhere) that new videos should resemble.

A reference is only something to look at. Its look (palette, layout, type, motion) is rebuilt in Remotion from
scratch; its pixels never go into a video, a cover or studio/public (they belong to other people). Everything in
references/ except README.md is git-ignored, so nothing of it is published with this public repo.

    references/<set>/<file>.jpg|.png|.webp|.gif|.mp4|.mov      a set = one idea or one video (any name)
    references/pinterest/<board>/<pin id>.jpg|.mp4 + pins.json  synced from the owner's own Pinterest board

    ./medialab refs                        # every set with its pictures and clips
    ./medialab refs frames <clip> [--n 8]  # stills of a clip, to look at its motion and cuts
    ./medialab refs pinterest [--board B]  # the owner's boards via the official API (PINTEREST_ACCESS_TOKEN in .env)
    ./medialab refs youtube <url> [--name N] [--start 1:15 --end 1:40] [--playlist]   # up to 4K + stills
    references/<set>/<title>.mp4 + <title>_frames/ + videos.json   a YouTube video, with its source and size

Pinterest is read only through its official API with the owner's own token (developers.pinterest.com: an app with
Trial access, then "Generate access token" with boards:read and pins:read). Pinterest pages are not scraped.
Full size: an image pin is saved as its original upload (up to 4K and more, as large as it was posted), a video pin
from the highest-resolution stream Pinterest keeps (usually 720p-1080p; Pinterest stores no 4K video). Each
file's size is in pins.json; anything under 1920 px is listed after the sync.
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Callable, Optional

from src.core.config import ROOT_DIR, shown
from src.core.media_utils import AAC

REFS = ROOT_DIR / "references"
IMAGES = {".jpg", ".jpeg", ".png", ".webp", ".gif", ".heic"}
CLIPS = {".mp4", ".mov", ".m4v", ".webm"}
API = "https://api.pinterest.com/v5"
FRAMES_SUFFIX = "_frames"


# ------------------------------------------------------------------ local sets

def sets(root: Path = REFS) -> dict[str, dict[str, list[Path]]]:
    """{set name: {"images": [...], "clips": [...]}} for every folder under references/ that holds media"""
    out: dict[str, dict[str, list[Path]]] = {}
    if not root.is_dir():
        return out
    for f in sorted(root.rglob("*")):
        rel = f.relative_to(root)
        if not f.is_file() or any(p.startswith(".") for p in rel.parts) or any(p.endswith(FRAMES_SUFFIX) for p in rel.parts):
            continue
        kind = "images" if f.suffix.lower() in IMAGES else "clips" if f.suffix.lower() in CLIPS else None
        if kind:
            name = rel.parent.as_posix() if rel.parent != Path(".") else "(loose)"
            out.setdefault(name, {"images": [], "clips": []})[kind].append(f)
    return out


def frames(clip: Path, n: int = 8, width: int = 720) -> list[Path]:
    """n stills spread evenly over a clip -> <clip>_frames/NN.jpg (to look at its motion, cuts and pacing)"""
    clip = Path(clip)
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(clip)],
                               capture_output=True, text=True, check=True).stdout.strip() or 0)
    if dur <= 0:
        raise SystemExit(f"[refs] cannot read the length of {clip.name}")
    out_dir = clip.with_name(clip.stem + FRAMES_SUFFIX)
    out_dir.mkdir(exist_ok=True)
    out = []
    for i in range(n):
        t = dur * (i + 0.5) / n
        jpg = out_dir / f"{i + 1:02d}_{t:05.1f}s.jpg"
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{t:.3f}", "-i", str(clip), "-frames:v", "1",
                        "-vf", f"scale={width}:-2", "-q:v", "3", str(jpg)], check=True)
        out.append(jpg)
    return out


# ------------------------------------------------------------------ Pinterest (official API, own token)

Fetch = Callable[[str, dict], dict]


def _token() -> str:
    from src.core.model_settings import load_dotenv

    load_dotenv()
    tok = os.environ.get("PINTEREST_ACCESS_TOKEN", "").strip()
    if not tok:
        raise SystemExit("[refs] PINTEREST_ACCESS_TOKEN is not set: add it to .env "
                         "(developers.pinterest.com -> My apps -> your app -> Generate access token, boards:read + pins:read)")
    return tok


def _get(url: str, headers: dict) -> dict:
    req = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.loads(r.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", "replace")[:300]
        hint = {401: "the token is wrong or expired (test tokens last 24 h): make a new one",
                403: "Pinterest refused (for a new app: PINNER_DATA_ACCESS_DENIED means the app needs Pinterest's approval)",
                429: "rate limit reached (Trial: 1000 requests a day): try again tomorrow"}.get(e.code, "")
        raise SystemExit(f"[refs] Pinterest {e.code}: {hint}\n  {body}") from None


def _pages(path: str, token: str, fetch: Fetch, **params) -> list[dict]:
    """every item of a paged v5 list (bookmark paging)"""
    items, bookmark = [], None
    while True:
        q = {**params, "page_size": 100, **({"bookmark": bookmark} if bookmark else {})}
        page = fetch(f"{API}{path}?{urllib.parse.urlencode(q)}", {"Authorization": f"Bearer {token}"})
        items += page.get("items") or []
        bookmark = page.get("bookmark")
        if not bookmark:
            return items


_SIZE_DIR = re.compile(r"/(?:\d+x\d*|\d+x)/")  # i.pinimg.com/<size>/ab/cd/ef/<hash>.jpg


def media_urls(pin: dict) -> tuple[list[str], str] | None:
    """(urls best first, extension) of a pin's media, at full size: a video pin's video (its HLS playlist gives
    the highest resolution Pinterest keeps); an image pin's ORIGINAL upload (i.pinimg.com/originals/...),
    then the largest size the API lists"""
    media = pin.get("media") or {}
    if media.get("media_type") == "video" and media.get("video_url"):
        return [media["video_url"]], ".mp4"
    images = sorted((v for v in (media.get("images") or {}).values() if isinstance(v, dict) and v.get("url")),
                    key=lambda v: (v.get("width") or 0) * (v.get("height") or 0), reverse=True)
    if images:
        best = images[0]["url"]
        ext = Path(urllib.parse.urlparse(best).path).suffix.lower()
        urls = [_SIZE_DIR.sub("/originals/", best, count=1)] if _SIZE_DIR.search(best) else []
        return list(dict.fromkeys(urls + [v["url"] for v in images])), ext if ext in IMAGES else ".jpg"
    if media.get("cover_image_url"):
        return [media["cover_image_url"]], ".jpg"
    return None


def _folder(name: str) -> str:
    return re.sub(r"[/:\\]+", "-", name).strip() or "board"


def _download(url: str, dst: Path) -> None:
    """one file; a video playlist (.m3u8) is saved as MP4 from its highest-resolution stream, stream copy"""
    tmp = dst.with_name(f".{dst.name}.part{dst.suffix}")
    if ".m3u8" in url:
        probe = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-of", "json", url],
                                          capture_output=True, text=True, check=True).stdout)
        video = max((st for st in probe["streams"] if st.get("codec_type") == "video"),
                    key=lambda st: (st.get("height") or 0) * (st.get("width") or 0))
        audio = [st for st in probe["streams"] if st.get("codec_type") == "audio"]
        maps = ["-map", f"0:{video['index']}"] + (["-map", f"0:{audio[0]['index']}"] if audio else [])
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", url, *maps, "-c", "copy", "-movflags", "+faststart", str(tmp)],
                       check=True)
    else:
        with urllib.request.urlopen(url, timeout=120) as r, open(tmp, "wb") as f:
            while chunk := r.read(1 << 20):
                f.write(chunk)
    tmp.replace(dst)


def _fetch_first(urls: list[str], dst: Path, download: Callable[[str, Path], None]) -> None:
    """the first url that downloads (the original may be missing for some pins)"""
    for i, url in enumerate(urls):
        try:
            download(url, dst)
            return
        except (urllib.error.URLError, subprocess.CalledProcessError, OSError):
            if i == len(urls) - 1:
                raise


def size(file: Path) -> tuple[int, int]:
    """(width, height) of a picture or clip"""
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height",
                          "-of", "csv=p=0:s=x", str(file)], capture_output=True, text=True).stdout.strip()
    w, _, h = out.partition("x")
    return (int(w), int(h)) if w.isdigit() and h.isdigit() else (0, 0)


FULL_SIZE = 1920  # long edge; below this a reference is flagged small (4K = 3840)


# ------------------------------------------------------------------ YouTube (yt-dlp, up to 4K)

PLAYS = {"h264", "hevc"}  # what QuickTime plays on every Mac (AV1 needs an M3 or newer)


def _codecs(clip: Path) -> tuple[str, Optional[str]]:
    probe = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-of", "json", str(clip)],
                                      capture_output=True, text=True, check=True).stdout)
    v = next((s["codec_name"] for s in probe["streams"] if s.get("codec_type") == "video"), "")
    a = next((s["codec_name"] for s in probe["streams"] if s.get("codec_type") == "audio"), None)
    return v, a


def playable(clip: Path) -> bool:
    """Make a clip play in QuickTime at its full size: VP9/AV1 -> HEVC (hardware encoder, high bitrate, hvc1 tag),
    Opus -> AAC. True if it was converted."""
    v, a = _codecs(clip)
    if v in PLAYS and a in (None, "aac"):
        return False
    w, h = size(clip)
    mbps = 45 if max(w, h) >= 3840 else 24 if max(w, h) >= 2560 else 14 if max(w, h) >= 1920 else 6
    video = ["-c:v", "copy"] if v in PLAYS else ["-c:v", "hevc_videotoolbox", "-b:v", f"{mbps}M", "-tag:v", "hvc1"]
    audio = [] if a is None else ["-c:a", "copy"] if a == "aac" else [*AAC, "-b:a", "256k"]
    tmp = clip.with_name(f".{clip.stem}.convert.mp4")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(clip), "-map", "0:v:0", *(["-map", "0:a:0"] if a else []),
                    *video, *audio, "-movflags", "+faststart", str(tmp)], check=True)
    tmp.replace(clip)
    print(f"[refs] {clip.name}: {v}/{a} -> {'hevc' if v not in PLAYS else v}/{'aac' if a else '-'} (plays in QuickTime)")
    return True


def youtube(url: str, name: Optional[str] = None, *, quality: str = "4k", start=None, end=None, playlist: bool = False,
            cookies_browser: Optional[str] = None, n_frames: int = 12, root: Path = REFS, ydl_cls=None,
            measure: Callable[[Path], tuple[int, int]] = size, stills: Callable[..., list[Path]] = frames,
            convert: Optional[Callable[[Path], bool]] = None) -> list[Path]:
    """A YouTube video, Short or playlist into references/<name or youtube>/ at the best quality up to `quality`
    (4K when the video has it), only the part from start to end if given; stills of each (<title>_frames/) and
    its source, channel and size in videos.json. A 4K video comes as VP9/AV1 + Opus, which QuickTime on this Mac
    cannot play: it is turned into HEVC + AAC at the same size (playable())."""
    from src.media import youtube as yt

    convert = playable if convert is None else convert

    folder = root / (_folder(name) if name else "youtube")
    got = yt.download(url, folder, quality, start=yt.seconds(start), end=yt.seconds(end), playlist=playlist,
                      cookies_browser=cookies_browser, ydl_cls=ydl_cls)
    log_file = folder / "videos.json"
    try:
        log = json.loads(log_file.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        log = []
    clips = []
    for clip, info in got:
        w, h = measure(clip)
        log = [e for e in log if e.get("file") != clip.name] + [{
            "file": clip.name, "url": info.get("webpage_url") or url, "title": info.get("title"),
            "channel": info.get("channel") or info.get("uploader"), "upload_date": info.get("upload_date"),
            "duration": info.get("duration"), "part": [start, end] if start or end else None,
            "width": w, "height": h, "fps": info.get("fps"), "vcodec": info.get("vcodec")}]
        note = "" if max(w, h) >= 3840 or quality != "4k" else f"  (the best YouTube has: {w}x{h})"
        print(f"[refs] {clip.name}: {w}x{h}{note}")
        if convert:
            convert(clip)
        if n_frames > 0:
            stills(clip, n=n_frames)
        clips.append(clip)
    log_file.write_text(json.dumps(log, ensure_ascii=False, indent=1), encoding="utf-8")
    return clips


def pinterest(board: Optional[str] = None, root: Path = REFS, fetch: Fetch = _get,
              download: Callable[[str, Path], None] = _download, measure: Callable[[Path], tuple[int, int]] = size) -> list[Path]:
    """Copy the pins of the owner's boards (or the one board named `board`) into references/pinterest/<board>/.
    Pins already there are skipped; pins.json keeps each pin's title, description, link and dominant colour."""
    token = _token()
    boards = _pages("/boards", token, fetch)
    if board:
        boards = [b for b in boards if b.get("name", "").casefold() == board.casefold()]
        if not boards:
            raise SystemExit(f"[refs] no board named {board!r}")
    new: list[Path] = []
    for b in boards:
        folder = root / "pinterest" / _folder(b.get("name") or b["id"])
        folder.mkdir(parents=True, exist_ok=True)
        notes, small = [], []
        for pin in _pages(f"/boards/{b['id']}/pins", token, fetch):
            got = media_urls(pin)
            file, wh = None, (0, 0)
            if got:
                urls, ext = got
                dst = folder / f"{pin['id']}{ext}"
                if not dst.exists():
                    _fetch_first(urls, dst, download)
                    new.append(dst)
                file, wh = dst.name, measure(dst)
                if 0 < max(wh) < FULL_SIZE:
                    small.append(f"{dst.name} {wh[0]}x{wh[1]}")
            notes.append({k: pin.get(k) for k in ("id", "title", "description", "link", "dominant_color", "created_at")}
                         | {"file": file, "type": (pin.get("media") or {}).get("media_type"), "width": wh[0], "height": wh[1]})
        (folder / "pins.json").write_text(json.dumps(notes, ensure_ascii=False, indent=1), encoding="utf-8")
        print(f"[refs] {b.get('name')}: {len(notes)} pins -> {shown(folder)}")
        if small:
            print(f"[refs]   only this size on Pinterest (under {FULL_SIZE} px): " + ", ".join(small))
    return new
