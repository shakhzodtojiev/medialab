"""
Animation Engine for Medialab.
Orchestrates Uzbek narration synthesis (Navoiy-TTS), procedural ambient scoring,
audio-first timeline synchronization, and streaming Pillow/NumPy -> FFmpeg rendering.
"""

from __future__ import annotations

import gc
import json
import os
import subprocess
from dataclasses import asdict, dataclass, field
from functools import lru_cache
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Tuple

import numpy as np
import soundfile as sf
from PIL import Image

from src.animation.audio_score import AmbientScoreGenerator
from src.animation.primitives import THEMES, build_backdrop_array, clamp, ease_in_out_cubic
from src.animation.scenes import SCENE_RENDERERS
from src.audio_mixer import AudioMixer
from src.config import DEFAULT_SPEAKER, OUTPUT_DIR, ROOT_DIR
from src.media_utils import detect_h264_encoder, release_torch_memory
from src.speaker_manager import SpeakerManager
from src.uzbek_normalizer import UzbekNormalizer
from src.video_builder import VideoBuilder

RESOLUTION_PRESETS: Dict[str, Tuple[int, int]] = {
    "720p": (1280, 720),
    "1080p": (1920, 1080),
    "youtube": (1920, 1080),
    "4k": (3840, 2160),
    "2160p": (3840, 2160),
    "youtube_4k": (3840, 2160),
    "reels": (1080, 1920),
    "shorts": (1080, 1920),
    "instagram": (1080, 1920),
    "4k_vertical": (2160, 3840),
    "2160p_vertical": (2160, 3840),
    "feed": (1080, 1350),
    "instagram_feed": (1080, 1350),
    "square": (1080, 1080),
    "instagram_post": (1080, 1080),
}


@dataclass
class AnimationScene:
    """Single animated scene paired with Uzbek narration."""

    id: str
    scene_type: str
    narration: str
    visual: Dict[str, Any] = field(default_factory=dict)
    emotion: str = "calm"
    speed: float = 1.0
    seed: int = 1986
    pause_after: float = 0.55
    min_duration: float = 3.0
    start: float = 0.0
    end: float = 0.0

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "AnimationScene":
        return cls(
            id=data["id"],
            scene_type=data["scene_type"],
            narration=data["narration"],
            visual=dict(data.get("visual", {})),
            emotion=data.get("emotion", "calm"),
            speed=float(data.get("speed", 1.0)),
            seed=int(data.get("seed", 1986)),
            pause_after=float(data.get("pause_after", 0.55)),
            min_duration=float(data.get("min_duration", 3.0)),
            start=float(data.get("start", 0.0)),
            end=float(data.get("end", 0.0)),
        )


@dataclass
class AnimationProject:
    """Complete storyboard & configuration for an animated explainer video."""

    name: str
    title: str
    speaker: str = DEFAULT_SPEAKER
    theme: str = "midnight"
    fps: int = 30
    resolution: str = "1080p"
    transition_sec: float = 0.35
    scenes: List[AnimationScene] = field(default_factory=list)
    # Optional per-project model choice (None = active engine from env / data/config/models.json)
    tts_engine: Optional[str] = None
    tts_voice: Optional[str] = None

    def save(self, path: str | Path) -> Path:
        p = Path(path)
        p.parent.mkdir(parents=True, exist_ok=True)
        payload = {
            "name": self.name,
            "title": self.title,
            "speaker": self.speaker,
            "theme": self.theme,
            "fps": self.fps,
            "resolution": self.resolution,
            "transition_sec": self.transition_sec,
            "scenes": [s.to_dict() for s in self.scenes],
        }
        if self.tts_engine:
            payload["tts_engine"] = self.tts_engine
        if self.tts_voice:
            payload["tts_voice"] = self.tts_voice
        with open(p, "w", encoding="utf-8") as f:
            json.dump(payload, f, ensure_ascii=False, indent=2)
        return p

    @classmethod
    def load(cls, path: str | Path) -> "AnimationProject":
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        return cls(
            name=data["name"],
            title=data.get("title", data["name"]),
            speaker=data.get("speaker", DEFAULT_SPEAKER),
            theme=data.get("theme", "midnight"),
            fps=int(data.get("fps", 30)),
            resolution=data.get("resolution", "1080p"),
            transition_sec=float(data.get("transition_sec", 0.35)),
            scenes=[AnimationScene.from_dict(s) for s in data.get("scenes", [])],
            tts_engine=data.get("tts_engine"),
            tts_voice=data.get("tts_voice"),
        )


@lru_cache(maxsize=8)
def _get_backdrop_rgba(width: int, height: int, theme_name: str = "midnight") -> Image.Image:
    """Cached RGBA backdrop copy source to avoid redundant per-frame color conversions."""
    return Image.fromarray(build_backdrop_array(width, height, theme_name), mode="RGB").convert("RGBA")


class AnimationEngine:
    """Renders code-driven 2D explainer videos synced to Navoiy-TTS Uzbek speech."""

    @staticmethod
    def resolve_dimensions(resolution: str = "1080p") -> Tuple[int, int]:
        key = resolution.lower().strip()
        if key in RESOLUTION_PRESETS:
            return RESOLUTION_PRESETS[key]
        if "x" in key:
            parts = key.split("x", 1)
            return (int(parts[0]), int(parts[1]))
        raise ValueError(f"Unsupported resolution preset: {resolution}")

    @staticmethod
    def render_scene_frame(
        scene: AnimationScene,
        width: int,
        height: int,
        progress: float,
        time_sec: float,
        theme_name: str = "midnight",
    ) -> Image.Image:
        """Renders a single scene RGBA overlay (without background)."""
        renderer = SCENE_RENDERERS.get(scene.scene_type)
        if renderer is None:
            raise ValueError(
                f"Unknown scene_type '{scene.scene_type}'. Available: {sorted(SCENE_RENDERERS)}"
            )
        theme = THEMES.get(theme_name, THEMES["midnight"])
        overlay = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        renderer(overlay, scene.visual, clamp(progress), time_sec, theme)
        return overlay

    @classmethod
    def compose_frame(
        cls,
        project: AnimationProject,
        time_sec: float,
        width: int,
        height: int,
    ) -> np.ndarray:
        """Composites cached backdrop + active scene (with 2D slide-push transition) into uint8 RGB array."""
        scenes = project.scenes
        if not scenes:
            return build_backdrop_array(width, height, project.theme).copy()

        # Find primary scene at time_sec
        idx = len(scenes) - 1
        for i, sc in enumerate(scenes):
            if time_sec < sc.end or i == len(scenes) - 1:
                idx = i
                break

        curr = scenes[idx]
        curr_dur = max(0.1, curr.end - curr.start)
        curr_prog = clamp((time_sec - curr.start) / curr_dur)
        curr_overlay = cls.render_scene_frame(curr, width, height, curr_prog, time_sec, project.theme)

        base = _get_backdrop_rgba(width, height, project.theme).copy()

        # Crisp non-overlapping horizontal slide-push transition (eliminates alpha ghosting)
        trans = min(project.transition_sec, curr_dur * 0.3)
        if idx > 0 and (time_sec - curr.start) < trans and trans > 0:
            prev = scenes[idx - 1]
            t_slide = ease_in_out_cubic(clamp((time_sec - curr.start) / trans))
            dx = int(round(width * t_slide))
            prev_overlay = cls.render_scene_frame(prev, width, height, 1.0, time_sec, project.theme)
            base.alpha_composite(prev_overlay, dest=(-dx, 0))
            base.alpha_composite(curr_overlay, dest=(width - dx, 0))
        else:
            base.alpha_composite(curr_overlay)

        return np.asarray(base.convert("RGB"), dtype=np.uint8)

    @classmethod
    def prepare_audio_and_timeline(
        cls,
        project: AnimationProject,
        job_dir: Path,
        use_tts: bool = True,
        force_resynth: bool = False,
        bg_volume: float = 0.24,
        vocal_volume: float = 1.55,
        use_whisper: bool = True,
        reuse_voiced: bool = True,
        tts: Any = None,
        tts_voice: Optional[str] = None,
    ) -> Tuple[Path, float]:
        """
        Synthesizes Uzbek narration for each scene (with Whisper QC if use_tts=True),
        with any registered TTS engine: `tts` is an engine name, an engine instance, or None for
        the project's `tts_engine` / the active engine (env MEDIALAB_TTS_ENGINE, models.json).
        Takes live in audio/navoiy (Navoiy) or audio/tts_<engine>_<voice>, so switching models
        never mixes takes; a take is reused only if the same engine+voice made it from this text.
        reusing a scene's QC'd take as is when its text has not changed (`reuse_voiced`), so a
        visual-only change re-renders in minutes without loading the TTS model.
        aligns scene timings directly to spoken duration, generates ambient score, and mixes EBU R128 audio.
        Returns (master_audio_path, total_duration_sec).
        """
        from src.animation.word_aligner import WordAligner

        from src.tts.base import take_matches
        from src.tts.registry import create_tts_engine, resolve_identity, takes_dirname

        # Resolve the engine without loading it (local models are loaded only if a take is missing).
        engine_obj: Any = None if (tts is None or isinstance(tts, str)) else tts
        ident = engine_obj if engine_obj is not None else resolve_identity(
            tts, tts_voice, project_engine=project.tts_engine, project_voice=project.tts_voice, speaker=project.speaker)
        engine_name = getattr(ident, "name", None) or "navoiy"
        engine_voice = getattr(ident, "voice_id", None)

        audio_dir = job_dir / "audio"
        navoiy_dir = audio_dir / takes_dirname(ident)
        mixed_dir = audio_dir / "mixed"
        navoiy_dir.mkdir(parents=True, exist_ok=True)
        mixed_dir.mkdir(parents=True, exist_ok=True)

        cloner = None
        ref_wav = None
        ref_prompt_text = None
        if use_tts:
            speaker_prof = SpeakerManager.get_speaker(project.speaker)
            ref_wav = speaker_prof.resolved_audio_path
            ref_prompt_text = speaker_prof.prompt_text

        def _voiced_take(seg_wav: Path, text: str) -> Optional[float]:
            """Duration of an existing QC'd take of exactly this text, else None."""
            if force_resynth or not reuse_voiced or not seg_wav.exists():
                return None
            if not take_matches(seg_wav.with_suffix(".qc.json"), text, engine_name, engine_voice):
                return None
            return float(sf.info(str(seg_wav)).duration)

        cursor = 0.35  # Brief visual intro breath before first word
        timed_segments: List[Tuple[float, float, Path]] = []

        try:
            for idx, scene in enumerate(project.scenes):
                seg_wav = navoiy_dir / f"scene_{idx:02d}_{scene.id}.wav"
                clean_text = UzbekNormalizer.normalize(scene.narration)

                reused = _voiced_take(seg_wav, clean_text) if use_tts else None
                if reused is not None:
                    speech_dur = reused
                    print(f"[AnimationEngine] Reusing voiced take {seg_wav.name} ({speech_dur:.2f}s)")
                elif use_tts:
                    if cloner is None:
                        cloner = engine_obj if engine_obj is not None else create_tts_engine(
                            engine_name, voice=tts_voice, speaker=project.speaker,
                            project_engine=project.tts_engine, project_voice=project.tts_voice)
                        print(f"[AnimationEngine] TTS engine: {engine_name}" + (f" (voice {engine_voice})" if engine_voice else ""))
                    assert ref_wav is not None
                    _, _, _, speech_dur = cloner.synthesize_with_qc(
                        text=clean_text,
                        speaker_wav=ref_wav,
                        output_path=seg_wav,
                        segment_start=round(cursor, 3),
                        emotion=scene.emotion,
                        speed=scene.speed,
                        seed=scene.seed,
                        prompt_text=ref_prompt_text,
                        overwrite=force_resynth,
                        use_whisper=use_whisper,
                    )
                else:
                    # Deterministic dry-run duration estimate (~13 chars/sec in Uzbek speech)
                    speech_dur = max(scene.min_duration, len(clean_text) / 13.5)
                    sr = 24000
                    sf.write(str(seg_wav), np.zeros(int(speech_dur * sr), dtype=np.float32), sr)

                scene_dur = max(scene.min_duration, speech_dur + scene.pause_after)
                scene.start = round(cursor, 3)
                scene.end = round(cursor + scene_dur, 3)
                timed_segments.append((scene.start, scene.start + speech_dur, seg_wav))
                cursor = scene.end
        finally:
            if cloner is not None:
                del cloner
            WordAligner.unload()
            release_torch_memory()

        total_duration = round(cursor + 0.85, 3)

        # Save updated timeline back into storyboard manifest
        project.save(job_dir / "storyboard.json")

        vocal_track = mixed_dir / "vocals_master.wav"
        bg_score = mixed_dir / "ambient_score.wav"
        master_audio = mixed_dir / "audio_master.wav"

        AmbientScoreGenerator.generate(total_duration + 0.5, bg_score)

        if use_tts:
            AudioMixer.assemble_vocal_track(
                timed_segments=timed_segments,
                total_duration=total_duration,
                output_path=vocal_track,
                min_gap=0.22,
                sequential=False,
            )
            AudioMixer.mix(
                background_music_path=bg_score,
                vocal_track_path=vocal_track,
                output_path=master_audio,
                bg_volume=bg_volume,
                vocal_volume=vocal_volume,
            )
            final_dur = sf.info(str(master_audio)).duration
            # Stretch last scene end if sequential gaps extended audio slightly
            if project.scenes and final_dur > project.scenes[-1].end:
                project.scenes[-1].end = round(final_dur, 3)
                project.save(job_dir / "storyboard.json")
            return master_audio, final_dur

        return bg_score, total_duration

    @staticmethod
    def _detect_video_encoder() -> Tuple[str, List[str]]:
        return detect_h264_encoder()

    @classmethod
    def render_video(
        cls,
        project: AnimationProject,
        audio_path: str | Path,
        output_path: str | Path,
        total_duration: float,
        resolution: Optional[str] = None,
        video_bitrate: Optional[str] = None,
        on_progress: Optional[Callable[[int, int], None]] = None,
    ) -> Path:
        """Streams rendered RGB24 frames directly to FFmpeg and muxes mastered audio."""
        res_name = resolution or project.resolution
        if os.environ.get("MEDIALAB_DRAFT") == "1":
            # Fast preview: same timeline and layout (everything scales with the canvas), 1080p
            res_name = "1080p" if cls.resolve_dimensions(res_name)[0] >= cls.resolve_dimensions(res_name)[1] else "reels"
            video_bitrate = video_bitrate or "8000k"
            print("[AnimationEngine] DRAFT mode: rendering a 1080p preview")
        width, height = cls.resolve_dimensions(res_name)
        fps = max(1, int(project.fps))
        total_frames = max(1, int(round(total_duration * fps)))

        out = Path(output_path).resolve()
        out.parent.mkdir(parents=True, exist_ok=True)
        temp_video = out.with_suffix(".render_tmp.mp4")

        encoder, enc_flags = cls._detect_video_encoder()
        if video_bitrate is None:
            video_bitrate = "38000k" if width >= 3840 else "16000k"

        cmd = [
            "ffmpeg", "-y", "-nostats", "-loglevel", "error",
            "-f", "rawvideo",
            "-vcodec", "rawvideo",
            "-s", f"{width}x{height}",
            "-pix_fmt", "rgb24",
            "-r", str(fps),
            "-i", "-",
            "-i", str(Path(audio_path).resolve()),
            "-map", "0:v:0",
            "-map", "1:a:0",
            "-c:v", encoder,
            *enc_flags,
            "-b:v", video_bitrate,
            "-c:a", "aac",
            "-b:a", "320k",
            "-ar", "48000",
            "-movflags", "+faststart",
            "-shortest",
            str(temp_video),
        ]

        print(
            f"[AnimationEngine] Rendering {total_frames} frames "
            f"({width}x{height} @ {fps}fps, {encoder} {video_bitrate})..."
        )

        proc = subprocess.Popen(
            cmd,
            stdin=subprocess.PIPE,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.PIPE,
        )
        assert proc.stdin is not None

        try:
            for f_idx in range(total_frames):
                t_sec = f_idx / float(fps)
                frame = cls.compose_frame(project, t_sec, width, height)
                proc.stdin.write(frame.tobytes())
                if on_progress and (f_idx % fps == 0 or f_idx == total_frames - 1):
                    on_progress(f_idx + 1, total_frames)
            proc.stdin.close()
        except BrokenPipeError:
            pass

        stderr_bytes = proc.stderr.read() if proc.stderr else b""
        ret = proc.wait()
        if ret != 0:
            err_msg = stderr_bytes.decode("utf-8", errors="replace")
            temp_video.unlink(missing_ok=True)
            raise RuntimeError(f"FFmpeg animation render failed (code {ret}): {err_msg}")

        temp_video.replace(out)
        print(f"[AnimationEngine] Render complete: {out}")
        return out

    @classmethod
    def render_thumbnail(
        cls,
        project: AnimationProject,
        output_path: str | Path,
        resolution: str = "4k",
    ) -> Path:
        """Generates a crisp cover art thumbnail from the hero title scene."""
        width, height = cls.resolve_dimensions(resolution)
        if not project.scenes:
            arr = build_backdrop_array(width, height, project.theme)
            img = Image.fromarray(arr, mode="RGB")
        else:
            hero = project.scenes[0]
            backdrop = Image.fromarray(build_backdrop_array(width, height, project.theme), mode="RGB").convert("RGBA")
            overlay = cls.render_scene_frame(hero, width, height, progress=0.85, time_sec=2.5, theme_name=project.theme)
            img = Image.alpha_composite(backdrop, overlay).convert("RGB")

        out = Path(output_path).resolve()
        out.parent.mkdir(parents=True, exist_ok=True)
        img.save(str(out), format="JPEG", quality=95)
        print(f"[AnimationEngine] Generated cover thumbnail: {out} ({width}x{height})")
        return out

    @classmethod
    def build(
        cls,
        project: AnimationProject | str | Path,
        output_path: Optional[str | Path] = None,
        thumbnail_path: Optional[str | Path] = None,
        resolution: Optional[str] = None,
        use_tts: bool = True,
        force_resynth: bool = False,
        design: Optional[str] = None,
        tts: Optional[str] = None,
        tts_voice: Optional[str] = None,
    ) -> Path:
        """End-to-end animated explainer pipeline: TTS + score + render + cover art."""
        from src.animation.designs import resolve_theme_name

        proj = AnimationProject.load(project) if isinstance(project, (str, Path)) else project
        if design is not None:
            proj.theme = resolve_theme_name(design)
        job_dir = ROOT_DIR / "data" / "jobs" / proj.name
        job_dir.mkdir(parents=True, exist_ok=True)

        audio_path, total_dur = cls.prepare_audio_and_timeline(
            proj,
            job_dir=job_dir,
            use_tts=use_tts,
            force_resynth=force_resynth,
            tts=tts,
            tts_voice=tts_voice,
        )

        out_video = Path(output_path) if output_path else (OUTPUT_DIR / "video.mp4")
        if thumbnail_path is not None:
            out_thumb = Path(thumbnail_path)
        elif out_video.resolve().parent == OUTPUT_DIR.resolve():
            out_thumb = OUTPUT_DIR / "thumbnail.jpg"
        else:
            out_thumb = out_video.with_suffix(".jpg")

        eff_res = resolution or proj.resolution
        cls.render_video(
            proj,
            audio_path=audio_path,
            output_path=out_video,
            total_duration=total_dur,
            resolution=eff_res,
        )
        res_key = eff_res.lower().strip()
        thumb_res = res_key if res_key in ("reels", "shorts", "instagram", "feed", "instagram_feed", "square", "instagram_post") else "4k"
        cls.render_thumbnail(proj, out_thumb, resolution=thumb_res)
        VideoBuilder.embed_cover_art(out_video, out_thumb)
        VideoBuilder.enforce_single_output_dir(OUTPUT_DIR, out_video, out_thumb)
        return out_video
