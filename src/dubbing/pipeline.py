#!/usr/bin/env python3
"""
AI Video Dubbing & Localization Pipeline.
Powered by Navoiy-TTS CosyVoice2 native Uzbek voice cloning, Big-LaMa neural inpainting,
automated Whisper QC, and dynamic multi-video job manifest orchestration.
"""

from __future__ import annotations

import json
import re
import shutil
import sys
from pathlib import Path
from typing import Optional

import soundfile as sf

# Add project root to path
ROOT_DIR = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT_DIR))

from src.media.ai_inpaint import AIWatermarkRemover
from src.voice.word_aligner import WordAligner
from src.audio.audio_mixer import AudioMixer
from src.core.config import DEFAULT_SPEAKER
from src.core.manifest import JobManifest, SubtitleCard
from src.core.media_utils import release_torch_memory
from src.core.platforms import detect_platform_from_dimensions
from src.core.projects import Project, get_project
from src.dubbing.labels import render_labels
from src.dubbing.sync import at_their_picture
from src.qa.spec_check import DUB_TITLE_MAX, script_problems, title_problems
from src.voice.speaker_manager import SpeakerManager
from src.remotion import covers
from src.remotion.subtitles import render_cards
from src.voice.tts import create_tts_engine, engine_label, takes_dirname
from src.media.video_builder import VideoBuilder
from src.audio.vocal_separator import VocalSeparator


def job_project(manifest: JobManifest) -> Project:
    """The job's project, once its title and cover texts keep the project's rules: the original's title translated, one script."""
    project = get_project(manifest.project, f"dubbing job {manifest.name} (--project)")
    texts = [("title", manifest.title), *((f"thumbnail.{k}", str(v)) for k, v in (manifest.thumbnail or {}).items() if k in ("title", "text1", "text2", "text3")),
             *((f"thumbnail.words[{i}]", str(w["text"])) for i, w in enumerate((manifest.thumbnail or {}).get("words") or []))]
    if bad := [f"title {manifest.title!r}: {m}" for m in title_problems(manifest.title, DUB_TITLE_MAX)] + script_problems(texts, project):
        raise SystemExit(f"[dubbing] {manifest.name} (--title): " + "; ".join(bad))
    return project


def output_file(manifest: JobManifest, vertical: bool) -> Path:
    """<project>/<title>/<title>.mp4 in Downloads; a vertical video is a Short: <project>/shorts/<title>/<title>.mp4."""
    project = job_project(manifest)
    folder = project.short_dir(manifest.title) if vertical else project.film_dir(manifest.title)
    return folder / f"{manifest.title}.mp4"


def written(text: str, names: dict[str, str]) -> str:
    """A line as it is read: names spelled for the voice («Gugl») in their own spelling («Google»), endings kept."""
    for spoken in sorted(names, key=len, reverse=True):
        text = re.sub(rf"\b{re.escape(spoken)}", names[spoken], text)
    return text


def picture_key(video: Path, overlays: list, resolution: str | None, sound_sec: float) -> str:
    """What a dub's picture is made of; of the voice only its length counts, the picture is cut or held to it."""
    files = [video, *(clip for clip, _first, _last in overlays)]
    return json.dumps([[str(f), f.stat().st_size, f.stat().st_mtime_ns] for f in files]
                      + [[first, last] for _clip, first, last in overlays] + [resolution, round(sound_sec, 2)])


def has_picture(note: Path, key: str, finished: Path) -> bool:
    """Is `finished` still the very file the last run left, with this picture? Then only its sound has to be new."""
    if not (note.exists() and finished.exists()):
        return False
    return json.loads(note.read_text(encoding="utf-8")) == [key, str(finished), finished.stat().st_size, finished.stat().st_mtime_ns]


def note_picture(note: Path, key: str, finished: Path) -> None:
    seen = finished.stat()
    note.write_text(json.dumps([key, str(finished), seen.st_size, seen.st_mtime_ns]), encoding="utf-8")


def background_bed(no_vocals: Path, vocals: Path, original_voice: float, out: Path) -> Path:
    """What stays under the dub: the music alone, or with the original speech at `original_voice` (a voice-over: the
    viewer still hears who speaks)."""
    if original_voice <= 0:
        return no_vocals
    music, sr = sf.read(str(no_vocals), always_2d=True)
    speech, speech_sr = sf.read(str(vocals), always_2d=True)
    if sr != speech_sr:
        raise ValueError(f"stems at two sample rates: {sr} and {speech_sr}")
    n = min(len(music), len(speech))
    sf.write(str(out), music[:n] + speech[:n] * original_voice, sr)
    return out


def subtitle_file(manifest: JobManifest, texts: list[str], placed: list[tuple[int, float, float]], total: float, video: Path, latin: bool) -> Path:
    """A dubbed long video's subtitles for YouTube, <title>.srt beside it: every voiced phrase where the mixer put it."""
    from src.films.captions import estimated_words
    from src.films.subtitles import cues
    from src.voice.linguistics_engine import LinguisticsEngine

    said = [written(text, manifest.written) for text in texts]
    lines = [{"words": estimated_words(said[i], start, end, latin)} for i, start, end in placed]
    return LinguisticsEngine.export_srt(cues(lines, total), video.with_suffix(".srt"))


def cover_plan(manifest: JobManifest, visual_video: Path) -> tuple[Path, tuple[str, ...], Optional[tuple[int, ...]], dict]:
    """The cover's picture, three headline lines, largest sizes and the words redrawn on the original's cover: the manifest's
    `thumbnail` block, else the video itself, its title and the template's own sizes."""
    cfg = manifest.thumbnail or {}
    base = Path(cfg.get("base_image") or visual_video)
    lines = covers.derive_headline_lines(str(cfg.get("title") or manifest.title or manifest.name))
    sizes = tuple(int(cfg[k]) for k in ("f1_size", "f2_size", "f3_size") if cfg.get(k))
    return (base if base.is_absolute() else ROOT_DIR / base,
            tuple(str(cfg.get(f"text{i}", line)) for i, line in enumerate(lines, 1)),
            sizes if len(sizes) == 3 else None,
            {"words": cfg.get("words") or [], "pictures": [{**p, "image": str(ROOT_DIR / p["image"])} for p in cfg.get("pictures") or []]})


def run_pipeline(
    input_video: Optional[Path | str] = None,
    manifest_path: Optional[Path | str] = None,
    project: Optional[str] = None,
    title: Optional[str] = None,
    burn_subtitles: bool = False,
    speaker: Optional[str] = None,
    emotion: Optional[str] = None,
    speed: float = 1.0,
    ref_wav: Optional[Path | str] = None,
    clean_watermark: Optional[bool] = None,
    force_tts: bool = False,
    output_path: Optional[Path | str] = None,
    job_dir: Optional[Path | str] = None,
    resolution: Optional[str] = None,
    qc_check: bool = True,
    tts_engine: Optional[str] = None,
    tts_voice: Optional[str] = None,
) -> Path:
    """
    Executes the end-to-end video localization pipeline:
    1. Resolve the manifest, the project and title it is published under, and the working directories
    2. Optional Big-LaMa watermark/title removal (zero blur, zero flicker)
    3. Demucs neural vocal isolation and clean instrumental score preservation
    4. Uzbek speech synthesis with automated Whisper QC loop
    5. Audio timeline assembly and broadcast EBU R128 mastering
    6. Video rendering (pure dubbing, no burned subtitles, by default) and its Remotion cover

    The video goes to its project's folder in Downloads (output_file), or to `output_path`.
    """
    # 1. Resolve Manifest and Job Configuration
    if manifest_path:
        m_file = Path(manifest_path)
        manifest = JobManifest.load(m_file if m_file.is_absolute() else ROOT_DIR / m_file)
        input_video = Path(input_video) if input_video else manifest.resolved_input_video
    elif input_video:
        input_video = Path(input_video)
        m_file = ROOT_DIR / "data" / "jobs" / input_video.stem / "manifest.json"
        if not m_file.exists():
            raise FileNotFoundError(f"No manifest at {m_file}: run `medialab init {input_video}` and fill in the translation first")
        print(f"[Pipeline] Found existing job manifest at: {m_file}")
        manifest = JobManifest.load(m_file)
    else:
        raise ValueError("Give a manifest or a video")

    if not input_video.is_absolute():
        input_video = ROOT_DIR / input_video
    if not input_video.exists():
        raise FileNotFoundError(f"Input video not found at {input_video}")

    manifest.project, manifest.title = project or manifest.project, title or manifest.title
    if clean_watermark is None:
        clean_watermark = manifest.clean_watermark
    speaker = speaker or manifest.speaker or DEFAULT_SPEAKER
    emotion = emotion or manifest.default_emotion or "calm"

    if not manifest.speech_segments:
        raise ValueError(
            f"Manifest '{manifest.name}' contains no speech_segments. "
            "Populate 'text' translations in manifest.json before running localization."
        )
    if all(not s.text.strip() for s in manifest.speech_segments):
        raise ValueError(
            f"Manifest '{manifest.name}' has {len(manifest.speech_segments)} speech_segments, "
            "but all 'text' fields are empty. Fill in Uzbek translations before running localization."
        )
    if clean_watermark and not manifest.watermark_bbox:
        raise ValueError(f"Manifest '{manifest.name}': clean_watermark needs watermark_bbox [x0, y0, x1, y1]")

    # 2. Where it goes, and the working directories (one job folder per video)
    platform = detect_platform_from_dimensions(*VideoBuilder._probe_dimensions(input_video))
    in_cyrillic = bool(manifest.project) and not job_project(manifest).latin
    out_master = Path(output_path) if output_path else output_file(manifest, vertical=platform.aspect_ratio == "9:16")
    j_dir = Path(job_dir) if job_dir else (ROOT_DIR / "data" / "jobs" / input_video.stem)
    work_stems_dir = j_dir / "audio" / "stems"
    work_navoiy_dir = j_dir / "audio" / "navoiy"
    work_mixed_dir = j_dir / "audio" / "mixed"
    work_subtitles_dir = j_dir / "subtitle_cards"
    clean_target = j_dir / f"{input_video.stem}_clean.mp4"
    for d in [work_stems_dir, work_navoiy_dir, work_mixed_dir, work_subtitles_dir]:
        d.mkdir(parents=True, exist_ok=True)

    print("=" * 65)
    print(f"🎬 AI Video Localization Pipeline: {input_video.name}")
    print(f"Job: {manifest.name} | Speaker: {speaker} | Emotion: {emotion} | CleanWatermark: {clean_watermark}")
    print(f"Subtitles: {'Burned-in' if burn_subtitles else 'Zero Burned-in (Pure Dubbing)'}")
    print("=" * 65)

    # Step 0: Clean Watermark / Hardcoded text using AI Inpainting
    visual_video = input_video
    if clean_watermark:
        if not clean_target.exists():
            print("\n[Step 0/6] Removing hardcoded watermark via AI Inpainting (Big-LaMa)...")
            remover = AIWatermarkRemover(
                manifest.watermark_bbox,
                mask_path=ROOT_DIR / manifest.watermark_mask if manifest.watermark_mask else None,  # an absolute path stays as it is
            )
            visual_video = remover.inpaint_video(input_video, clean_target, preserve_audio=False)
            del remover
            release_torch_memory()
        else:
            print(f"\n[Step 0/6] Using existing AI-inpainted clean video: {clean_target.name}")
            visual_video = clean_target

    # Step 1: Vocal Separation (Demucs)
    no_vocals = work_stems_dir / "no_vocals.wav"
    vocals = work_stems_dir / "vocals.wav"
    extracted_ref = work_stems_dir / "ref_speaker.wav"

    if not no_vocals.exists():
        print("\n[Step 1/6] Isolating background score & vocal stems via Demucs...")
        no_vocals, vocals = VocalSeparator.separate(input_video, work_stems_dir)
        VocalSeparator.extract_reference_clip(vocals, 12.5, 6.0, extracted_ref)
    else:
        print("\n[Step 1/6] Using cached background score & vocal stems.")

    # Determine reference prompt audio for voice cloning
    active_prompt_text = None
    if ref_wav and Path(ref_wav).exists():
        active_ref = Path(ref_wav)
        print(f"[Voice] Using explicit reference audio: {active_ref.name}")
    else:
        speaker_profile = SpeakerManager.get_speaker(speaker)
        active_ref = speaker_profile.resolved_audio_path
        active_prompt_text = speaker_profile.prompt_text
        print(f"[Voice] Active Voice Profile: '{speaker_profile.name}' (ID: {speaker_profile.id})")
        print(f"[Voice] Reference Audio: {active_ref} ({speaker_profile.duration:.2f}s)")
        if emotion == "default" and speaker_profile.default_emotion != "default":
            emotion = speaker_profile.default_emotion

    vocal_track = work_mixed_dir / "uzbek_vocals.wav"
    final_audio = work_mixed_dir / "uzbek_final_audio.wav"

    # Step 2: Speech Generation (segment by segment with Navoiy-TTS + Whisper QC)
    segments_to_synthesize = [s.to_dict() for s in manifest.speech_segments]
    cloner = create_tts_engine(
        tts_engine, voice=tts_voice, speaker=speaker,
        project_engine=manifest.tts_engine, project_voice=manifest.tts_voice,
    )
    if takes_dirname(cloner) != "navoiy":
        # Each engine/voice (or Navoiy checkpoint) keeps its own takes folder: models never mix takes.
        work_navoiy_dir = work_navoiy_dir.parent / takes_dirname(cloner)
        work_navoiy_dir.mkdir(parents=True, exist_ok=True)
    print(f"\n[Step 2/6] Synthesizing {len(segments_to_synthesize)} speech segments with TTS engine "
          f"'{engine_label(cloner)}' ({active_ref.name if cloner.name == 'navoiy' else 'catalogue voice'})...")
    try:
        timed_segments = cloner.generate_all_segments(
            segments_to_synthesize,
            active_ref,
            work_navoiy_dir,
            emotion=emotion,
            speed=speed,
            overwrite=force_tts,
            prompt_text=active_prompt_text,
            qc_check=qc_check,
            use_whisper=qc_check,
        )
    finally:
        del cloner
        WordAligner.unload()
        release_torch_memory()

    # Step 3: Render Subtitle Cards (if needed)
    cards_data = manifest.subtitle_cards or manifest.auto_generate_subtitle_cards()
    if burn_subtitles:
        if in_cyrillic:  # the voice text they are made from is always Latin
            from src.films.captions import to_cyr

            cards_data = [SubtitleCard(c.start, c.end, [to_cyr(line) for line in c.lines]) for c in cards_data]
        print(f"\n[Step 3/6] Rendering {len(cards_data)} subtitle cards in Remotion...")
        render_cards(cards_data, work_subtitles_dir, layout=manifest.layout or None)
    else:
        print("\n[Step 3/6] Skipping subtitle cards render (Pure Dubbing mode).")

    # Step 4: Audio Mixing & Broadcast Mastering
    print("\n[Step 4/6] Assembling synchronized audio track & broadcast mastering...")
    v_dur = VideoBuilder._get_video_duration(input_video)
    pieces = at_their_picture([s for s in manifest.speech_segments if s.text.strip()], timed_segments, v_dur, work_mixed_dir / "pieces")
    _, placed = AudioMixer.assemble_vocal_track_detailed(
        [(p.start, p.end, p.path) for p in pieces],
        total_duration=v_dur,
        output_path=vocal_track,
        min_gap=0.22,
        sequential=False,
    )
    bed = background_bed(no_vocals, vocals, manifest.original_voice, work_mixed_dir / "bed.wav")
    AudioMixer.mix(bed, vocal_track, final_audio, bg_volume=0.35, vocal_volume=1.55)

    # Step 5: Render Final Video (Zero burned-in subtitles by default)
    print("\n[Step 5/6] Building localized video...")
    layout_d = manifest.layout or {}
    overlay_x = layout_d.get("overlay_x")
    overlay_y = layout_d.get("overlay_y")

    if not burn_subtitles:
        print("[Pipeline] Rendering pure dubbed video (Visuals + Master Uzbek Audio)...")
        overlays = render_labels(manifest.labels, j_dir / "labels", scale=2.0 if resolution in ("4k", "2160p", "3840x2160") else 1.0)
        drawn = picture_key(Path(visual_video), overlays, resolution, sf.info(str(final_audio)).duration)
        if has_picture(j_dir / "picture.json", drawn, out_master):
            print("[Pipeline] The picture has not changed: only the sound is new")
            VideoBuilder.replace_audio(out_master, final_audio)
        else:
            VideoBuilder.build_dubbed(visual_video, final_audio, out_master, resolution=resolution, overlays=overlays)
    else:
        print("[Pipeline] Rendering full video with subtitle cards overlay...")
        VideoBuilder.build_full(
            video_path=visual_video,
            audio_path=final_audio,
            cards_dir=work_subtitles_dir,
            output_path=out_master,
            cards_timing=cards_data,
            overlay_x=overlay_x,
            overlay_y=overlay_y,
            mask_underlying=clean_watermark,
            resolution=resolution,
        )

    if platform.aspect_ratio != "9:16" and not burn_subtitles:  # every long video brings its subtitles as a file
        subtitle_file(manifest, [p.text for p in pieces], placed, v_dur, out_master, latin=not in_cyrillic)
    if (upload_text := j_dir / "upload" / "description.txt").exists():
        shutil.copyfile(upload_text, out_master.with_suffix(".txt"))

    # Step 6: Automated Thumbnail Generation
    print("\n[Step 6/6] Rendering the cover in Remotion...")
    master_thumb = out_master.with_suffix(".jpg")
    picture, lines, sizes, redrawn = cover_plan(manifest, visual_video)
    try:
        covers.render_cover(picture, master_thumb, platform=platform.thumbnail_platform, lines=lines, sizes=sizes, **redrawn)
        print(f"🖼️ Master Localized Thumbnail: {master_thumb}")
        VideoBuilder.embed_cover_art(out_master, master_thumb)
    except Exception as e:
        print(f"[Warning] Automated thumbnail generation notice: {e}")
    if not burn_subtitles:
        note_picture(j_dir / "picture.json", drawn, out_master)

    print("\n" + "=" * 65)
    print("✅ Localization Pipeline Completed Successfully!")
    print(f"📁 Master Output Video:     {out_master}")
    print(f"🖼️ Master Output Thumbnail: {master_thumb}")
    print("=" * 65)
    return out_master


def main():
    """Delegates execution to unified medialab CLI."""
    from src.cli import main as cli_main
    cli_main()


if __name__ == "__main__":
    main()
