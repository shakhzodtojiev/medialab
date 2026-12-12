"""
Medialab command line (`./medialab`, `python -m src.cli`).

    app.py              parser and dispatch
    commands/system     status, formats
    commands/media      download, probe, video, audio, image, subtitles
    commands/dubbing    transcribe, init, auto-subtitles, run, cover
    commands/voice      voices, models (+ global --tts-* / --use-model flags)
    commands/films      remotion (MedKit)
"""

from src.cli.app import main
from src.cli.commands.dubbing import cmd_auto_subtitles, cmd_cover, cmd_init, cmd_run, cmd_transcribe
from src.cli.commands.films import cmd_remotion
from src.cli.commands.media import _build_ytdlp_format, cmd_audio, cmd_download, cmd_image, cmd_probe, cmd_subtitles, cmd_video
from src.cli.commands.system import cmd_formats, cmd_status
from src.cli.commands.voice import _apply_model_flags, cmd_models, cmd_voices

__all__ = [
    "main", "cmd_status", "cmd_formats", "cmd_download", "cmd_probe", "cmd_video", "cmd_audio", "cmd_image",
    "cmd_subtitles", "cmd_transcribe", "cmd_init", "cmd_auto_subtitles", "cmd_run", "cmd_cover", "cmd_voices",
    "cmd_models", "cmd_remotion", "_apply_model_flags", "_build_ytdlp_format",
]
