"""Slow motion from ordinary footage: a short moment is stretched with pictures drawn between the filmed ones.

`footage` with `rate` melts one filmed picture into the next. That reads as smooth down to about half speed; slower, a moving
thing shows twice. For such a moment make a clip of its own: ffmpeg follows what moved between two pictures and puts it at
the places in between. What was filmed stays as it was.

    uv run python -m src.media.slow_motion <clip.mp4> <from> <to> <seconds> [name]

writes `<name>.mp4` (default `<clip>_<from>.mp4`) beside the clip, `seconds` long, without sound; in shots.json it plays at
rate 1. `to` may be the last picture before a cut or a change of lens: nothing after it is used. Give it half a second more
than the scene lasts, for the dissolve. Look at every picture of it before it goes into a video: something fast or blurred
can bend, and then `rate` is the better one.
"""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

from src.media.video_analyzer import VideoAnalyzer

FPS = 30
AHEAD = 4        # copies of the last picture: the filter looks this far ahead and would drop the end otherwise
BETWEEN = f"minterpolate=fps={FPS}:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:me=epzs:vsbmc=1:scd=none"


def slow(clip: Path, start: float, end: float, seconds: float, name: str = "") -> Path:
    """The pictures of `clip` from `start` to `end`, spread over `seconds`."""
    times = VideoAnalyzer.frame_times(clip)
    if end > (long := times[-1] + 1 / FPS):
        raise SystemExit(f"[slow] {clip.name}: only {long:.2f} s long, {end:.2f} s asked for")
    part = [t for t in times if start - 0.5 / FPS <= t <= end + 0.002]
    if len(part) < 3:
        raise SystemExit(f"[slow] {clip.name}: {len(part)} pictures between {start} and {end} s, too few to slow down")
    out = clip.with_name(f"{name or f'{clip.stem}_{start:g}'}.mp4")
    tmp = out.with_name(out.stem + ".part.mp4")
    many = seconds / (part[-1] - part[0])
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{max(0.0, part[0] - 0.004):.4f}", "-i", str(clip), "-map", "0:v:0", "-vf",
                    f"trim=end_frame={len(part)},tpad=stop={AHEAD}:stop_mode=clone,setpts=(PTS-STARTPTS)*{many:.6f},{BETWEEN}",
                    "-frames:v", str(round(seconds * FPS)), "-c:v", "libx264", "-preset", "medium", "-crf", "12", "-pix_fmt", "yuv420p", "-g", str(FPS),
                    "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv", "-movflags", "+faststart", str(tmp)], check=True)
    tmp.replace(out)
    return out


if __name__ == "__main__":
    if len(sys.argv) not in (5, 6):
        sys.exit(__doc__)
    print(slow(Path(sys.argv[1]), *map(float, sys.argv[2:5]), *sys.argv[5:]))
