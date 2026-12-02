"""
Remotion Studio Bridge for Medialab.
Connects Navoiy-TTS Uzbek speech synthesis, Whisper word-level alignment + QC,
procedural SFX + ambient scoring, and AudioMixer (-14 LUFS) directly to
Remotion's React/SVG/Spring motion graphics renderer.
"""

from __future__ import annotations

import gc
import json
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import soundfile as sf

from src.animation.audio_score import AmbientScoreGenerator
from src.animation.engine import AnimationProject
from src.animation.sfx import SFXCue, SFXGenerator
from src.animation.sfx_choreography import choreograph_timeline_sfx
from src.animation.word_aligner import WordAligner, WordTiming
from src.audio_mixer import AudioMixer
from src.config import OUTPUT_DIR, ROOT_DIR
from src.speaker_manager import SpeakerManager
from src.uzbek_normalizer import UzbekNormalizer
from src.video_builder import VideoBuilder

STUDIO_DIR = ROOT_DIR / "studio"
CHROME_MAC_PATH = Path("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")


class RemotionStudioBridge:
    """Orchestrates Uzbek TTS + Whisper alignment + SFX mastering + Remotion render."""

    QC_SEEDS = [1986, 2024, 42, 100, 777, 314, 555]

    @staticmethod
    def _mix_bg_and_sfx(
        bg_wav: Path,
        sfx_wav: Path,
        out_wav: Path,
        sfx_gain: float = 0.85,
    ) -> Path:
        bg_data, sr = sf.read(str(bg_wav))
        sfx_data, sfx_sr = sf.read(str(sfx_wav))
        if bg_data.ndim == 1:
            bg_data = np.stack([bg_data, bg_data], axis=1)
        if sfx_data.ndim == 1:
            sfx_data = np.stack([sfx_data, sfx_data], axis=1)

        n = max(len(bg_data), len(sfx_data))
        mixed = np.zeros((n, 2), dtype=np.float32)
        mixed[: len(bg_data)] += bg_data.astype(np.float32)
        mixed[: len(sfx_data)] += sfx_data.astype(np.float32) * float(sfx_gain)
        mixed = np.clip(mixed, -0.95, 0.95)
        sf.write(str(out_wav), mixed, sr, subtype="PCM_16")
        return out_wav

    @classmethod
    def prepare_timeline(
        cls,
        project: AnimationProject | str | Path,
        use_tts: bool = True,
        use_whisper: bool = True,
        force_resynth: bool = False,
        bg_volume: float = 0.24,
        vocal_volume: float = 1.60,
        timeline_output_path: Optional[str | Path] = None,
        studio_audio_path: Optional[str | Path] = None,
    ) -> Tuple[Path, Dict[str, Any]]:
        """
        Synthesizes narration, extracts Whisper word timings + QC, builds SFX & ambient
        audio bed, masters to EBU R128 (-14 LUFS), and exports studio/src/data/timeline.json.
        """
        proj = AnimationProject.load(project) if isinstance(project, (str, Path)) else project
        job_dir = ROOT_DIR / "data" / "jobs" / proj.name
        audio_dir = job_dir / "audio"
        navoiy_dir = audio_dir / "navoiy"
        mixed_dir = audio_dir / "mixed"
        navoiy_dir.mkdir(parents=True, exist_ok=True)
        mixed_dir.mkdir(parents=True, exist_ok=True)

        fps = max(24, int(proj.fps))
        cloner = None
        ref_wav = None
        ref_prompt_text = None

        def _ensure_cloner():
            nonlocal cloner, ref_wav, ref_prompt_text
            if cloner is None:
                from src.tts import NavoiyTTSEngine

                spk = SpeakerManager.get_speaker(proj.speaker)
                ref_wav = spk.resolved_audio_path
                ref_prompt_text = spk.prompt_text
                cloner = NavoiyTTSEngine()
            return cloner, ref_wav, ref_prompt_text

        cursor = 0.30
        timed_segments: List[Tuple[float, float, Path]] = []
        scene_entries: List[Dict[str, Any]] = []
        all_words: List[Dict[str, Any]] = []

        for idx, scene in enumerate(proj.scenes):
            seg_wav = navoiy_dir / f"scene_{idx:02d}_{scene.id}.wav"
            clean_text = UzbekNormalizer.normalize(scene.narration)
            caption_text = str(scene.visual.get("caption_text") or scene.narration)

            if use_tts:
                candidate_seeds = [scene.seed] + [s for s in cls.QC_SEEDS if s != scene.seed]
                need_synth = force_resynth or not seg_wav.exists()
                words: List[WordTiming] = []
                transcript = ""
                speech_dur = scene.min_duration

                for attempt_idx, try_seed in enumerate(candidate_seeds):
                    if need_synth or attempt_idx > 0:
                        tts_engine, spk_wav, spk_prompt_text = _ensure_cloner()
                        print(f"[RemotionBridge] Synthesizing beat {idx:02d} ({scene.id}, seed={try_seed}): {clean_text}")
                        tts_engine.synthesize(
                            text=clean_text,
                            speaker_wav=spk_wav,
                            output_path=seg_wav,
                            emotion=scene.emotion,
                            speed=scene.speed,
                            seed=try_seed,
                            prompt_text=spk_prompt_text,
                        )
                    raw_data, sr = sf.read(str(seg_wav))
                    trimmed = AudioMixer.trim_silence(raw_data, sr)
                    speech_dur = len(trimmed) / float(sr)
                    internal_gaps = AudioMixer.find_internal_gaps(trimmed, sr, min_gap_sec=0.45)

                    scene_start_tmp = round(cursor, 3)
                    words, transcript = WordAligner.align_segment(
                        seg_wav,
                        canonical_text=caption_text,
                        segment_start=scene_start_tmp,
                        segment_end=scene_start_tmp + speech_dur,
                        use_whisper=use_whisper,
                    )
                    if internal_gaps:
                        msg = f"Abnormal internal silence gap detected: {internal_gaps}"
                        print(f"[RemotionBridge] QC retry ({scene.id}, seed={try_seed}): {msg}")
                        need_synth = True
                        continue
                    if not use_whisper or not transcript:
                        break
                    ok, msg = WordAligner.check_uzbek_qc(transcript, expected_text=clean_text)
                    if ok:
                        print(f"[RemotionBridge] Whisper QC OK ({scene.id}, seed={try_seed}): {transcript}")
                        break
                    print(f"[RemotionBridge] QC retry ({scene.id}, seed={try_seed}): {msg}")
                    need_synth = True
            else:
                speech_dur = max(scene.min_duration, len(clean_text) / 14.0)
                sr = 24000
                sf.write(str(seg_wav), np.zeros(int(speech_dur * sr), dtype=np.float32), sr)
                words = WordAligner.proportional_align(caption_text, round(cursor, 3), round(cursor + speech_dur, 3))

            scene_dur = max(scene.min_duration, speech_dur + scene.pause_after)
            scene.start = round(cursor, 3)
            scene.end = round(cursor + scene_dur, 3)
            timed_segments.append((scene.start, scene.start + speech_dur, seg_wav))

            # SFX cues are synthesized post-quantization via choreograph_timeline_sfx.

            start_frame = int(round(scene.start * fps))
            end_frame = int(round(scene.end * fps))
            duration_frames = max(fps, end_frame - start_frame)

            word_dicts = [w.to_dict() for w in words]
            all_words.extend(word_dicts)

            scene_entries.append(
                {
                    "id": scene.id,
                    "sceneType": scene.scene_type,
                    "narration": scene.narration,
                    "startSec": scene.start,
                    "endSec": scene.end,
                    "startFrame": start_frame,
                    "durationFrames": duration_frames,
                    "visual": scene.visual,
                    "words": word_dicts,
                }
            )
            cursor = scene.end

        # Release neural TTS & Whisper weights before launching Chrome for 4K Remotion render
        if cloner is not None:
            del cloner
        WordAligner.unload()
        if "torch" in sys.modules:
            import torch

            if hasattr(torch, "mps") and torch.backends.mps.is_available():
                torch.mps.empty_cache()
        gc.collect()

        total_duration = round(cursor + 0.85, 3)
        total_frames = int(round(total_duration * fps))

        # Keep first scene starting cleanly at frame 0 (absorbing initial 0.30s intro breath)
        if scene_entries:
            first_end = scene_entries[0]["startFrame"] + scene_entries[0]["durationFrames"]
            scene_entries[0]["startFrame"] = 0
            scene_entries[0]["durationFrames"] = first_end
            # Ensure contiguous frame coverage with zero gaps
            running = 0
            for entry in scene_entries:
                entry["startFrame"] = running
                running += entry["durationFrames"]
            total_frames = running
            total_duration = round(total_frames / float(fps), 3)

        # Build audio stems and master mix
        vocal_track = mixed_dir / "vocals_master.wav"
        ambient_wav = mixed_dir / "ambient_score.wav"
        sfx_wav = mixed_dir / "sfx_track.wav"
        bed_wav = mixed_dir / "bed_plus_sfx.wav"
        master_audio = mixed_dir / "audio_master.wav"

        AmbientScoreGenerator.generate(total_duration + 0.5, ambient_wav)
        sfx_cues = choreograph_timeline_sfx(
            scene_entries,
            fps=fps,
            total_duration_sec=total_duration,
        )
        SFXGenerator.assemble_sfx_track(sfx_cues, total_duration + 0.5, sfx_wav)
        cls._mix_bg_and_sfx(ambient_wav, sfx_wav, bed_wav, sfx_gain=0.90)

        if use_tts:
            AudioMixer.assemble_vocal_track(
                timed_segments=timed_segments,
                total_duration=total_duration,
                output_path=vocal_track,
                min_gap=0.18,
                sequential=False,
            )
            AudioMixer.mix(
                background_music_path=ambient_wav,
                vocal_track_path=vocal_track,
                output_path=master_audio,
                bg_volume=bg_volume,
                vocal_volume=vocal_volume,
                sfx_track_path=sfx_wav,
                sfx_volume=0.88,
            )
        else:
            shutil.copy2(bed_wav, master_audio)

        # Copy master audio into studio/public/audio/master_audio.wav for Remotion staticFile()
        studio_audio = Path(studio_audio_path) if studio_audio_path else (STUDIO_DIR / "public" / "audio" / "master_audio.wav")
        studio_audio.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(master_audio, studio_audio)

        timeline_payload: Dict[str, Any] = {
            "name": proj.name,
            "title": proj.title,
            "fps": fps,
            "totalDurationSec": total_duration,
            "totalFrames": total_frames,
            "audioFile": "audio/master_audio.wav",
            "theme": proj.theme,
            "scenes": scene_entries,
            "sfxCues": [
                {
                    "kind": c.kind,
                    "timeSec": round(c.time_sec, 3),
                    "frame": int(round(c.time_sec * fps)),
                    "gain": round(c.gain, 3),
                    "pan": round(c.pan, 2),
                }
                for c in sfx_cues
            ],
            "words": all_words,
        }

        timeline_json = Path(timeline_output_path) if timeline_output_path else (STUDIO_DIR / "src" / "data" / "timeline.json")
        timeline_json.parent.mkdir(parents=True, exist_ok=True)
        with open(timeline_json, "w", encoding="utf-8") as f:
            json.dump(timeline_payload, f, ensure_ascii=False, indent=2)

        proj.save(job_dir / "storyboard.json")
        return timeline_json, timeline_payload

    @classmethod
    def _remotion_browser_args(cls) -> List[str]:
        if CHROME_MAC_PATH.exists():
            return ["--browser-executable", str(CHROME_MAC_PATH)]
        return []

    @staticmethod
    def _default_gl() -> Optional[str]:
        """Prefer ANGLE on macOS headless Chromium to prevent shared-memory GPU tile glitches."""
        return "angle" if sys.platform == "darwin" else None

    @classmethod
    def render_remotion(
        cls,
        composition_id: str = "ViralExplainer16x9",
        output_path: Optional[str | Path] = None,
        scale: float = 1.0,
        crf: int = 12,
        gl: Optional[str] = None,
        concurrency: Optional[int] = None,
        verify_flicker: bool = True,
    ) -> Path:
        """Executes npx remotion render inside studio/ with safe capture & flicker verification."""
        out = Path(output_path).resolve() if output_path else (OUTPUT_DIR / "video_uzbek_full.mp4").resolve()
        out.parent.mkdir(parents=True, exist_ok=True)
        eff_gl = gl if gl is not None else cls._default_gl()

        def _run_render(run_gl: Optional[str], run_concurrency: Optional[int]) -> None:
            cmd = [
                "npx", "remotion", "render",
                "src/index.ts",
                composition_id,
                str(out),
                "--codec", "h264",
                "--image-format", "png",
                "--x264-preset", "medium",
                "--color-space", "bt709",
                "--pixel-format", "yuv420p",
                "--audio-codec", "aac",
                "--audio-bitrate", "320k",
                "--disable-shared-memory-capture",
            ]
            if scale >= 2.0:
                cmd.extend(["--video-bitrate", "35M", "--timeout", "60000"])
            else:
                cmd.extend(["--crf", str(crf), "--timeout", "60000"])
            if scale != 1.0:
                cmd.extend(["--scale", str(scale)])
            if run_gl:
                cmd.extend(["--gl", run_gl])
            if run_concurrency is not None:
                cmd.extend(["--concurrency", str(run_concurrency)])
            cmd.extend(cls._remotion_browser_args())

            print(
                f"[RemotionBridge] Rendering {composition_id} -> {out} "
                f"(scale={scale}, gl={run_gl or 'default'}, concurrency={run_concurrency or 'config'})..."
            )
            subprocess.run(cmd, cwd=str(STUDIO_DIR), check=True)

        _run_render(eff_gl, concurrency)
        if verify_flicker:
            flickers = VideoBuilder.detect_video_flicker(out)
            if flickers and (eff_gl != "swangle" or concurrency != 1):
                print(
                    f"[RemotionBridge] Detected compositor flicker at frames {flickers[:5]}; "
                    "retrying cleanly with --gl swangle --concurrency 1..."
                )
                _run_render("swangle", 1)
                flickers = VideoBuilder.detect_video_flicker(out)
            if flickers:
                raise RuntimeError(f"Rendered video failed post-render flicker QC: {flickers[:5]}")
        return out

    @classmethod
    def render_thumbnail_still(
        cls,
        output_path: Optional[str | Path] = None,
        composition_id: str = "ViralThumbnail4K",
        gl: Optional[str] = None,
    ) -> Path:
        """Renders the 4K high-contrast React/SVG or 3D Three.js thumbnail composition."""
        out = Path(output_path).resolve() if output_path else (OUTPUT_DIR / "thumbnail.jpg").resolve()
        out.parent.mkdir(parents=True, exist_ok=True)
        eff_gl = gl if gl is not None else cls._default_gl()

        cmd = [
            "npx", "remotion", "still",
            "src/index.ts",
            composition_id,
            str(out),
            "--image-format", "jpeg",
            "--jpeg-quality", "95",
        ]
        if eff_gl:
            cmd.extend(["--gl", eff_gl])
        cmd.extend(cls._remotion_browser_args())

        print(f"[RemotionBridge] Rendering 4K thumbnail {composition_id} -> {out}...")
        subprocess.run(cmd, cwd=str(STUDIO_DIR), check=True)
        return out

    @classmethod
    def build(
        cls,
        project: AnimationProject | str | Path,
        video_format: str = "youtube",  # "youtube" (16:9) | "reels" (9:16)
        resolution: str = "1080p",       # "1080p" | "4k"
        output_path: Optional[str | Path] = None,
        thumbnail_path: Optional[str | Path] = None,
        use_tts: bool = True,
        use_whisper: bool = True,
        force_resynth: bool = False,
    ) -> Path:
        """Full end-to-end 2D realistic documentary motion-graphics pipeline."""
        cls.prepare_timeline(
            project=project,
            use_tts=use_tts,
            use_whisper=use_whisper,
            force_resynth=force_resynth,
        )

        is_reels = video_format.lower() in ("reels", "shorts", "9:16", "vertical")
        comp_id = "ViralShorts9x16" if is_reels else "ViralExplainer16x9"
        scale = 2.0 if (not is_reels and resolution.lower() in ("4k", "2160p")) else 1.0

        out_video = Path(output_path) if output_path else (OUTPUT_DIR / "video_uzbek_full.mp4")
        out_thumb = Path(thumbnail_path) if thumbnail_path else (OUTPUT_DIR / "thumbnail.jpg")

        cls.render_remotion(composition_id=comp_id, output_path=out_video, scale=scale)
        cls.render_thumbnail_still(output_path=out_thumb, composition_id="ViralThumbnail4K")
        VideoBuilder.embed_cover_art(out_video, out_thumb)
        VideoBuilder.enforce_single_output_dir(OUTPUT_DIR, out_video, out_thumb)
        return out_video
