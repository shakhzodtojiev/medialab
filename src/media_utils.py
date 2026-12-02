"""Shared media, FFmpeg encoder, subprocess, and cross-platform font utilities."""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
from functools import lru_cache
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple

from PIL import ImageFont

FONT_CANDIDATES: Dict[str, List[str]] = {
    "sans": [
        "/System/Library/Fonts/SFNS.ttf",
        "/System/Library/Fonts/HelveticaNeue.ttc",
        "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
        "/System/Library/Fonts/Supplemental/Arial.ttf",
        "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf",
        "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
        "/usr/share/fonts/TTF/DejaVuSans-Bold.ttf",
        "C:/Windows/Fonts/arialbd.ttf",
        "C:/Windows/Fonts/arial.ttf",
    ],
    "bold": [
        "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
        "/System/Library/Fonts/SFNS.ttf",
        "/System/Library/Fonts/HelveticaNeue.ttc",
        "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
        "/usr/share/fonts/TTF/DejaVuSans-Bold.ttf",
        "C:/Windows/Fonts/arialbd.ttf",
    ],
    "black": [
        "/System/Library/Fonts/Supplemental/Arial Black.ttf",
        "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
        "/System/Library/Fonts/SFNS.ttf",
        "/usr/share/fonts/truetype/noto/NotoSans-ExtraBold.ttf",
        "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
        "/usr/share/fonts/TTF/DejaVuSans-Bold.ttf",
        "C:/Windows/Fonts/ariblk.ttf",
        "C:/Windows/Fonts/arialbd.ttf",
    ],
    "rounded": [
        "/System/Library/Fonts/SFNSRounded.ttf",
        "/System/Library/Fonts/SFNS.ttf",
        "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "C:/Windows/Fonts/arialbd.ttf",
    ],
    "mono": [
        "/System/Library/Fonts/SFNSMono.ttf",
        "/System/Library/Fonts/Menlo.ttc",
        "/System/Library/Fonts/Supplemental/Courier New Bold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationMono-Bold.ttf",
        "/usr/share/fonts/TTF/DejaVuSansMono-Bold.ttf",
        "C:/Windows/Fonts/consolab.ttf",
        "C:/Windows/Fonts/courbd.ttf",
    ],
}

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
    root = Path(root_dir) if root_dir else Path(__file__).resolve().parent.parent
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


def _extra_font_fallbacks(style: str) -> List[str]:
    """Collect cross-platform fallback TrueType fonts (matplotlib, fontconfig, user dirs)."""
    extras: List[str] = []

    try:
        import matplotlib

        mpl_ttf = Path(matplotlib.get_data_path()) / "fonts" / "ttf"
        if style == "mono":
            names = ["DejaVuSansMono-Bold.ttf", "DejaVuSansMono.ttf"]
        elif style in ("bold", "black", "rounded"):
            names = ["DejaVuSans-Bold.ttf", "DejaVuSans.ttf"]
        else:
            names = ["DejaVuSans.ttf", "DejaVuSans-Bold.ttf"]
        for name in names:
            extras.append(str(mpl_ttf / name))
    except Exception:
        pass

    if shutil.which("fc-match"):
        pattern = "monospace:bold" if style == "mono" else "sans:bold"
        try:
            res = subprocess.run(
                ["fc-match", "-f", "%{file}\n", pattern],
                capture_output=True,
                text=True,
                timeout=3,
            )
            matched = (res.stdout or "").strip().splitlines()
            if matched and matched[0]:
                extras.append(matched[0].strip())
        except (OSError, subprocess.TimeoutExpired):
            pass

    return extras


@lru_cache(maxsize=32)
def _resolve_font_path_cached(preferred_str: Optional[str], style: str) -> Optional[str]:
    candidates: List[str] = []
    if preferred_str:
        candidates.append(preferred_str)
    candidates.extend(FONT_CANDIDATES.get(style, FONT_CANDIDATES["bold"]))
    candidates.extend(_extra_font_fallbacks(style))

    for path_str in candidates:
        p = Path(path_str)
        if p.exists():
            return str(p)

    # Last-resort scan of system/user font directories
    font_dirs = [
        Path("/usr/share/fonts"),
        Path("/usr/local/share/fonts"),
        Path.home() / ".local" / "share" / "fonts",
        Path.home() / "Library" / "Fonts",
    ]
    for fdir in font_dirs:
        if not fdir.exists():
            continue
        for ext in ("*.ttf", "*.otf"):
            match = next(fdir.rglob(ext), None)
            if match is not None:
                return str(match)
    return None


def resolve_font_path(
    preferred: Optional[str | Path] = None,
    style: str = "bold",
) -> Optional[str]:
    """Resolve an existing TrueType/OpenType font file across macOS, Linux, and Windows."""
    pref_str = str(preferred) if preferred else None
    return _resolve_font_path_cached(pref_str, style)


@lru_cache(maxsize=64)
def load_truetype_font(
    size: int,
    preferred: Optional[str | Path] = None,
    style: str = "sans",
) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    """Load a sized TrueType font with cross-platform candidates and safe default fallback."""
    px = max(10, int(size))
    candidates: List[str] = []
    if preferred:
        candidates.append(str(preferred))
    resolved = resolve_font_path(preferred=None, style=style)
    if resolved:
        candidates.append(resolved)
    candidates.extend(FONT_CANDIDATES.get(style, FONT_CANDIDATES["sans"]))

    for path_str in candidates:
        p = Path(path_str)
        if p.exists():
            try:
                return ImageFont.truetype(str(p), size=px)
            except Exception:
                continue

    try:
        return ImageFont.load_default(size=px)
    except TypeError:
        return ImageFont.load_default()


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
