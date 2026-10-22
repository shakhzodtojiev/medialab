import subprocess
from pathlib import Path
from src.config import MIXED_DIR

class AudioMixer:
    """Assembles synchronized vocal tracks and mixes them with background music."""

    @staticmethod
    def assemble_vocal_track(
        timed_segments: list[tuple[float, str | Path]],
        total_duration: float,
        output_path: str
    ) -> Path:
        out = Path(output_path)
        out.parent.mkdir(parents=True, exist_ok=True)

        inputs = []
        filter_parts = []
        for i, (delay_sec, path) in enumerate(timed_segments):
            delay_ms = int(delay_sec * 1000)
            inputs.extend(["-i", str(path)])
            filter_parts.append(f"[{i}:a]adelay={delay_ms}|{delay_ms}[a{i}]")

        amix_inputs = "".join(f"[a{i}]" for i in range(len(timed_segments)))
        filter_complex = f"{';'.join(filter_parts)};{amix_inputs}amix=inputs={len(timed_segments)}:normalize=0[voice_out]"

        cmd = [
            "ffmpeg", "-y",
            *inputs,
            "-filter_complex", filter_complex,
            "-map", "[voice_out]",
            "-t", str(total_duration),
            str(out)
        ]
        print(f"[AudioMixer] Assembling vocal track for duration {total_duration}s...")
        subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return out

    @staticmethod
    def mix(
        background_music_path: str | Path,
        vocal_track_path: str | Path,
        output_path: str | Path,
        bg_volume: float = 0.85,
        vocal_volume: float = 1.35
    ) -> Path:
        out = Path(output_path)
        out.parent.mkdir(parents=True, exist_ok=True)

        mix_filter = (
            f"[0:a]volume={bg_volume}[bg];"
            f"[1:a]volume={vocal_volume}[vox];"
            f"[bg][vox]amix=inputs=2:duration=first:dropout_transition=0:weights=1 1[out]"
        )

        cmd = [
            "ffmpeg", "-y",
            "-i", str(background_music_path),
            "-i", str(vocal_track_path),
            "-filter_complex", mix_filter,
            "-map", "[out]",
            "-c:a", "pcm_s16le",
            str(out)
        ]
        print(f"[AudioMixer] Mixing background score and vocals into: {out}")
        subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return out
