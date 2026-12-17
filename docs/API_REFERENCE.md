# API reference

The Python modules, classes and functions in `src/`. Pictures are never made here: every one is a Remotion
composition in `studio/` (see §6 and §25).

---

## 1. Module: `src.core.config`

Paths, the default speaker and the subtitle plate metrics of the built-in demo job.

### Global Path Constants
* **`ROOT_DIR`** (`Path`): Project root directory.
* **`DATA_DIR`** (`Path`): Working data (`data/`): jobs, voices, config, cache.
* **`INPUT_DIR`** (`Path`): Downloaded foreign videos (`data/input/`, made on the first download).
* **`OUTPUT_DIR`** (`Path`): Where finished videos go: `~/Downloads/medialab/` (`MEDIALAB_OUTPUT_DIR` overrides). `shown(path)` prints a path relative to the repo or as `~/…`.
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

---

## 2. Module: `src.media.ai_inpaint`

Contains the [`AIWatermarkRemover`](../src/media/ai_inpaint.py) class responsible for neural video watermark and title removal using Big-LaMa on Apple Silicon Metal Performance Shaders (`mps`).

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
  * `mask_path` (`str | Path | None`): Path to PNG mask file (defaults to `src/media/assets/watermark_mask.png`).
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

## 3. Module: `src.voice.uzbek_normalizer`

Contains the [`UzbekNormalizer`](../src/voice/uzbek_normalizer.py) class for deep linguistic standardization, apostrophe cleaning, numeral expansion, and audio artifact suppression.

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

## 4. Module: `src.audio.vocal_separator`

Contains the [`VocalSeparator`](../src/audio/vocal_separator.py) class responsible for audio extraction and source separation using the Demucs neural network.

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

## 5. Package: `src.voice.tts`

Contains the pluggable voice synthesis engines in [`src/voice/tts/`](../src/voice/tts). Guide: [MODEL_SELECTION.md](MODEL_SELECTION.md).

### Registry (`src.voice.tts.registry`) — always create engines through it

| Function | Purpose |
|---|---|
| `create_tts_engine(name=None, *, voice=None, model=None, speaker=None, project_engine=None, project_voice=None, **opts)` | Instantiate the selected engine (arg > `MEDIALAB_TTS_ENGINE` > project > `models.json` > `navoiy`). |
| `resolve_engine_name(explicit=None, project_engine=None)` | Engine name only, no model loading. |
| `resolve_voice(engine, voice=None, *, project_voice=None, speaker=None)` | Provider voice id from an alias or raw id. |
| `resolve_identity(name=None, voice=None, ...)` | Lightweight `(name, voice_id, variant)` stand-in for folders/cache keys. |
| `engine_label(obj)` / `takes_dirname(obj)` | `"elevenlabs:farruh"` / `"tts_elevenlabs_farruh"` (`"navoiy"` for stock Navoiy). |
| `list_engines()`, `get_spec(name)`, `register_engine(EngineSpec(...))` | Inspect / extend the registry. |
| `set_active_engine(name, voice=None, model=None)`, `add_voice_alias(engine, alias, voice_id)`, `describe_active()` | Persist choices in `data/config/models.json`. |

### Engine contract (`src.voice.tts.base.TTSBackend`)
Every engine has `name`, `kind` (`"local"`/`"cloud"`), `voice_id` and:
* `synthesize(text, speaker_wav=None, output_path=None, ...) -> Path`
* `synthesize_with_qc(text, speaker_wav, output_path, *, caption_text, segment_start, slot_sec, emotion, speed, seed, overwrite, ...) -> (wav, words, transcript, duration)`
* `generate_all_segments(segments_data, speaker_wav, out_dir, ...) -> list`
`CloudTTSEngine` implements all three; a provider only supplies `_render(text, output_path, *, attempt, seed, previous_text, next_text, speed)`.
`take_matches(report_path, text, engine, voice_id)` decides take reuse. Cloud engines: `ElevenLabsTTSEngine` (`eleven_v4`), `VoiceLabTTSEngine` (`lison-v2`).

### Model slots (`src.core.model_settings`)
`model_for(slot, explicit=None)` returns the model of `transcriber`, `speaker_transcriber`, `aligner`, `uzbek_asr`,
`separator`, `upscaler` or `inpaint` (arg > `MEDIALAB_MODEL_<SLOT>` > `models.json` > default); `set_model(slot, model)` persists it.

### Local engine classes
* [`NavoiyTTSEngine`](../src/voice/tts/navoiy_engine.py) (aliased as `TTSEngine`)
* [`NavoiyVoice2`](../src/voice/tts/navoiy_engine.py)

### `NavoiyVoice2` & `NavoiyTTSEngine` (CosyVoice2 Runtime)
Zero-shot voice cloning engine fine-tuned by Aisha Group on 600 hours of Uzbek studio speech.

#### `NavoiyVoice2(base_model_dir, checkpoint_path, device=None)`
Subclass of CosyVoice2 with zero-copy memory mapping (`mmap=True`) and direct checkpoint injection without requiring original Chinese/English model files.

#### `NavoiyTTSEngine.synthesize(text, speaker_wav, output_path, emotion="calm", speed=1.0)`
Synthesizes a single text phrase conditioned on a reference speaker WAV and emotion tag.

#### `NavoiyTTSEngine.generate_all_segments(segments_data, speaker_wav, out_dir, emotion="calm", speed=1.0)`
Iterates over a timeline schedule, calculating segment rates automatically, synthesizing speech, and returning timing offsets.

---

## 6. Package: `src.remotion` (the one bridge to Remotion)

Every picture Python asks for is a Remotion composition. Python passes data (props) and real frames; it draws nothing.

**`src.remotion.bridge`**: `STUDIO_DIR`, `PUBLIC_DIR`, `STAGE_DIR = studio/public/jobs/_stage`.
* `stage(path, slot) -> str` copies a real image into the staging folder and returns its `staticFile()` path; `unstage(slot)` removes it.
* `still(composition, props, output, frame=0, scale=1, image_format="png") -> Path`: one still (`npx remotion still`, props via a temp JSON file).
* `stills(jobs) -> list[Path]`: many stills from one bundle and one browser (`studio/scripts/render-stills.mjs`); a job is `{composition, props, output, frame?, scale?, imageFormat?, jpegQuality?}`.
* `render(composition, props, output, ...) -> Path`: a video render.
* `to_jpeg(png, jpg, quality=92, max_bytes=None) -> Path`: encode only (steps quality down to fit a size cap).

**`src.remotion.covers`** (Still `DubCover`, `studio/src/dubbing/DubCover.tsx`): the three-plate cover of a dubbed video on a real frame.
* `PLATFORMS` (`youtube` 1920×1080, `instagram` 1080², `reels` 1080×1920, `feed` 1080×1350), aliases `shorts`, `square`, `9:16`, `4:5`, …; `platform_key(name)`.
* `PRESET_VARIANTS` (`"1"`…`"4"`), `derive_headline_lines(name) -> (str, str, str)`.
* `render_cover(background, output, platform="youtube", lines=None, sizes=None, timestamp_sec=None) -> Path` (a video is reduced to its best frame first; JPEG under `MAX_BYTES` = 2 MB).
* `render_pack(background, output_dir, variant="1", timestamp_sec=None, lines=None, master=...) -> dict[str, Path]`: all four platforms in one batch.
* `render_variants(background, output_dir, primary_variant="1", master=...)`.

**`src.remotion.subtitles`** (Still `SubtitleCard`, `studio/src/dubbing/SubtitleCard.tsx`): transparent subtitle plates.
* `card_style(layout) -> dict`: plate size, border and base font from the video's layout.
* `render_cards(cards, out_dir, layout=None) -> list[Path]`: `blank_card.png` (empty plate, seals the original subtitles) + `card_{i}.png`; same files `VideoBuilder` overlays.

---

## 7. Module: `src.audio.audio_mixer`

Contains [`AudioMixer`](../src/audio/audio_mixer.py) for sequential vocal assembly, 8-stage broadcast mastering, dynamic sidechain ducking, and EBU R128 loudness normalization.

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

## 8. Module: `src.media.video_builder`

Contains [`VideoBuilder`](../src/media/video_builder.py) for hardware-accelerated video rendering.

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

## 9. Module: `src.voice.speaker_manager`

Contains the multi-speaker profile registry and reference audio management system in [`src/voice/speaker_manager.py`](../src/voice/speaker_manager.py).

### Built-in Voice Profiles
1. **`donolik_sari` (Default):** Deep, calm, philosophical monologue narrator (*Donolik Sari* channel).
2. **`najot_nur`:** Clear, resonant modern conversational vocal timbre (*Najot Nur* channel).
3. **`nurli_media`:** Wise, measured philosophical narrator voice (*Nurli Media* channel).
4. **`afzal_rafiqov`:** Calm, solemn, measured reader (Afzal Rafiqov).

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

## 10. Module: `src.dubbing.pipeline`

The primary CLI orchestrator and entry point.

### `run_pipeline(...)`
Executes the full pipeline according to specified arguments or manifest:
* **Parameters:**
  * `input_video` (`Path | None`): Path to input video file (defaults to `DEFAULT_INPUT_VIDEO`).
  * `manifest_path` (`Path | None`): Path to `JobManifest` JSON (loads all segments, layout, and video settings).
  * `mode` (`str`): Execution mode (`"all"`, `"separate"`, `"subtitles"`, `"dubbed"`).
  * `speaker` (`str`): Cloned speaker voice name or ID (`"donolik_sari"`, `"najot_nur"`, `"nurli_media"`, `"afzal_rafiqov"`).
  * `emotion` (`str`): Navoiy emotion preset (`"calm"`, `"warm"`, etc.).
  * `speed` (`float`): Global tempo multiplier (default `1.0`).
  * `ref_wav` (`Path | None`): Custom reference prompt WAV (overrides `speaker`).
  * `clean_watermark` (`bool | None`): Inpaint hardcoded watermark using Big-LaMa.
  * `force_tts` (`bool`): Force re-synthesis of speech segments even if cached.
  * `output_path` (`Path | None`): Custom destination path for master output MP4.
  * `job_dir` (`Path | None`): Custom isolated workspace folder.

---

## 11. Module: `src.core.manifest`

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

## 12. Module: `src.media.video_analyzer`

Provides video container inspection and responsive subtitle geometry calculation.

### `VideoAnalyzer.probe(video_path) -> VideoMetadata`
Uses `ffprobe` to extract width, height, duration, fps, aspect ratio (9:16, 16:9, 1:1, etc.), and audio properties.

### `VideoAnalyzer.calculate_layout(metadata: VideoMetadata) -> SubtitleLayout`
Computes proportional subtitle plate dimensions (`card_width`, `card_height`, `overlay_x`, `overlay_y`, `border_thickness`, `base_font_size`) tailored for vertical (Shorts/Reels) or horizontal (widescreen) videos.

---

## 13. Module: `src.dubbing.transcriber`

Automates foreign speech transcription and initial job manifest generation.

### `AudioTranscriber(model_size="tiny", device=None)`
Loads OpenAI Whisper onto Apple Silicon MPS or CPU.

### `AudioTranscriber.transcribe(media_path, language=None) -> list[SpeechSegment]`
Transcribes audio/video speech into timestamped `SpeechSegment` objects.

### `AudioTranscriber.create_manifest_from_video(video_path, manifest_output_path, ...) -> JobManifest`
Probes video, calculates layout, transcribes foreign speech, and exports an editable manifest.

---

## 14. Package: `src.cli`

`./medialab` = `python -m src.cli` = `medialab` console script (`src.cli:main`). `app.py` builds the parser and dispatches;
the handlers live in `commands/`: `system` (status, formats), `media` (download, probe, video, audio, image, subtitles),
`dubbing` (transcribe, init, auto-subtitles, run, cover), `voice` (voices, models, global `--tts-*` / `--use-model` flags),
`films` (article, remotion), `media` also holds `refs` and `styles`.

* `status`: Audits system health, neural models, voices, and active jobs.
* `styles`: Every video style by its unique name (`studio/styles.json`), or one style and how to render it.
* `refs`: Style references (`list`, `frames`, `pinterest`, `youtube`), see §26.
* `formats`: Displays canonical YouTube (`16:9` / `9:16`) and Instagram (`9:16` / `4:5` / `1:1`) specifications.
* `download`: Downloads YouTube videos in 4K or best available quality via `yt-dlp`.
* `probe`: Inspects video resolution, orientation, and calculated subtitle layout.
* `transcribe`: Transcribes foreign audio via Whisper into timestamps.
* `init`: Sets up workspace and manifest for a new video (`./medialab init <video>`).
* `auto-subtitles`: Regenerates subtitle plates from segments.
* `run`: Executes full dubbing and localization from a manifest or video file.
* `voices`: Manages speaker voice profiles (`./medialab voices list|add|from-video|test`).
* `video`: probe, trim, extract-audio, extract-frame, extract-candidates, compress, upscale-ai, broll, jumpcut, concat, grade, speed, reframe.
* `audio`: separate, transcribe, synthesize, master, enhance, fade.
* `article`: a clinic article to a draft DocFilm `shots.json` (`src.films.article`).
* `cover` (alias `thumbnail`): Remotion `DubCover` for a dubbed video or image (`--platform youtube|instagram|reels|feed|all`, `--variant`, `--text1..3`, `--candidates`).
* `image`: cover (Remotion), optimization, social aspect cropping, AI upscaling.
* `subtitles`: Domain engine for exporting manifest to SRT and WebVTT.
* `models`: Engine/voice/model selection and model slots (`list|use|voices|add-voice|test|slots|set|reset`).
* `remotion`: Remotion MedKit (`icons` lists the SVG pictograms, `export`, `render [--draft|--frames|--lambda]`, `lambda-deploy`, `publish`), see §25.

---

## 15. Module: `src.media.video_engine`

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

## 16. Module: `src.audio.audio_engine`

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

## 17. Module: `src.media.image_engine`

Image tools: covers (rendered by Remotion through `src.remotion.covers`), social crops, compression and AI upscaling.

### Class: `ImageEngine`

#### `ImageEngine.thumbnail(base_image: str | Path, output_path: str | Path, variant: str = "1", text1: str | None = None, text2: str | None = None, text3: str | None = None) -> Path`
YouTube cover via Remotion `DubCover` (`covers.render_cover`). A video input is reduced to its best frame first.

#### `ImageEngine.thumbnail_from_video(video_path: str | Path, output_path: str | Path, platform: str = "youtube", variant: str = "1", timestamp_sec: float | None = None, text1: str | None = None, text2: str | None = None, text3: str | None = None) -> Path`
Best frame of the video → Remotion `DubCover` for one platform (`youtube`, `instagram`, `reels`, `feed`).

#### `ImageEngine.generate_multiplatform_pack(video_or_image: str | Path, output_dir: str | Path | None = None, variant: str = "1", timestamp_sec: float | None = None, text1: str | None = None, text2: str | None = None, text3: str | None = None) -> dict[str, Path]`
All four covers in one Remotion batch (`covers.render_pack`): YouTube 16:9, Instagram 1:1, Reels/Shorts 9:16, Feed 4:5.

#### `ImageEngine.optimize(image_path: str | Path, output_path: str | Path, max_width: int = 1920, quality: int = 90) -> Path`
Resizes image to max_width preserving aspect ratio and compresses to JPEG, WebP, or PNG with EXIF orientation correction.

#### `ImageEngine.crop_social(image_path: str | Path, output_path: str | Path, aspect_ratio: str = "1:1") -> Path`
Crops image centered to exact target social media aspect ratio (`"1:1"` square, `"16:9"` landscape, `"9:16"` vertical story/reel, `"4:5"` feed portrait).

#### `ImageEngine.upscale_ai(image_path: str | Path, output_path: str | Path, scale: int = 2, model_name: str = "realesr-animevideov3") -> Path`
Upscales image to Ultra HD (e.g. 720p/1080p -> 4K) using Tencent ARC Lab's Real-ESRGAN neural network with native Apple Silicon GPU acceleration. Supports `realesr-animevideov3` (animations/graphics), `realesrgan-x4plus-anime`, and `realesrgan-x4plus`.

---

## 18. Module: `src.voice.linguistics_engine`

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

## 19. Module: `src.core.status_reporter`

Comprehensive diagnostic tool for inspecting hardware acceleration (MPS/CUDA), neural model weights, studio voice profiles, active jobs, and output files.

### Class: `StatusReporter`

#### `StatusReporter.report() -> dict[str, Any]`
Scans the environment and prints a formatted terminal audit report while returning structured health status dictionary.

---

## 20. Module: `src.media.frames`

Picks and extracts **real** frames (no drawing). Class `Frames`:
* `extract_frame(video_path, output_path, timestamp_sec=0.0) -> Path`
* `extract_best_frame(video_path, output_path=None, timestamp_sec=None) -> Path`: scores brightness balance and contrast over candidate frames.
* `extract_candidates(video_path, output_dir, count=6) -> list[tuple[float, Path]]`
* `download_thumbnail(url, output_path) -> Path`; `VIDEO_EXTENSIONS`.

---

## 21. Python SDK: `src.sdk`

One import for scripts and notebooks (media tools, voice and dubbing; pictures are Remotion):

```python
from src import sdk as ml

ml.video         # VideoEngine
ml.editor        # VideoEditor
ml.audio         # AudioEngine
ml.image         # ImageEngine
ml.linguistics   # LinguisticsEngine
ml.voices        # SpeakerManager
ml.models        # src.voice.tts.registry (create_tts_engine, set_active_engine, list_engines)

ml.PLATFORM_SPECS, ml.FORMAT_CHOICES, ml.resolve_platform("instagram")
ml.COLOR_PRESETS

ml.status()      # StatusReporter.report()
ml.dub(...)      # run_pipeline(...)
ml.__version__   # "3.0.0"
```

---

## 22. Module: `src.core.platforms` (Canonical YouTube & Instagram Formats)
* `PlatformSpec` dataclass encapsulating `width`, `height`, `aspect_ratio`, `thumbnail_platform`, `resolution_preset`, bitrates, and EBU R128 `-14 LUFS` target.
* `resolve_platform(name, default="youtube") -> PlatformSpec`: Resolves `"youtube"`, `"instagram"`, `"reels"`, `"shorts"`, `"feed"`, `"square"` and ratio aliases (`"16:9"`, `"9:16"`, `"4:5"`, `"1:1"`).
* `detect_platform_from_dimensions(width, height) -> PlatformSpec`: Classifies incoming footage cleanly into `youtube`, `instagram` (`9:16`), `feed` (`4:5`), or `square` (`1:1`).

---

## 23. Films and sound packs: `src.films.docfilm`, `src.films.viral_voice`, `src.voice.forced_align`, `src.audio.keynote_sfx`, `src.audio.viral_sfx`
* **`src.films.docfilm`** (CLI `uv run python -m src.films.docfilm <cmd> <job>`): `Job`, `kinds()` (object catalogue kinds from `studio/src/docfilm/CATALOG.md`), `check()`, `timing()`, `stills()`, `voice()`, `mix()`, `render(final, title)`, `reel()`, `cover()`, `description()` (`data/jobs/<job>/YOUTUBE.txt` and `<title>/<title>.txt`), `qa(path)` (flicker + freeze gate), `prepend_cover()`. Finals: `~/Downloads/medialab/<title>/<title>.mp4`, `.jpg`, `.txt`, `Инстаграм/<title>.mp4`.
* **`src.films.viral_voice`** (CLI `uv run python -m src.films.viral_voice {preview,voice,mix,render,deliver,cover} <name> [--redo 2,5] [--render] [--final] [--folder shorts]`): `Short(name)` (spec `studio/public/viral/<name>.json`, takes in `data/jobs/viral_<name>/audio/elevenlabs_farruh/`, voiced spec `studio/public/jobs/viral_<name>/spec.json`), `voice(sh, redo)` (one ElevenLabs take per beat, a take of the same sentence reused for free), `build(sh, silent)` (beat lengths from the takes or estimates, word-synced caption pages), `render(sh, final, folder=None)` (1080p draft or 4K final with QA; a final goes to `~/Downloads/medialab/<folder>/<title>/<title>.mp4` and copies the spec to `projects/<folder or title>/<title>.json`), `deliver(title, folder=None)` (copies the one description `projects/<folder or title>/<title>.txt` beside the final), `cover(sh, folder=None)` (renders `<style>-reelcover` at 2160×3840 to `<title>.jpg` beside the final, rebuilds the MP4 from the master with the cover as its first `COVER_SEC` = 0.5 s and embeds it as cover art), `prepend_cover(src, jpg, dst, fps, sec)`. Timing constants: `FIRST_LEAD = 0.1`, `LEAD = 0.3`, `GAP = 0.3`, `CTA_TAIL = 1.4`, `MIN_SEC` (shortest beat per kind).
* **`src.voice.forced_align`**: `align(wav, text) -> list[Word]` (`Word(text, start, end)`): ElevenLabs forced alignment of the known text, cached beside the take as `.align.json`; one aligned word per written word, a dash joins the word before it.
* **`src.audio.keynote_sfx`** (CLI `uv run python -m src.audio.keynote_sfx [--music ID …] [--audition]`): the keynote sound pack from Mixkit (`build_pack()` → `studio/public/sfx/viral/keynote/`), music (`fetch_music(id)` → `studio/public/music/`), downloads cached in `data/cache/mixkit/`; `build_audition()` writes a listening page to `data/jobs/sfx_audition/`.
* **`src.audio.viral_sfx`** (CLI `uv run python -m src.audio.viral_sfx`, the classic look): `ROLES` (19 sound roles), procedural synths (`boom`, `ping`, `bubble`, `ding`, `buzzer`, `alarm`, `laser`, `synth_whoosh`, `counter`, `phone`, `clock_tick`, `vs_hit`, `confetti`, `reverse_swell`, `key_click`, `drone`), `BASE` + `PACKS` (per-template sound choices); `build(out)` writes `studio/public/sfx/viral/<template>/<role>.wav` + `manifest.json`.
* **`src.audio.sfx`**: `SFXGenerator` (procedural 48 kHz studio sounds, reused by the viral packs).
* **TypeScript (`studio/src/viral/`)**: `STYLES`, `TEMPLATE_IDS`, `fontOf` (`styles.ts`); `ViralSpec`, `Beat`, `CoverSpec` (`types.ts`); `T`, `layout`, `words`, `beatSec` (`timing.ts`); `cuesFor`, `SfxTrack`, `Camera`, `FxOverlay` (`fx.tsx`); `ViralVideo`, `ViralCover`, `viralCalculateMetadata` (`ViralTemplate.tsx`); keynote motion (`vfx.tsx`); word-synced caption pages (`captions.tsx`); `SAMPLES` (`samples.ts`). Seven templates: `neon`, `paper`, `messenger`, `dusk`, `hazard`, `arena`, `confetti`.

---

## 24. Module: `src.media.video_editor` & Super App NLE Extensions (`VideoEngine`, `AudioEngine`, `ml.editor`)
* **`VideoEngine.insert_broll(a_roll_video, b_roll_video, output_path, start_sec=0.0, duration_sec=None, mode="fullscreen"|"pip", pip_position="top-right")`**
* **`VideoEngine.remove_silences(video_path, output_path, noise_db="-34dB", min_silence_sec=0.45)`** (Auto Jump-Cut)
* **`VideoEngine.concat_clips(clips, output_path)`** (hard-cut join; transitions belong in a Remotion composition)
* **`VideoEngine.color_grade(video_path, output_path, preset="cinematic"|"noir"|"warm_editorial"|"vibrant_reels"|"clean_studio")`**
* **`VideoEngine.change_speed(video_path, output_path, factor=1.25)`** (0.25x..4.0x pitch-safe `atempo`)
* **`VideoEngine.reframe(video_path, output_path, platform="instagram", blur_bg=True, smart_track=False)`** (Smart YouTube/Instagram reframing + subject tracking)
* **`AudioEngine.enhance_voice(media_path, output_path)`** & **`AudioEngine.fade_audio(media_path, output_path, fade_in=0.35, fade_out=0.60)`**

---

## 25. Module: `src.films.remotion_medkit` (Remotion MedKit bridge)

Renders a resolved explainer storyboard with the React templates in `studio/src/medkit/` (composition `MedExplainer`),
reusing an existing narration bit-for-bit. Constants: `STUDIO_DIR`, `PUBLIC_DIR`, `ICONS_TSX`,
`COMPOSITION_ID = "MedExplainer"`, `SUPPORTED_SCENES = ("illustrated", "grid", "flowchart", "comparison", "timeline", "stat_chart", "outro")`,
`ACCENTS`, `ACCENT_ORDER`, `DESIGN_SIZE = (1920, 1080)`, `LAMBDA_REGION = "eu-central-1"`, `LAMBDA_SITE = "medialab-medkit"`.

**Assets**
* `accent_rgb() -> dict`: accent colours (primary, gold, success, secondary, danger), mirrors `studio/src/medkit/theme.ts`.
* `icon_names() -> list[str]`: the SVG pictograms in `studio/src/medkit/art/icons.tsx` (preview: Still `MedIcons`). Props carry the icon **name** and accent; an unknown name fails the export.

**Props**
* `build_payload(storyboard, name, audio_rel, duration_sec=None) -> dict`: storyboard → `MedProps` (`fps`, `width`, `height`, `durationSec`, `transitionSec`, `audio`, `accents`, `scenes[{id, type, start, end, narration, visual}]`). Injects `accent` (and checks `icon` against `icon_names()`) per item, `lab_icon` / `lab_accent` for morcellation art, `takeaway_icons` / `takeaway_accents` for the outro. Passes through `visual.emphasis`, `visual.lottie`, `visual.transition`. Raises `ValueError` for an unsupported scene type or an untimed scene. Never mutates the storyboard.
* `export_job(storyboard_path, audio_path=None, name=None) -> Path`: writes `studio/public/jobs/<name>/props.json`; a video `audio_path` is stream-copied to `audio.m4a` (written to a temp name first, so a failure never deletes the previous audio).

**Render and output**
* `render_job(name, output, scale=2.0, draft=False, concurrency=None, frames=None, timeout_ms=120000) -> Path`: local `npx remotion render --muted` (master: CRF 16 `slow`; draft: 1080p CRF 23 `veryfast`), then `mux_audio`.
* `render_job_lambda(name, output, scale=2.0, frames_per_lambda=None, region=LAMBDA_REGION, site=LAMBDA_SITE, max_lambdas=9) -> Path`: same on Remotion Lambda; props go up with `audio: null`, the audio is muxed locally.
* `deploy_lambda_site(region=LAMBDA_REGION, site=LAMBDA_SITE)`: uploads the studio bundle without `public/jobs/`.
* `work_dir(name) -> Path`: `data/jobs/remotion/<name>/`, home of pending/REJECTED/draft renders and temp stills.
* `default_video_output(name, title=None, output_dir=OUTPUT_DIR) -> Path`: `~/Downloads/medialab/<title>/<title>.mp4`, or `<title> (new).mp4` if taken.
* `film_dir(title)`: `~/Downloads/medialab/<title>/`; `in_output_dir(path) -> bool`.
* `finished_films(output_dir=OUTPUT_DIR) -> list[Path]`: MP4s with sound in `~/Downloads/medialab/` and its film folders; `has_audio(path) -> bool`.
* `cover_path(film) -> Path`: the film's cover beside it (`<title>.jpg`).
* `embed_cover(cover, videos=None) -> list[Path]`: embeds the cover (stream copy) into the given films or the one finished film; raises if the audio packets change.
* `render_thumbnail(output=OUTPUT_DIR / "thumbnail.jpg", variant="question", scale=2.0, brand_name=None, tag=None, quality=92) -> Path`: the film's one cover. Renders the `MedThumbnail` still at frame `THUMB_FRAME` (59), saves a 3840x2160 JPG and lowers quality until it is ≤ `THUMB_MAX_BYTES` (2 MB). `variant` ∈ `THUMB_VARIANTS = ("question", "solution", "recovery", "process")` (kept equal to the TS list by a test); raises `ValueError` otherwise.
* `mux_audio(picture, audio, output) -> Path`: `-c:v copy -c:a copy` (AAC/M4A), no `-shortest`.
* `audio_packets_md5(path) -> str`: MD5 of the first audio stream's packets (identity check).
* `freeze_spans(path, min_sec=4.0) -> list[(start, end)]`: stretches with no picture change (`freezedetect`).
* `publish(pending, final, audio_source=None, cover=None, allow_freeze=False) -> dict`: QA gate (flicker audit, freezes, audio MD5 == source) → cover art → move to `final`; on failure `*.REJECTED.mp4`, report `passed: False`.

**TypeScript side (`studio/src/medkit/`)**: `MedExplainer` + `medCalculateMetadata` (`MedExplainer.tsx`), `TEMPLATES` (`scenes/templates.tsx`), `HERO_ART` / `HeroArt` (`art/heroes.tsx`), `T`, `ART`, `FONT_HEAD`, `FONT_BODY` (`theme.ts`), `EASE`, `QUICK`, `STANDARD`, `SLOW`, `useScene`, `useReveal`, `useFocus`, `usePop`, `Backdrop`, `Header`, `Card`, `FocusTitle`, `Pictogram`, `Tag` (`ui/kit.tsx`), `transitionFor` (`push|rise|split|iris`), `MedThumbnail` / `THUMB_VARIANTS` (`Thumbnail.tsx`, the cover), `ClinicCard` / `ClinicEndCard` / `withClinicSec` / `loadClinicTiming` / `clinicCalculateMetadata` (`ClinicCard.tsx`, the contact end card; themes `light|navy`; voice-synced from `public/jobs/clinic_card/timing.json`; both film compositions take `clinic?: boolean`, `clinicTiming`). Python: `src.films.clinic_card` (`LINES`, `voice()`, `export()`, `timeline()`, `total_sec(film_sec)`, `extend_vocals(film_vocals, film_sec, out, film_segments=None)`, `extend_music(src, total, out, cut_at, loop_from=20, xfade=3)`), `CLINIC` / `CLINIC_DESCRIPTION` (`brand.ts`). `render_job(..., composition=COMPOSITION_ID)` renders any registered composition.

---

## 26. Style references: `src.media.references`, `src.media.youtube`

Looks the owner likes, kept in `references/<set>/` (git-ignored except `README.md`) to study and rebuild in Remotion.
CLI: `./medialab refs` (Recipe 3 in [CLI_AND_WORKFLOWS.md](CLI_AND_WORKFLOWS.md)).

**`src.media.references`**: `REFS` (`references/`), `IMAGES`, `CLIPS`, `FULL_SIZE = 1920` (a reference with a
shorter long edge is flagged small).
* `sets(root=REFS) -> dict`: every set with its pictures and clips.
* `frames(clip, n=8, width=720) -> list[Path]`: stills spread over a clip into `<clip>_frames/`.
* `media_urls(pin) -> (urls, ext) | None`: the best sources of a Pinterest pin: the original image
  (`i.pinimg.com/originals/…`) then the largest listed size, or the highest-resolution HLS stream of a video pin.
* `pinterest(board=None) -> list[Path]`: the owner's boards (or one) into `references/pinterest/<board>/`, through the
  official API v5 (`https://api.pinterest.com/v5`, `PINTEREST_ACCESS_TOKEN`), with each file's size in `pins.json`. No scraping.
* `playable(clip) -> bool`: H.264 and HEVC are kept; VP9/AV1 video and Opus audio are converted to HEVC
  (`hevc_videotoolbox`, tag `hvc1`, bitrate by size) + AAC so QuickTime plays the clip.
* `youtube(url, name=None, *, quality="4k", start=None, end=None, playlist=False, cookies_browser=None, n_frames=12)
  -> list[Path]`: download, make playable, write stills and `videos.json` (source, channel and size of each clip).

**`src.media.youtube`** (also used by `./medialab download`):
* `ytdlp_format(quality) -> str`: the best video up to `BOUNDS[quality]`, SDR before HDR, plus the best audio.
* `seconds(stamp) -> float | None`: `75`, `"1:15"` or `"0:01:15"` to seconds.
* `download(url, out_dir, quality="4k", *, start=None, end=None, playlist=False, cookies_browser=None)
  -> list[(Path, info)]`: yt-dlp with `format_sort` resolution, fps, H.264, AAC; `start`/`end` download only that part.
