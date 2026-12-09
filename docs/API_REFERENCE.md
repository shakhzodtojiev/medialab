# API Reference & Developer Guide

This document provides a comprehensive technical reference for all Python modules, classes, and utility functions in the `src/` codebase.

---

## 1. Module: `src.config`

The central configuration repository containing directory structures, subtitle layout metrics, and timing segment schedules.

### Global Path Constants
* **`ROOT_DIR`** (`Path`): Project root directory.
* **`DATA_DIR`** (`Path`): Storage directory for inputs, outputs, and intermediate stems.
* **`INPUT_DIR`** (`Path`): Location of raw foreign videos (`data/input/`).
* **`OUTPUT_DIR`** (`Path`): Location of processed output videos (`data/output/`).
* **`STEMS_DIR`** (`Path`): Demucs isolated audio stems (`data/audio/stems/`).
* **`NAVOIY_DIR`** (`Path`): Synthesized Navoiy-TTS speech segments (`data/audio/navoiy/`).
* **`MIXED_DIR`** (`Path`): Master vocal and background mix tracks (`data/audio/mixed/`).
* **`SUBTITLES_DIR`** (`Path`): Rendered PNG subtitle overlay plates (`data/subtitle_cards/`).
* **`VOICES_DIR`** (`Path`): Cloned speaker voice profiles library (`data/voices/`).
* **`DEFAULT_SPEAKER`** (`str = "donolik_sari"`): Primary default cloned speaker voice profile ID (*Donolik Sari*).

### Subtitle Card Styling Metrics
* **`CARD_WIDTH`** (`int = 818`): Width of the subtitle plate in pixels.
* **`CARD_HEIGHT`** (`int = 220`): Height of the subtitle plate in pixels.
* **`CARD_BORDER_THICKNESS`** (`int = 16`): Pixel thickness of the rounded border.
* **`CARD_BORDER_COLOR`** (`tuple[int, int, int, int] = (210, 203, 206, 255)`): RGBA silver-grey border.
* **`CARD_BG_COLOR`** (`tuple[int, int, int, int] = (33, 25, 26, 255)`): RGBA slate-black card plate.
* **`CARD_TEXT_COLOR`** (`tuple[int, int, int, int] = (255, 255, 255, 255)`): RGBA crisp white text.
* **`CARD_OVERLAY_X`** (`int = 131`): Absolute X position on the $1080 \times 1920$ canvas.
* **`CARD_OVERLAY_Y`** (`int = 972`): Absolute Y position on the $1080 \times 1920$ canvas.
* **`CARD_FONT_PATH`** (`str`): Path to the TrueType bold font (defaults to `/System/Library/Fonts/Supplemental/Arial Bold.ttf` on macOS).

---

## 2. Module: `src.ai_inpaint`

Contains the [`AIWatermarkRemover`](file:///Users/shakhzodtojiev/Downloads/Dev/medialab/src/ai_inpaint.py) class responsible for neural video watermark and title removal using Big-LaMa on Apple Silicon Metal Performance Shaders (`mps`).

### Coordinates & Window Metrics
* **`NATIVE_X0`** (`int = 156`): Top-left X coordinate of the inpainting window on the $1080 \times 1920$ canvas.
* **`NATIVE_Y0`** (`int = 95`): Top-left Y coordinate of the inpainting window.
* **`NATIVE_X1`** (`int = 924`): Bottom-right X coordinate.
* **`NATIVE_Y1`** (`int = 255`): Bottom-right Y coordinate.
* **`CROP_WIDTH`** (`int = 768`): Native crop width (divisible by 64).
* **`CROP_HEIGHT`** (`int = 160`): Native crop height (divisible by 32).
* **`KNOWN_SCENE_CUT_FRAMES`** (`set[int] = {219, 455, 686}`): Key scene transition frame indices (at 30fps: $7.30\text{s}, 15.17\text{s}, 22.87\text{s}$) triggering instant temporal resets.

### Class: `AIWatermarkRemover`

#### `__init__(model_path=None, mask_path=None, device=None)`
Initializes the inpainting engine, loads the Big-LaMa TorchScript neural model onto the selected device (`mps` on Apple Silicon, fallback to `cpu`), loads the tight character mask, and precomputes the Gaussian feathered alpha blending mask ($\sigma = 1.5\text{ px}$).
* **Parameters:**
  * `model_path` (`str | Path | None`): Path to local `lama.pt` or downloads from Hugging Face (`JosephCatrambone/big-lama-torchscript`).
  * `mask_path` (`str | Path | None`): Path to PNG mask file (defaults to `src/assets/watermark_mask.png`).
  * `device` (`str | None`): Compute device override (`"mps"`, `"cuda"`, or `"cpu"`).

#### `inpaint_frame(full_frame: Image.Image) -> Image.Image`
Inpaints a single PIL image frame at 1:1 native resolution with zero downscaling blur and soft alpha feathering.
* **Parameters:**
  * `full_frame` (`PIL.Image.Image`): Full $1080 \times 1920$ input image.
* **Returns:** `PIL.Image.Image`: Cleaned image with watermark seamlessly removed.

#### `inpaint_video(input_video, output_video, batch_size=4, bitrate="9000k", force=False) -> Path`
Processes an entire MP4 video stream at 1:1 scale using FFmpeg rawvideo pipes and hardware-accelerated encoding (`h264_videotoolbox`).
* **Parameters:**
  * `input_video` (`str | Path`): Path to input source video.
  * `output_video` (`str | Path`): Destination path for the clean video (`data/input/video_clean.mp4`).
  * `batch_size` (`int`, default `4`): Number of crops processed per neural forward pass.
  * `bitrate` (`str`, default `"9000k"`): Target video bitrate for VideoToolbox encoder.
  * `force` (`bool`, default `False`): If `True`, forces regeneration even if the output file already exists.
* **Returns:** `Path`: Resolved path to the cleaned video file.

---

## 3. Module: `src.uzbek_normalizer`

Contains the [`UzbekNormalizer`](file:///Users/shakhzodtojiev/Downloads/Dev/medialab/src/uzbek_normalizer.py) class for deep linguistic standardization, apostrophe cleaning, numeral expansion, and audio artifact suppression.

### Class: `UzbekNormalizer`

#### `normalize(text: str) -> str`
Main text entrypoint. Executes full normalization pipeline: apostrophe canonicalization, number expansion, punctuation pacing, and dialectal pronunciation standardization.
* **Parameters:** `text` (`str`): Input raw Uzbek text.
* **Returns:** `str`: Normalized text ready for phoneme synthesis.

#### `clean_apostrophes(text: str) -> str`
Harmonizes all typographical variations (`‘`, `’`, `'`, `ʻ`, `ʼ`) into standard Uzbek Latin letter representations for `o‘` and `g‘`.

#### `expand_numbers(text: str) -> str`
Converts cardinal numbers, ordinals, dates, percentages, and currencies into natural spoken Uzbek words (e.g. `2024` $\to$ `"ikki ming yigirma to‘rtinchi yil"`).

#### `fix_pronunciations(text: str) -> str`
Applies phonetic orthographic rules to prevent dialectal distortions and foreign sound drift (e.g. standardizes `halovat` to prevent phonemic degradation).

#### `filter_laughter_and_fillers(audio_path, output_path) -> Path`
Audits synthesized audio waveforms and trims non-speech acoustic artifacts (such as trailing giggles, "ih" breath releases, or throat clearings).

---

## 4. Module: `src.vocal_separator`

Contains the [`VocalSeparator`](file:///Users/shakhzodtojiev/Downloads/Dev/medialab/src/vocal_separator.py) class responsible for audio extraction and source separation using the Demucs neural network.

### `VocalSeparator.separate(video_path, output_dir, model_name="htdemucs")`
Runs source separation on the input video, combining `drums + bass + other` into an instrumental background score while saving dry vocals separately.
* **Parameters:**
  * `video_path` (`str | Path`): Path to input MP4.
  * `output_dir` (`str | Path`): Directory to store separated stems.
  * `model_name` (`str`, default `"htdemucs"`): Pretrained Demucs model architecture.
* **Returns:** `tuple[Path, Path]`: `(no_vocals_wav, vocals_wav)`.

### `VocalSeparator.extract_reference_clip(vocals_path, start_sec, duration_sec, output_path)`
Extracts a clean vocal slice from the isolated vocal track to serve as the reference speaker prompt for voice cloning.
* **Parameters:**
  * `vocals_path` (`str | Path`): Path to Demucs `vocals.wav`.
  * `start_sec` (`float`): Offset in seconds (e.g. `12.5`).
  * `duration_sec` (`float`): Window duration in seconds (e.g. `6.0`).
  * `output_path` (`str | Path`): Output destination for the speaker slice.
* **Returns:** `Path`: Resolved path to `ref_speaker.wav`.

---

## 5. Package: `src.tts`

Contains the pluggable voice synthesis engines in [`src/tts/`](file:///Users/shakhzodtojiev/Downloads/Dev/medialab/src/tts). Guide: [MODEL_SELECTION.md](MODEL_SELECTION.md).

### Registry (`src.tts.registry`) — always create engines through it

| Function | Purpose |
|---|---|
| `create_tts_engine(name=None, *, voice=None, model=None, speaker=None, project_engine=None, project_voice=None, **opts)` | Instantiate the selected engine (arg > `MEDIALAB_TTS_ENGINE` > project > `models.json` > `navoiy`). |
| `resolve_engine_name(explicit=None, project_engine=None)` | Engine name only, no model loading. |
| `resolve_voice(engine, voice=None, *, project_voice=None, speaker=None)` | Provider voice id from an alias or raw id. |
| `resolve_identity(name=None, voice=None, ...)` | Lightweight `(name, voice_id, variant)` stand-in for folders/cache keys. |
| `engine_label(obj)` / `takes_dirname(obj)` | `"elevenlabs:farruh"` / `"tts_elevenlabs_farruh"` (`"navoiy"` for stock Navoiy). |
| `list_engines()`, `get_spec(name)`, `register_engine(EngineSpec(...))` | Inspect / extend the registry. |
| `set_active_engine(name, voice=None, model=None)`, `add_voice_alias(engine, alias, voice_id)`, `describe_active()` | Persist choices in `data/config/models.json`. |

### Engine contract (`src.tts.base.TTSBackend`)
Every engine has `name`, `kind` (`"local"`/`"cloud"`), `voice_id` and:
* `synthesize(text, speaker_wav=None, output_path=None, ...) -> Path`
* `synthesize_with_qc(text, speaker_wav, output_path, *, caption_text, segment_start, slot_sec, emotion, speed, seed, overwrite, ...) -> (wav, words, transcript, duration)`
* `generate_all_segments(segments_data, speaker_wav, out_dir, ...) -> list`
`CloudTTSEngine` implements all three; a provider only supplies `_render(text, output_path, *, attempt, seed, previous_text, next_text, speed)`.
`take_matches(report_path, text, engine, voice_id)` decides take reuse. Cloud engines: `ElevenLabsTTSEngine` (`eleven_v4`), `VoiceLabTTSEngine` (`lison-v2`).

### Model slots (`src.model_settings`)
`model_for(slot, explicit=None)` returns the model of `transcriber`, `speaker_transcriber`, `aligner`, `uzbek_asr`,
`separator`, `upscaler` or `inpaint` (arg > `MEDIALAB_MODEL_<SLOT>` > `models.json` > default); `set_model(slot, model)` persists it.

### Local engine classes
* [`NavoiyTTSEngine`](file:///Users/shakhzodtojiev/Downloads/Dev/medialab/src/tts/navoiy_engine.py) (aliased as `TTSEngine`)
* [`NavoiyVoice2`](file:///Users/shakhzodtojiev/Downloads/Dev/medialab/src/tts/navoiy_engine.py)

### `NavoiyVoice2` & `NavoiyTTSEngine` (CosyVoice2 Runtime)
Zero-shot voice cloning engine fine-tuned by Aisha Group on 600 hours of Uzbek studio speech.

#### `NavoiyVoice2(base_model_dir, checkpoint_path, device=None)`
Subclass of CosyVoice2 with zero-copy memory mapping (`mmap=True`) and direct checkpoint injection without requiring original Chinese/English model files.

#### `NavoiyTTSEngine.synthesize(text, speaker_wav, output_path, emotion="calm", speed=1.0)`
Synthesizes a single text phrase conditioned on a reference speaker WAV and emotion tag.

#### `NavoiyTTSEngine.generate_all_segments(segments_data, speaker_wav, out_dir, emotion="calm", speed=1.0)`
Iterates over a timeline schedule, calculating segment rates automatically, synthesizing speech, and returning timing offsets.

---

## 6. Module: `src.subtitle_cards`

Contains [`SubtitleCardRenderer`](file:///Users/shakhzodtojiev/Downloads/Dev/medialab/src/subtitle_cards.py) for rendering PNG card plates with rounded corners and centered typography.

### `SubtitleCardRenderer.render_card(lines, output_path)`
Renders a single subtitle card plate with a transparent background.
* **Parameters:**
  * `lines` (`list[str]`): Lines of text to display on the card (1 to 2 lines). If empty `[]`, renders a clean blank base card plate (`blank_card.png`).
  * `output_path` (`str | Path`): Target PNG destination path.
* **Returns:** `Path`: Path to the rendered transparent PNG.

### `SubtitleCardRenderer.render_all(cards_data=None, out_dir=None)`
Renders an entire sequence of subtitle cards based on timeline timing definitions. Automatically generates `blank_card.png` to act as an un-breached physical barrier over the original video's subtitle bounding area.
* **Returns:** `list[Path]`: List of written image paths (including `blank_card.png`).

---

## 7. Module: `src.audio_mixer`

Contains [`AudioMixer`](file:///Users/shakhzodtojiev/Downloads/Dev/medialab/src/audio_mixer.py) for sequential vocal assembly, 8-stage broadcast mastering, dynamic sidechain ducking, and EBU R128 loudness normalization.

### `AudioMixer.assemble_vocal_track(timed_segments, total_duration, output_path, sample_rate=48000, min_gap=0.20, sequential=True)`
Constructs a master vocal track from individual segment clips by inspecting durations, removing silence artifacts, standardizing RMS levels to `-18.5 dB`, and placing segments sequentially with natural human pauses.
* **Returns:** `Path`: Path to the assembled 24-bit/48kHz master vocal WAV (`uzbek_vocals.wav`).

### `AudioMixer.mix(background_music_path, vocal_track_path, output_path, bg_volume=0.35, vocal_volume=1.55)`
Applies an 8-stage broadcast mastering chain (High-pass 75Hz, Warmth 220Hz, De-mud 480Hz, Presence 3400Hz, Brilliance 10.5kHz, Harmonic Exciter, Compressor, Limiter) and dynamic sidechain compression ducking (`sidechaincompress`) + EBU R128 (`loudnorm=I=-14.0:TP=-0.8:LRA=6.0`).
* **Parameters:**
  * `background_music_path` (`str | Path`): Clean instrumental stem (`no_vocals.wav`).
  * `vocal_track_path` (`str | Path`): Assembled master vocal track (`uzbek_vocals.wav`).
  * `output_path` (`str | Path`): Master mixed WAV destination (`uzbek_final_audio.wav`).
* **Returns:** `Path`: Mixed audio track path.

---

## 8. Module: `src.video_builder`

Contains [`VideoBuilder`](file:///Users/shakhzodtojiev/Downloads/Dev/medialab/src/video_builder.py) for hardware-accelerated video rendering.

### `VideoBuilder.build_dubbed(video_path, audio_path, output_path, video_bitrate="20000k", audio_bitrate="320k", resolution=None)`
Combines video visuals with the new localized audio track (no subtitles). Retimes background video smoothly using `setpts` if audio duration exceeds video length. Supports `resolution="4k"` for hardware Lanczos scaling to 3840x2160 at 40 Mbps.

### `VideoBuilder.embed_cover_art(video_path, thumbnail_path, output_path=None)`
Embeds a thumbnail image directly into the MP4 container as cover art / poster frame (`attached_pic`) using zero re-encoding stream copy in ~0.2s.

### `VideoBuilder.build_full(video_path, audio_path, cards_dir, output_path, cards_timing=None, video_bitrate="9000k")`
Combines video visuals, localized audio, and time-enabled subtitle card overlays.
* Automatically injects `blank_card.png` over the subtitle coordinate window from `t=0` to `t=99999` to physically obscure 100% of the original video's subtitle boxes.
* Smoothly retimes video motion with `setpts` so the background never freezes.
* Encodes via Apple Silicon `h264_videotoolbox` hardware acceleration at 9000 kbps.

---

## 9. Module: `src.speaker_manager`

Contains the multi-speaker profile registry and reference audio management system in [`src/speaker_manager.py`](file:///Users/shakhzodtojiev/Downloads/Dev/medialab/src/speaker_manager.py).

### Built-in Voice Profiles
1. **`donolik_sari` (Default):** Deep, calm, philosophical monologue narrator (*Donolik Sari* channel).
2. **`najot_nur`:** Clear, resonant modern conversational vocal timbre (*Najot Nur* channel).
3. **`nurli_media`:** Wise, measured philosophical narrator voice (*Nurli Media* channel).

### `SpeakerProfile`
Dataclass representing a registered speaker profile:
* `id` (`str`): Normalized alphanumeric slug identifier (e.g. `"donolik_sari"`).
* `name` (`str`): Display name (e.g. `"Donolik Sari"`).
* `audio_path` (`str`): Relative path to reference WAV (`data/voices/<id>/reference.wav`).
* `description` (`str`): Profile description and speaker metadata.
* `default_emotion` (`str`): Preferred emotion preset (default `"calm"`).
* `engine` (`str`): Synthesis engine (default `"navoiy"`).
* `voices` (`Dict[str, str]`): Optional per-engine voice ids, e.g. `{"elevenlabs": "<voice_id>"}`, used when a cloud engine narrates for this speaker.
* `duration` (`float`): Audio duration in seconds.
* `sample_rate` (`int`): Standardized to `24000` Hz.

### `SpeakerManager.list_speakers()`
Returns a list of all registered `SpeakerProfile` objects.

### `SpeakerManager.get_speaker(name_or_id)`
Resolves a speaker profile by ID or name (case-insensitive, slug-tolerant). If empty, returns the default speaker (`donolik_sari`).

### `SpeakerManager.register_speaker(name, audio_path, speaker_id=None, description="", default_emotion="calm", engine="navoiy")`
Processes reference audio (converts to mono 24000Hz PCM WAV, trims silence, normalizes peak), saves to `data/voices/<id>/reference.wav`, and registers the profile into `data/voices/voices.json`.

### `SpeakerManager.register_from_video(video_path, name, speaker_id=None, start_sec=0.0, duration_sec=6.0, description="", default_emotion="calm")`
Isolates vocal stems from video via Demucs, extracts reference slice, and registers speaker profile.

---

## 10. Module: `src.pipeline`

The primary CLI orchestrator and entry point.

### `run_pipeline(...)`
Executes the full pipeline according to specified arguments or manifest:
* **Parameters:**
  * `input_video` (`Path | None`): Path to input video file (defaults to `DEFAULT_INPUT_VIDEO`).
  * `manifest_path` (`Path | None`): Path to `JobManifest` JSON (loads all segments, layout, and video settings).
  * `mode` (`str`): Execution mode (`"all"`, `"separate"`, `"subtitles"`, `"dubbed"`).
  * `speaker` (`str`): Cloned speaker voice name or ID (`"donolik_sari"`, `"najot_nur"`, `"nurli_media"`).
  * `emotion` (`str`): Navoiy emotion preset (`"calm"`, `"warm"`, etc.).
  * `speed` (`float`): Global tempo multiplier (default `1.0`).
  * `ref_wav` (`Path | None`): Custom reference prompt WAV (overrides `speaker`).
  * `clean_watermark` (`bool | None`): Inpaint hardcoded watermark using Big-LaMa.
  * `force_tts` (`bool`): Force re-synthesis of speech segments even if cached.
  * `output_path` (`Path | None`): Custom destination path for master output MP4.
  * `job_dir` (`Path | None`): Custom isolated workspace folder.

---

## 11. Module: `src.manifest`

Contains data models and serializers for managing video translation projects and schedules.

### Classes:
* **`SpeechSegment`**: Represents an audio segment with `start`, `end`, `text` (Uzbek), `source_text` (original), `speed`, `seed`, `emotion`.
* **`SubtitleCard`**: Represents a lower-third subtitle plate with `start`, `end`, and `lines` (`list[str]`).
* **`JobManifest`**: Central project container:
  * `load(path) -> JobManifest`: Reads manifest from JSON.
  * `save(path)`: Writes manifest to JSON.
  * `from_default_config() -> JobManifest`: Creates manifest for default short.
  * `auto_generate_subtitle_cards(max_chars_per_line=26)`: Automatically generates subtitle cards from speech segments with balanced timings.

---

## 12. Module: `src.video_analyzer`

Provides video container inspection and responsive subtitle geometry calculation.

### `VideoAnalyzer.probe(video_path) -> VideoMetadata`
Uses `ffprobe` to extract width, height, duration, fps, aspect ratio (9:16, 16:9, 1:1, etc.), and audio properties.

### `VideoAnalyzer.calculate_layout(metadata: VideoMetadata) -> SubtitleLayout`
Computes proportional subtitle plate dimensions (`card_width`, `card_height`, `overlay_x`, `overlay_y`, `border_thickness`, `base_font_size`) tailored for vertical (Shorts/Reels) or horizontal (widescreen) videos.

---

## 13. Module: `src.transcriber`

Automates foreign speech transcription and initial job manifest generation.

### `AudioTranscriber(model_size="tiny", device=None)`
Loads OpenAI Whisper onto Apple Silicon MPS or CPU.

### `AudioTranscriber.transcribe(media_path, language=None) -> list[SpeechSegment]`
Transcribes audio/video speech into timestamped `SpeechSegment` objects.

### `AudioTranscriber.create_manifest_from_video(video_path, manifest_output_path, ...) -> JobManifest`
Probes video, calculates layout, transcribes foreign speech, and exports an editable manifest.

---

## 14. Module: `src.cli`

Unified command-line interface:
* `status`: Audits system health, neural models, voices, and active jobs.
* `formats`: Displays canonical YouTube (`16:9` / `9:16`) and Instagram (`9:16` / `4:5` / `1:1`) specifications.
* `download`: Downloads YouTube videos in 4K or best available quality via `yt-dlp`.
* `probe`: Inspects video resolution, orientation, and calculated subtitle layout.
* `transcribe`: Transcribes foreign audio via Whisper into timestamps.
* `init`: Sets up workspace and manifest for a new video (`./medialab init <video>`).
* `auto-subtitles`: Regenerates subtitle plates from segments.
* `run`: Executes full dubbing and localization from a manifest or video file.
* `studio`: Renders Remotion motion graphics (`--format`, `--resolution`, `--design`, `--sfx`, `--no-sfx`).
* `designs`: Manages UI/UX design presets (`list`, `scaffold`, `init`, `preview`).
* `overlay`: Transcribes existing videos and overlays smart motion graphics (`init`, `render`, `auto`).
* `concepts`: Lists the 12 semantic visual objects & animations triggered by speech.
* `sfx`: Lists, scaffolds, or auditions the 7 SFX templates and 14 WAV assets (`list`, `scaffold`, `test`).
* `thumbnail`: Generates localized Uzbek thumbnails (`youtube`, `instagram`, `reels`, `shorts`, `feed`, `square`).
* `voices`: Manages speaker voice profiles (`./medialab voices list|add|from-video|test`).
* `video`: Domain engine for probe, trim, extract-audio, and compress.
* `audio`: Domain engine for stem separation, transcription, synthesis, and mastering.
* `image`: Domain engine for thumbnail generation, optimization, and social aspect cropping.
* `subtitles`: Domain engine for exporting manifest to SRT and WebVTT.
* `models`: Engine/voice/model selection and model slots (`list|use|voices|add-voice|test|slots|set|reset`).
* `remotion`: Remotion MedKit (`icons`, `export`, `render [--draft|--frames|--lambda]`, `lambda-deploy`, `publish`), see §25.

---

## 15. Module: `src.video_engine`

Provides video manipulation, Apple Silicon VideoToolbox compression, zero-loss trimming, audio extraction, neural inpainting, and dubbing assembly.

### Class: `VideoEngine`

#### `VideoEngine.probe(video_path: str | Path) -> VideoMetadata`
Inspects video resolution, duration, aspect ratio, frame rate, and audio stream properties via `VideoAnalyzer`.

#### `VideoEngine.extract_frame(video_path: str | Path, output_path: str | Path, timestamp_sec: float = 0.0) -> Path`
Extracts a pristine full-resolution video frame at specified timestamp.

#### `VideoEngine.extract_best_frame(video_path: str | Path, output_path: str | Path | None = None, timestamp_sec: float | None = None) -> Path`
Extracts the highest-quality, most visually dynamic keyframe from video using intelligent contrast & brightness scoring.

#### `VideoEngine.extract_candidates(video_path: str | Path, output_dir: str | Path, count: int = 6) -> list[tuple[float, Path]]`
Extracts multiple evenly-spaced candidate frames across video duration for preview/selection.

#### `VideoEngine.trim(video_path: str | Path, output_path: str | Path, start_sec: float = 0.0, duration_sec: float | None = None) -> Path`
Extracts a video clip instantly using zero-loss stream copy (`-c copy`, no re-encoding).

#### `VideoEngine.extract_audio(video_path: str | Path, output_path: str | Path, sample_rate: int = 48000, channels: int = 2) -> Path`
Extracts uncompressed WAV (`pcm_s16le`) or high-bitrate MP3 (`libmp3lame`) audio stream from video container.

#### `VideoEngine.compress(video_path: str | Path, output_path: str | Path, quality: str = "medium", target_resolution: str | None = None) -> Path`
Compresses video for web delivery using hardware-accelerated Apple Silicon VideoToolbox (`h264_videotoolbox`) or CPU fallback (`libx264`).

#### `VideoEngine.inpaint(video_path: str | Path, output_path: str | Path, mask_path: str | Path | None = None) -> Path`
Removes hardcoded text, watermarks, or titles using Big-LaMa neural large mask inpainting.

#### `VideoEngine.dub(video_path: str | Path, audio_path: str | Path, output_path: str | Path, video_bitrate: str = "20000k", resolution: str | None = None) -> Path`
Muxes master visual track with localized audio track into high-bitrate MP4 with zero burned-in subtitles. Supports `resolution="4k"` for hardware Lanczos scaling at 40 Mbps.

#### `VideoEngine.upscale_ai(video_path: str | Path, output_path: str | Path, scale: int = 2, model_name: str = "realesr-animevideov3", audio_path: str | Path | None = None, bitrate: str = "35000k", start_sec: float | None = None, duration_sec: float | None = None) -> Path`
Upscales video to 4K Ultra HD using Tencent ARC Lab's Real-ESRGAN neural network on Apple Silicon GPU/Metal via Vulkan. Extracts frames, applies super-resolution, and multiplexes into broadcast-grade 4K MP4 with master audio.

---

## 16. Module: `src.audio_engine`

Comprehensive neural audio processing engine for separation, Whisper transcription, Navoiy-TTS voice synthesis, and broadcast mastering.

### Class: `AudioEngine`

#### `AudioEngine.separate(media_path: str | Path, output_dir: str | Path | None = None) -> tuple[Path, Path]`
Isolates vocal stem and clean instrumental background music using Meta Demucs (`htdemucs`). Returns `(no_vocals_path, vocals_path)`.

#### `AudioEngine.transcribe(media_path: str | Path, model_size: str = "tiny", language: str | None = None) -> list[SpeechSegment]`
Transcribes speech from audio/video file with timestamps using OpenAI Whisper.

#### `AudioEngine.synthesize(text: str, speaker: str | None = None, output_path: str | Path | None = None, emotion: str = "calm", speed: float = 1.0, seed: int = 1986, qc_check: bool = False, engine: str | None = None, voice: str | None = None) -> Path`
Synthesizes native Uzbek speech with the selected TTS engine (`engine`/`voice` override it: `navoiy`, `elevenlabs`, `voicelab`). The engine instance is cached per engine+voice (`AudioEngine.get_tts_engine`, `unload_tts_engine`).

#### `AudioEngine.master(background_path: str | Path, vocals_path: str | Path, output_path: str | Path, bg_volume: float = 0.35, vocal_volume: float = 1.55) -> Path`
Masters vocal and background stems into broadcast-grade EBU R128 (-14 LUFS) audio track with dynamic sidechain ducking and 8-stage parametric EQ.

#### `AudioEngine.trim_silence(audio_path: str | Path, output_path: str | Path) -> Path`
Trims leading and trailing silence and breath artifacts from audio clips.

---

## 17. Module: `src.image_engine`

Graphic asset and image manipulation engine for YouTube thumbnail localization, aspect ratio cropping for social platforms, and compression.

### Class: `ImageEngine`

#### `ImageEngine.thumbnail(base_image: str | Path, output_path: str | Path, variant: str = "1", text1: str | None = None, text2: str | None = None, text3: str | None = None) -> Path`
Renders localized Uzbek YouTube thumbnail with authentic high-contrast typography, drop shadows, and exact background clearing. Supports video files as input (automatically extracts best frame).

#### `ImageEngine.thumbnail_from_video(video_path: str | Path, output_path: str | Path, platform: str = "youtube", variant: str = "1", timestamp_sec: float | None = None, text1: str | None = None, text2: str | None = None, text3: str | None = None) -> Path`
Extracts optimal keyframe from video and renders platform-specific localized thumbnail (`youtube`, `instagram`, `reels`, `feed`).

#### `ImageEngine.generate_multiplatform_pack(video_or_image: str | Path, output_dir: str | Path | None = None, variant: str = "1", timestamp_sec: float | None = None, text1: str | None = None, text2: str | None = None, text3: str | None = None) -> dict[str, Path]`
Generates full social media thumbnail suite: YouTube (16:9), Instagram Post (1:1), Reels/Shorts (9:16), Portrait Feed (4:5).

#### `ImageEngine.optimize(image_path: str | Path, output_path: str | Path, max_width: int = 1920, quality: int = 90) -> Path`
Resizes image to max_width preserving aspect ratio and compresses to JPEG, WebP, or PNG with EXIF orientation correction.

#### `ImageEngine.crop_social(image_path: str | Path, output_path: str | Path, aspect_ratio: str = "1:1") -> Path`
Crops image centered to exact target social media aspect ratio (`"1:1"` square, `"16:9"` landscape, `"9:16"` vertical story/reel, `"4:5"` feed portrait).

#### `ImageEngine.upscale_ai(image_path: str | Path, output_path: str | Path, scale: int = 2, model_name: str = "realesr-animevideov3") -> Path`
Upscales image to Ultra HD (e.g. 720p/1080p -> 4K) using Tencent ARC Lab's Real-ESRGAN neural network with native Apple Silicon GPU acceleration. Supports `realesr-animevideov3` (animations/graphics), `realesrgan-x4plus-anime`, and `realesrgan-x4plus`.

---

## 18. Module: `src.linguistics_engine`

Uzbek language normalizer, orthoepy anti-reduction engine, and subtitle serializer.

### Class: `LinguisticsEngine`

#### `LinguisticsEngine.normalize(text: str) -> str`
Normalizes raw Uzbek text: expands numbers, ordinals, percentages, dates, units, currencies, abbreviations, fixes Cyrillic/Latin apostrophes, and tunes specialized phonetic subwords.

#### `LinguisticsEngine.apply_orthoepy(text: str) -> str`
Applies specialized phonetic subword tuning for Navoiy-TTS / CosyVoice2 to prevent Russian reduction (akanye) and English phoneme distortion.

#### `LinguisticsEngine.export_srt(segments: list, output_path: str | Path) -> Path`
Exports speech segments or subtitle cards into standard SubRip (`.srt`) file.

#### `LinguisticsEngine.export_vtt(segments: list, output_path: str | Path) -> Path`
Exports speech segments or subtitle cards into standard WebVTT (`.vtt`) file.

---

## 19. Module: `src.status_reporter`

Comprehensive diagnostic tool for inspecting hardware acceleration (MPS/CUDA), neural model weights, studio voice profiles, active jobs, and output files.

### Class: `StatusReporter`

#### `StatusReporter.report() -> dict[str, Any]`
Scans the environment and prints a formatted terminal audit report while returning structured health status dictionary.

---

## 20. Module: `src.thumbnail_generator` (legacy)

> Frozen by PROJECT_RULES Rule 0: new covers are Remotion renders (`remotion_medkit.render_thumbnail`, §25). Kept for old jobs only.

Generates localized Uzbek YouTube thumbnails by clearing original foreign text plates and rendering high-impact typography with drop shadows.

### Class: `ThumbnailGenerator`

#### `ThumbnailGenerator.extract_frame(video_path, output_path, timestamp_sec=0.0) -> Path`
Extracts full-resolution frame from video at specified second timestamp.

#### `ThumbnailGenerator.extract_best_frame(video_path, output_path=None, timestamp_sec=None) -> Path`
Analyzes multiple candidate frames across timeline, scores brightness balance and contrast variance, and extracts the optimal keyframe.

#### `ThumbnailGenerator.extract_candidates(video_path, output_dir, count=6) -> list[tuple[float, Path]]`
Extracts multiple evenly-spaced frames across video for preview and selection.

#### `ThumbnailGenerator.render_uzbek_thumbnail(...) -> Path`
Main YouTube thumbnail rendering entrypoint with 3 headline plates. Automatically extracts frame if input is a video.

#### `ThumbnailGenerator.render_social_thumbnail(base_image_path, output_path, platform="youtube", ...) -> Path`
Composes and renders localized thumbnail for specific platform: `"youtube"` (16:9), `"instagram"` (1:1), `"reels"` (9:16), `"feed"` (4:5).

#### `ThumbnailGenerator.generate_multiplatform_pack(base_image_or_video, output_dir=None, ...) -> dict[str, Path]`
Generates full multi-platform suite and updates primary master at `data/output/thumbnail.jpg`.

#### `PRESET_VARIANTS`
Preconfigured typography and copy presets:
* `Variant 1`: "ALGORITMLARNI" / "KIM O'YLAB" / "TOPGAN?"
* `Variant 2`: "ALGORITM SO'ZI" / "QAYERDAN" / "PAYDO BO'LGAN?"
* `Variant 3`: "AL-XORAZMIY" / "VA ZAMONAVIY" / "ALGORITMLAR"
* `Variant 4`: "DAHIY BOBOMIZ" / "AL-XORAZMIY" / "MEROSI"

---

## 21. Python SDK Root: `medialab` (`medialab.py`)

Top-level facade enabling clean `import medialab as ml` access:

```python
import medialab as ml

# Core Engines
ml.video         # VideoEngine
ml.audio         # AudioEngine
ml.image         # ImageEngine
ml.linguistics   # LinguisticsEngine
ml.voices        # SpeakerManager
ml.animation     # AnimationEngine
ml.studio        # RemotionStudioBridge
ml.overlay       # VideoOverlayPipeline

# Design, Platform, Semantic Object & SFX Registries
ml.DESIGN_TEMPLATES
ml.PLATFORM_SPECS
ml.SFX_TEMPLATES
ml.SEMANTIC_OBJECTS
ml.resolve_platform("instagram")
ml.detect_semantic_object("Inson aqli cheksiz")
ml.list_sfx_templates()

# Top-level functions
ml.status()      # Runs StatusReporter.report()
ml.dub(...)      # Runs run_pipeline(...)
```

---

## 22. Module: `src.platforms` (Canonical YouTube & Instagram Formats)
* `PlatformSpec` dataclass encapsulating `width`, `height`, `aspect_ratio`, `composition_id`, `thumbnail_composition_id`, `thumbnail_platform`, `resolution_preset`, bitrates, and EBU R128 `-14 LUFS` target.
* `resolve_platform(name, default="youtube") -> PlatformSpec`: Resolves `"youtube"`, `"instagram"`, `"reels"`, `"shorts"`, `"feed"`, `"square"` and ratio aliases (`"16:9"`, `"9:16"`, `"4:5"`, `"1:1"`).
* `detect_platform_from_dimensions(width, height) -> PlatformSpec`: Classifies incoming footage cleanly into `youtube`, `instagram` (`9:16`), `feed` (`4:5`), or `square` (`1:1`).

---

## 23. Package: `src.animation` (Motion Studio, Overlays, Designs, SFX & Semantic Objects)
* **`designs` (`src.animation.designs`)**: `DESIGN_TEMPLATES` (9 UI/UX presets), `list_designs()`, `get_design()`, `init_project_from_design(..., video_format=...)`, `precache_design_tts()`, `render_design_preview(..., video_format=..., music_path=None, show_captions=False)`, `scaffold_design_files()`.
* **`video_overlay` (`src.animation.video_overlay`)**: `OverlayProject`, `OverlayScene`, `TranscriptMotionAnalyzer.classify_beat()`, `VideoOverlayPipeline.attach_broll_from_dir()`, `.init_from_video(..., broll_dir=None)`, `.render(..., music_path=None, show_captions=False)`, `.auto(..., broll_dir=None, music_path=None, show_captions=False)`.
* **`semantic_objects` (`src.animation.semantic_objects`)**: `SEMANTIC_OBJECTS` (12 animated vector SVG definitions: `mind`, `idea`, `money`, `growth`, `strategy`, `audience`, `time`, `problem`, `success`, `camera_media`, `security`, `rocket_launch`), `detect_semantic_object()`, `list_semantic_objects()`.
* **`sfx` & `sfx_templates` (`src.animation.sfx`, `src.animation.sfx_templates`, `src.animation.sfx_choreography`)**: `SFXGenerator.export_pack()`, `.build_bank(..., custom_dir=...)`, `.assemble_sfx_track()`, `SFX_TEMPLATES` (7 templates + `DEFAULT_SFX_BY_DESIGN`), `scaffold_sfx_templates()`, `choreograph_timeline_sfx()` (with J-Cut pre-roll cues).
* **`toolkit` (`src.animation.toolkit`)**: `StoryboardBuilder` with `.add_concept()`, `.add_broll()`, `.add_stat_chart()`, `.add_code_demo()`, `.add_grid()`, `.add_comparison()`, `.add_timeline()`, `.add_flowchart()`, `.add_outro()`, and `validate_storyboard()`.

---

## 24. Module: `src.video_editor` & Super App NLE Extensions (`VideoEngine`, `AudioEngine`, `ml.editor`)
* **`VideoEngine.insert_broll(a_roll_video, b_roll_video, output_path, start_sec=0.0, duration_sec=None, mode="fullscreen"|"pip", pip_position="top-right")`**
* **`VideoEngine.remove_silences(video_path, output_path, noise_db="-34dB", min_silence_sec=0.45)`** (Auto Jump-Cut)
* **`VideoEngine.concat_clips(clips, output_path, transition="fade", transition_sec=0.4)`** (Multi-clip `xfade` + `acrossfade` montage)
* **`VideoEngine.color_grade(video_path, output_path, preset="cinematic"|"noir"|"warm_editorial"|"vibrant_reels"|"clean_studio")`**
* **`VideoEngine.change_speed(video_path, output_path, factor=1.25)`** (0.25x..4.0x pitch-safe `atempo`)
* **`VideoEngine.reframe(video_path, output_path, platform="instagram", blur_bg=True, smart_track=False)`** (Smart YouTube/Instagram reframing + subject tracking)
* **`AudioEngine.enhance_voice(media_path, output_path)`** & **`AudioEngine.fade_audio(media_path, output_path, fade_in=0.35, fade_out=0.60)`**

---

## 25. Module: `src.animation.remotion_medkit` (Remotion MedKit bridge)

Renders a resolved explainer storyboard with the React templates in `studio/src/medkit/` (composition `MedExplainer`),
reusing an existing narration bit-for-bit. Constants: `STUDIO_DIR`, `PUBLIC_DIR`, `ICON_LIB_DIR`,
`COMPOSITION_ID = "MedExplainer"`, `SUPPORTED_SCENES = ("illustrated", "grid", "flowchart", "comparison", "timeline", "stat_chart", "outro")`,
`ACCENT_ORDER`, `ICON_PX = 384`, `DESIGN_SIZE = (1920, 1080)`, `LAMBDA_REGION = "eu-central-1"`, `LAMBDA_SITE = "medialab-medkit"`.

**Assets**
* `accent_rgb(theme_name="corporate_clean") -> dict`: accent colours (primary, gold, success, secondary, danger).
* `icon_filename(name, rgb, label="") -> str`, `render_icon_png(name, rgb, label="", out_dir=ICON_LIB_DIR, ...) -> Path`: a Python pictogram (`illustrations.ICONS`) as a fully revealed PNG.
* `export_icon_library(theme_name="corporate_clean") -> list[Path]`: every pictogram × every accent + `index.json`.

**Props**
* `build_payload(storyboard, name, audio_rel, duration_sec=None) -> dict`: storyboard → `MedProps` (`fps`, `width`, `height`, `durationSec`, `transitionSec`, `audio`, `accents`, `scenes[{id, type, start, end, narration, visual}]`). Injects `accent` / `icon_src` per item, `lab_icon_src` for morcellation art, `takeaway_srcs` / `takeaway_accents` for the outro. Passes through `visual.emphasis`, `visual.lottie`, `visual.transition`. Raises `ValueError` for an unsupported scene type or an untimed scene. Never mutates the storyboard.
* `export_job(storyboard_path, audio_path=None, name=None) -> Path`: writes `studio/public/jobs/<name>/props.json`; a video `audio_path` is stream-copied to `audio.m4a` (written to a temp name first, so a failure never deletes the previous audio).

**Render & delivery**
* `render_job(name, output, scale=2.0, draft=False, concurrency=None, frames=None, timeout_ms=120000) -> Path`: local `npx remotion render --muted` (master: CRF 16 `slow`; draft: 1080p CRF 23 `veryfast`), then `mux_audio`.
* `render_job_lambda(name, output, scale=2.0, frames_per_lambda=None, region=LAMBDA_REGION, site=LAMBDA_SITE, max_lambdas=9) -> Path`: same on Remotion Lambda; props go up with `audio: null`, the audio is muxed locally.
* `deploy_lambda_site(region=LAMBDA_REGION, site=LAMBDA_SITE)`: uploads the studio bundle without `public/jobs/`.
* `work_dir(name) -> Path`: `data/jobs/remotion/<name>/`, home of pending/REJECTED/draft renders and temp stills.
* `default_video_output(name, title=None, output_dir=OUTPUT_DIR) -> Path`: `data/output/<title>.mp4`, or `<title> (yangi).mp4` if taken.
* `clean_output_dir(output_dir=OUTPUT_DIR) -> list[Path]`: removes folders, hidden, non-media and transient files (`TRANSIENT_MARKERS`) from `data/output/` (Rule 5.1).
* `finished_films(output_dir=OUTPUT_DIR) -> list[Path]`: MP4s in `data/output/` that have sound; `has_audio(path) -> bool`.
* `embed_cover(cover, videos=None) -> list[Path]`: embeds the cover (stream copy) into the given films or the one finished film; raises if the audio packets change.
* `render_thumbnail(output=OUTPUT_DIR / "thumbnail.jpg", variant="savol", scale=2.0, brand_name=None, tag=None, quality=92) -> Path`: the film's one cover (Rule 8.6). Renders the `MedThumbnail` still at frame `THUMB_FRAME` (59), saves a 3840x2160 JPG and lowers quality until it is ≤ `THUMB_MAX_BYTES` (2 MB). `variant` ∈ `THUMB_VARIANTS = ("savol", "yechim", "tiklanish")` (kept equal to the TS list by a test); raises `ValueError` otherwise.
* `mux_audio(picture, audio, output) -> Path`: `-c:v copy -c:a copy` (AAC/M4A), no `-shortest`.
* `audio_packets_md5(path) -> str`: MD5 of the first audio stream's packets (identity check).
* `freeze_spans(path, min_sec=4.0) -> list[(start, end)]`: stretches with no picture change (`freezedetect`).
* `publish(pending, final, audio_source=None, cover=None, allow_freeze=False) -> dict`: QA gate (flicker audit, freezes, audio MD5 == source) → cover art → move to `final`; on failure `*.REJECTED.mp4`, report `passed: False`.

**TypeScript side (`studio/src/medkit/`)**: `MedExplainer` + `medCalculateMetadata` (`MedExplainer.tsx`), `TEMPLATES` (`scenes/templates.tsx`), `HERO_ART` / `HeroArt` (`art/heroes.tsx`), `T`, `ART`, `FONT_HEAD`, `FONT_BODY` (`theme.ts`), `EASE`, `QUICK`, `STANDARD`, `SLOW`, `useScene`, `useReveal`, `useFocus`, `usePop`, `Backdrop`, `Header`, `Card`, `FocusTitle`, `Pictogram`, `Tag` (`ui/kit.tsx`), `transitionFor` (`push|rise|split|iris`), `MedThumbnail` / `THUMB_VARIANTS` (`Thumbnail.tsx`, the cover), `ClinicCard` / `ClinicEndCard` / `withClinicSec` / `loadClinicTiming` / `clinicCalculateMetadata` (`ClinicCard.tsx`, the Rule 8.7 contact end card; themes `light|navy`; voice-synced from `public/jobs/clinic_card/timing.json`; both film compositions take `clinic?: boolean`, `clinicTiming`). Python: `src.animation.clinic_card` (`LINES`, `voice()`, `export()`, `timeline()`, `total_sec(film_sec)`, `extend_vocals(film_vocals, film_sec, out, film_segments=None)`, `extend_music(src, total, out, cut_at, loop_from=20, xfade=3)`), `CLINIC` / `CLINIC_DESCRIPTION` (`brand.ts`), `FootageExplainer` + `footageCalculateMetadata` (`footage/FootageExplainer.tsx`: dubbed footage card + intro, step tracker, callouts, Lottie, end card; props `steps`, `cuts`, `callouts` of kind `underline|circle|pulse|lottie` in footage pixels, `intro`, `outro`). `render_job(..., composition=COMPOSITION_ID)` renders either composition.

