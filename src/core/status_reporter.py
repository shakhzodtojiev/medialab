#!/usr/bin/env python3
"""
Status Reporter & System Health Auditor for medialab.
Displays hardware/encoder capabilities, model weights, voice profiles, jobs, and each project's finished videos.
"""

from __future__ import annotations

import json
import shutil
from pathlib import Path

import torch

from src.core.config import OUTPUT_DIR, shown
from src.core.media_utils import detect_h264_encoder, resolve_realesrgan_binary
from src.core.projects import INPUT, SHORTS, load_projects

ROOT_DIR = Path(__file__).resolve().parents[2]
SPECS = {"shots.json": "YouTube video", "manifest.json": "dubbing", "storyboard.json": "MedKit film"}


def jobs(folder: Path) -> list[tuple[str, str, str, str]]:
    """(name, kind, project, title) of every job folder: the one spec file in it says what it makes."""
    found = []
    for spec in sorted(f for f in Path(folder).glob("*/*.json") if f.name in SPECS):
        d = json.loads(spec.read_text(encoding="utf-8"))
        kind = "Short" if d.get("format") == "short" else SPECS[spec.name]
        found.append((spec.parent.name, kind, d.get("project", ""), d.get("title", "")))
    return found


def finished_videos(output: Path = OUTPUT_DIR) -> dict[str, tuple[int, int]]:
    """project -> (films, Shorts) in its Downloads folder."""
    return {name: (sum(f.parent.name not in (SHORTS, INPUT) for f in p.folder(output).glob("*/*.mp4")),
                   len(list((p.folder(output) / SHORTS).glob("*/*.mp4")))) for name, p in load_projects().items()}


class StatusReporter:
    """Audits system setup, pretrained models, jobs, and output videos."""

    @staticmethod
    def report() -> None:
        print("\n" + "=" * 68)
        print("🎬 medialab SYSTEM STATUS & HEALTH REPORT")
        print("=" * 68)

        # 1. Hardware & Acceleration
        device = "mps" if torch.backends.mps.is_available() else ("cuda" if torch.cuda.is_available() else "cpu")
        print(f"• Compute Hardware:    Apple Silicon MPS ({device.upper()})" if device == "mps" else f"• Compute Hardware:    {device.upper()}")
        print(f"• PyTorch Version:     {torch.__version__}")
        encoder, _ = detect_h264_encoder()
        ffmpeg_ok = bool(shutil.which("ffmpeg"))
        print(f"• FFmpeg & Encoder:    {'✅ ' + encoder if ffmpeg_ok else '❌ ffmpeg not found in PATH'}")

        # 2. Pretrained Models
        cosy_dir = ROOT_DIR / "pretrained_models" / "CosyVoice2-0.5B"
        navoiy_pt = ROOT_DIR / "pretrained_models" / "navoiy-tts" / "emotion_600h_joint.pt"

        cosy_ready = cosy_dir.exists() and (cosy_dir / "flow.pt").exists() and (cosy_dir / "hift.pt").exists()
        navoiy_ready = navoiy_pt.exists() and navoiy_pt.stat().st_size > 1_000_000_000
        try:
            resolve_realesrgan_binary(ROOT_DIR)
            realesr_ready = True
        except FileNotFoundError:
            realesr_ready = False

        lama_ready = False
        try:
            from huggingface_hub import hf_hub_download

            from src.core.model_settings import model_for

            inpaint = model_for("inpaint")
            repo, _, fname = inpaint.partition(":")
            lama_path = Path(inpaint) if Path(inpaint).exists() else Path(
                hf_hub_download(repo_id=repo, filename=fname or "lama.pt", local_files_only=True)
            )
            lama_ready = lama_path.exists()
        except Exception:
            lama_ready = False

        print("\n📦 Neural Models:")
        print(f"• CosyVoice2 0.5B:     {'✅ Ready' if cosy_ready else '❌ Missing (run scripts/download_models.py)'}")
        if navoiy_ready:
            print(f"• Navoiy-TTS 600h:     ✅ Ready ({navoiy_pt.stat().st_size / 1e9:.2f} GB studio model)")
        else:
            print("• Navoiy-TTS 600h:     ❌ Missing")
        print(f"• Big-LaMa Inpaint:    {'✅ Cached (Offline Ready)' if lama_ready else '⏳ Not cached yet (run scripts/download_models.py)'}")
        try:
            from src.voice.tts.registry import describe_active

            info = describe_active()
            voice = f" / voice {info['voice']} / model {info['model']}" if info.get("kind") == "cloud" else ""
            print(f"• Active TTS engine:   🎙️ {info['engine']} [{info['kind']}]{voice}  (change: medialab models use <engine>)")
        except Exception as e:
            print(f"• Active TTS engine:   ⚠️ {e}")
        print(f"• Real-ESRGAN 4K AI:   {'✅ Ready (Vulkan FP16)' if realesr_ready else '❌ Missing'}")

        # 3. Voice Profiles
        voices_file = ROOT_DIR / "data" / "voices" / "voices.json"
        print("\n🎙️ Studio Voice Profiles:")
        if voices_file.exists():
            with open(voices_file, encoding="utf-8") as f:
                v_data = json.load(f)
            speakers = v_data.get("speakers", {})
            def_spk = v_data.get("default_speaker", "")
            for s_id, s_info in speakers.items():
                is_def = " (Default)" if s_id == def_spk else ""
                dur = s_info.get("duration", 0.0)
                print(f"  - [{s_id}] {s_info.get('name')}{is_def} — {dur:.1f}s sample ({s_info.get('default_emotion')})")
        else:
            print("  ❌ No voice registry found.")

        # 4. Jobs in data/jobs/
        print("\n📁 Jobs (data/jobs/):")
        for name, kind, project, title in jobs(ROOT_DIR / "data" / "jobs"):
            print(f"  • {name} [{kind}] {project or 'no project'}: {title or 'no title'}")

        # 5. Finished videos
        print(f"\n🎬 Finished videos ({shown(OUTPUT_DIR)}/):")
        for name, (films, shorts) in finished_videos().items():
            print(f"  • {name}: {films} film(s), {shorts} Short(s)")

        print("=" * 68 + "\n")
