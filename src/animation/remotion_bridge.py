"""
Remotion Studio Bridge for Medialab.
Connects Navoiy-TTS Uzbek speech synthesis, Whisper word-level alignment + QC,
procedural SFX + ambient scoring, and AudioMixer (-14 LUFS) directly to
Remotion's React/SVG/Spring motion graphics renderer.
"""

from __future__ import annotations

import gc
import hashlib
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
from src.animation.word_aligner import WordAligner, WordTiming
from src.audio_mixer import AudioMixer
from src.config import OUTPUT_DIR, ROOT_DIR
from src.media_utils import release_torch_memory
from src.speaker_manager import SpeakerManager
from src.uzbek_normalizer import UzbekNormalizer
from src.video_builder import VideoBuilder

STUDIO_DIR = ROOT_DIR / "studio"
TTS_CACHE_DIR = ROOT_DIR / "data" / "cache" / "tts"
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



def active_tts_label(tts_engine: Any = None, project_engine: Optional[str] = None,
                     project_voice: Optional[str] = None, speaker: Optional[str] = None) -> str:
    """'navoiy' or '<engine>:<voice>' for an engine instance or the resolved active engine."""
    from src.tts.registry import engine_label, resolve_identity

    if tts_engine is not None:
        return engine_label(tts_engine) if getattr(tts_engine, "name", None) else "navoiy"
    return engine_label(resolve_identity(None, project_engine=project_engine,
                                         project_voice=project_voice, speaker=speaker))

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

    @staticmethod
    def _tts_cache_key(
        clean_text: str,
        caption_text: str,
        speaker: str,
        emotion: str,
        speed: float,
        seed: int,
        engine: str = "navoiy",
    ) -> str:
        fields: List[Any] = [clean_text, caption_text, speaker, emotion, round(float(speed), 3), int(seed)]
        if engine and engine != "navoiy":
            fields.append(engine)  # Navoiy keys stay as before, so the existing cache remains valid
        raw = json.dumps(fields, ensure_ascii=False)
        return hashlib.sha256(raw.encode("utf-8")).hexdigest()[:24]

    @staticmethod
    def _prepare_music_bed(
        music_path: str | Path,
        duration_sec: float,
        output_wav: Path,
        sample_rate: int = 48000,
    ) -> Path:
        """Loop/trim custom music track to 48kHz stereo WAV with smooth fade-out."""
        from src.media_utils import run_checked

        src = Path(music_path).resolve()
        if not src.exists():
            raise FileNotFoundError(f"Music track not found: {src}")
        fo_start = max(0.0, float(duration_sec) - 0.8)
        cmd = [
            "ffmpeg",
            "-y",
            "-stream_loop",
            "-1",
            "-i",
            str(src),
            "-t",
            f"{duration_sec:.3f}",
            "-af",
            f"aformat=sample_rates={sample_rate}:channel_layouts=stereo,afade=t=in:st=0:d=0.35,afade=t=out:st={fo_start:.3f}:d=0.75",
            "-ar",
            str(sample_rate),
            "-ac",
            "2",
            "-c:a",
            "pcm_s16le",
            str(output_wav),
        ]
        run_checked(cmd, label="RemotionBridge.prepare_music")
        return output_wav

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
        sfx_preset: Optional[str] = None,
        sfx_custom_dir: Optional[str | Path] = None,
        music_path: Optional[str | Path] = None,
        tts_engine: Any = None,
    ) -> Tuple[Path, Dict[str, Any]]:
        """
        Synthesizes narration, extracts Whisper word timings + QC, builds SFX & ambient
        audio bed, masters to EBU R128 (-14 LUFS), and exports isolated timeline payload JSON.
        """
        proj = AnimationProject.load(project) if isinstance(project, (str, Path)) else project
        job_dir = ROOT_DIR / "data" / "jobs" / proj.name
        audio_dir = job_dir / "audio"
        from src.tts.registry import create_tts_engine

        tts_label = active_tts_label(tts_engine, proj.tts_engine, proj.tts_voice, proj.speaker)
        navoiy_dir = audio_dir / ("navoiy" if tts_label == "navoiy" else "tts_" + tts_label.replace(":", "_"))
        mixed_dir = audio_dir / "mixed"
        navoiy_dir.mkdir(parents=True, exist_ok=True)
        mixed_dir.mkdir(parents=True, exist_ok=True)

        fps = max(24, int(proj.fps))
        owns_cloner = tts_engine is None
        cloner = tts_engine
        ref_wav = None
        ref_prompt_text = None

        def _ensure_cloner():
            nonlocal cloner, ref_wav, ref_prompt_text
            if ref_wav is None:
                spk = SpeakerManager.get_speaker(proj.speaker)
                ref_wav = spk.resolved_audio_path
                ref_prompt_text = spk.prompt_text
            if cloner is None:
                cloner = create_tts_engine(speaker=proj.speaker, project_engine=proj.tts_engine,
                                           project_voice=proj.tts_voice)
            return cloner, ref_wav, ref_prompt_text

        intro_pad_sec = 0.30
        running_frame = 0
        timed_segments: List[Tuple[float, float, Path]] = []
        orig_speech_bounds: List[Tuple[float, float]] = []
        scene_entries: List[Dict[str, Any]] = []
        TTS_CACHE_DIR.mkdir(parents=True, exist_ok=True)

        try:
            for idx, scene in enumerate(proj.scenes):
                seg_wav = navoiy_dir / f"scene_{idx:02d}_{scene.id}.wav"
                clean_text = UzbekNormalizer.normalize(scene.narration)
                caption_text = str(scene.visual.get("caption_text") or scene.narration)

                speech_start = round((running_frame / float(fps)) + (intro_pad_sec if idx == 0 else 0.0), 3)

                if use_tts:
                    cache_key = cls._tts_cache_key(
                        clean_text, caption_text, proj.speaker, scene.emotion, scene.speed, scene.seed, tts_label
                    )
                    c_wav = TTS_CACHE_DIR / f"{cache_key}.wav"
                    c_meta = TTS_CACHE_DIR / f"{cache_key}.json"
                    if not force_resynth and c_wav.exists() and c_meta.exists():
                        shutil.copy2(c_wav, seg_wav)
                        meta_obj = json.loads(c_meta.read_text(encoding="utf-8"))
                        speech_dur = float(meta_obj["duration"])
                        words = [
                            WordTiming(
                                word=str(w["word"]),
                                start=round(speech_start + float(w["relStart"]), 3),
                                end=round(speech_start + float(w["relEnd"]), 3),
                            )
                            for w in meta_obj.get("words", [])
                        ]
                    else:
                        eng, spk_wav, spk_prompt_text = _ensure_cloner()
                        _, words, _, speech_dur = eng.synthesize_with_qc(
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
                        if seg_wav.exists():
                            shutil.copy2(seg_wav, c_wav)
                            c_meta.write_text(
                                json.dumps(
                                    {
                                        "duration": float(speech_dur),
                                        "words": [
                                            {
                                                "word": w.word,
                                                "relStart": round(w.start - speech_start, 3),
                                                "relEnd": round(w.end - speech_start, 3),
                                            }
                                            for w in words
                                        ],
                                    },
                                    ensure_ascii=False,
                                ),
                                encoding="utf-8",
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
            if owns_cloner and cloner is not None:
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

        if music_path:
            cls._prepare_music_bed(music_path, total_duration + 0.5, ambient_wav)
        else:
            AmbientScoreGenerator.generate(total_duration + 0.5, ambient_wav)
        from src.animation.sfx_templates import SFX_TEMPLATES_DIR, resolve_sfx_template

        eff_tpl = resolve_sfx_template(sfx_preset=sfx_preset, design_name=proj.theme)
        eff_custom_dir = sfx_custom_dir or (SFX_TEMPLATES_DIR / eff_tpl.id if eff_tpl else None)
        sfx_cues = choreograph_timeline_sfx(
            scene_entries,
            fps=fps,
            total_duration_sec=total_duration,
            sfx_preset=sfx_preset,
            design_name=proj.theme,
        )
        SFXGenerator.assemble_sfx_track(
            sfx_cues,
            total_duration + 0.5,
            sfx_wav,
            custom_dir=eff_custom_dir,
        )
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
        out = Path(output_path).resolve() if output_path else (OUTPUT_DIR / "video.mp4").resolve()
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

    @staticmethod
    def stage_broll_videos(payload: Dict[str, Any], project_slug: str) -> List[Path]:
        """Copy/transcode any scene.visual.broll_video into studio/public/videos/ and return temp paths."""
        from src.media_utils import run_checked

        staged: List[Path] = []
        videos_dir = STUDIO_DIR / "public" / "videos"
        videos_dir.mkdir(parents=True, exist_ok=True)
        for idx, entry in enumerate(payload.get("scenes") or []):
            vis = entry.get("visual") or {}
            raw_broll = vis.get("broll_video") or entry.get("brollVideo")
            if not raw_broll:
                continue
            src = Path(str(raw_broll))
            if not src.is_absolute():
                src = ROOT_DIR / src
            if not src.exists():
                raise FileNotFoundError(f"B-Roll video not found for scene '{entry.get('id')}': {src}")
            rel = f"videos/{project_slug}_broll_{idx:02d}.mp4"
            dest = STUDIO_DIR / "public" / rel
            if src.suffix.lower() == ".mp4":
                shutil.copy2(src, dest)
            else:
                run_checked(
                    ["ffmpeg", "-y", "-i", str(src), "-c:v", "libx264", "-pix_fmt", "yuv420p", "-an", str(dest)],
                    label="RemotionBridge.stage_broll",
                )
            entry["brollVideo"] = rel
            if "broll_mode" in vis:
                entry["brollMode"] = str(vis["broll_mode"])
            if "broll_label" in vis:
                entry["brollLabel"] = str(vis["broll_label"])
            staged.append(dest)
        return staged

    @classmethod
    def build(
        cls,
        project: AnimationProject | str | Path,
        video_format: str = "youtube",  # "youtube" | "instagram" | "reels" | "shorts" | "feed" | "square"
        resolution: str = "1080p",       # "1080p" | "4k"
        output_path: Optional[str | Path] = None,
        thumbnail_path: Optional[str | Path] = None,
        use_tts: bool = True,
        use_whisper: bool = True,
        force_resynth: bool = False,
        design: Optional[str] = None,
        sfx_preset: Optional[str] = None,
        sfx_custom_dir: Optional[str | Path] = None,
        music_path: Optional[str | Path] = None,
        show_captions: bool = False,
    ) -> Path:
        """Full end-to-end 2D realistic documentary motion-graphics pipeline (job-isolated via --props)."""
        from src.animation.designs import resolve_theme_name
        from src.platforms import resolve_platform

        proj = AnimationProject.load(project) if isinstance(project, (str, Path)) else project
        if design is not None:
            proj.theme = resolve_theme_name(design)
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
            sfx_preset=sfx_preset,
            sfx_custom_dir=sfx_custom_dir,
            music_path=music_path,
        )

        staged_broll = cls.stage_broll_videos(payload, proj.name)
        props_file = job_dir / "remotion_props.json"
        with open(props_file, "w", encoding="utf-8") as f:
            json.dump({"timeline": payload, "showCaptions": bool(show_captions)}, f, ensure_ascii=False, indent=2)

        plat = resolve_platform(video_format)
        comp_id = plat.composition_id
        thumb_comp_id = plat.thumbnail_composition_id
        scale = plat.remotion_scale(resolution)

        out_video = Path(output_path) if output_path else (OUTPUT_DIR / "video.mp4")
        if thumbnail_path is not None:
            out_thumb = Path(thumbnail_path)
        elif out_video.resolve().parent == OUTPUT_DIR.resolve():
            out_thumb = OUTPUT_DIR / "thumbnail.jpg"
        else:
            out_thumb = out_video.with_suffix(".jpg")

        try:
            cls.render_remotion(
                composition_id=comp_id,
                output_path=out_video,
                scale=scale,
                props_file=props_file,
            )
            cls.render_thumbnail_still(
                output_path=out_thumb,
                composition_id=thumb_comp_id,
                props_file=props_file,
            )
        finally:
            studio_audio.unlink(missing_ok=True)
            for bp in staged_broll:
                bp.unlink(missing_ok=True)

        VideoBuilder.embed_cover_art(out_video, out_thumb)
        if out_video.resolve().parent == OUTPUT_DIR.resolve():
            VideoBuilder.enforce_single_output_dir(OUTPUT_DIR, out_video, out_thumb)
        return out_video
