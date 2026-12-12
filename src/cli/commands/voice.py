"""Voices and models: speaker profiles, TTS engine / voice / model, model slots."""

from __future__ import annotations

import os
import sys
from pathlib import Path

from src.voice.speaker_manager import SpeakerManager
from src.core.config import ROOT_DIR


def cmd_voices(args):
    """Voice profile management subcommands."""
    sub = args.voice_cmd
    if sub == "list" or not sub:
        SpeakerManager.print_speakers()
    elif sub == "add":
        SpeakerManager.register_speaker(
            name=args.name,
            audio_path=args.audio,
            speaker_id=args.id,
            description=args.description or "",
            prompt_text=getattr(args, "prompt_text", "") or "",
            default_emotion=args.emotion or "calm",
            auto_transcribe=bool(getattr(args, "transcribe", False)),
        )
        print(f"✅ Voice profile '{args.name}' registered successfully!")
    elif sub == "from-video":
        SpeakerManager.register_from_video(
            video_path=args.video,
            name=args.name,
            speaker_id=args.id,
            start_sec=args.start,
            duration_sec=args.duration,
            description=args.description or "",
            prompt_text=getattr(args, "prompt_text", "") or "",
            default_emotion=args.emotion or "calm",
            auto_transcribe=bool(getattr(args, "transcribe", False)),
        )
        print(f"✅ Voice profile '{args.name}' extracted and registered from video!")
    elif sub == "default":
        profile = SpeakerManager.set_default_speaker(args.speaker)
        print(f"✅ Default speaker set to: {profile.name} ({profile.id})")
    elif sub == "test":
        profile = SpeakerManager.get_speaker(args.speaker)
        out_wav = ROOT_DIR / "data" / "audio" / f"test_{profile.id}.wav"
        from src.voice.tts import create_tts_engine

        engine = create_tts_engine(speaker=profile.id)
        text = args.text or "Jimlik orzularni asraydi."
        engine.synthesize(
            text,
            profile.resolved_audio_path,
            out_wav,
            emotion=profile.default_emotion,
            prompt_text=profile.prompt_text,
        )
        print(f"✅ Test audio generated at: {out_wav}")


def _apply_model_flags(argv: list) -> list:
    """Global model selection usable with ANY subcommand (and before or after it):

        --tts-engine NAME   navoiy | elevenlabs | voicelab | any registered engine
        --tts-voice VOICE   voice alias from data/config/models.json or a raw provider voice id
        --tts-model MODEL   model id inside the engine (eleven_v4, lison, lison-v2, ...)

    They only set MEDIALAB_TTS_ENGINE / MEDIALAB_TTS_VOICE / MEDIALAB_TTS_MODEL for this run, which
    every pipeline resolves through src.voice.tts.registry; nothing is persisted (use `models use` for that).
    """
    flags = {"--tts-engine": "MEDIALAB_TTS_ENGINE", "--tts-voice": "MEDIALAB_TTS_VOICE", "--tts-model": "MEDIALAB_TTS_MODEL"}
    rest, i = [], 0
    while i < len(argv):
        arg = argv[i]
        key, _, val = arg.partition("=")
        if key == "--use-model":  # --use-model slot=model (repeatable), e.g. --use-model transcriber=medium
            spec = arg[len("--use-model="):] if "=" in arg and arg.startswith("--use-model=") else (argv[i + 1] if i + 1 < len(argv) else "")
            if not arg.startswith("--use-model="):
                i += 1
            slot, _, model = spec.partition("=")
            from src.core.model_settings import MODEL_SLOTS

            if slot not in MODEL_SLOTS or not model:
                print(f"Error: --use-model needs slot=model; slots: {', '.join(MODEL_SLOTS)}")
                sys.exit(2)
            os.environ[f"MEDIALAB_MODEL_{slot.upper()}"] = model
        elif key in flags:
            if not val:
                if i + 1 >= len(argv):
                    print(f"Error: {key} needs a value")
                    sys.exit(2)
                val = argv[i + 1]
                i += 1
            os.environ[flags[key]] = val
        else:
            rest.append(arg)
        i += 1
    if os.environ.get("MEDIALAB_TTS_ENGINE"):
        from src.voice.tts.registry import get_spec

        try:
            get_spec(os.environ["MEDIALAB_TTS_ENGINE"])
        except ValueError as e:
            print(f"Error: {e}")
            sys.exit(2)
    return rest


def _print_slots() -> None:
    from src.core.model_settings import MODEL_SLOTS, model_for

    print("\nOther model slots (change: `medialab models set <slot> <model>`, one run: --use-model slot=model):\n")
    for slot, meta in MODEL_SLOTS.items():
        cur = model_for(slot)
        tag = "" if cur == str(meta["default"]) else f"  (default {meta['default']})"
        print(f"   {slot:<20} {cur:<46}{tag}")
        print(f"   {'':<20} {meta['description']}; e.g. {', '.join(meta['examples'])}")


def cmd_models(args):
    """Model selection: list engines, switch the active one, manage voice aliases, test a voice."""
    from src.core.model_settings import engine_settings, settings_path
    from src.voice.tts.registry import (
        add_voice_alias,
        create_tts_engine,
        describe_active,
        engine_label,
        list_engines,
        resolve_engine_name,
        set_active_engine,
    )

    sub = getattr(args, "models_cmd", None) or "list"
    if sub == "list":
        active = resolve_engine_name()
        print("TTS engines (select with `medialab models use <engine>` or --tts-engine for one run):\n")
        for spec in list_engines():
            mark = "●" if spec.name == active else " "
            cfg = engine_settings(spec.name)
            extra = f"  model={cfg.get('model')}  voice={cfg.get('voice')}" if spec.kind == "cloud" else ""
            print(f" {mark} {spec.name:<11} [{spec.kind}] {spec.description}{extra}")
            for req in spec.requires:
                print(f"     needs: {req}")
        info = describe_active()
        print(f"\nActive: {info['engine']}" + (f" / voice {info.get('voice')} / model {info.get('model')}" if info["kind"] == "cloud" else ""))
        _print_slots()
        print(f"\nSettings: {settings_path()}")
    elif sub == "slots":
        _print_slots()
    elif sub == "set":
        from src.core.model_settings import model_for, set_model

        set_model(args.slot, args.model)
        print(f"✅ Model slot '{args.slot}' -> {model_for(args.slot)}")
    elif sub == "reset":
        from src.core.model_settings import model_for, set_model

        set_model(args.slot, None)
        print(f"✅ Model slot '{args.slot}' reset to default: {model_for(args.slot)}")
    elif sub == "use":
        name = set_active_engine(args.engine, voice=args.voice, model=args.model)
        info = describe_active()
        print(f"✅ Active TTS engine: {name}" + (f" (voice {info.get('voice')}, model {info.get('model')})" if info["kind"] == "cloud" else ""))
        if os.environ.get("MEDIALAB_TTS_ENGINE") and os.environ["MEDIALAB_TTS_ENGINE"] != name:
            print(f"⚠️  MEDIALAB_TTS_ENGINE={os.environ['MEDIALAB_TTS_ENGINE']} in this shell still overrides it.")
    elif sub == "voices":
        engine = resolve_engine_name(args.engine)
        cfg = engine_settings(engine)
        aliases = cfg.get("voices") or {}
        if not aliases:
            print(f"{engine}: clones the speaker's reference audio - see `medialab voices list`.")
        for alias, vid in aliases.items():
            mark = "●" if alias == cfg.get("voice") else " "
            print(f" {mark} {alias:<12} {vid}")
        if getattr(args, "remote", False) and engine == "voicelab":
            from src.voice.tts.voicelab_engine import VoiceLabTTSEngine

            print("\nVoiceLab catalogue (uz):")
            for v in VoiceLabTTSEngine.list_voices("uz"):
                print(f"   {v.get('display_name', '')[:28]:<28} {v.get('gender', ''):<7} {v['id']}")
    elif sub == "add-voice":
        add_voice_alias(args.engine, args.alias, args.voice_id)
        print(f"✅ {args.engine}: voice alias '{args.alias}' -> {args.voice_id}")
    elif sub == "test":
        eng = create_tts_engine(args.engine, voice=args.voice)
        label = engine_label(eng).replace(":", "_")
        out = Path(args.output) if args.output else ROOT_DIR / "data" / "audio" / f"test_{label}.wav"
        out.parent.mkdir(parents=True, exist_ok=True)
        if eng.name == "navoiy":
            from src.voice.speaker_manager import SpeakerManager

            prof = SpeakerManager.get_speaker(args.speaker)
            eng.synthesize(args.text, prof.resolved_audio_path, out, emotion=prof.default_emotion,
                           prompt_text=prof.prompt_text)
        else:
            eng.synthesize(args.text, None, out)
        print(f"✅ {engine_label(eng)} test speech: {out}")
