#!/usr/bin/env python3
"""
Status Reporter & System Health Auditor for medialab.
Displays hardware/encoder capabilities, model weights, voice profiles, active jobs, and outputs.
"""

from __future__ import annotations

import json
import shutil
from pathlib import Path

import torch

from src.core.config import OUTPUT_DIR, shown
from src.core.media_utils import detect_h264_encoder, resolve_realesrgan_binary

ROOT_DIR = Path(__file__).resolve().parents[2]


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
        jobs_dir = ROOT_DIR / "data" / "jobs"
        print("\n📁 Active Localization Jobs:")
        if jobs_dir.exists():
            jobs = [d for d in jobs_dir.iterdir() if d.is_dir() and not d.name.startswith(".")]
            if jobs:
                for j in jobs:
                    m_file = j / "manifest.json"
                    sb_file = j / "storyboard.json"
                    seg_count = 0
                    if sb_file.exists():
                        try:
                            with open(sb_file, encoding="utf-8") as f:
                                sb = json.load(f)
                            seg_count = len(sb.get("scenes", []))
                        except Exception:
                            pass
                    elif m_file.exists():
                        try:
                            with open(m_file, encoding="utf-8") as f:
                                m = json.load(f)
                            seg_count = len(m.get("speech_segments", []))
                        except Exception:
                            pass
                    stems_ready = (j / "audio" / "stems" / "no_vocals.wav").exists()
                    navoiy_audios = list((j / "audio" / "navoiy").glob("*.wav")) if (j / "audio" / "navoiy").exists() else []
                    print(f"  • Job '{j.name}':")
                    if sb_file.exists():
                        print(f"    - Storyboard: ✅ Found ({seg_count} animated scenes)")
                    else:
                        print(f"    - Manifest:   {'✅ Found (' + str(seg_count) + ' segments)' if m_file.exists() else '❌ Missing'}")
                        print(f"    - Stems:      {'✅ Isolated' if stems_ready else '⏳ Not separated'}")
                    print(f"    - Audios:     {'✅ ' + str(len(navoiy_audios)) + ' synthesized segments' if navoiy_audios else '⏳ Pending'}")
            else:
                print("  (No jobs in data/jobs/ yet)")
        else:
            print("  (Jobs directory empty)")

        # 5. Output Video
        out_master = OUTPUT_DIR / "video.mp4"
        out_thumb = OUTPUT_DIR / "thumbnail.jpg"
        print(f"\n🎬 Final Outputs ({shown(OUTPUT_DIR)}/):")
        if out_master.exists():
            mb = out_master.stat().st_size / (1024 * 1024)
            print(f"  • Master Video:    ✅ video.mp4 ({mb:.1f} MB)")
        else:
            print("  • Master Video:    ⏳ Not rendered yet")

        if out_thumb.exists():
            print("  • Master Thumbnail:✅ thumbnail.jpg")
        else:
            print("  • Master Thumbnail:⏳ Not generated yet")

        print("=" * 68 + "\n")
