#!/usr/bin/env python3
"""
Audio Engine for Medialab Super App.
Provides Demucs vocal separation, Whisper transcription, Navoiy-TTS voice synthesis,
silence trimming, timeline assembly, and broadcast mastering (EBU R128 -14 LUFS).
"""

from __future__ import annotations

from pathlib import Path
from typing import Any, List, Optional, Tuple

import soundfile as sf

ROOT_DIR = Path(__file__).resolve().parents[2]

from src.audio.audio_mixer import AudioMixer
from src.core.manifest import SpeechSegment
from src.voice.speaker_manager import SpeakerManager
from src.dubbing.transcriber import AudioTranscriber
from src.voice.tts import create_tts_engine, engine_label
from src.audio.vocal_separator import VocalSeparator


class AudioEngine:
    """Comprehensive neural and broadcast audio processing engine."""

    _cached_tts_engine: Any = None
    _cached_tts_key: Optional[str] = None

    @classmethod
    def get_tts_engine(cls, engine: Optional[str] = None, voice: Optional[str] = None,
                       speaker: Optional[str] = None) -> Any:
        """Return the selected TTS engine (any registered model), cached per engine+voice so a
        local model's ~2 GB weights are loaded once."""
        from src.voice.tts.registry import get_spec, resolve_engine_name, resolve_voice

        name = resolve_engine_name(engine)
        vid = resolve_voice(name, voice, speaker=speaker) if get_spec(name).kind == "cloud" else None
        key = f"{name}:{vid or ''}"
        if cls._cached_tts_engine is None or cls._cached_tts_key != key:
            cls._cached_tts_engine = create_tts_engine(name, voice=vid, speaker=speaker)
            cls._cached_tts_key = key
        return cls._cached_tts_engine

    @classmethod
    def unload_tts_engine(cls) -> None:
        """Release the cached TTS engine (and a local model's weights) from memory."""
        import gc

        cls._cached_tts_engine = None
        cls._cached_tts_key = None
        gc.collect()

    @staticmethod
    def separate(
        media_path: str | Path,
        output_dir: Optional[str | Path] = None,
    ) -> Tuple[Path, Path]:
        """
        Isolates vocal stem and clean instrumental background music using Meta Demucs.
        Returns: (no_vocals_path, vocals_path)
        """
        out_d = Path(output_dir) if output_dir else (ROOT_DIR / "data" / "audio" / "stems")
        return VocalSeparator.separate(media_path, out_d)

    @staticmethod
    def transcribe(
        media_path: str | Path,
        model_size: Optional[str] = None,
        language: Optional[str] = None,
    ) -> List[SpeechSegment]:
        """
        Transcribes speech from audio/video file with timestamps using OpenAI Whisper.
        """
        transcriber = AudioTranscriber(model_size=model_size)
        return transcriber.transcribe(media_path, language=language)

    @staticmethod
    def synthesize(
        text: str,
        speaker: Optional[str] = None,
        output_path: Optional[str | Path] = None,
        emotion: str = "calm",
        speed: float = 1.0,
        seed: int = 1986,
        qc_check: bool = False,
        engine: Optional[str] = None,
        voice: Optional[str] = None,
    ) -> Path:
        """
        Synthesizes native Uzbek speech with the selected TTS engine (`engine`: navoiy |
        elevenlabs | voicelab | ...; None = active engine from env / data/config/models.json).
        """
        speaker_profile = SpeakerManager.get_speaker(speaker)
        ref_wav = speaker_profile.resolved_audio_path

        if not output_path:
            out_file = ROOT_DIR / "data" / "audio" / f"speech_{speaker_profile.id}_{int(speed*100)}.wav"
        else:
            out_file = Path(output_path)
        out_file.parent.mkdir(parents=True, exist_ok=True)

        cloner = AudioEngine.get_tts_engine(engine, voice, speaker=speaker_profile.id)
        print(f"[AudioEngine] TTS engine: {engine_label(cloner)}")
        if qc_check:
            cloner.synthesize_with_qc(
                text=text,
                speaker_wav=ref_wav,
                output_path=out_file,
                emotion=emotion,
                speed=speed,
                seed=seed,
                prompt_text=speaker_profile.prompt_text,
                overwrite=True,
            )
        else:
            cloner.synthesize(
                text=text,
                speaker_wav=ref_wav,
                output_path=out_file,
                emotion=emotion,
                speed=speed,
                seed=seed,
                prompt_text=speaker_profile.prompt_text,
            )
        return out_file

    @staticmethod
    def master(
        background_path: str | Path,
        vocals_path: str | Path,
        output_path: str | Path,
        bg_volume: float = 0.35,
        vocal_volume: float = 1.55,
    ) -> Path:
        """
        Masters vocal and background stems into broadcast-grade EBU R128 (-14 LUFS)
        audio track with dynamic sidechain ducking and parametric EQ.
        """
        return AudioMixer.mix(
            background_music_path=background_path,
            vocal_track_path=vocals_path,
            output_path=output_path,
            bg_volume=bg_volume,
            vocal_volume=vocal_volume,
        )

    @staticmethod
    def trim_silence(
        audio_path: str | Path,
        output_path: str | Path,
    ) -> Path:
        """Trims leading and trailing silence and breath artifacts from audio."""
        data, sr = sf.read(str(audio_path))
        trimmed = AudioMixer.trim_silence(data, sr)
        out_p = Path(output_path)
        out_p.parent.mkdir(parents=True, exist_ok=True)
        sf.write(str(out_p), trimmed, sr)
        return out_p

    @staticmethod
    def enhance_voice(
        media_path: str | Path,
        output_path: str | Path,
    ) -> Path:
        """Polish spoken microphone voice with broadcast EQ and -14 LUFS loudness normalization."""
        from src.media.video_editor import VideoEditor

        return VideoEditor.enhance_voice(media_path, output_path)

    @staticmethod
    def fade_audio(
        media_path: str | Path,
        output_path: str | Path,
        *,
        fade_in: float = 0.35,
        fade_out: float = 0.60,
    ) -> Path:
        """Apply smooth audio fade-in and fade-out curves on audio or video files."""
        from src.media.video_editor import VideoEditor

        return VideoEditor.fade_audio(media_path, output_path, fade_in=fade_in, fade_out=fade_out)
