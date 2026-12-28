"""
Words drawn in the picture of a dubbed video (name tags, chapter cards), redrawn in Uzbek.

Each entry of the manifest's `labels` is one label of the original: its box in 1920x1080, its first and last frame and the
way it comes in (`motion`, measured frame by frame). Remotion draws the Uzbek one on a transparent canvas (composition
"DubLabel"), VideoBuilder.build_dubbed lays it over the original at exactly those frames.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any, Dict, List, Tuple

from src.remotion import bridge

COMPOSITION = "DubLabel"
ALPHA = ("--codec=prores", "--prores-profile=4444", "--pixel-format=yuva444p10le", "--image-format=png", "--muted", "--concurrency=2")
PROPS = ("kind", "box", "title", "sub", "motion", "items")

Overlay = Tuple[Path, int, int]  # the clip, the first and the last frame it covers


def clip_frames(label: Dict[str, Any]) -> int:
    """Only the moving part is rendered, ffmpeg holds the last frame; the list changes to its end."""
    whole = int(label["last"]) - int(label["first"]) + 1
    return whole if label["kind"] == "list" else min(whole, len(label["motion"]) + 1)


def render_labels(labels: List[Dict[str, Any]], out_dir: str | Path, scale: float = 1.0) -> List[Overlay]:
    """One transparent clip per label; a clip already rendered from the same words is used again."""
    import json

    done: List[Overlay] = []
    for i, label in enumerate(labels):
        props = {k: label[k] for k in PROPS if k in label} | {"frames": clip_frames(label)}
        clip = Path(out_dir) / f"label_{i:02d}.mov"
        note, said = clip.with_suffix(".json"), json.dumps({**props, "scale": scale}, ensure_ascii=False, sort_keys=True)
        if not (clip.exists() and note.exists() and note.read_text(encoding="utf-8") == said):
            bridge.render(COMPOSITION, clip, props=props, scale=scale, extra=ALPHA)
            note.write_text(said, encoding="utf-8")
        done.append((clip, int(label["first"]), int(label["last"])))
    return done


def overlay_chain(overlays: List[Overlay], fps: str, first_input: int, before: str | None = None) -> str:
    """The ffmpeg filter that lays the clips over [0:v] (`before`: a filter for the picture first, e.g. the 4K scale) as [labelled]."""
    parts = [f"[0:v]{before or 'null'}[v0]"]
    for i, (_clip, first, last) in enumerate(overlays):
        out = "labelled" if i == len(overlays) - 1 else f"v{i + 1}"
        parts.append(f"[{first_input + i}:v]setpts='(N+{first}-0.2)/({fps})/TB'[l{i}]")
        parts.append(f"[v{i}][l{i}]overlay=eof_action=repeat:format=auto:enable='between(n,{first},{last})'[{out}]")
    return ";".join(parts)
