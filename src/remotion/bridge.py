"""
Remotion bridge: stage files into `studio/public/`, render stills (one or many with a single
bundle) and videos, and encode stills as JPEG covers. Every call runs inside `studio/`.
"""

from __future__ import annotations

import hashlib
import json
import shutil
import subprocess
import tempfile
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Sequence

from PIL import Image

ROOT_DIR = Path(__file__).resolve().parents[2]
STUDIO_DIR = ROOT_DIR / "studio"
PUBLIC_DIR = STUDIO_DIR / "public"
ENTRY = "src/index.ts"
STAGE_DIR = PUBLIC_DIR / "jobs" / "_stage"  # git-ignored; emptied after each render
TIMEOUT_MS = 60000


def stage(path: str | Path, slot: str = "misc") -> str:
    """Copy a file into studio/public/jobs/_stage/<slot>/ and return its staticFile() path."""
    src = Path(path).resolve()
    if not src.is_file():
        raise FileNotFoundError(src)
    digest = hashlib.sha1(f"{src}:{src.stat().st_mtime_ns}".encode()).hexdigest()[:10]
    dst = STAGE_DIR / slot / f"{digest}{src.suffix.lower()}"
    dst.parent.mkdir(parents=True, exist_ok=True)
    if not dst.exists():
        shutil.copy2(src, dst)
    return dst.relative_to(PUBLIC_DIR).as_posix()


def unstage(slot: Optional[str] = None) -> None:
    """Remove staged files (one slot, or all)."""
    target = STAGE_DIR / slot if slot else STAGE_DIR
    shutil.rmtree(target, ignore_errors=True)


def _run(cmd: Sequence[str], label: str) -> None:
    print(f"[Remotion] {label}: " + " ".join(cmd[:4]) + (" …" if len(cmd) > 4 else ""))
    subprocess.run(list(cmd), cwd=STUDIO_DIR, check=True)


def still(composition: str, output: str | Path, props: Optional[Dict[str, Any]] = None, frame: int = 0,
          scale: float = 1.0, image_format: str = "png") -> Path:
    """Render one still of a composition (props go through calculateMetadata)."""
    out = Path(output).resolve()
    out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8") as fh:
        json.dump(props or {}, fh, ensure_ascii=False)
        props_file = fh.name
    try:
        _run(["npx", "remotion", "still", ENTRY, composition, str(out), f"--frame={frame}", f"--scale={scale}",
              f"--props={props_file}", f"--image-format={image_format}", f"--timeout={TIMEOUT_MS}"], f"still {composition}")
    finally:
        Path(props_file).unlink(missing_ok=True)
    return out


def stills(jobs: Iterable[Dict[str, Any]]) -> List[Path]:
    """Render many stills with one bundle and one browser (studio/scripts/render-stills.mjs).

    Each job: {"composition", "output", "props"?, "frame"?, "scale"?, "imageFormat"?}."""
    items = []
    for j in jobs:
        out = Path(j["output"]).resolve()
        out.parent.mkdir(parents=True, exist_ok=True)
        items.append({**j, "output": str(out)})
    if not items:
        return []
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8") as fh:
        json.dump(items, fh, ensure_ascii=False)
        jobs_file = fh.name
    try:
        _run(["node", "scripts/render-stills.mjs", jobs_file], f"{len(items)} stills")
    finally:
        Path(jobs_file).unlink(missing_ok=True)
    return [Path(i["output"]) for i in items]


def render(composition: str, output: str | Path, props: Optional[Dict[str, Any]] = None,
           scale: float = 1.0, extra: Sequence[str] = ()) -> Path:
    """Render a video composition to MP4."""
    out = Path(output).resolve()
    out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8") as fh:
        json.dump(props or {}, fh, ensure_ascii=False)
        props_file = fh.name
    try:
        _run(["npx", "remotion", "render", ENTRY, composition, str(out), f"--props={props_file}", f"--scale={scale}",
              f"--timeout={TIMEOUT_MS}", *extra], f"render {composition}")
    finally:
        Path(props_file).unlink(missing_ok=True)
    return out


def to_jpeg(png: str | Path, jpg: str | Path, quality: int = 92, max_bytes: Optional[int] = None,
            remove_png: bool = True) -> Path:
    """Encode a rendered still as JPEG, lowering quality until it fits `max_bytes` (e.g. YouTube's 2 MB)."""
    src, out = Path(png), Path(jpg)
    out.parent.mkdir(parents=True, exist_ok=True)
    with Image.open(src) as im:
        rgb = im.convert("RGB")
    q = quality
    while True:
        rgb.save(out, quality=q, optimize=True, subsampling=0)
        if max_bytes is None or out.stat().st_size <= max_bytes or q <= 70:
            break
        q -= 4
    if remove_png and src.resolve() != out.resolve():
        src.unlink(missing_ok=True)
    return out
