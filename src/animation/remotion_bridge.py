"""
Remotion Studio Bridge for Medialab.
Connects Navoiy-TTS Uzbek speech synthesis, Whisper word-level alignment + QC,
procedural SFX + ambient scoring, and AudioMixer (-14 LUFS) directly to
Remotion's React/SVG/Spring motion graphics renderer.
"""

from __future__ import annotations

import gc
import json
import math
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import soundfile as sf

from src.animation.audio_score import AmbientScoreGenerator
from src.animation.engine import AnimationProject
from src.animation.sfx import SFXGenerator
from src.animation.sfx_choreography import choreograph_timeline_sfx
from src.animation.word_aligner import WordAligner
from src.audio_mixer import AudioMixer
from src.config import OUTPUT_DIR, ROOT_DIR
from src.media_utils import release_torch_memory
from src.speaker_manager import SpeakerManager
from src.uzbek_normalizer import UzbekNormalizer
from src.video_builder import VideoBuilder

STUDIO_DIR = ROOT_DIR / "studio"
CHROME_MAC_PATH = Path("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")


def _recompute_scene_frames(scene_entries: List[Dict[str, Any]], fps: int) -> int:
    """Keep scene 0 anchored at frame 0 with contiguous, gapless frame ranges."""
    if not scene_entries:
        return 0
    running = 0
    for idx, entry in enumerate(scene_entries):
        entry["startFrame"] = running
        entry["startSec"] = round(running / float(fps), 3)
        dur_frames = max(fps, int(entry["durationFrames"]))
        entry["durationFrames"] = dur_frames
        running += dur_frames
        entry["endSec"] = round(running / float(fps), 3)
        if idx == 0:
            entry["startFrame"] = 0
    return running


def _reproject_scene_words(
    words: List[Dict[str, Any]],
    orig_start: float,
    orig_end: float,
    act_start: float,
    act_end: float,
) -> None:
    """Re-anchor word timings from pre-mix cursor span onto actual AudioMixer placement."""
    if not words:
        return
    orig_dur = max(0.05, orig_end - orig_start)
    act_dur = max(0.05, act_end - act_start)
    scale = act_dur / orig_dur
    for w in words:
        ws = (float(w["start"]) - orig_start) * scale + act_start
        we = (float(w["end"]) - orig_start) * scale + act_start
        if we <= ws:
            we = ws + 0.04
        w["start"] = round(ws, 3)
        w["end"] = round(we, 3)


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
        sfx_data, _sfx_sr = sf.read(str(sfx_wav))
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
        audio_public_rel: str = "audio/master_audio.wav",
    ) -> Tuple[Path, Dict[str, Any]]:
        """
        Synthesizes narration, extracts Whisper word timings + QC, builds SFX & ambient
        audio bed, masters to EBU R128 (-14 LUFS), and exports isolated timeline payload JSON.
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

        intro_pad_sec = 0.30
        running_frame = 0
        timed_segments: List[Tuple[float, float, Path]] = []
        orig_speech_bounds: List[Tuple[float, float]] = []
        scene_entries: List[Dict[str, Any]] = []

        try:
            for idx, scene in enumerate(proj.scenes):
                seg_wav = navoiy_dir / f"scene_{idx:02d}_{scene.id}.wav"
                clean_text = UzbekNormalizer.normalize(scene.narration)
                caption_text = str(scene.visual.get("caption_text") or scene.narration)

                speech_start = round((running_frame / float(fps)) + (intro_pad_sec if idx == 0 else 0.0), 3)

                if use_tts:
                    tts_engine, spk_wav, spk_prompt_text = _ensure_cloner()
                    _, words, _, speech_dur = tts_engine.synthesize_with_qc(
                        text=clean_text,
                        speaker_wav=spk_wav,
                        output_path=seg_wav,
                        caption_text=caption_text,
                        segment_start=speech_start,
                        emotion=scene.emotion,
                        speed=scene.speed,
                        seed=scene.seed,
                        prompt_text=spk_prompt_text,
                        overwrite=force_resynth,
                        use_whisper=use_whisper,
                        seeds=cls.QC_SEEDS,
                    )
                else:
                    speech_dur = max(scene.min_duration, len(clean_text) / 14.0)
                    sr = 24000
                    sf.write(str(seg_wav), np.zeros(int(speech_dur * sr), dtype=np.float32), sr)
                    words = WordAligner.proportional_align(
                        caption_text, speech_start, round(speech_start + speech_dur, 3)
                    )

                speech_end = round(speech_start + speech_dur, 3)
                timed_segments.append((speech_start, speech_end, seg_wav))
                orig_speech_bounds.append((speech_start, speech_end))

                visual_start_sec = round(running_frame / float(fps), 3)
                lead = intro_pad_sec if idx == 0 else 0.0
                scene_dur = lead + max(scene.min_duration, speech_dur + scene.pause_after)
                duration_frames = max(fps, int(round(scene_dur * fps)))

                start_frame = running_frame
                running_frame += duration_frames
                visual_end_sec = round(running_frame / float(fps), 3)

                scene.start = visual_start_sec
                scene.end = visual_end_sec

                scene_entries.append(
                    {
                        "id": scene.id,
                        "sceneType": scene.scene_type,
                        "narration": scene.narration,
                        "startSec": visual_start_sec,
                        "endSec": visual_end_sec,
                        "startFrame": start_frame,
                        "durationFrames": duration_frames,
                        "visual": scene.visual,
                        "words": [w.to_dict() for w in words],
                    }
                )
        finally:
            # Release neural TTS & Whisper weights before launching Chrome for 4K Remotion render
            if cloner is not None:
                del cloner
            WordAligner.unload()
            release_torch_memory()

        total_frames = running_frame
        total_duration = round(total_frames / float(fps), 3) if total_frames > 0 else 0.0

        vocal_track = mixed_dir / "vocals_master.wav"
        ambient_wav = mixed_dir / "ambient_score.wav"
        sfx_wav = mixed_dir / "sfx_track.wav"
        bed_wav = mixed_dir / "bed_plus_sfx.wav"
        master_audio = mixed_dir / "audio_master.wav"

        if use_tts and scene_entries:
            min_pause = min((s.pause_after for s in proj.scenes), default=0.18)
            eff_min_gap = max(0.05, min(0.18, min_pause))
            _, placements = AudioMixer.assemble_vocal_track_detailed(
                timed_segments=timed_segments,
                total_duration=total_duration,
                output_path=vocal_track,
                min_gap=eff_min_gap,
                sequential=False,
                tail_pad=0.10,
            )
            placed_by_idx = {seg_idx: (a_s, a_e) for seg_idx, a_s, a_e in placements}
            running_frame = 0
            for idx, entry in enumerate(scene_entries):
                sc = proj.scenes[idx]
                if idx in placed_by_idx:
                    act_start, act_end = placed_by_idx[idx]
                    orig_s, orig_e = orig_speech_bounds[idx]
                    _reproject_scene_words(entry["words"], orig_s, orig_e, act_start, act_end)
                    if idx > 0:
                        target_start_frame = int(round(act_start * fps))
                        extra_prev = target_start_frame - running_frame
                        if extra_prev > 0:
                            scene_entries[idx - 1]["durationFrames"] += extra_prev
                            running_frame = target_start_frame
                            prev_end = round(running_frame / float(fps), 3)
                            scene_entries[idx - 1]["endSec"] = prev_end
                            proj.scenes[idx - 1].end = prev_end

                entry["startFrame"] = running_frame
                entry["startSec"] = round(running_frame / float(fps), 3)
                sc.start = entry["startSec"]

                if idx in placed_by_idx:
                    act_start, act_end = placed_by_idx[idx]
                    min_end = (act_start + sc.min_duration) if idx == 0 else (entry["startSec"] + sc.min_duration)
                    target_end = max(min_end, act_end + sc.pause_after)
                    dur_frames = max(fps, int(round((target_end - entry["startSec"]) * fps)))
                else:
                    dur_frames = max(fps, int(entry["durationFrames"]))

                entry["durationFrames"] = dur_frames
                running_frame += dur_frames
                entry["endSec"] = round(running_frame / float(fps), 3)
                sc.end = entry["endSec"]

            total_frames = _recompute_scene_frames(scene_entries, fps)
            total_duration = round(total_frames / float(fps), 3)

        AmbientScoreGenerator.generate(total_duration + 0.5, ambient_wav)
        sfx_cues = choreograph_timeline_sfx(
            scene_entries,
            fps=fps,
            total_duration_sec=total_duration,
        )
        SFXGenerator.assemble_sfx_track(sfx_cues, total_duration + 0.5, sfx_wav)
        cls._mix_bg_and_sfx(ambient_wav, sfx_wav, bed_wav, sfx_gain=0.90)

        if use_tts:
            AudioMixer.mix(
                background_music_path=ambient_wav,
                vocal_track_path=vocal_track,
                output_path=master_audio,
                bg_volume=bg_volume,
                vocal_volume=vocal_volume,
                sfx_track_path=sfx_wav,
                sfx_volume=0.88,
                target_duration=total_duration,
            )
            master_dur = sf.info(str(master_audio)).duration
            if master_dur > total_duration + (1.0 / fps) and scene_entries:
                extra_frames = int(math.ceil((master_dur - total_duration) * fps))
                scene_entries[-1]["durationFrames"] += extra_frames
                total_frames = _recompute_scene_frames(scene_entries, fps)
                total_duration = round(total_frames / float(fps), 3)
                proj.scenes[-1].end = total_duration
        else:
            shutil.copy2(bed_wav, master_audio)

        all_words: List[Dict[str, Any]] = []
        for entry in scene_entries:
            all_words.extend(entry.get("words", []))

        studio_audio = (
            Path(studio_audio_path)
            if studio_audio_path
            else (STUDIO_DIR / "public" / audio_public_rel)
        )
        studio_audio.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(master_audio, studio_audio)

        timeline_payload: Dict[str, Any] = {
            "name": proj.name,
            "title": proj.title,
            "fps": fps,
            "totalDurationSec": total_duration,
            "totalFrames": total_frames,
            "audioFile": audio_public_rel,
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

        timeline_json = (
            Path(timeline_output_path)
            if timeline_output_path
            else (job_dir / "timeline.json")
        )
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
        props_file: Optional[str | Path] = None,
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
            if props_file is not None:
                cmd.extend(["--props", str(Path(props_file).resolve())])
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
        props_file: Optional[str | Path] = None,
    ) -> Path:
        """Renders the 4K high-contrast React/SVG thumbnail composition."""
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
        if props_file is not None:
            cmd.extend(["--props", str(Path(props_file).resolve())])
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
        """Full end-to-end 2D realistic documentary motion-graphics pipeline (job-isolated via --props)."""
        proj = AnimationProject.load(project) if isinstance(project, (str, Path)) else project
        job_dir = ROOT_DIR / "data" / "jobs" / proj.name
        job_dir.mkdir(parents=True, exist_ok=True)

        audio_rel = f"audio/{proj.name}_master.wav"
        studio_audio = STUDIO_DIR / "public" / audio_rel
        job_timeline = job_dir / "timeline.json"

        _, payload = cls.prepare_timeline(
            project=proj,
            use_tts=use_tts,
            use_whisper=use_whisper,
            force_resynth=force_resynth,
            timeline_output_path=job_timeline,
            studio_audio_path=studio_audio,
            audio_public_rel=audio_rel,
        )

        props_file = job_dir / "remotion_props.json"
        with open(props_file, "w", encoding="utf-8") as f:
            json.dump({"timeline": payload, "showCaptions": False}, f, ensure_ascii=False, indent=2)

        is_reels = video_format.lower() in ("reels", "shorts", "9:16", "vertical")
        comp_id = "ViralShorts9x16" if is_reels else "ViralExplainer16x9"
        scale = 2.0 if (not is_reels and resolution.lower() in ("4k", "2160p")) else 1.0

        out_video = Path(output_path) if output_path else (OUTPUT_DIR / "video_uzbek_full.mp4")
        out_thumb = Path(thumbnail_path) if thumbnail_path else (OUTPUT_DIR / "thumbnail.jpg")

        try:
            cls.render_remotion(
                composition_id=comp_id,
                output_path=out_video,
                scale=scale,
                props_file=props_file,
            )
            cls.render_thumbnail_still(
                output_path=out_thumb,
                composition_id="ViralThumbnail4K",
                props_file=props_file,
            )
        finally:
            studio_audio.unlink(missing_ok=True)

        VideoBuilder.embed_cover_art(out_video, out_thumb)
        if out_video.resolve().parent == OUTPUT_DIR.resolve():
            VideoBuilder.enforce_single_output_dir(OUTPUT_DIR, out_video, out_thumb)
        return out_video
