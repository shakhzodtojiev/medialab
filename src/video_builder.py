import subprocess
from pathlib import Path
from src.config import CARD_OVERLAY_X, CARD_OVERLAY_Y, SUBTITLE_CARDS_DATA

class VideoBuilder:
    """Builds final high-bitrate video with Apple Silicon hardware acceleration."""

    @staticmethod
    def build_dubbed(video_path: str | Path, audio_path: str | Path, output_path: str | Path) -> Path:
        out = Path(output_path)
        out.parent.mkdir(parents=True, exist_ok=True)

        cmd = [
            "ffmpeg", "-y",
            "-i", str(video_path),
            "-i", str(audio_path),
            "-map", "0:v:0",
            "-map", "1:a:0",
            "-c:v", "copy",
            "-c:a", "aac",
            "-b:a", "192k",
            "-shortest",
            str(out)
        ]
        print(f"[VideoBuilder] Rendering dubbed video to: {out}")
        subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return out

    @staticmethod
    def build_full(
        video_path: str | Path,
        audio_path: str | Path,
        cards_dir: str | Path,
        output_path: str | Path,
        cards_timing: list = None,
        video_bitrate: str = "9000k"
    ) -> Path:
        out = Path(output_path)
        out.parent.mkdir(parents=True, exist_ok=True)

        cards = cards_timing or SUBTITLE_CARDS_DATA
        c_dir = Path(cards_dir)

        inputs = ["-i", str(video_path), "-i", str(audio_path)]
        filter_chains = []
        prev_v = "0:v"

        for idx, item in enumerate(cards, start=2):
            start, end = item[0], item[1]
            card_filename = f"card_{idx - 2}.png"
            card_path = c_dir / card_filename
            inputs.extend(["-i", str(card_path)])

            next_v = f"v{idx}" if idx < len(cards) + 1 else "vout"
            filter_chains.append(
                f"[{prev_v}][{idx}:v]overlay={CARD_OVERLAY_X}:{CARD_OVERLAY_Y}:enable='between(t,{start},{end})'[{next_v}]"
            )
            prev_v = next_v

        filter_complex = ";".join(filter_chains)

        cmd = [
            "ffmpeg", "-y",
            *inputs,
            "-filter_complex", filter_complex,
            "-map", f"[{prev_v}]",
            "-map", "1:a:0",
            "-c:v", "h264_videotoolbox",
            "-b:v", video_bitrate,
            "-c:a", "aac",
            "-b:a", "192k",
            "-shortest",
            str(out)
        ]
        print(f"[VideoBuilder] Rendering full video with subtitles to: {out}")
        subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return out
