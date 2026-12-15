#!/usr/bin/env python3
"""
Speaker & Voice Profile Manager for Navoiy-TTS and CosyVoice2.
Allows registering, naming, storing, and selecting multi-speaker voice cloning profiles.
"""

from __future__ import annotations

import argparse
import datetime
import json
import math
import re
import shutil
import sys
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import numpy as np
import scipy.signal
import soundfile as sf

# Project root
ROOT_DIR = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT_DIR))

from src.core.config import (
    DATA_DIR,
    DEFAULT_SPEAKER,
    STEMS_DIR,
    VOICES_DIR,
)
from src.core.media_utils import run_checked


def slugify_speaker_id(text: str) -> str:
    """Normalizes a speaker name into a clean, safe alphanumeric ID/slug."""
    text = text.strip().lower()
    text = re.sub(r"[\s\-\.]+", "_", text)
    text = re.sub(r"[^\w_]", "", text)
    return text.strip("_")


@dataclass
class SpeakerProfile:
    id: str
    name: str
    audio_path: str  # Relative to project root or absolute
    description: str = ""
    prompt_text: str = ""
    default_emotion: str = "calm"
    engine: str = "navoiy"
    duration: float = 0.0
    sample_rate: int = 24000
    created_at: str = ""
    # Catalogue voices of this speaker on cloud engines, e.g. {"elevenlabs": "<voice_id>"}
    voices: Dict[str, str] = field(default_factory=dict)

    @property
    def resolved_audio_path(self) -> Path:
        p = Path(self.audio_path)
        if not p.is_absolute():
            return ROOT_DIR / p
        return p

    def exists(self) -> bool:
        return self.resolved_audio_path.exists()

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict) -> SpeakerProfile:
        return cls(
            id=data["id"],
            name=data["name"],
            audio_path=data["audio_path"],
            description=data.get("description", ""),
            prompt_text=data.get("prompt_text", ""),
            default_emotion=data.get("default_emotion", "calm"),
            engine=data.get("engine", "navoiy"),
            duration=float(data.get("duration", 0.0)),
            sample_rate=int(data.get("sample_rate", 24000)),
            created_at=data.get("created_at", ""),
            voices=dict(data.get("voices") or {}),
        )


class SpeakerManager:
    """
    Central Manager for Voice Cloning Profiles in medialab.
    Manages registering, retrieving, and organizing multi-speaker references.
    """

    VOICES_DIR = VOICES_DIR
    REGISTRY_FILE = VOICES_DIR / "voices.json"
    TARGET_SR = 24000  # Native sample rate for CosyVoice2 / Navoiy-TTS

    @classmethod
    def _ensure_initialized(cls) -> Dict[str, SpeakerProfile]:
        """Ensures the voices directory and registry exist, bootstrapping default speakers if needed."""
        cls.VOICES_DIR.mkdir(parents=True, exist_ok=True)

        if cls.REGISTRY_FILE.exists():
            try:
                with open(cls.REGISTRY_FILE, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    speakers = {
                        k: SpeakerProfile.from_dict(v)
                        for k, v in data.get("speakers", {}).items()
                    }
                    if speakers:
                        return speakers
            except Exception as e:
                print(f"[SpeakerManager] Warning reading registry: {e}. Reinitializing.")

        # Bootstrap the 4 built-in voices: Donolik Sari, Najot Nur, Nurli Media, Afzal Rafiqov
        speakers = cls._bootstrap_default_speaker()
        cls._save_registry(speakers, default_id=DEFAULT_SPEAKER)
        return speakers

    @classmethod
    def _bootstrap_default_speaker(cls) -> Dict[str, SpeakerProfile]:
        """Sets up the 4 built-in voice profiles: Donolik Sari, Najot Nur, Nurli Media and Afzal Rafiqov."""
        now_iso = datetime.datetime.now().isoformat()

        preset_definitions = [
            {
                "id": "donolik_sari",
                "name": "Donolik Sari",
                "rel_path": "data/voices/donolik_sari/reference.wav",
                "description": "Narrator of the Donolik Sari channel (Luqmoni Hakim teachings) - calm, wise, philosophical monologue voice",
                "default_emotion": "clone",  # zero-shot: full voice + speaking-style clone
                "default_duration": 18.6,
                "candidate_sources": [],
            },
            {
                "id": "najot_nur",
                "name": "Najot Nur",
                "rel_path": "data/voices/najot_nur/reference.wav",
                "description": "Najot Nur - clean vocal from YouTube video ZXiFPQw2-rM",
                "default_emotion": "clone",
                "default_duration": 12.49,
                "candidate_sources": [
                    STEMS_DIR / "ref_speaker_24k.wav",
                    STEMS_DIR / "ref_speaker.wav",
                    DATA_DIR / "audio" / "stems" / "vocals.wav",
                ],
            },
            {
                "id": "nurli_media",
                "name": "Nurli Media",
                "rel_path": "data/voices/nurli_media/reference.wav",
                "description": "Nurli Media - 12.9 s of clean speech (no music) from YouTube video Zu7xMI6A8hs",
                "default_emotion": "clone",
                "default_duration": 12.9,
                "candidate_sources": [],
            },
            {
                "id": "afzal_rafiqov",
                "name": "Afzal Rafiqov",
                "rel_path": "data/voices/afzal_rafiqov/reference.wav",
                "description": "Afzal Rafiqov - calm, solemn reader; 6.6 s from the music-free intro of YouTube video TIw_vvm2PqQ",
                "default_emotion": "clone",
                "default_duration": 6.6,
                "candidate_sources": [],
            },
        ]

        speakers: Dict[str, SpeakerProfile] = {}

        for preset in preset_definitions:
            sid = preset["id"]
            target_dir = cls.VOICES_DIR / sid
            target_dir.mkdir(parents=True, exist_ok=True)
            target_wav = ROOT_DIR / preset["rel_path"]

            duration = preset["default_duration"]
            sample_rate = cls.TARGET_SR

            if target_wav.exists():
                try:
                    info = sf.info(str(target_wav))
                    duration = round(info.duration, 2)
                    sample_rate = info.samplerate
                except Exception:
                    pass
            else:
                # Check candidate sources
                found_src = None
                for src in preset["candidate_sources"]:
                    if src.exists():
                        found_src = src
                        break

                if found_src and found_src.exists():
                    try:
                        duration, sample_rate = cls._process_and_save_audio(found_src, target_wav)
                    except Exception as e:
                        print(f"[SpeakerManager] Audio processing warning for {sid}: {e}")
                        shutil.copy2(found_src, target_wav)

            profile = SpeakerProfile(
                id=sid,
                name=preset["name"],
                audio_path=preset["rel_path"],
                description=preset["description"],
                default_emotion=preset["default_emotion"],
                engine="navoiy",
                duration=duration,
                sample_rate=sample_rate,
                created_at=now_iso,
            )
            speakers[sid] = profile

        return speakers

    @classmethod
    def _get_default_speaker_id(cls) -> str:
        if cls.REGISTRY_FILE.exists():
            try:
                with open(cls.REGISTRY_FILE, "r", encoding="utf-8") as f:
                    data = json.load(f)
                val = data.get("default_speaker")
                if isinstance(val, str) and val.strip():
                    return val.strip()
            except Exception:
                pass
        return DEFAULT_SPEAKER

    @classmethod
    def _save_registry(cls, speakers: Dict[str, SpeakerProfile], default_id: Optional[str] = None):
        cls.VOICES_DIR.mkdir(parents=True, exist_ok=True)
        resolved_default = default_id or cls._get_default_speaker_id()
        if resolved_default not in speakers and speakers:
            resolved_default = DEFAULT_SPEAKER if DEFAULT_SPEAKER in speakers else next(iter(speakers))
        payload = {
            "default_speaker": resolved_default,
            "speakers": {k: v.to_dict() for k, v in speakers.items()},
        }
        with open(cls.REGISTRY_FILE, "w", encoding="utf-8") as f:
            json.dump(payload, f, indent=2, ensure_ascii=False)

    @classmethod
    def set_default_speaker(cls, name_or_id: str) -> SpeakerProfile:
        """Persist a registered speaker as the default voice profile."""
        speakers = cls._ensure_initialized()
        profile = cls.get_speaker(name_or_id)
        cls._save_registry(speakers, default_id=profile.id)
        return profile

    @classmethod
    def list_speakers(cls) -> List[SpeakerProfile]:
        """Lists all registered speaker voice profiles."""
        speakers = cls._ensure_initialized()
        return list(speakers.values())

    @classmethod
    def get_speaker(cls, name_or_id: Optional[str] = None) -> SpeakerProfile:
        """
        Resolves a speaker profile by ID or name (case-insensitive, flexible slug matching).
        If name_or_id is None or empty, returns the default speaker (Donolik Sari).
        """
        speakers = cls._ensure_initialized()
        if not name_or_id or name_or_id.strip() == "":
            name_or_id = cls._get_default_speaker_id()

        query = name_or_id.strip()
        slug = slugify_speaker_id(query)

        # 1. Exact ID match
        if query in speakers:
            return speakers[query]
        if slug in speakers:
            return speakers[slug]

        # 2. Case-insensitive exact name match
        for s in speakers.values():
            if s.name.strip().lower() == query.lower():
                return s

        # 3. Slugified name match
        for s in speakers.values():
            if slugify_speaker_id(s.name) == slug:
                return s

        # 4. Partial / Substring match if unique
        matches = [
            s for s in speakers.values()
            if slug in slugify_speaker_id(s.name) or slug in s.id
        ]
        if len(matches) == 1:
            return matches[0]

        # Not found: provide clear error with available options
        available = [f"'{s.name}' (ID: {s.id})" for s in speakers.values()]
        raise KeyError(
            f"Voice / speaker '{name_or_id}' not found.\n"
            f"Choose one of the registered voices:\n  - " + "\n  - ".join(available)
        )

    @classmethod
    def _process_and_save_audio(
        cls,
        input_audio: Path,
        output_wav: Path,
        target_sr: int = TARGET_SR,
        max_duration: float = 12.0,
    ) -> Tuple[float, int]:
        """
        Converts input audio to 24kHz mono PCM WAV, trims silence,
        normalizes volume, and guarantees optimal prompt audio quality.
        """
        try:
            data, sr = sf.read(str(input_audio))
        except Exception:
            import tempfile
            with tempfile.TemporaryDirectory(prefix="medialab_voice_") as tmp_dir:
                decoded_wav = Path(tmp_dir) / "decoded.wav"
                run_checked(
                    [
                        "ffmpeg", "-y", "-i", str(input_audio),
                        "-ar", str(target_sr), "-ac", "1", str(decoded_wav),
                    ],
                    label="SpeakerManager.decode_audio",
                )
                data, sr = sf.read(str(decoded_wav))
        if data.ndim > 1:
            data = data.mean(axis=1)

        # Resample to target_sr if necessary
        if sr != target_sr:
            g = math.gcd(sr, target_sr)
            up = target_sr // g
            down = sr // g
            data = scipy.signal.resample_poly(data, up, down)
            sr = target_sr

        # Trim leading/trailing silence
        active = np.where(np.abs(data) > 0.005)[0]
        if len(active) > 0:
            pre_pad = int(sr * 0.02)
            post_pad = int(sr * 0.02)
            start_i = max(0, active[0] - pre_pad)
            end_i = min(len(data), active[-1] + post_pad)
            data = data[start_i:end_i]

        duration = len(data) / sr

        # Truncate if excessively long (prompt audio ideally 4-10s)
        if duration > max_duration:
            data = data[: int(max_duration * sr)]
            duration = max_duration

        # Peak normalization to -1.0 dB
        max_peak = np.max(np.abs(data))
        if max_peak > 0:
            data = data * (0.89 / max_peak)

        output_wav.parent.mkdir(parents=True, exist_ok=True)
        sf.write(str(output_wav), data.astype(np.float32), sr, subtype="PCM_16")

        return duration, sr

    @classmethod
    def transcribe_prompt(
        cls,
        audio_path: str | Path,
        model_size: Optional[str] = None,
        language: Optional[str] = None,
    ) -> str:
        """Transcribe reference speech via Whisper to populate prompt_text for zero-shot mode."""
        from src.dubbing.transcriber import AudioTranscriber

        from src.core.model_settings import model_for

        transcriber = AudioTranscriber(model_size=model_for("speaker_transcriber", model_size))
        try:
            segs = transcriber.transcribe(audio_path, language=language)
            return " ".join(s.source_text.strip() for s in segs if s.source_text.strip()).strip()
        finally:
            del transcriber

    @classmethod
    def register_speaker(
        cls,
        name: str,
        audio_path: str | Path,
        speaker_id: Optional[str] = None,
        description: str = "",
        prompt_text: str = "",
        default_emotion: str = "calm",
        engine: str = "navoiy",
        overwrite: bool = True,
        auto_transcribe: bool = False,
        whisper_model: Optional[str] = None,
        language: Optional[str] = None,
    ) -> SpeakerProfile:
        """
        Registers a new speaker voice into the profile library.
        Preprocesses and saves reference audio into data/voices/<id>/reference.wav.
        """
        speakers = cls._ensure_initialized()
        sid = slugify_speaker_id(speaker_id or name)
        if not sid:
            raise ValueError(f"Invalid speaker ID: '{speaker_id or name}'")
        if not overwrite and sid in speakers:
            raise FileExistsError(f"Speaker ID '{sid}' already exists (overwrite=False).")

        src_audio = Path(audio_path)
        if not src_audio.exists():
            raise FileNotFoundError(f"Audio file not found: {src_audio}")

        target_dir = cls.VOICES_DIR / sid
        target_dir.mkdir(parents=True, exist_ok=True)
        target_wav = target_dir / "reference.wav"

        duration, sample_rate = cls._process_and_save_audio(src_audio, target_wav)

        if duration < 1.5:
            print(f"[SpeakerManager] Warning: Audio duration ({duration:.2f}s) is very short. 4-10s recommended.")

        resolved_prompt = prompt_text.strip()
        if not resolved_prompt and auto_transcribe:
            try:
                resolved_prompt = cls.transcribe_prompt(
                    target_wav, model_size=whisper_model, language=language
                )
            except Exception as exc:
                print(f"[SpeakerManager] Warning: Could not auto-transcribe prompt_text: {exc}")

        rel_path = (
            str(target_wav.relative_to(ROOT_DIR))
            if target_wav.is_relative_to(ROOT_DIR)
            else str(target_wav)
        )

        profile = SpeakerProfile(
            id=sid,
            name=name.strip(),
            audio_path=rel_path,
            description=description.strip(),
            prompt_text=resolved_prompt,
            default_emotion=default_emotion.strip(),
            engine=engine.strip(),
            duration=round(duration, 2),
            sample_rate=sample_rate,
            created_at=datetime.datetime.now().isoformat(),
        )

        speakers[sid] = profile
        cls._save_registry(speakers)
        print(f"✅ Speaker registered: '{profile.name}' (ID: {sid})")
        print(f"   Audio: {rel_path} ({duration:.2f}s, {sample_rate}Hz)")
        return profile

    @classmethod
    def register_from_video(
        cls,
        video_path: str | Path,
        name: str,
        speaker_id: Optional[str] = None,
        start_sec: float = 0.0,
        duration_sec: float = 6.0,
        description: str = "",
        prompt_text: str = "",
        default_emotion: str = "calm",
        auto_transcribe: bool = False,
        whisper_model: Optional[str] = None,
        language: Optional[str] = None,
    ) -> SpeakerProfile:
        """
        Extracts vocal audio from a video, isolates speech, and registers a new speaker profile.
        """
        from src.audio.vocal_separator import VocalSeparator

        v_path = Path(video_path)
        if not v_path.exists():
            raise FileNotFoundError(f"Video file not found: {v_path}")

        sid = slugify_speaker_id(speaker_id or name)
        if not sid:
            raise ValueError(f"Invalid speaker ID: '{speaker_id or name}'")
        temp_dir = cls.VOICES_DIR / ".temp" / sid
        temp_dir.mkdir(parents=True, exist_ok=True)

        try:
            print(f"[SpeakerManager] Videodan vokal ajratilmoqda: {v_path.name}...")
            no_vocals, vocals = VocalSeparator.separate(v_path, temp_dir)

            temp_ref = temp_dir / "extracted_clip.wav"
            VocalSeparator.extract_reference_clip(vocals, start_sec, duration_sec, temp_ref)

            profile = cls.register_speaker(
                name=name,
                audio_path=temp_ref,
                speaker_id=sid,
                description=description or f"Voice extracted from video: {v_path.name}",
                prompt_text=prompt_text,
                default_emotion=default_emotion,
                auto_transcribe=auto_transcribe,
                whisper_model=whisper_model,
                language=language,
            )
            return profile
        finally:
            try:
                shutil.rmtree(temp_dir)
            except OSError:
                pass

    @classmethod
    def remove_speaker(cls, name_or_id: str, delete_files: bool = False) -> bool:
        """Removes a speaker profile from registry."""
        speakers = cls._ensure_initialized()
        profile = cls.get_speaker(name_or_id)
        sid = profile.id

        if sid == cls._get_default_speaker_id() or sid == DEFAULT_SPEAKER:
            raise ValueError(f"The built-in default speaker '{sid}' cannot be removed.")

        del speakers[sid]
        cls._save_registry(speakers)

        if delete_files:
            speaker_dir = cls.VOICES_DIR / sid
            if speaker_dir.exists():
                shutil.rmtree(speaker_dir)

        print(f"🗑️ Speaker removed: {profile.name} (ID: {sid})")
        return True

    @classmethod
    def print_speakers(cls):
        """Prints a styled terminal table listing all registered speakers."""
        speakers = cls.list_speakers()
        active_default = cls._get_default_speaker_id()
        print("\n" + "=" * 80)
        print("🎤 REGISTERED VOICES (SPEAKER PROFILES)")
        print("=" * 80)
        for s in speakers:
            is_default = " (DEFAULT)" if s.id == active_default else ""
            print(f"• ID: {s.id:<16} | Name: {s.name}{is_default}")
            print(f"  Duration: {s.duration:.2f}s | Emotion: {s.default_emotion} | Engine: {s.engine}")
            print(f"  File: {s.audio_path}")
            if s.description:
                print(f"  Description: {s.description}")
            print("-" * 80)
        print("Usage: medialab run <manifest_or_video> --speaker <id_or_name>\n")


def main():
    parser = argparse.ArgumentParser(description="Multi-Speaker Voice Profile Manager for Navoiy-TTS")
    subparsers = parser.add_subparsers(dest="command", help="Amallar")

    # list
    subparsers.add_parser("list", help="List all speakers")

    # show
    show_parser = subparsers.add_parser("show", help="Show one speaker's details")
    show_parser.add_argument("speaker", help="Speaker name or ID")

    # add
    add_parser = subparsers.add_parser("add", help="Register a new speaker voice")
    add_parser.add_argument("--name", required=True, help="Speaker's full name (e.g. 'Donolik Sari')")
    add_parser.add_argument("--audio", required=True, type=Path, help="Voice sample (WAV or MP3)")
    add_parser.add_argument("--id", default=None, help="Optional short ID (default: made from the name)")
    add_parser.add_argument("--emotion", default="calm", help="Default emotion (calm, happy, warm, etc.)")
    add_parser.add_argument("--description", default="", help="Short description of the speaker")
    add_parser.add_argument("--prompt-text", default="", help="Transcript of the sample audio (for zero-shot cloning)")
    add_parser.add_argument("--transcribe", action="store_true", help="Transcribe prompt_text automatically with Whisper")

    # from-video
    video_parser = subparsers.add_parser("from-video", help="Extract a speaker voice from a video and register it")
    video_parser.add_argument("--video", required=True, type=Path, help="Video file path")
    video_parser.add_argument("--name", required=True, help="Speaker's full name")
    video_parser.add_argument("--id", default=None, help="Optional short ID")
    video_parser.add_argument("--start", type=float, default=0.0, help="Voice start time (seconds)")
    video_parser.add_argument("--duration", type=float, default=6.0, help="Voice sample length (seconds)")
    video_parser.add_argument("--emotion", default="calm", help="Default emotion")
    video_parser.add_argument("--description", default="", help="Speaker description")
    video_parser.add_argument("--prompt-text", default="", help="Transcript of the sample audio (for zero-shot cloning)")
    video_parser.add_argument("--transcribe", action="store_true", help="Transcribe prompt_text automatically with Whisper")

    # default
    def_parser = subparsers.add_parser("default", help="Set the default speaker")
    def_parser.add_argument("speaker", help="Speaker name or ID")

    # remove
    rm_parser = subparsers.add_parser("remove", help="Remove a speaker")
    rm_parser.add_argument("speaker", help="Speaker name or ID")
    rm_parser.add_argument("--delete-files", action="store_true", help="Also delete its files")

    # test
    test_parser = subparsers.add_parser("test", help="Synthesize test audio in a speaker voice")
    test_parser.add_argument("speaker", help="Speaker name or ID")
    test_parser.add_argument("--text", default="Jimlik orzularni asraydi.", help="Sintez qilinadigan matn")
    test_parser.add_argument("--out", default=None, help="Output WAV path")

    args = parser.parse_args()

    if not args.command or args.command == "list":
        SpeakerManager.print_speakers()
    elif args.command == "show":
        profile = SpeakerManager.get_speaker(args.speaker)
        print(json.dumps(profile.to_dict(), indent=2, ensure_ascii=False))
    elif args.command == "add":
        SpeakerManager.register_speaker(
            name=args.name,
            audio_path=args.audio,
            speaker_id=args.id,
            description=args.description,
            prompt_text=args.prompt_text,
            default_emotion=args.emotion,
            auto_transcribe=args.transcribe,
        )
    elif args.command == "from-video":
        SpeakerManager.register_from_video(
            video_path=args.video,
            name=args.name,
            speaker_id=args.id,
            start_sec=args.start,
            duration_sec=args.duration,
            description=args.description,
            prompt_text=args.prompt_text,
            default_emotion=args.emotion,
            auto_transcribe=args.transcribe,
        )
    elif args.command == "default":
        prof = SpeakerManager.set_default_speaker(args.speaker)
        print(f"✅ Default speaker set: {prof.name} ({prof.id})")
    elif args.command == "remove":
        SpeakerManager.remove_speaker(args.speaker, delete_files=args.delete_files)
    elif args.command == "test":
        profile = SpeakerManager.get_speaker(args.speaker)
        from src.voice.tts import create_tts_engine
        engine = create_tts_engine(speaker=profile.id)
        out_file = Path(args.out) if args.out else DATA_DIR / "audio" / f"test_{profile.id}.wav"
        print(f"Generating test speech with {profile.name} ({profile.id})...")
        engine.synthesize(
            text=args.text,
            speaker_wav=profile.resolved_audio_path,
            output_path=out_file,
            emotion=profile.default_emotion,
            prompt_text=profile.prompt_text,
        )
        print(f"Test speech saved to: {out_file}")


if __name__ == "__main__":
    main()
