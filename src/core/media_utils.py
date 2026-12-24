"""Shared media, FFmpeg encoder and subprocess utilities."""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
from functools import lru_cache
from pathlib import Path
from typing import List, Optional, Sequence, Tuple

# Every AAC encode of the project starts with these. FFmpeg's own encoder has temporal noise shaping on by default, which
# put a click 2.3 dB over full scale into a film mixed to -1 dB (2026-12-24); without it the peak stays at -0.8 dB.
AAC = ["-c:a", "aac", "-aac_tns", "0"]

_MACHO_MAGICS = (
    b"\xcf\xfa\xed\xfe",
    b"\xfe\xed\xfa\xcf",
    b"\xca\xfe\xba\xbe",
    b"\xbe\xba\xfe\xca",
    b"\xce\xfa\xed\xfe",
)


def run_checked(
    cmd: Sequence[str | Path],
    *,
    cwd: Optional[str | Path] = None,
    label: str = "Subprocess",
) -> subprocess.CompletedProcess[str]:
    """Run a subprocess capturing output and surfacing stderr clearly on failure."""
    str_cmd = [str(c) for c in cmd]
    try:
        res = subprocess.run(
            str_cmd,
            cwd=str(cwd) if cwd else None,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
    except FileNotFoundError as exc:
        raise FileNotFoundError(
            f"[{label}] Executable not found: {str_cmd[0]!r}"
        ) from exc

    if res.returncode != 0:
        detail = (res.stderr or res.stdout or "").strip()
        if len(detail) > 1500:
            detail = "...\n" + detail[-1500:]
        cmd_preview = " ".join(str_cmd[:8]) + (" ..." if len(str_cmd) > 8 else "")
        raise RuntimeError(
            f"[{label}] Command failed (exit {res.returncode}): {cmd_preview}\n{detail}"
        )
    return res


def _probe_h264_encoder(encoder: str) -> bool:
    """Verify an FFmpeg H.264 encoder can actually initialize on current hardware."""
    try:
        probe = subprocess.run(
            [
                "ffmpeg",
                "-v",
                "error",
                "-f",
                "lavfi",
                "-i",
                "color=c=black:s=64x64:d=0.04",
                "-frames:v",
                "1",
                "-c:v",
                encoder,
                "-f",
                "null",
                "-",
            ],
            capture_output=True,
            text=True,
            timeout=8,
        )
        return probe.returncode == 0
    except (OSError, subprocess.TimeoutExpired):
        return False


@lru_cache(maxsize=1)
def detect_h264_encoder() -> Tuple[str, List[str]]:
    """Detect best verified H.264 encoder (VideoToolbox -> NVENC -> libx264)."""
    if shutil.which("ffmpeg"):
        try:
            res = subprocess.run(
                ["ffmpeg", "-hide_banner", "-encoders"],
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=8,
            )
            encoders = res.stdout or ""
            if (
                sys.platform == "darwin"
                and "h264_videotoolbox" in encoders
                and _probe_h264_encoder("h264_videotoolbox")
            ):
                return "h264_videotoolbox", ["-pix_fmt", "yuv420p", "-profile:v", "high"]
            if "h264_nvenc" in encoders and _probe_h264_encoder("h264_nvenc"):
                return "h264_nvenc", ["-pix_fmt", "yuv420p", "-preset", "p4"]
        except (OSError, subprocess.TimeoutExpired):
            pass
    return "libx264", ["-pix_fmt", "yuv420p", "-preset", "medium"]


def build_h264_encode_args(
    bitrate: str = "20000k",
    *,
    is_4k: bool = False,
) -> List[str]:
    """Build portable H.264 video encoder CLI args with hardware fallback."""
    encoder, enc_flags = detect_h264_encoder()
    args = ["-c:v", encoder, *enc_flags, "-b:v", str(bitrate)]
    if encoder == "h264_videotoolbox" and is_4k:
        args.extend(["-level:v", "5.1"])
    return args


def _is_compatible_executable(path: Path) -> bool:
    """Check whether a binary matches the current host OS executable format."""
    if not path.is_file():
        return False
    if sys.platform != "win32" and not os.access(path, os.X_OK):
        return False
    try:
        with open(path, "rb") as f:
            magic = f.read(4)
    except OSError:
        return False
    if magic.startswith(b"#!"):
        return True
    if sys.platform == "darwin":
        return magic in _MACHO_MAGICS
    if sys.platform.startswith("linux"):
        return magic == b"\x7fELF"
    if sys.platform == "win32":
        return magic[:2] == b"MZ"
    return True


def resolve_realesrgan_binary(root_dir: Optional[str | Path] = None) -> Tuple[Path, Path]:
    """Locate a host-compatible realesrgan-ncnn-vulkan executable and its models directory."""
    root = Path(root_dir) if root_dir else Path(__file__).resolve().parents[2]
    local_dir = root / "pretrained_models" / "realesrgan"
    exe_names = (
        ["realesrgan-ncnn-vulkan.exe"]
        if sys.platform == "win32"
        else [f"realesrgan-ncnn-vulkan-{sys.platform}", "realesrgan-ncnn-vulkan"]
    )

    candidates: List[Path] = []
    env_bin = os.environ.get("MEDIALAB_REALESRGAN_BIN")
    if env_bin:
        candidates.append(Path(env_bin))
    for name in exe_names:
        found = shutil.which(name)
        if found:
            candidates.append(Path(found))
    for name in exe_names:
        candidates.append(local_dir / name)

    incompatible_notes: List[str] = []
    for cand in candidates:
        if not cand.exists():
            continue
        if _is_compatible_executable(cand):
            models_dir = (
                cand.parent / "models"
                if (cand.parent / "models").exists()
                else (local_dir / "models")
            )
            return cand, models_dir
        incompatible_notes.append(f"{cand} (incompatible with platform {sys.platform!r})")

    detail = (
        f" Incompatible candidates skipped: {', '.join(incompatible_notes)}."
        if incompatible_notes
        else ""
    )
    raise FileNotFoundError(
        f"No compatible Real-ESRGAN binary found for {sys.platform!r} under {local_dir} or PATH.{detail} "
        "Install realesrgan-ncnn-vulkan for your OS or set MEDIALAB_REALESRGAN_BIN."
    )


def release_torch_memory() -> None:
    """Collect Python garbage and flush PyTorch GPU/MPS allocator caches if loaded."""
    import gc

    gc.collect()
    torch_mod = sys.modules.get("torch")
    if torch_mod is None:
        return
    if hasattr(torch_mod, "cuda") and torch_mod.cuda.is_available():
        torch_mod.cuda.empty_cache()
    if hasattr(torch_mod, "mps") and torch_mod.backends.mps.is_available():
        torch_mod.mps.empty_cache()
