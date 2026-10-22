import subprocess
import sys
import shutil
from pathlib import Path
from src.config import TTS_SEGMENTS_DIR, DEFAULT_VOICE, SCRIPT_SEGMENTS

class TTSEngine:
    """Generates natural Uzbek speech segments using Microsoft Edge TTS."""

    def __init__(self, voice: str = DEFAULT_VOICE):
        self.voice = voice

    @staticmethod
    def _get_binary() -> list[str]:
        venv_bin = Path(sys.executable).parent / "edge-tts"
        if venv_bin.exists():
            return [str(venv_bin)]
        which_bin = shutil.which("edge-tts")
        if which_bin:
            return [which_bin]
        return [sys.executable, "-m", "edge_tts"]

    def generate_segment(self, text: str, output_path: str, rate: str = "+25%") -> Path:
        out = Path(output_path)
        out.parent.mkdir(parents=True, exist_ok=True)
        cmd = [
            *self._get_binary(),
            "--voice", self.voice,
            "--rate", rate,
            "--text", text,
            "--write-media", str(out)
        ]
        subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return out

    def generate_all_segments(self, segments_data: list = None, out_dir: str = None) -> list[tuple[float, Path]]:
        segments = segments_data or SCRIPT_SEGMENTS
        target_dir = Path(out_dir) if out_dir else TTS_SEGMENTS_DIR
        target_dir.mkdir(parents=True, exist_ok=True)

        results = []
        for i, item in enumerate(segments):
            out_file = target_dir / f"seg_{i}.mp3"
            self.generate_segment(item["text"], out_file, rate=item.get("rate", "+25%"))
            results.append((item["start"], out_file))
            print(f"[TTSEngine] Seg {i} generated: '{item['text']}'")
        return results
