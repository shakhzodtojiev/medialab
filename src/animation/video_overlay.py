"""
Video-to-Motion Overlay Pipeline for Medialab.
Studies existing videos via Whisper transcription, classifies spoken segments into
smart UI/UX motion graphics (HUD callouts, Split-Screen charts/comparisons,
and Full-Screen Cutaways), mixes original or Navoiy-TTS dubbed audio with
animation-locked SFX, and renders via Remotion <OffthreadVideo>.
"""

from __future__ import annotations

import json
import math
import re
import shutil
import subprocess
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

import numpy as np
import soundfile as sf

from src.animation.designs import resolve_theme_name
from src.animation.remotion_bridge import RemotionStudioBridge, STUDIO_DIR
from src.animation.sfx import SFXGenerator
from src.animation.sfx_choreography import choreograph_timeline_sfx
from src.animation.toolkit import STUDIO_SCENE_TYPES
from src.animation.word_aligner import WordAligner
from src.audio_mixer import AudioMixer
from src.config import DEFAULT_SPEAKER, OUTPUT_DIR, ROOT_DIR
from src.manifest import SpeechSegment
from src.media_utils import release_torch_memory, run_checked
from src.speaker_manager import SpeakerManager
from src.uzbek_normalizer import UzbekNormalizer
from src.video_analyzer import VideoAnalyzer
from src.video_builder import VideoBuilder

VALID_VIDEO_MODES = ("clean", "hud", "split", "cutaway")
VALID_AUDIO_MODES = ("original", "dub")

_NUMBER_RE = re.compile(r"(\d+(?:[.,]\d+)?)\s*(%|foiz|percent|million|mln|mlrd|milliard|ming|x|\$|dollar|yevro|so'm)?", re.IGNORECASE)
_COMPARE_RE = re.compile(r"\b(lekin|ammo|biroq|farq|taqqos|aks holda|oldin|avval|hozir|vs|versus|but|however|instead|unlike|compared)\b", re.IGNORECASE)
_TIMELINE_RE = re.compile(r"\b(birinchi|ikkinchi|uchinchi|avval|keyin|so'ng|oxirida|qadam|bosqich|yil|asr|first|second|third|then|next|step|timeline|history)\b", re.IGNORECASE)
_CODE_RE = re.compile(r"\b(kod|code|python|javascript|typescript|api|funksiya|function|algoritm|algorithm|server|database|sql|terminal|script|model|ai)\b", re.IGNORECASE)


@dataclass
class OverlayScene:
    """Single timed UI/UX motion overlay beat anchored to background video timestamps."""

    id: str
    start_sec: float
    end_sec: float
    video_mode: str = "hud"  # "clean" | "hud" | "split" | "cutaway"
    scene_type: str = "title"
    source_text: str = ""
    narration: str = ""
    visual: Dict[str, Any] = field(default_factory=dict)
    emotion: str = "warm"
    speed: float = 1.0
    seed: int = 1986

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "OverlayScene":
        v_mode = str(data.get("video_mode", "hud")).lower().strip()
        if v_mode not in VALID_VIDEO_MODES:
            v_mode = "hud"
        s_type = str(data.get("scene_type", "title")).lower().strip()
        if s_type not in STUDIO_SCENE_TYPES:
            s_type = "title"
        return cls(
            id=str(data["id"]),
            start_sec=float(data.get("start_sec", 0.0)),
            end_sec=float(data.get("end_sec", 0.0)),
            video_mode=v_mode,
            scene_type=s_type,
            source_text=str(data.get("source_text", "")),
            narration=str(data.get("narration", data.get("source_text", ""))),
            visual=dict(data.get("visual", {})),
            emotion=str(data.get("emotion", "warm")),
            speed=float(data.get("speed", 1.0)),
            seed=int(data.get("seed", 1986)),
        )


@dataclass
class OverlayProject:
    """Editable storyboard linking an existing video to smart motion graphics overlays."""

    name: str
    title: str
    input_video: str
    design: str = "tech_neon"
    audio_mode: str = "original"  # "original" | "dub"
    speaker: str = DEFAULT_SPEAKER
    fps: int = 30
    video_format: str = "youtube"  # "youtube" | "reels" | "feed" | "square"
    sfx_preset: Optional[str] = None
    scenes: List[OverlayScene] = field(default_factory=list)
    tts_engine: Optional[str] = None  # dub mode: model choice (None = active engine)
    tts_voice: Optional[str] = None

    @property
    def resolved_input_video(self) -> Path:
        p = Path(self.input_video)
        return p if p.is_absolute() else (ROOT_DIR / p)

    def save(self, path: str | Path) -> Path:
        p = Path(path)
        p.parent.mkdir(parents=True, exist_ok=True)
        payload = {
            "name": self.name,
            "title": self.title,
            "input_video": self.input_video,
            "design": self.design,
            "audio_mode": self.audio_mode,
            "speaker": self.speaker,
            "fps": self.fps,
            "video_format": self.video_format,
            "sfx_preset": self.sfx_preset,
            "scenes": [s.to_dict() for s in self.scenes],
            **({"tts_engine": self.tts_engine} if self.tts_engine else {}),
            **({"tts_voice": self.tts_voice} if self.tts_voice else {}),
        }
        with open(p, "w", encoding="utf-8") as f:
            json.dump(payload, f, ensure_ascii=False, indent=2)
        return p

    @classmethod
    def load(cls, path: str | Path) -> "OverlayProject":
        p = Path(path)
        if not p.is_absolute():
            p = ROOT_DIR / p
        with open(p, "r", encoding="utf-8") as f:
            data = json.load(f)
        return cls(
            name=str(data["name"]),
            title=str(data.get("title", data["name"])),
            input_video=str(data["input_video"]),
            design=resolve_theme_name(data.get("design", "tech_neon")),
            audio_mode=str(data.get("audio_mode", "original")).lower(),
            speaker=str(data.get("speaker", DEFAULT_SPEAKER)),
            fps=max(24, int(round(float(data.get("fps", 30))))),
            video_format=str(data.get("video_format", "youtube")),
            sfx_preset=data.get("sfx_preset"),
            scenes=[OverlayScene.from_dict(s) for s in data.get("scenes", [])],
            tts_engine=data.get("tts_engine"),
            tts_voice=data.get("tts_voice"),
        )


def _summarize_headline(text: str, max_words: int = 7) -> str:
    cleaned = re.sub(r"\s+", " ", text.strip())
    words = cleaned.split()
    if len(words) <= max_words:
        return cleaned
    return " ".join(words[:max_words]).rstrip(",.;:") + "..."


def _extract_key_bullets(text: str, limit: int = 3) -> List[str]:
    parts = [p.strip(" .,:;!?") for p in re.split(r"[,;:]|\b(?:va|and|yoki|or)\b", text) if p.strip(" .,:;!?")]
    out = [p for p in parts if len(p) >= 3][:limit]
    if not out and text.strip():
        out = [_summarize_headline(text, max_words=5)]
    return out


class TranscriptMotionAnalyzer:
    """Converts raw Whisper speech segments into balanced, visually varied motion overlay scenes."""

    @staticmethod
    def merge_short_segments(
        segments: Sequence[SpeechSegment],
        min_beat_sec: float = 2.0,
        max_beat_sec: float = 6.5,
    ) -> List[SpeechSegment]:
        """Group tiny Whisper fragments into readable 2.0-6.5s motion beats without losing timestamps."""
        if not segments:
            return []
        merged: List[SpeechSegment] = []
        cur = SpeechSegment(
            start=float(segments[0].start),
            end=float(segments[0].end),
            text=(segments[0].text or segments[0].source_text).strip(),
            source_text=(segments[0].source_text or segments[0].text).strip(),
            speed=segments[0].speed,
            seed=segments[0].seed,
            emotion=segments[0].emotion,
        )
        for nxt in segments[1:]:
            nxt_src = (nxt.source_text or nxt.text).strip()
            nxt_txt = (nxt.text or nxt.source_text).strip()
            cur_dur = round(cur.end - cur.start, 3)
            gap = round(float(nxt.start) - cur.end, 3)
            combined_dur = round(float(nxt.end) - cur.start, 3)
            if cur_dur < min_beat_sec and gap < 0.8 and combined_dur <= max_beat_sec:
                cur.end = float(nxt.end)
                cur.source_text = f"{cur.source_text} {nxt_src}".strip()
                cur.text = f"{cur.text} {nxt_txt}".strip()
            else:
                merged.append(cur)
                cur = SpeechSegment(
                    start=float(nxt.start),
                    end=float(nxt.end),
                    text=nxt_txt,
                    source_text=nxt_src,
                    speed=nxt.speed,
                    seed=nxt.seed,
                    emotion=nxt.emotion,
                )
        merged.append(cur)
        return merged

    @staticmethod
    def classify_beat(
        text: str,
        index: int,
        total_beats: int,
        project_title: str,
    ) -> Tuple[str, str, Dict[str, Any]]:
        """Choose optimal (video_mode, scene_type, visual) for a spoken beat."""
        clean = text.strip()
        headline = _summarize_headline(clean, max_words=7)
        bullets = _extract_key_bullets(clean, limit=3)

        from src.animation.semantic_objects import detect_semantic_object

        sem_obj = detect_semantic_object(clean)

        if index == 0:
            vis0: Dict[str, Any] = {
                "badge": sem_obj.badge if sem_obj else "KIRISH",
                "title": headline or project_title,
                "subtitle": clean if len(clean) > len(headline) else "",
                "bullets": bullets[:2],
            }
            if sem_obj:
                vis0["object"] = sem_obj.id
            return ("hud", "title", vis0)

        if total_beats >= 3 and index == total_beats - 1:
            return (
                "cutaway",
                "outro",
                {
                    "badge": "XULOSA",
                    "title": headline,
                    "subtitle": clean,
                    "takeaways": bullets,
                    "show_bridge": False,
                },
            )

        num_matches = _NUMBER_RE.findall(clean)
        numeric_items: List[Tuple[float, str]] = []
        for raw_num, unit in num_matches:
            try:
                val = float(raw_num.replace(",", "."))
                if val > 0:
                    numeric_items.append((val, unit or ""))
            except ValueError:
                continue

        if numeric_items and not (len(numeric_items) == 1 and 1900 <= numeric_items[0][0] <= 2099 and _TIMELINE_RE.search(clean)):
            top_val, top_unit = numeric_items[0]
            disp_val = int(top_val) if top_val.is_integer() else round(top_val, 1)
            bars = [
                {"label": bullets[i] if i < len(bullets) else f"Ko'rsatkich {i + 1}", "value": (int(v) if v.is_integer() else round(v, 1)), "suffix": u}
                for i, (v, u) in enumerate(numeric_items[:3])
            ]
            if len(bars) == 1:
                bars.append({"label": "Bazaviy ko'rsatkich", "value": max(1, round(bars[0]["value"] * 0.45, 1)), "suffix": top_unit})
            return (
                "split",
                "stat_chart",
                {
                    "badge": "RAQAMLAR VA STATISTIKA",
                    "heading": headline,
                    "metric": f"{disp_val}{top_unit}",
                    "metrics": [{"label": "ASOSIY KO'RSATKICh", "value": disp_val, "suffix": top_unit}],
                    "bars": bars,
                    "insight": clean if len(clean) <= 75 else headline,
                },
            )

        if _CODE_RE.search(clean):
            code_lines = [
                {"code": f"# {b}", "highlight": i == 0}
                for i, b in enumerate(bullets[:3])
            ] or [{"code": f"# {headline}", "highlight": True}]
            return (
                "cutaway",
                "code_demo",
                {
                    "badge": "TEXNOLOGIYA VA KOD",
                    "heading": headline,
                    "filename": "workflow.py",
                    "lines": code_lines,
                    "output": bullets[-1] if bullets else headline,
                    "takeaways": bullets[:2],
                },
            )

        if _COMPARE_RE.search(clean):
            left_txt = bullets[0] if len(bullets) >= 1 else "Avvalgi holat"
            right_txt = bullets[1] if len(bullets) >= 2 else headline
            return (
                "split",
                "comparison",
                {
                    "badge": "TAQQOSLASH",
                    "heading": headline,
                    "left": {"tag": "OLDIN", "title": _summarize_headline(left_txt, 4), "bullets": [left_txt]},
                    "right": {"tag": "YANGI", "title": _summarize_headline(right_txt, 4), "bullets": [right_txt]},
                },
            )

        if _TIMELINE_RE.search(clean) and len(bullets) >= 2:
            stops = [
                {"year": f"0{i + 1}", "title": _summarize_headline(b, 3), "desc": b}
                for i, b in enumerate(bullets[:4])
            ]
            return (
                "split",
                "timeline",
                {
                    "badge": "BOSQICHLAR",
                    "heading": headline,
                    "milestones": stops,
                },
            )

        if len(bullets) >= 3 and sem_obj is None:
            items = [
                {"tag": f"0{i + 1}", "title": _summarize_headline(b, 3), "desc": b}
                for i, b in enumerate(bullets[:4])
            ]
            return (
                "split",
                "grid",
                {
                    "badge": "ASOSIY FIKRLAR",
                    "heading": headline,
                    "items": items,
                },
            )

        if sem_obj is not None:
            mode = "split" if index % 2 == 1 else "hud"
            return (
                mode,
                "concept",
                {
                    "object": sem_obj.id,
                    "badge": sem_obj.badge,
                    "title": headline,
                    "subtitle": clean if len(clean) > len(headline) else "",
                    "bullets": bullets[:3],
                },
            )

        # Alternate between HUD callout and clean breathing segments so viewer never feels clutter
        if index % 3 == 2:
            return ("clean", "title", {"badge": project_title[:24]})

        return (
            "hud",
            "title",
            {
                "badge": "MUHIM FIKR",
                "title": headline,
                "subtitle": clean if len(clean) > len(headline) else "",
                "bullets": bullets[:2] if len(bullets) > 1 else [],
            },
        )

    @classmethod
    def analyze_segments(
        cls,
        segments: Sequence[SpeechSegment],
        *,
        title: str,
        total_duration: float,
    ) -> List[OverlayScene]:
        """Build contiguous [0, total_duration] overlay scenes covering every frame of the video."""
        dur = max(1.0, float(total_duration))
        merged = cls.merge_short_segments(segments)

        if not merged:
            return [
                OverlayScene(
                    id="scene_00",
                    start_sec=0.0,
                    end_sec=round(dur, 3),
                    video_mode="hud",
                    scene_type="title",
                    source_text=title,
                    narration=title,
                    visual={"badge": "ASOSIY MAVZU", "title": title},
                )
            ]

        scenes: List[OverlayScene] = []
        cursor = 0.0
        n = len(merged)
        for idx, seg in enumerate(merged):
            s_start = max(cursor, float(seg.start))
            s_end = min(dur, max(s_start + 0.5, float(seg.end)))

            # Keep silent gaps >= 1.0s as clean un-cluttered video; absorb smaller pauses smoothly
            if s_start - cursor >= 1.0:
                scenes.append(
                    OverlayScene(
                        id=f"gap_{len(scenes):02d}",
                        start_sec=round(cursor, 3),
                        end_sec=round(s_start, 3),
                        video_mode="clean",
                        scene_type="title",
                        source_text="",
                        narration="",
                        visual={},
                    )
                )
            else:
                s_start = cursor

            text_val = (seg.text or seg.source_text).strip()
            v_mode, s_type, visual = cls.classify_beat(text_val, idx, n, title)
            scenes.append(
                OverlayScene(
                    id=f"beat_{idx:02d}",
                    start_sec=round(s_start, 3),
                    end_sec=round(s_end, 3),
                    video_mode=v_mode,
                    scene_type=s_type,
                    source_text=seg.source_text or text_val,
                    narration=text_val,
                    visual=visual,
                    emotion=seg.emotion,
                    speed=seg.speed,
                    seed=seg.seed,
                )
            )
            cursor = s_end

        if dur - cursor >= 0.2:
            # Extend final scene cleanly or append clean tail
            if scenes and (dur - cursor) < 1.2:
                scenes[-1].end_sec = round(dur, 3)
            else:
                scenes.append(
                    OverlayScene(
                        id=f"tail_{len(scenes):02d}",
                        start_sec=round(cursor, 3),
                        end_sec=round(dur, 3),
                        video_mode="clean",
                        scene_type="title",
                        visual={},
                    )
                )
        elif scenes:
            scenes[-1].end_sec = round(dur, 3)

        return scenes


class VideoOverlayPipeline:
    """Orchestrates Whisper study -> editable overlay storyboard -> Remotion video+motion render."""

    @staticmethod
    def _has_audio_stream(video_path: Path) -> bool:
        res = subprocess.run(
            [
                "ffprobe", "-v", "error", "-select_streams", "a:0",
                "-show_entries", "stream=codec_type", "-of", "default=noprint_wrappers=1:nokey=1",
                str(video_path),
            ],
            capture_output=True,
            text=True,
        )
        return res.returncode == 0 and bool((res.stdout or "").strip())

    @classmethod
    def _extract_or_create_audio(cls, video_path: Path, out_wav: Path, duration_sec: float, sr: int = 48000) -> Path:
        out_wav.parent.mkdir(parents=True, exist_ok=True)
        if cls._has_audio_stream(video_path):
            run_checked(
                [
                    "ffmpeg", "-y", "-i", str(video_path),
                    "-vn", "-ar", str(sr), "-ac", "2", "-c:a", "pcm_s16le",
                    str(out_wav),
                ],
                label="VideoOverlayPipeline.extract_audio",
            )
        else:
            samples = max(sr, int(round(duration_sec * sr)))
            sf.write(str(out_wav), np.zeros((samples, 2), dtype=np.float32), sr, subtype="PCM_16")
        return out_wav

    @staticmethod
    def _mix_original_audio_with_sfx(
        orig_wav: Path,
        sfx_wav: Path,
        out_wav: Path,
        duration_sec: float,
        sfx_volume: float = 0.75,
    ) -> Path:
        out_wav.parent.mkdir(parents=True, exist_ok=True)
        cmd = [
            "ffmpeg", "-y",
            "-i", str(orig_wav),
            "-i", str(sfx_wav),
            "-filter_complex",
            (
                f"[0:a]atrim=0:{duration_sec:.4f},asetpts=PTS-STARTPTS[orig];"
                f"[1:a]atrim=0:{duration_sec:.4f},asetpts=PTS-STARTPTS,volume={sfx_volume}[sfx];"
                f"[orig][sfx]amix=inputs=2:duration=first:dropout_transition=0:normalize=0,"
                f"alimiter=limit=-0.8dB:attack=2:release=40:asc=1,"
                f"aformat=sample_rates=48000:channel_layouts=stereo[out]"
            ),
            "-map", "[out]",
            "-c:a", "pcm_s16le",
            str(out_wav),
        ]
        run_checked(cmd, label="VideoOverlayPipeline.mix_original_and_sfx")
        return out_wav

    @staticmethod
    def attach_broll_from_dir(scenes: Sequence[OverlayScene], broll_dir: str | Path) -> int:
        """Auto-match .mp4/.mov/.mkv/.webm clips in broll_dir to overlay scenes by semantic object or keywords."""
        from src.animation.semantic_objects import detect_semantic_object

        folder = Path(broll_dir)
        if not folder.is_absolute():
            folder = ROOT_DIR / folder
        folder = folder.resolve()
        if not folder.exists() or not folder.is_dir():
            return 0

        clips: Dict[str, Path] = {}
        for p in sorted(folder.iterdir()):
            if p.is_file() and p.suffix.lower() in (".mp4", ".mov", ".mkv", ".webm"):
                clips[p.stem.lower().replace("-", "_").replace(" ", "_")] = p
        if not clips:
            return 0

        matched = 0
        last_clip: Optional[Path] = None
        for sc in scenes:
            if sc.visual.get("broll_video") or sc.video_mode == "clean":
                continue
            chosen: Optional[Path] = None
            obj_name = str(sc.visual.get("object") or "").lower().strip()
            if obj_name and obj_name in clips:
                chosen = clips[obj_name]
            else:
                text = f"{sc.narration} {sc.source_text}".strip()
                spec = detect_semantic_object(text) if text else None
                if spec is not None:
                    candidates = [spec.id, *spec.keywords]
                    for cand in candidates:
                        c_key = cand.lower().replace("-", "_").replace(" ", "_")
                        if c_key in clips:
                            chosen = clips[c_key]
                            break
                if chosen is None:
                    lower_text = text.lower()
                    for stem, path in clips.items():
                        tokens = [t for t in stem.split("_") if len(t) >= 3]
                        if tokens and any(t in lower_text for t in tokens):
                            chosen = path
                            break
            if chosen is not None and chosen != last_clip:
                rel_clip = str(chosen.relative_to(ROOT_DIR)) if chosen.is_relative_to(ROOT_DIR) else str(chosen)
                sc.visual["broll_video"] = rel_clip
                sc.visual.setdefault("broll_mode", "pip" if sc.video_mode == "split" else "fullscreen")
                sc.visual.setdefault("broll_label", chosen.stem.replace("_", " ").upper())
                last_clip = chosen
                matched += 1
        return matched

    @classmethod
    def init_from_video(
        cls,
        video_path: str | Path,
        *,
        design: str = "tech_neon",
        audio_mode: str = "original",
        speaker: str = DEFAULT_SPEAKER,
        whisper_model: Optional[str] = None,  # None = slot "transcriber"
        language: Optional[str] = None,
        transcribe: bool = True,
        output_path: Optional[str | Path] = None,
        project_name: Optional[str] = None,
        video_format: Optional[str] = None,
        sfx_preset: Optional[str] = None,
        broll_dir: Optional[str | Path] = None,
    ) -> Path:
        """Analyze video speech via Whisper and generate an editable overlay_storyboard.json."""
        from src.platforms import detect_platform_from_dimensions, resolve_platform
        from src.transcriber import AudioTranscriber

        v_path = Path(video_path)
        if not v_path.is_absolute():
            v_path = ROOT_DIR / v_path
        v_path = v_path.resolve()
        if not v_path.exists():
            raise FileNotFoundError(f"Input video not found: {v_path}")

        eff_design = resolve_theme_name(design)
        eff_audio = audio_mode.lower().strip()
        if eff_audio not in VALID_AUDIO_MODES:
            raise ValueError(f"Invalid audio_mode {audio_mode!r}; expected {VALID_AUDIO_MODES}")

        meta = VideoAnalyzer.probe(v_path)
        slug = (project_name or f"{v_path.stem}_overlay").strip().replace(" ", "_").lower()
        plat = resolve_platform(video_format) if video_format else detect_platform_from_dimensions(meta.width, meta.height)
        fmt = plat.id if plat.id != "instagram" else "reels"
        fps = max(24, int(round(meta.fps or 30)))

        segments: List[SpeechSegment] = []
        if transcribe and cls._has_audio_stream(v_path):
            transcriber = AudioTranscriber(model_size=whisper_model)
            try:
                segments = transcriber.transcribe(v_path, language=language)
            finally:
                del transcriber
                release_torch_memory()

        title_text = v_path.stem.replace("_", " ").replace("-", " ").strip().upper()
        scenes = TranscriptMotionAnalyzer.analyze_segments(
            segments,
            title=title_text,
            total_duration=meta.duration,
        )
        if broll_dir:
            cls.attach_broll_from_dir(scenes, broll_dir)

        rel_vid = str(v_path.relative_to(ROOT_DIR)) if v_path.is_relative_to(ROOT_DIR) else str(v_path)
        proj = OverlayProject(
            name=slug,
            title=title_text,
            input_video=rel_vid,
            design=eff_design,
            audio_mode=eff_audio,
            speaker=speaker,
            fps=fps,
            video_format=fmt,
            sfx_preset=sfx_preset,
            scenes=scenes,
        )
        dest = Path(output_path) if output_path else (ROOT_DIR / "data" / "jobs" / slug / "overlay_storyboard.json")
        proj.save(dest)
        print(f"[VideoOverlay] Initialized {len(scenes)} smart overlay scenes ({fmt}, {eff_design}) -> {dest}")
        return dest

    @classmethod
    def prepare_timeline(
        cls,
        project: OverlayProject | str | Path,
        *,
        design: Optional[str] = None,
        audio_mode: Optional[str] = None,
        speaker: Optional[str] = None,
        use_whisper_qc: bool = True,
        force_resynth: bool = False,
        timeline_output_path: Optional[str | Path] = None,
        studio_audio_path: Optional[str | Path] = None,
        audio_public_rel: Optional[str] = None,
        video_public_rel: Optional[str] = None,
        sfx_preset: Optional[str] = None,
        sfx_custom_dir: Optional[str | Path] = None,
        music_path: Optional[str | Path] = None,
    ) -> Tuple[Path, Dict[str, Any]]:
        """Quantize overlay scenes to video frames, mix audio + SFX, and write timeline JSON."""
        proj = OverlayProject.load(project) if isinstance(project, (str, Path)) else project
        if design is not None:
            proj.design = resolve_theme_name(design)
        if audio_mode is not None:
            m = audio_mode.lower().strip()
            if m not in VALID_AUDIO_MODES:
                raise ValueError(f"Invalid audio_mode {audio_mode!r}; expected {VALID_AUDIO_MODES}")
            proj.audio_mode = m
        if speaker is not None:
            proj.speaker = speaker

        v_path = proj.resolved_input_video
        if not v_path.exists():
            raise FileNotFoundError(f"Background video not found: {v_path}")

        meta = VideoAnalyzer.probe(v_path)
        fps = max(24, int(round(proj.fps or meta.fps or 30)))
        total_frames = max(fps, int(round(meta.duration * fps)))
        total_duration = round(total_frames / float(fps), 3)

        job_dir = ROOT_DIR / "data" / "jobs" / proj.name
        audio_dir = job_dir / "audio"
        mixed_dir = audio_dir / "mixed"
        from src.animation.remotion_bridge import active_tts_label

        tts_label = active_tts_label(None, getattr(proj, "tts_engine", None), getattr(proj, "tts_voice", None), proj.speaker)
        navoiy_dir = audio_dir / ("navoiy" if tts_label == "navoiy" else "tts_" + tts_label.replace(":", "_"))
        stems_dir = audio_dir / "stems"
        for d in (mixed_dir, navoiy_dir, stems_dir):
            d.mkdir(parents=True, exist_ok=True)

        # Quantize scenes strictly to contiguous [0, total_frames] matching the video
        scene_entries: List[Dict[str, Any]] = []
        raw_scenes = proj.scenes or [
            OverlayScene(id="s0", start_sec=0.0, end_sec=total_duration, video_mode="hud", scene_type="title", visual={"title": proj.title})
        ]

        running = 0
        for idx, sc in enumerate(raw_scenes):
            if running >= total_frames:
                break
            is_last = idx == len(raw_scenes) - 1
            if is_last:
                dur_frames = max(1, total_frames - running)
            else:
                target_end = int(round(min(total_duration, max(sc.end_sec, sc.start_sec + 0.5)) * fps))
                dur_frames = max(12, min(total_frames - running, target_end - running))
            start_sec = round(running / float(fps), 3)
            end_sec = round((running + dur_frames) / float(fps), 3)
            words = WordAligner.proportional_align(sc.narration, start_sec, end_sec) if sc.narration.strip() else []
            scene_entries.append(
                {
                    "id": sc.id,
                    "sceneType": sc.scene_type,
                    "videoMode": sc.video_mode,
                    "narration": sc.narration,
                    "startSec": start_sec,
                    "endSec": end_sec,
                    "startFrame": running,
                    "durationFrames": dur_frames,
                    "visual": sc.visual,
                    "words": [w.to_dict() for w in words],
                }
            )
            running += dur_frames

        if scene_entries and running < total_frames:
            scene_entries[-1]["durationFrames"] += total_frames - running
            scene_entries[-1]["endSec"] = total_duration

        # Choreograph SFX strictly on active non-clean scenes
        from src.animation.sfx_templates import SFX_TEMPLATES_DIR, resolve_sfx_template

        eff_sfx = sfx_preset if sfx_preset is not None else proj.sfx_preset
        eff_tpl = resolve_sfx_template(sfx_preset=eff_sfx, design_name=proj.design)
        eff_custom_dir = sfx_custom_dir or (SFX_TEMPLATES_DIR / eff_tpl.id if eff_tpl else None)
        sfx_cues = choreograph_timeline_sfx(
            [e for e in scene_entries if e.get("videoMode") != "clean"] or scene_entries,
            fps=fps,
            total_duration_sec=total_duration,
            sfx_preset=eff_sfx,
            design_name=proj.design,
        )
        sfx_wav = mixed_dir / "sfx_track.wav"
        SFXGenerator.assemble_sfx_track(
            sfx_cues,
            total_duration + 0.3,
            sfx_wav,
            custom_dir=eff_custom_dir,
        )

        master_audio = mixed_dir / "audio_master.wav"
        if proj.audio_mode == "dub":
            from src.tts import create_tts_engine
            from src.vocal_separator import VocalSeparator

            no_vocals = stems_dir / "no_vocals.wav"
            if not no_vocals.exists():
                if cls._has_audio_stream(v_path):
                    no_vocals, _ = VocalSeparator.separate(v_path, stems_dir)
                else:
                    samples = max(48000, int(round(total_duration * 48000)))
                    sf.write(str(no_vocals), np.zeros((samples, 2), dtype=np.float32), 48000)

            spk = SpeakerManager.get_speaker(proj.speaker)
            cloner = create_tts_engine(speaker=proj.speaker, project_engine=getattr(proj, "tts_engine", None),
                                       project_voice=getattr(proj, "tts_voice", None))
            timed_segs: List[Tuple[float, float, Path]] = []
            try:
                for idx, sc in enumerate(raw_scenes):
                    txt = (sc.narration or "").strip()
                    if not txt:
                        continue
                    seg_wav = navoiy_dir / f"overlay_seg_{idx:02d}_{sc.id}.wav"
                    clean_txt = UzbekNormalizer.normalize(txt)
                    _, words, _, sp_dur = cloner.synthesize_with_qc(
                        text=clean_txt,
                        speaker_wav=spk.resolved_audio_path,
                        output_path=seg_wav,
                        caption_text=txt,
                        segment_start=sc.start_sec,
                        emotion=sc.emotion,
                        speed=sc.speed,
                        seed=sc.seed,
                        prompt_text=spk.prompt_text,
                        overwrite=force_resynth,
                        use_whisper=use_whisper_qc,
                    )
                    if idx < len(scene_entries):
                        scene_entries[idx]["words"] = [w.to_dict() for w in words]
                    timed_segs.append((sc.start_sec, sc.start_sec + sp_dur, seg_wav))
            finally:
                del cloner
                WordAligner.unload()
                release_torch_memory()

            vocal_track = mixed_dir / "vocals_master.wav"
            AudioMixer.assemble_vocal_track(
                timed_segments=timed_segs,
                total_duration=total_duration,
                output_path=vocal_track,
                min_gap=0.18,
                sequential=False,
                tail_pad=0.1,
            )
            bg_bed = no_vocals
            if music_path:
                music_wav = mixed_dir / "custom_music_bed.wav"
                RemotionStudioBridge._prepare_music_bed(music_path, total_duration + 0.3, music_wav)
                bg_bed = music_wav

            AudioMixer.mix(
                background_music_path=bg_bed,
                vocal_track_path=vocal_track,
                output_path=master_audio,
                bg_volume=0.30,
                vocal_volume=1.55,
                sfx_track_path=sfx_wav,
                sfx_volume=0.80,
                target_duration=total_duration,
            )
        else:
            orig_wav = mixed_dir / "original_audio.wav"
            cls._extract_or_create_audio(v_path, orig_wav, total_duration)
            if music_path:
                music_wav = mixed_dir / "custom_music_bed.wav"
                RemotionStudioBridge._prepare_music_bed(music_path, total_duration + 0.3, music_wav)
                pre_mix = mixed_dir / "original_sfx.wav"
                cls._mix_original_audio_with_sfx(orig_wav, sfx_wav, pre_mix, total_duration, sfx_volume=0.72)
                AudioMixer.mix(
                    background_music_path=music_wav,
                    vocal_track_path=pre_mix,
                    output_path=master_audio,
                    bg_volume=0.22,
                    vocal_volume=1.0,
                    target_duration=total_duration,
                )
            else:
                cls._mix_original_audio_with_sfx(orig_wav, sfx_wav, master_audio, total_duration, sfx_volume=0.72)

        aud_rel = audio_public_rel or f"audio/{proj.name}_master.wav"
        vid_rel = video_public_rel or f"videos/{proj.name}_bg.mp4"
        st_aud = Path(studio_audio_path) if studio_audio_path else (STUDIO_DIR / "public" / aud_rel)
        st_aud.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(master_audio, st_aud)

        all_words: List[Dict[str, Any]] = []
        for entry in scene_entries:
            all_words.extend(entry.get("words", []))

        payload: Dict[str, Any] = {
            "name": proj.name,
            "title": proj.title,
            "fps": fps,
            "totalDurationSec": total_duration,
            "totalFrames": total_frames,
            "audioFile": aud_rel,
            "backgroundVideo": vid_rel,
            "theme": proj.design,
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

        tl_path = Path(timeline_output_path) if timeline_output_path else (job_dir / "timeline.json")
        tl_path.parent.mkdir(parents=True, exist_ok=True)
        with open(tl_path, "w", encoding="utf-8") as f:
            json.dump(payload, f, ensure_ascii=False, indent=2)
        return tl_path, payload

    @classmethod
    def render(
        cls,
        project: OverlayProject | str | Path,
        *,
        design: Optional[str] = None,
        audio_mode: Optional[str] = None,
        speaker: Optional[str] = None,
        video_format: Optional[str] = None,
        resolution: str = "1080p",
        output_path: Optional[str | Path] = None,
        thumbnail_path: Optional[str | Path] = None,
        use_whisper_qc: bool = True,
        force_resynth: bool = False,
        sfx_preset: Optional[str] = None,
        sfx_custom_dir: Optional[str | Path] = None,
        music_path: Optional[str | Path] = None,
        show_captions: bool = False,
    ) -> Path:
        """Render final video+motion composition via Remotion <OffthreadVideo> with flicker QC."""
        proj = OverlayProject.load(project) if isinstance(project, (str, Path)) else project
        job_dir = ROOT_DIR / "data" / "jobs" / proj.name
        job_dir.mkdir(parents=True, exist_ok=True)

        audio_rel = f"audio/{proj.name}_master.wav"
        video_rel = f"videos/{proj.name}_bg.mp4"
        studio_audio = STUDIO_DIR / "public" / audio_rel
        studio_video = STUDIO_DIR / "public" / video_rel
        studio_video.parent.mkdir(parents=True, exist_ok=True)

        bg_src = proj.resolved_input_video
        if not bg_src.exists():
            raise FileNotFoundError(f"Background video not found: {bg_src}")

        # Stage MP4 copy for Remotion HTTP server (transcode only if non-MP4 container)
        if bg_src.suffix.lower() == ".mp4":
            shutil.copy2(bg_src, studio_video)
        else:
            run_checked(
                ["ffmpeg", "-y", "-i", str(bg_src), "-c:v", "libx264", "-pix_fmt", "yuv420p", "-an", str(studio_video)],
                label="VideoOverlayPipeline.stage_video",
            )

        out_video = Path(output_path) if output_path else (OUTPUT_DIR / "video.mp4")
        if thumbnail_path is not None:
            out_thumb = Path(thumbnail_path)
        elif out_video.resolve().parent == OUTPUT_DIR.resolve():
            out_thumb = OUTPUT_DIR / "thumbnail.jpg"
        else:
            out_thumb = out_video.with_suffix(".jpg")

        from src.platforms import resolve_platform

        eff_fmt = video_format or proj.video_format or "youtube"
        plat = resolve_platform(eff_fmt)
        comp_id = plat.composition_id
        thumb_comp_id = plat.thumbnail_composition_id
        scale = plat.remotion_scale(resolution)

        staged_broll: List[Path] = []
        try:
            _, payload = cls.prepare_timeline(
                project=proj,
                design=design,
                audio_mode=audio_mode,
                speaker=speaker,
                use_whisper_qc=use_whisper_qc,
                force_resynth=force_resynth,
                timeline_output_path=job_dir / "timeline.json",
                studio_audio_path=studio_audio,
                audio_public_rel=audio_rel,
                video_public_rel=video_rel,
                sfx_preset=sfx_preset,
                sfx_custom_dir=sfx_custom_dir,
                music_path=music_path,
            )
            staged_broll = RemotionStudioBridge.stage_broll_videos(payload, proj.name)

            props_file = job_dir / "remotion_props.json"
            with open(props_file, "w", encoding="utf-8") as f:
                json.dump({"timeline": payload, "showCaptions": bool(show_captions)}, f, ensure_ascii=False, indent=2)

            RemotionStudioBridge.render_remotion(
                composition_id=comp_id,
                output_path=out_video,
                scale=scale,
                props_file=props_file,
            )
            RemotionStudioBridge.render_thumbnail_still(
                output_path=out_thumb,
                composition_id=thumb_comp_id,
                props_file=props_file,
            )
        finally:
            studio_audio.unlink(missing_ok=True)
            studio_video.unlink(missing_ok=True)
            for bp in staged_broll:
                bp.unlink(missing_ok=True)

        VideoBuilder.embed_cover_art(out_video, out_thumb)
        if out_video.resolve().parent == OUTPUT_DIR.resolve():
            VideoBuilder.enforce_single_output_dir(OUTPUT_DIR, out_video, out_thumb)
        return out_video

    @classmethod
    def auto(
        cls,
        video_path: str | Path,
        *,
        design: str = "tech_neon",
        audio_mode: str = "original",
        speaker: str = DEFAULT_SPEAKER,
        whisper_model: Optional[str] = None,  # None = slot "transcriber"
        language: Optional[str] = None,
        video_format: Optional[str] = None,
        resolution: str = "1080p",
        output_path: Optional[str | Path] = None,
        thumbnail_path: Optional[str | Path] = None,
        sfx_preset: Optional[str] = None,
        sfx_custom_dir: Optional[str | Path] = None,
        music_path: Optional[str | Path] = None,
        show_captions: bool = False,
        broll_dir: Optional[str | Path] = None,
    ) -> Path:
        """One-shot workflow: transcribe video -> build smart overlay storyboard -> render MP4."""
        sb_path = cls.init_from_video(
            video_path=video_path,
            design=design,
            audio_mode=audio_mode,
            speaker=speaker,
            whisper_model=whisper_model,
            language=language,
            video_format=video_format,
            sfx_preset=sfx_preset,
            broll_dir=broll_dir,
        )
        return cls.render(
            sb_path,
            video_format=video_format,
            resolution=resolution,
            output_path=output_path,
            thumbnail_path=thumbnail_path,
            sfx_preset=sfx_preset,
            sfx_custom_dir=sfx_custom_dir,
            music_path=music_path,
            show_captions=show_captions,
        )
