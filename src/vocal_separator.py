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
        from src.model_settings import model_for

        out_path = Path(output_dir) if output_dir else STEMS_DIR
        out_path.mkdir(parents=True, exist_ok=True)
        model_name = model_for("separator")  # slot "separator" (default: htdemucs)

        cmd = [
            *cls._get_binary(),
            "--two-stems=vocals",
            "-n", model_name,
            "-o", str(out_path / "demucs_temp"),
            str(video_or_audio_path)
        ]
        print(f"[VocalSeparator] Running Demucs on: {video_or_audio_path}")
        run_checked(cmd, label="VocalSeparator.separate")

        input_stem = Path(video_or_audio_path).stem
        model_out_dir = out_path / "demucs_temp" / model_name
        demucs_res = model_out_dir / input_stem
        if not demucs_res.exists() and model_out_dir.exists():
            subdirs = [d for d in model_out_dir.iterdir() if d.is_dir()]
            if len(subdirs) == 1:
                demucs_res = subdirs[0]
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
        import soundfile as sf

        out = Path(output_path)
        out.parent.mkdir(parents=True, exist_ok=True)
        eff_start = max(0.0, float(start_sec))
        eff_dur = max(0.5, float(duration_sec))
        try:
            total_dur = sf.info(str(vocals_path)).duration
            if total_dur > 0 and eff_start >= total_dur:
                eff_start = max(0.0, total_dur - min(eff_dur, total_dur))
        except Exception:
            pass
        cmd = [
            "ffmpeg", "-y",
            "-i", str(vocals_path),
            "-ss", str(eff_start),
            "-t", str(eff_dur),
            "-ar", "24000",
            "-ac", "1",
            str(out)
        ]
        run_checked(cmd, label="VocalSeparator.extract_reference_clip")
        print(f"[VocalSeparator] Reference speaker clip extracted to: {out}")
        return out
