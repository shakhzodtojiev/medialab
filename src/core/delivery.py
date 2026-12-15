"""Finished videos also land in ONE folder in Downloads: ~/Downloads/Medialab/ (owner, 2026-12-16).

data/output/ keeps every finished project in its own folder (a film with its cover, YouTube text and Instagram
reel; a Shorts series side by side). After every command that can finish something (`./medialab …`,
`python -m src.films.docfilm …`, `python -m src.films.viral_voice …`) `sync()` copies what is new or changed
into the same place under the delivery folder:

    data/output/<project>/<file>   ->   ~/Downloads/Medialab/<project>/<file>

Only finished media and their texts go (video, cover, description); drafts, pending or rejected renders, temp
files and the tool folders (voice samples, sound audition) stay behind. Nothing in Downloads is ever deleted or
overwritten unless its source changed: a ledger (`.medialab-delivered.json`) remembers what was delivered, so a
file the owner moved or deleted there is not copied back again until a new version of it is made.

    ./medialab deliver                 # copy everything finished now (also runs after every command)
    MEDIALAB_DELIVERY_DIR=<dir>        # another folder; MEDIALAB_DELIVERY=off turns delivery off (tests)
"""

from __future__ import annotations

import json
import os
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUTPUT = ROOT / "data" / "output"
DEFAULT_DIR = Path.home() / "Downloads" / "Medialab"
LEDGER = ".medialab-delivered.json"

MEDIA = {".mp4", ".mov", ".m4v", ".jpg", ".jpeg", ".png", ".txt", ".srt", ".vtt", ".pdf"}
SKIP_DIRS = {"local_voices", "sfx_audition"}  # tool output, not projects
SKIP_MARKS = ("pending", "REJECTED", ".tmp", ".raw", ".part", "draft")


def delivery_dir() -> Path | None:
    if os.environ.get("MEDIALAB_DELIVERY", "").lower() in ("off", "0", "no", "false"):
        return None
    return Path(os.environ.get("MEDIALAB_DELIVERY_DIR") or DEFAULT_DIR).expanduser()


def finished(output: Path = OUTPUT) -> list[Path]:
    """finished files in data/output (relative paths), project folders and loose files alike"""
    if not output.exists():
        return []
    out = []
    for p in sorted(output.rglob("*")):
        rel = p.relative_to(output)
        if not p.is_file() or any(part.startswith(".") for part in rel.parts) or rel.parts[0] in SKIP_DIRS:
            continue
        if p.suffix.lower() in MEDIA and not any(m in p.name for m in SKIP_MARKS):
            out.append(rel)
    return out


def sync(output: Path = OUTPUT, dest: Path | None = None, quiet: bool = False) -> list[Path]:
    """copy new or changed finished files to the delivery folder; returns the delivered paths"""
    dest = dest or delivery_dir()
    if dest is None:
        return []
    files = finished(output)
    if not files:
        return []
    ledger_path = dest / LEDGER
    try:
        ledger = json.loads(ledger_path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        ledger = {}
    done = []
    for rel in files:
        src = output / rel
        st = src.stat()
        stamp = [st.st_size, int(st.st_mtime)]
        if ledger.get(str(rel)) == stamp:
            continue  # delivered already (even if the owner moved it since)
        dst = dest / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        tmp = dst.with_name(f".{dst.name}.part")
        shutil.copy2(src, tmp)
        tmp.replace(dst)
        ledger[str(rel)] = stamp
        done.append(dst)
    if done:
        ledger_path.write_text(json.dumps(ledger, ensure_ascii=False, indent=1), encoding="utf-8")
        if not quiet:
            print(f"[deliver] {len(done)} file(s) -> {dest}")
            for d in done:
                print(f"  {d.relative_to(dest)}")
    return done


def sync_quietly() -> None:
    """the hook after every command: never lets delivery break the command that just finished"""
    try:
        sync()
    except Exception as e:  # noqa: BLE001 - a full disk or a missing Downloads must not fail a render
        print(f"[deliver] skipped: {e}")


if __name__ == "__main__":
    print("\n".join(str(p) for p in sync()) or "[deliver] nothing new")
