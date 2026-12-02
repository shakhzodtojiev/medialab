import subprocess
import sys
import shutil
from pathlib import Path
from src.config import STEMS_DIR
from src.media_utils import run_checked

class VocalSeparator:
    """Separates vocal and background music stems using Meta Demucs AI."""

    @staticmethod
    def _get_binary() -> list[str]:
        venv_bin = Path(sys.executable).parent / "demucs"
        if venv_bin.exists():
            return [str(venv_bin)]
        which_bin = shutil.which("demucs")
        if which_bin:
            return [which_bin]
        return [sys.executable, "-m", "demucs"]

    @classmethod
    def separate(cls, video_or_audio_path: str | Path, output_dir: str | Path = None) -> tuple[Path, Path]:
        out_path = Path(output_dir) if output_dir else STEMS_DIR
        out_path.mkdir(parents=True, exist_ok=True)

        cmd = [
            *cls._get_binary(),
            "--two-stems=vocals",
            "-n", "htdemucs",
            "-o", str(out_path / "demucs_temp"),
            str(video_or_audio_path)
        ]
        print(f"[VocalSeparator] Running Demucs on: {video_or_audio_path}")
        run_checked(cmd, label="VocalSeparator.separate")

        input_stem = Path(video_or_audio_path).stem
        demucs_res = out_path / "demucs_temp" / "htdemucs" / input_stem
        no_vocals = demucs_res / "no_vocals.wav"
        vocals = demucs_res / "vocals.wav"

        final_no_vocals = out_path / "no_vocals.wav"
        final_vocals = out_path / "vocals.wav"

        no_vocals.replace(final_no_vocals)
        vocals.replace(final_vocals)
        shutil.rmtree(out_path / "demucs_temp", ignore_errors=True)
        print(f"[VocalSeparator] Clean Instrumental: {final_no_vocals}")
        print(f"[VocalSeparator] Isolated Vocals: {final_vocals}")
        return final_no_vocals, final_vocals

    @staticmethod
    def extract_reference_clip(vocals_path: str | Path, start_sec: float, duration_sec: float, output_path: str | Path) -> Path:
        out = Path(output_path)
        out.parent.mkdir(parents=True, exist_ok=True)
        cmd = [
            "ffmpeg", "-y",
            "-i", str(vocals_path),
            "-ss", str(start_sec),
            "-t", str(duration_sec),
            "-ar", "24000",
            "-ac", "1",
            str(out)
        ]
        run_checked(cmd, label="VocalSeparator.extract_reference_clip")
        print(f"[VocalSeparator] Reference speaker clip extracted to: {out}")
        return out
