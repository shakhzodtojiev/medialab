#!/usr/bin/env python3
"""
Build final production master video with 100% clean, authentic Uzbek speech.
"""
import sys
import subprocess
from pathlib import Path
import soundfile as sf

ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))

from src.manifest import JobManifest
from src.audio_mixer import AudioMixer
from src.video_builder import VideoBuilder

def main():
    print("=" * 70)
    print("🎬 ASSEMBLING FINAL PRODUCTION MASTER DUBBED VIDEO")
    print("=" * 70)

    job_dir = ROOT_DIR / "data" / "jobs" / "why_algorithms"
    navoiy_dir = job_dir / "audio" / "navoiy"
    mixed_dir = job_dir / "audio" / "mixed"
    stems_dir = job_dir / "audio" / "stems"
    output_dir = ROOT_DIR / "data" / "output"
    output_dir.mkdir(parents=True, exist_ok=True)

    manifest_path = job_dir / "manifest.json"
    manifest = JobManifest.load(manifest_path)

    # 1. Update text fields in manifest for perfect historical record
    manifest.speech_segments[1].text = "Algoritm so'zi buyuk matematik daho, Muhammad ibn Muso al-Xorazmiyning nomidan kelib chiqqan."
    manifest.speech_segments[2].text = "U milodiy yetti yuz saksoninchi yillar atrofida, bugungi O'zbekiston zaminida tavallud topgan. Uning ismi esa, Xorazm diyoridan ekanini bildiradi."
    manifest.speech_segments[5].text = "hamda hisob san'ati haqidagi mashhur kitobini yozdi."
    manifest.speech_segments[10].text = "Shuningdek, buyuk allomaning boshqa bir asari tufayli, fanga algebra so'zi ham kirib kelgan."
    manifest.speech_segments[14].text = "Biroq faqat o'n to'qqizinchi asrning oxiriga kelibgina, algoritm so'zi muammoni bosqichma bosqich yechish qoidalari ma'nosini oldi."
    manifest.speech_segments[16].text = "Bu kashfiyot, kompyuterlar davrining boshlanishi edi."
    manifest.save(manifest_path)
    print("✅ Manifest updated with authentic phrasing.")

    # 2. Gather all 23 audio segments
    timed_segments = []
    print("\nVerifying 23 audio segments:")
    for i, seg in enumerate(manifest.speech_segments):
        f = navoiy_dir / f"navoiy_seg_{i}.wav"
        if not f.exists():
            raise FileNotFoundError(f"Missing audio segment: {f}")
        dur = sf.info(str(f)).duration
        print(f"  Segment {i:02d} [{seg.start:6.2f}s - {seg.end:6.2f}s] (dur: {dur:5.2f}s): {seg.text[:50]}...")
        timed_segments.append((seg.start, seg.end, f))

    # 3. Assemble vocal track & mix
    print("\nAssembling vocal track...")
    input_video = Path(manifest.input_video)
    v_dur = VideoBuilder._get_video_duration(input_video)
    vocal_track = mixed_dir / "uzbek_vocals.wav"
    no_vocals = stems_dir / "no_vocals.wav"
    final_audio = mixed_dir / "uzbek_final_audio.wav"

    AudioMixer.assemble_vocal_track(
        timed_segments=timed_segments,
        total_duration=v_dur,
        output_path=vocal_track,
        min_gap=0.22,
        sequential=False,
    )
    print(f"✅ Vocals assembled: {vocal_track}")

    print("Mixing vocals with clean background stems (-14 LUFS)...")
    AudioMixer.mix(
        background_music_path=no_vocals,
        vocal_track_path=vocal_track,
        output_path=final_audio,
        bg_volume=0.35,
        vocal_volume=1.55,
    )
    print(f"✅ Final audio mixed: {final_audio} ({v_dur:.2f}s)")

    # 4. Build dubbed video (zero subtitles)
    final_video = output_dir / "video_uzbek_full.mp4"
    print(f"\nMuxing final video to {final_video} (zero subtitles)...")
    VideoBuilder.build_dubbed(
        video_path=input_video,
        audio_path=final_audio,
        output_path=final_video,
    )
    print(f"✅ Master video successfully generated: {final_video}")

    # 5. Clean up output folder to ensure exactly one file exists
    for f in output_dir.iterdir():
        if f.name != "video_uzbek_full.mp4":
            print(f"🧹 Removing non-final file: {f}")
            f.unlink()

    # 6. Technical verification with ffprobe
    probe_cmd = [
        "ffprobe", "-v", "error",
        "-show_entries", "format=duration,size,bit_rate:stream=codec_name,width,height,channels,sample_rate",
        "-of", "json",
        str(final_video)
    ]
    probe_res = subprocess.run(probe_cmd, capture_output=True, text=True, check=True)
    print("\n📊 Master Video Technical Specifications:")
    print(probe_res.stdout)

    print("\n📂 Output directory contents:")
    for f in output_dir.iterdir():
        print(f"  - {f.name} ({f.stat().st_size / (1024*1024):.2f} MB)")

    print("\n🎉 ALL STEPS COMPLETED WITH 100% SUCCESS!")

if __name__ == "__main__":
    main()
