"""The ./medialab command line: argument parser and dispatch (commands live in src/cli/commands/)."""

from __future__ import annotations

import argparse
import sys

from src.core.config import DEFAULT_SPEAKER
from src.cli.commands.system import cmd_status, cmd_formats, cmd_styles
from src.cli.commands.media import cmd_download, cmd_probe, cmd_video, cmd_audio, cmd_image, cmd_subtitles, cmd_refs
from src.cli.commands.dubbing import cmd_transcribe, cmd_init, cmd_auto_subtitles, cmd_run, cmd_cover
from src.cli.commands.voice import cmd_voices, _apply_model_flags, cmd_models
from src.cli.commands.films import cmd_remotion, cmd_article


def main():
    from src.core.platforms import FORMAT_CHOICES

    parser = argparse.ArgumentParser(
        prog="medialab",
        description="medialab: Uzbek medical videos rendered in Remotion, plus dubbing, voices and media tools.",
    )
    subparsers = parser.add_subparsers(dest="subcommand", help="Available Commands")

    # Command: status
    subparsers.add_parser("status", help="Inspect system health, neural models, voices, and active jobs")


    # Command: formats
    subparsers.add_parser("formats", help="Show supported YouTube & Instagram video/thumbnail presets")

    # Command: styles (every video style by its unique name: golden, neon, paper, ...)
    p_styles = subparsers.add_parser("styles", help="List every video style by its unique name, or show one and how to render it")
    p_styles.add_argument("name", nargs="?", help="Style name, e.g. golden, neon, paper (omit to list all)")

    # Command: refs (style references: Pinterest boards and saved pictures/clips the videos should resemble)
    p_refs = subparsers.add_parser("refs", help="Style references in references/: list them, stills of a clip, Pinterest boards, YouTube videos")
    refs_sub = p_refs.add_subparsers(dest="refs_cmd")
    refs_sub.add_parser("list", help="Every reference set with its pictures and clips (default)")
    r_fr = refs_sub.add_parser("frames", help="Stills spread over a clip, to look at its motion and cuts")
    r_fr.add_argument("clip", help="A clip in references/")
    r_fr.add_argument("--n", type=int, default=8, help="How many stills (default 8)")
    r_pin = refs_sub.add_parser("pinterest", help="Copy your own Pinterest boards at full size (official API, PINTEREST_ACCESS_TOKEN)")
    r_pin.add_argument("--board", default=None, help="Only this board (default: every board)")
    r_yt = refs_sub.add_parser("youtube", help="A YouTube video, Short or playlist as a reference, up to 4K, with stills")
    r_yt.add_argument("url", help="YouTube video, Shorts or playlist URL")
    r_yt.add_argument("--name", default=None, help="Reference set (folder in references/; default: youtube)")
    r_yt.add_argument("--quality", default="4k", choices=["4k", "2k", "1080", "best"], help="Maximum quality (default 4k)")
    r_yt.add_argument("--start", default=None, help="Only from here: seconds or m:ss (e.g. 1:15)")
    r_yt.add_argument("--end", default=None, help="Only up to here: seconds or m:ss")
    r_yt.add_argument("--playlist", action="store_true", help="Every video of a playlist URL")
    r_yt.add_argument("--frames", type=int, default=12, help="Stills per video to study it (default 12, 0 = none)")
    r_yt.add_argument("--cookies-from-browser", default=None, help="Browser (chrome, safari) for age-restricted videos")

    # Command: download
    p_dl = subparsers.add_parser("download", help="Download YouTube video in 4K or best quality")
    p_dl.add_argument("url", help="YouTube video URL")
    p_dl.add_argument("--quality", default="4k", choices=["4k", "2k", "1080", "best"], help="Maximum video quality")
    p_dl.add_argument("--output-dir", default=None, help="Output directory (default: data/input/)")
    p_dl.add_argument("--init", action="store_true", help="Automatically initialize translation job after download")
    p_dl.add_argument("--speaker", default=None, help=f"Default voice profile if initializing (default: active or {DEFAULT_SPEAKER})")
    p_dl.add_argument("--cookies-from-browser", default=None, help="Optional browser name (e.g. chrome, safari) for age-restricted/auth videos")

    # Command: probe
    p_probe = subparsers.add_parser("probe", help="Inspect video resolution, aspect ratio and layout")
    p_probe.add_argument("video", help="Path to video file")

    # Command: transcribe
    p_trans = subparsers.add_parser("transcribe", help="Transcribe foreign speech via Whisper")
    p_trans.add_argument("media", help="Path to video or audio file")
    p_trans.add_argument("--model", default=None, choices=["tiny", "base", "small", "medium"], help="Whisper model size (small+ recommended; tiny/base mis-hear technical terms)")
    p_trans.add_argument("--lang", default=None, help="Language code (e.g. en, ru, tr)")

    # Command: init
    p_init = subparsers.add_parser("init", help="Initialize a translation job for a new video")
    p_init.add_argument("video", help="Path to input video to translate")
    p_init.add_argument("--speaker", default=None, help=f"Default voice profile (default: active or {DEFAULT_SPEAKER})")
    p_init.add_argument("--model", default=None, help="Whisper model for transcription (default: models slot 'transcriber')")
    p_init.add_argument("--lang", default=None, help="Source audio language code (e.g. en, ru, tr)")
    p_init.add_argument("--clean-watermark", action="store_true", help="Enable Big-LaMa watermark removal in manifest")
    p_init.add_argument("--no-transcribe", action="store_true", help="Skip automatic Whisper speech transcription")

    # Command: auto-subtitles
    p_subs = subparsers.add_parser("auto-subtitles", help="Regenerate subtitle cards from manifest segments")
    p_subs.add_argument("manifest", help="Path to job manifest JSON")
    p_subs.add_argument("--max-chars", type=int, default=26, help="Max characters per line before splitting")

    # Command: run
    p_run = subparsers.add_parser("run", help="Run full dubbing & localization pipeline")
    p_run.add_argument("target", help="Path to job manifest JSON or input video MP4")
    p_run.add_argument("--speaker", default=None, help=f"Override voice profile (default: manifest or {DEFAULT_SPEAKER})")
    p_run.add_argument("--emotion", default=None, help="Override emotion preset (calm, warm, happy, etc.)")
    p_run.add_argument("--speed", type=float, default=1.0, help="Speech tempo multiplier")
    p_run.add_argument("--resolution", default=None, choices=["1080p", "4k", "2160p"], help="Target video output resolution")
    p_run.add_argument("--output", default=None, help="Custom output MP4 path (default: ~/Downloads/medialab/video.mp4)")
    p_run.add_argument("--clean-watermark", action="store_true", default=None, help="Enable Big-LaMa watermark removal")
    p_run.add_argument("--force-tts", action="store_true", help="Force re-synthesis of speech segments")
    p_run.add_argument("--no-qc", action="store_true", help="Skip automated Whisper QC loop (not recommended)")
    p_run.add_argument("--burn-subtitles", action="store_true", default=False, help="Burn subtitle cards onto video (default: False, pure dubbing)")

    # Command: thumbnail
    p_thumb = subparsers.add_parser("cover", aliases=["thumbnail"], help="Cover of a dubbed video (Remotion DubCover), any platform")
    p_thumb.add_argument("target", nargs="?", default=None, help="Base image, video, or YouTube URL")
    p_thumb.add_argument("--platform", default="youtube", choices=["youtube", "instagram", "reels", "shorts", "feed", "square", "all"],
                         help="youtube 16:9, instagram/square 1:1, reels/shorts 9:16, feed 4:5, or all")
    p_thumb.add_argument("--timestamp", type=float, default=None, help="Extract frame at specific timestamp from video")
    p_thumb.add_argument("--candidates", action="store_true", help="Extract candidate frames across video duration")
    p_thumb.add_argument("--variant", default="1", choices=["1", "2", "3", "4"], help="Preset layout variant (1-4, default: 1)")
    p_thumb.add_argument("--all", action="store_true", help="Generate all 4 preset variants")
    p_thumb.add_argument("--text1", default=None, help="Custom text for Box 1 (Orange)")
    p_thumb.add_argument("--text2", default=None, help="Custom text for Box 2 (White)")
    p_thumb.add_argument("--text3", default=None, help="Custom text for Box 3 (Orange)")

    # Command: voices
    p_v = subparsers.add_parser("voices", help="Manage multi-speaker voice profiles")
    v_subs = p_v.add_subparsers(dest="voice_cmd")

    v_subs.add_parser("list", help="List registered voices")
    v_add = v_subs.add_parser("add", help="Add speaker from audio file")
    v_add.add_argument("--name", required=True, help="Speaker display name")
    v_add.add_argument("--audio", required=True, help="Path to reference WAV/MP3")
    v_add.add_argument("--id", default=None, help="Unique slug ID")
    v_add.add_argument("--description", default="", help="Profile description")
    v_add.add_argument("--prompt-text", default="", help="Transcript of reference audio for zero-shot cloning")
    v_add.add_argument("--transcribe", action="store_true", help="Auto-transcribe prompt_text via Whisper if omitted")
    v_add.add_argument("--emotion", default="calm", help="Default emotion")

    v_vid = v_subs.add_parser("from-video", help="Extract voice from video clip")
    v_vid.add_argument("--video", required=True, help="Path to video")
    v_vid.add_argument("--name", required=True, help="Speaker display name")
    v_vid.add_argument("--start", type=float, default=0.0, help="Start offset in seconds")
    v_vid.add_argument("--duration", type=float, default=6.0, help="Duration in seconds")
    v_vid.add_argument("--id", default=None, help="Unique slug ID")
    v_vid.add_argument("--description", default="", help="Profile description")
    v_vid.add_argument("--prompt-text", default="", help="Transcript of extracted clip for zero-shot cloning")
    v_vid.add_argument("--transcribe", action="store_true", help="Auto-transcribe prompt_text via Whisper if omitted")
    v_vid.add_argument("--emotion", default="calm", help="Default emotion")

    v_def = v_subs.add_parser("default", help="Set default speaker profile")
    v_def.add_argument("speaker", help="Speaker name or ID")

    v_test = v_subs.add_parser("test", help="Synthesize test speech for speaker")
    v_test.add_argument("speaker", help="Speaker name or ID")
    v_test.add_argument("--text", default="Jimlik orzularni asraydi.", help="Test text to speak")

    # Domain Group: video
    p_video_group = subparsers.add_parser("video", help="Video engine: probe, trim, extract-audio, compress, upscale-ai")
    video_subs = p_video_group.add_subparsers(dest="video_cmd")
    p_vg_probe = video_subs.add_parser("probe", help="Inspect video metadata and layout")
    p_vg_probe.add_argument("video", help="Path to video file")

    p_vg_trim = video_subs.add_parser("trim", help="Zero-loss stream trimming")
    p_vg_trim.add_argument("video", help="Path to input video")
    p_vg_trim.add_argument("--start", type=float, default=0.0, help="Start time in seconds")
    p_vg_trim.add_argument("--duration", type=float, default=None, help="Duration in seconds")
    p_vg_trim.add_argument("--output", default=None, help="Output trimmed video path")

    p_vg_ext = video_subs.add_parser("extract-audio", help="Extract pristine audio stream")
    p_vg_ext.add_argument("video", help="Path to input video")
    p_vg_ext.add_argument("--output", default=None, help="Output audio path (.wav or .mp3)")
    p_vg_ext.add_argument("--sample-rate", type=int, default=48000, help="Audio sample rate (default 48000)")

    p_vg_frame = video_subs.add_parser("extract-frame", help="Extract video frame at timestamp or auto-pick best")
    p_vg_frame.add_argument("video", help="Path to input video")
    p_vg_frame.add_argument("--timestamp", type=float, default=None, help="Timestamp in seconds (default: auto best)")
    p_vg_frame.add_argument("--output", default=None, help="Output image path (.jpg)")

    p_vg_cands = video_subs.add_parser("extract-candidates", help="Extract preview candidate frames across video")
    p_vg_cands.add_argument("video", help="Path to input video")
    p_vg_cands.add_argument("--count", type=int, default=6, help="Number of candidate frames")
    p_vg_cands.add_argument("--output-dir", default=None, help="Output directory for candidate frames")

    p_vg_comp = video_subs.add_parser("compress", help="Compress video for web/social")
    p_vg_comp.add_argument("video", help="Path to input video")
    p_vg_comp.add_argument("--output", default=None, help="Output compressed video path")
    p_vg_comp.add_argument("--quality", choices=["high", "medium", "low"], default="medium", help="Compression quality")
    p_vg_comp.add_argument("--resolution", choices=["1080p", "720p", "480p"], default=None, help="Target resolution")

    p_vg_up = video_subs.add_parser("upscale-ai", help="AI Super-Resolution 4K upscaler via Real-ESRGAN")
    p_vg_up.add_argument("video", help="Path to input video")
    p_vg_up.add_argument("--output", default=None, help="Output 4K video path")
    p_vg_up.add_argument("--scale", type=int, default=2, choices=[2, 3, 4], help="Upscaling factor (default: 2 for 1080p->4K)")
    p_vg_up.add_argument("--model", default=None, choices=["realesr-animevideov3", "realesrgan-x4plus-anime", "realesrgan-x4plus"], help="Real-ESRGAN model architecture")
    p_vg_up.add_argument("--bitrate", default="35000k", help="Video bitrate (default: 35000k for broadcast 4K)")
    p_vg_up.add_argument("--audio", default=None, help="Optional external audio track to multiplex")
    p_vg_up.add_argument("--start", type=float, default=None, help="Start offset in seconds (for clipping/preview)")
    p_vg_up.add_argument("--duration", type=float, default=None, help="Duration in seconds (for clipping/preview)")

    p_vg_br = video_subs.add_parser("broll", help="Insert B-Roll footage over A-Roll video (fullscreen or PiP)")
    p_vg_br.add_argument("a_roll", help="Main speaker / A-Roll video")
    p_vg_br.add_argument("b_roll", help="B-Roll cutaway clip")
    p_vg_br.add_argument("--start", type=float, default=0.0, help="Insert timestamp on A-Roll (seconds)")
    p_vg_br.add_argument("--duration", type=float, default=None, help="B-Roll duration in seconds")
    p_vg_br.add_argument("--mode", choices=["fullscreen", "pip"], default="fullscreen", help="B-Roll layout mode")
    p_vg_br.add_argument("--pip-pos", choices=["top-right", "top-left", "bottom-right", "bottom-left"], default="top-right", help="PiP corner")
    p_vg_br.add_argument("--output", default=None, help="Output MP4 path")

    p_vg_jc = video_subs.add_parser("jumpcut", help="Remove dead-air silences (Auto Jump-Cut)")
    p_vg_jc.add_argument("video", help="Path to input video")
    p_vg_jc.add_argument("--threshold", default="-34dB", help="Silence dB threshold (default: -34dB)")
    p_vg_jc.add_argument("--min-silence", type=float, default=0.45, help="Minimum pause length in seconds")
    p_vg_jc.add_argument("--output", default=None, help="Output MP4 path")

    p_vg_cat = video_subs.add_parser("concat", help="Join clips end to end with hard cuts")
    p_vg_cat.add_argument("clips", nargs="+", help="2 or more video clips in order")
    p_vg_cat.add_argument("--output", default=None, help="Output merged MP4 path")

    p_vg_gr = video_subs.add_parser("grade", help="Apply cinematic color grading LUT preset")
    p_vg_gr.add_argument("video", help="Path to input video")
    p_vg_gr.add_argument("--preset", choices=["cinematic", "noir", "warm_editorial", "vibrant_reels", "clean_studio"], default="cinematic", help="Color look")
    p_vg_gr.add_argument("--output", default=None, help="Output MP4 path")

    p_vg_sp = video_subs.add_parser("speed", help="Change video & pitch-safe audio speed (0.25x..4.0x)")
    p_vg_sp.add_argument("video", help="Path to input video")
    p_vg_sp.add_argument("--factor", type=float, default=1.25, help="Speed multiplier (e.g. 0.5 or 1.5)")
    p_vg_sp.add_argument("--output", default=None, help="Output MP4 path")

    p_vg_rf = video_subs.add_parser("reframe", help="Smart reframe video for YouTube (16:9) or Instagram (9:16/4:5/1:1)")
    p_vg_rf.add_argument("video", help="Path to input video")
    p_vg_rf.add_argument("--platform", choices=FORMAT_CHOICES, default="instagram", help="Target platform")
    p_vg_rf.add_argument("--crop", action="store_true", help="Tight center crop instead of blurred ambient background fill")
    p_vg_rf.add_argument("--smart-track", action="store_true", help="Auto-track active speaker/subject across frames for full-bleed crop")
    p_vg_rf.add_argument("--output", default=None, help="Output MP4 path")

    # Domain Group: audio
    p_audio_group = subparsers.add_parser("audio", help="Audio engine: separate, transcribe, synthesize, master")
    audio_subs = p_audio_group.add_subparsers(dest="audio_cmd")

    p_ag_sep = audio_subs.add_parser("separate", help="Separate stems via Meta Demucs")
    p_ag_sep.add_argument("media", help="Path to audio or video")
    p_ag_sep.add_argument("--output-dir", default=None, help="Output stems directory")

    p_ag_tra = audio_subs.add_parser("transcribe", help="Transcribe speech via Whisper")
    p_ag_tra.add_argument("media", help="Path to audio or video")
    p_ag_tra.add_argument("--model", default=None, choices=["tiny", "base", "small", "medium"], help="Whisper model")
    p_ag_tra.add_argument("--lang", default=None, help="Language code")

    p_ag_syn = audio_subs.add_parser("synthesize", help="Synthesize authentic Uzbek speech")
    p_ag_syn.add_argument("text", help="Text to speak")
    p_ag_syn.add_argument("--speaker", default=None, help=f"Voice profile (default: active or {DEFAULT_SPEAKER})")
    p_ag_syn.add_argument("--output", default=None, help="Output WAV path")
    p_ag_syn.add_argument("--emotion", default="calm", help="Emotion preset")
    p_ag_syn.add_argument("--speed", type=float, default=1.0, help="Speech tempo")

    p_ag_mas = audio_subs.add_parser("master", help="Broadcast mastering (EBU R128 -14 LUFS)")
    p_ag_mas.add_argument("--background", required=True, help="Background music WAV/MP3")
    p_ag_mas.add_argument("--vocals", required=True, help="Dubbed vocal WAV")
    p_ag_mas.add_argument("--output", required=True, help="Output mastered audio WAV")
    p_ag_mas.add_argument("--bg-volume", type=float, default=0.35, help="Background music gain")
    p_ag_mas.add_argument("--vocal-volume", type=float, default=1.55, help="Vocal gain")

    p_ag_enh = audio_subs.add_parser("enhance", help="Apply broadcast EQ + -14 LUFS loudness polish to audio/video")
    p_ag_enh.add_argument("media", help="Path to input WAV/MP3/MP4")
    p_ag_enh.add_argument("--output", default=None, help="Output enhanced file path")

    p_ag_fd = audio_subs.add_parser("fade", help="Apply smooth fade-in / fade-out curves")
    p_ag_fd.add_argument("media", help="Path to input audio/video")
    p_ag_fd.add_argument("--fade-in", type=float, default=0.35, help="Fade-in seconds")
    p_ag_fd.add_argument("--fade-out", type=float, default=0.60, help="Fade-out seconds")
    p_ag_fd.add_argument("--output", default=None, help="Output file path")

    # Domain Group: image
    p_img_group = subparsers.add_parser("image", help="Image engine: thumbnail, optimize, crop, upscale-ai")
    img_subs = p_img_group.add_subparsers(dest="image_cmd")

    p_ig_th = img_subs.add_parser("thumbnail", help="Generate localized YouTube & social thumbnails")
    p_ig_th.add_argument("target", nargs="?", default=None, help="Base image or video")
    p_ig_th.add_argument(
        "--platform",
        default="youtube",
        choices=["youtube", "instagram", "reels", "shorts", "feed", "square", "all"],
        help="Target platform (youtube, instagram, reels, shorts, feed, square, all)",
    )
    p_ig_th.add_argument("--timestamp", type=float, default=None, help="Extract frame at specific timestamp from video")
    p_ig_th.add_argument("--candidates", action="store_true", help="Extract candidate frames across video duration")
    p_ig_th.add_argument("--variant", default="1", choices=["1", "2", "3", "4"], help="Preset variant")
    p_ig_th.add_argument("--all", action="store_true", help="Generate all 4 variants")
    p_ig_th.add_argument("--text1", default=None, help="Box 1 text")
    p_ig_th.add_argument("--text2", default=None, help="Box 2 text")
    p_ig_th.add_argument("--text3", default=None, help="Box 3 text")

    p_ig_opt = img_subs.add_parser("optimize", help="Compress and optimize image")
    p_ig_opt.add_argument("image", help="Path to input image")
    p_ig_opt.add_argument("--output", default=None, help="Output image path")
    p_ig_opt.add_argument("--max-width", type=int, default=1920, help="Max image width")
    p_ig_opt.add_argument("--quality", type=int, default=90, help="Image quality (1-100)")

    p_ig_crop = img_subs.add_parser("crop", help="Crop image to social aspect ratio")
    p_ig_crop.add_argument("image", help="Path to input image")
    p_ig_crop.add_argument("--ratio", choices=["1:1", "16:9", "9:16", "4:5"], default="1:1", help="Aspect ratio")
    p_ig_crop.add_argument("--output", default=None, help="Output cropped image path")

    p_ig_up = img_subs.add_parser("upscale-ai", help="AI Super-Resolution upscaler via Real-ESRGAN")
    p_ig_up.add_argument("image", help="Path to input image")
    p_ig_up.add_argument("--output", default=None, help="Output upscaled image path")
    p_ig_up.add_argument("--scale", type=int, default=2, choices=[2, 3, 4], help="Upscaling factor (default: 2)")
    p_ig_up.add_argument("--model", default=None, choices=["realesr-animevideov3", "realesrgan-x4plus-anime", "realesrgan-x4plus"], help="Real-ESRGAN model architecture")

    # Domain Group: subtitles
    p_sub_group = subparsers.add_parser("subtitles", help="Subtitles engine: export-srt, export-vtt")
    sub_subs = p_sub_group.add_subparsers(dest="subtitles_cmd")

    p_sg_srt = sub_subs.add_parser("export-srt", help="Export manifest to standard SRT")
    p_sg_srt.add_argument("manifest", help="Path to job manifest JSON")
    p_sg_srt.add_argument("--output", default=None, help="Output .srt path")

    p_sg_vtt = sub_subs.add_parser("export-vtt", help="Export manifest to standard WebVTT")
    p_sg_vtt.add_argument("manifest", help="Path to job manifest JSON")
    p_sg_vtt.add_argument("--output", default=None, help="Output .vtt path")

    # Command: article (a clinic article -> draft DocFilm shots.json in the golden style)
    p_art = subparsers.add_parser("article", help="Draft a golden-style DocFilm (shots.json) from a clinic article")
    p_art.add_argument("source", help="Article page URL, or a local .html / .md / .json file")
    p_art.add_argument("--job", default=None, help="Job name (default: article_<slug>) -> data/jobs/<job>/")
    p_art.add_argument("--max-words", type=int, default=450, help="Narration word budget (~450 = 3 min)")
    p_art.add_argument("--max-chapters", type=int, default=6, help="Numbered chapters, one per article section (max 8)")
    p_art.add_argument("--force", action="store_true", help="Replace an existing shots.json")

    # Command: remotion (MedKit: Python storyboard -> Remotion templates -> 4K, original audio kept)
    p_rm = subparsers.add_parser("remotion", help="Render a storyboard with the Remotion MedKit templates (reuses existing narration)")
    rm_subs = p_rm.add_subparsers(dest="remotion_cmd")
    rm_subs.add_parser("icons", help="List the MedKit pictogram names (SVG in studio/src/medkit/art/icons.tsx)")
    rm_exp = rm_subs.add_parser("export", help="Write studio/public/jobs/<name>/props.json (+ copy narration audio)")
    rm_exp.add_argument("storyboard", help="Resolved storyboard.json (scenes with start/end)")
    rm_exp.add_argument("--audio", default=None, help="Narration: a WAV/M4A, or a finished video whose audio is stream-copied")
    rm_exp.add_argument("--name", default=None, help="Job name (default: storyboard folder name)")
    rm_ren = rm_subs.add_parser("render", help="Render an exported job; master = 4K, QA-gated, original audio muxed bit-exact")
    rm_ren.add_argument("name", help="Job name used at export")
    rm_ren.add_argument("--output", default=None, help="Final MP4 path (default: ~/Downloads/medialab/<title>/<title>.mp4, ' (new)' if taken)")
    rm_ren.add_argument("--composition", default="MedExplainer",
                        help="Remotion composition id (default MedExplainer, the storyboard film)")
    rm_ren.add_argument("--title", default=None, help="Publish title = file name in ~/Downloads/medialab (default: job name)")
    rm_ren.add_argument("--scale", type=float, default=2.0, help="2 = 3840x2160 (default), 1 = 1080p")
    rm_ren.add_argument("--concurrency", type=int, default=None)
    rm_ren.add_argument("--draft", action="store_true", help="Fast 1080p preview, no QA gate")
    rm_ren.add_argument("--frames", default=None, help="Frame range preview, e.g. 3440-3475")
    rm_ren.add_argument("--audio-source", default=None, help="Video whose audio must match bit-for-bit")
    rm_ren.add_argument("--cover", default=None, help="Cover art JPG to embed (default: ~/Downloads/medialab/thumbnail.jpg if present)")
    rm_ren.add_argument("--lambda", dest="use_lambda", action="store_true",
                        help="Render on Remotion Lambda (AWS); audio stays local and is muxed after")
    rm_ren.add_argument("--frames-per-lambda", type=int, default=None)
    rm_ren.add_argument("--max-lambdas", type=int, default=9, help="Stay under the AWS concurrency limit (new accounts: 10)")
    rm_subs.add_parser("lambda-deploy", help="Upload the studio bundle to S3 (run after any template change); job audio is never uploaded")
    rm_th = rm_subs.add_parser("thumbnail", help="Render the film's one cover in Remotion: 3840x2160 JPG under 2 MB")
    rm_th.add_argument("--output", default=None, help="Default: beside the film (<title>/<title>.jpg) with one --video, else ~/Downloads/medialab/thumbnail.jpg")
    rm_th.add_argument("--video", nargs="*", default=None, help="Film(s) to embed the cover into (default: the one film in ~/Downloads/medialab)")
    rm_th.add_argument("--no-embed", action="store_true", help="Only write the JPG")
    rm_th.add_argument("--variant", default="question", choices=["question", "solution", "recovery", "process"],
                       help="Layout: question = symptom question (default), solution = before/after, recovery = recovery numbers, "
                            "process = how the operation goes (step-by-step film)")
    rm_th.add_argument("--brand-name", default=None, help="Channel name pill (default: ПРОСТАТА БЕЗИ АДЕНОМАСИ)")
    rm_th.add_argument("--tag", default=None, help="Ribbon text: the operation name (default: HoLEP АМАЛИЁТИ)")
    rm_pub = rm_subs.add_parser("publish", help="QA-gate a *.qa_pending.mp4 and move it to its final path")
    rm_pub.add_argument("pending")
    rm_pub.add_argument("--output", required=True)
    rm_pub.add_argument("--audio-source", default=None)
    rm_pub.add_argument("--cover", default=None)

    # Command: models (pick any TTS model at any time)
    p_models = subparsers.add_parser("models", help="Choose the TTS model/engine and voice (navoiy, elevenlabs, voicelab, ...)")
    m_subs = p_models.add_subparsers(dest="models_cmd")
    m_subs.add_parser("list", help="List engines and show the active one")
    m_use = m_subs.add_parser("use", help="Set the default TTS engine (persisted in data/config/models.json)")
    m_use.add_argument("engine", help="Engine name (navoiy, elevenlabs, voicelab)")
    m_use.add_argument("--voice", default=None, help="Default voice alias or voice id for this engine")
    m_use.add_argument("--model", default=None, help="Default model id for this engine (e.g. eleven_v4, lison-v2)")
    m_voi = m_subs.add_parser("voices", help="List voice aliases of an engine")
    m_voi.add_argument("engine", nargs="?", default=None, help="Engine name (default: active)")
    m_voi.add_argument("--remote", action="store_true", help="Also fetch the provider's Uzbek catalogue (VoiceLab)")
    m_add = m_subs.add_parser("add-voice", help="Register a voice alias for an engine")
    m_add.add_argument("engine")
    m_add.add_argument("alias")
    m_add.add_argument("voice_id")
    m_subs.add_parser("slots", help="Show every non-TTS model slot (STT, aligner, Uzbek ASR, separator, upscaler, inpaint)")
    m_set = m_subs.add_parser("set", help="Choose the model of a slot (persisted in data/config/models.json)")
    m_set.add_argument("slot", help="transcriber | speaker_transcriber | aligner | uzbek_asr | separator | upscaler | inpaint")
    m_set.add_argument("model", help="Model name, HF id or local path")
    m_reset = m_subs.add_parser("reset", help="Reset a model slot to its built-in default")
    m_reset.add_argument("slot")
    m_test = m_subs.add_parser("test", help="Speak a short test sentence with an engine/voice")
    m_test.add_argument("--engine", default=None, help="Engine name (default: active)")
    m_test.add_argument("--voice", default=None, help="Voice alias or id (cloud engines)")
    m_test.add_argument("--speaker", default=None, help="Speaker profile (navoiy)")
    m_test.add_argument("--text", default="Jimlik orzularni asraydi.", help="Text to speak")
    m_test.add_argument("--output", default=None, help="Output WAV path")

    parser.epilog = ("Model selection for any command: --tts-engine NAME --tts-voice VOICE --tts-model MODEL, "
                     "--use-model SLOT=MODEL (or `medialab models use NAME` / `models set SLOT MODEL` to persist).")
    args = parser.parse_args(_apply_model_flags(sys.argv[1:]))

    if not args.subcommand:
        parser.print_help()
        sys.exit(0)

    dispatch = {
        "status": cmd_status,
        "formats": cmd_formats,
        "styles": cmd_styles,
        "download": cmd_download,
        "refs": cmd_refs,
        "probe": cmd_probe,
        "transcribe": cmd_transcribe,
        "init": cmd_init,
        "auto-subtitles": cmd_auto_subtitles,
        "run": cmd_run,
        "cover": cmd_cover,
        "thumbnail": cmd_cover,
        "voices": cmd_voices,
        "video": cmd_video,
        "audio": cmd_audio,
        "image": cmd_image,
        "subtitles": cmd_subtitles,
        "models": cmd_models,
        "remotion": cmd_remotion,
        "article": cmd_article,
    }

    handler = dispatch.get(args.subcommand)
    if handler:
        handler(args)
    else:
        parser.print_help()
