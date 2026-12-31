# API reference

The Python modules, classes and functions in `src/`. Pictures are never made here: every one is a Remotion
composition in `studio/` (see §6 and §25).

---

## 1. Module: `src.core.config`

Paths, the default speaker and the default subtitle plate metrics.

### Paths
* **`ROOT_DIR`** (`Path`): Project root directory.
* **`DATA_DIR`** (`Path`): Working data (`data/`): jobs, voices, config, cache.
* **`INPUT_DIR`** (`Path`): Downloaded foreign videos (`data/input/`, made on the first download).
* **`OUTPUT_DIR`** (`Path`): Where finished videos go: `~/Downloads/medialab/` (`MEDIALAB_OUTPUT_DIR` overrides; the tests use a temp folder). The folders inside it come from `src.core.projects` (§27).
* **`AUDIO_DIR`**, **`STEMS_DIR`** (`Path`): where `audio separate` without `--output-dir` leaves its stems (`data/audio/stems/`).
* **`VOICES_DIR`** (`Path`): Cloned speaker voice profiles library (`data/voices/`).
* **`shown(path) -> str`**: a path as printed: relative to the repo, or `~/…`.
* **`DEFAULT_SPEAKER`** (`str = "donolik_sari"`): Primary default cloned speaker voice profile ID (*Donolik Sari*).

### Subtitle plate (used where a manifest's `layout` says nothing)
* **`CARD_WIDTH`** `= 818`, **`CARD_HEIGHT`** `= 220`, **`CARD_BORDER_THICKNESS`** `= 16` (pixels).
* **`CARD_BORDER_COLOR`** `= (210, 203, 206, 255)`, **`CARD_BG_COLOR`** `= (33, 25, 26, 255)`, **`CARD_TEXT_COLOR`** `= (255, 255, 255, 255)` (RGBA).
* **`CARD_OVERLAY_X`** `= 131`, **`CARD_OVERLAY_Y`** `= 972`: its place on a $1080 \times 1920$ picture.

---

## 2. Module: `src.media.ai_inpaint`

Contains the [`AIWatermarkRemover`](../src/media/ai_inpaint.py) class responsible for neural video watermark and title removal using Big-LaMa on Apple Silicon Metal Performance Shaders (`mps`).

### Class: `AIWatermarkRemover`

#### `__init__(bbox, mask_path=None, model_path=None, device=None)`
Loads the Big-LaMa TorchScript model onto the selected device (`mps`, `cuda` or `cpu`) and prepares the crop window, the mask and its Gaussian feathered edge ($\sigma = 1.5\text{ px}$).
* **Parameters:**
  * `bbox` (`Sequence[int]`): The watermark in the video's pixels, `[x0, y0, x1, y1]`. Required: there is no default box. The crop window is this box plus 16 px, grown to a multiple of 32 px (at least 64).
  * `mask_path` (`str | Path | None`): A picture of the crop window, white where the letters are, to repaint only them. Without it the whole box is repainted.
  * `model_path` (`str | Path | None`): Path to a local `lama.pt`; the default comes from the model slot `inpaint` (Hugging Face `JosephCatrambone/big-lama-torchscript`).
  * `device` (`str | None`): Compute device override (`"mps"`, `"cuda"`, or `"cpu"`).

#### `inpaint_frame(full_frame: Image.Image) -> Image.Image`
Inpaints a single PIL image at 1:1 native resolution with soft alpha feathering. The crop window is shifted to stay inside a smaller picture.

#### `inpaint_video(input_video, output_video, batch_size=4, bitrate="9000k", force=False, preserve_audio=False) -> Path`
Processes an entire MP4 video stream at 1:1 scale using FFmpeg rawvideo pipes and hardware-accelerated encoding (`h264_videotoolbox`).
* **Parameters:**
  * `input_video`, `output_video` (`str | Path`): The source and the cleaned video.
  * `batch_size` (`int`, default `4`): Number of crops processed per neural forward pass.
  * `bitrate` (`str`, default `"9000k"`): Target video bitrate for the encoder.
  * `force` (`bool`, default `False`): If `True`, forces regeneration even if the output file already exists.
  * `preserve_audio` (`bool`, default `False`): Copies the source's sound into the result.
* **Returns:** `Path`: the cleaned video file.

---

## 3. Module: `src.voice.uzbek_normalizer`

Contains the [`UzbekNormalizer`](../src/voice/uzbek_normalizer.py) class: raw Uzbek text to words a voice can read.

### Class: `UzbekNormalizer`

#### `normalize(text: str, mode: str = "infer", to_lower: bool = False) -> str`
Main entrypoint: quotes and dashes, Cyrillic to Latin, apostrophes, dates, times, currencies, percentages, fractions, Roman numerals, ordinals, abbreviations and numbers in words, then orthoepy. `mode="train"` stops after the safe steps (script, apostrophes).

#### The steps, each a static method
* `sanitize_speech_punctuation(text)`: drops quotation marks and turns dashes into comma pauses.
* `cyrillic_to_latin(text)`, `canonicalize_apostrophes(text)`: one script, one apostrophe (`‘`, `’`, `ʻ`, `ʼ`, … become `'`).
* `expand_dates`, `expand_time`, `expand_currencies`, `expand_percentages`, `expand_fractions`, `expand_math_symbols`, `expand_roman_numerals`, `expand_ordinals_and_suffixes`, `expand_abbreviations`, `expand_colloquial`, `expand_all_numbers`: digits and signs in natural spoken Uzbek.
* `apply_orthoepy(text)`: respells words the local model would reduce or assimilate wrongly (e.g. `halovat`).
* `int_to_words(n)`, `ordinal_words(n)`, `number_to_words(num_str)`: helpers.

---

## 4. Module: `src.audio.vocal_separator`

Contains the [`VocalSeparator`](../src/audio/vocal_separator.py) class responsible for audio extraction and source separation using the Demucs neural network.

### `VocalSeparator.separate(video_or_audio_path, output_dir=None)`
Runs Demucs with `--two-stems=vocals`: the instrumental score and the dry vocals. The model is the slot `separator` (default `htdemucs`).
* **Parameters:**
  * `video_or_audio_path` (`str | Path`): Path to the video or audio.
  * `output_dir` (`str | Path | None`): Directory for the stems (default `STEMS_DIR`).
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
| `engine_label(engine_obj)` / `takes_dirname(engine_obj)` | `"elevenlabs:farruh"` / `"tts_elevenlabs_farruh"` (`"navoiy"` for stock Navoiy). |
| `list_engines()`, `get_spec(name)`, `register_engine(EngineSpec(...))` | Inspect / extend the registry. |
| `set_active_engine(name, voice=None, model=None)`, `add_voice_alias(engine, alias, voice_id)`, `describe_active()` | Persist choices in `data/config/models.json`. |

### Engine contract (`src.voice.tts.base.TTSBackend`)
Every engine has `name`, `kind` (`"local"`/`"cloud"`), `voice_id` and:
* `synthesize(text, speaker_wav=None, output_path=None, ...) -> Path`
* `synthesize_with_qc(text, speaker_wav, output_path, *, caption_text, segment_start, slot_sec, emotion, speed, seed, overwrite, ...) -> (wav, words, transcript, duration)`
* `generate_all_segments(segments_data, speaker_wav, out_dir, ...) -> list`
`CloudTTSEngine` implements all three; a provider only supplies `_render(text, output_path, *, attempt, seed, previous_text, next_text, speed)`.
`voice_text(text)` turns Uzbek Cyrillic into Latin; the cloud engines pass every text and its neighbours through it, so a model never gets Cyrillic.
`take_matches(report_path, text, engine, voice_id)` decides take reuse. `CreditBudgetExceeded` stops a run before it spends more characters than its budget. Cloud engines: `ElevenLabsTTSEngine` (`eleven_v4`), `VoiceLabTTSEngine` (`lison-v2`).

### Model slots (`src.core.model_settings`)
`model_for(slot, explicit=None)` returns the model of `transcriber`, `speaker_transcriber`, `aligner`, `uzbek_asr`,
`separator`, `upscaler` or `inpaint` (arg > `MEDIALAB_MODEL_<SLOT>` > `models.json` > default); `set_model(slot, model)` persists it.
`load_settings()` is the defaults with `data/config/models.json` over them (`settings_path()`), `get_setting("tts.engine")` and `set_setting(dotted, value)`
read and write one value, `engine_settings(engine)` one engine's block; `load_dotenv()` reads the keys of `.env`.

### Local engine classes
* [`NavoiyTTSEngine`](../src/voice/tts/navoiy_engine.py) (aliased as `TTSEngine`)
* [`NavoiyVoice2`](../src/voice/tts/navoiy_engine.py)
* [`MlxModel`](../src/voice/tts/navoiy_mlx.py) (its model on the Apple GPU, used by itself once installed)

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
* `stills(jobs) -> list[Path]`: one or many stills from one bundle and one browser (`studio/scripts/render-stills.mjs`); a job is `{composition, props, output, frame?, scale?, imageFormat?, jpegQuality?}`.
* `render(composition, output, props=None, scale=1.0, extra=()) -> Path`: a video render (`npx remotion render`, props via a temp JSON file, `extra` = more flags).
* `to_jpeg(png, jpg, quality=92, max_bytes=None) -> Path`: encode only (steps quality down to fit a size cap).

**`src.remotion.covers`** (Still `DubCover`, `studio/src/dubbing/DubCover.tsx`): the three-plate cover of a dubbed video on a real frame.
* `PLATFORMS` (`youtube` 1920×1080, `instagram` 1080², `reels` 1080×1920, `feed` 1080×1350), aliases `shorts`, `square`, `9:16`, `4:5`, …; `platform_key(platform)`.
* `derive_headline_lines(title) -> (str, str, str)`: the title split into three uppercase lines; a short one is filled up in its own script.
* `render_cover(background, output, platform="youtube", *, lines, sizes=None, timestamp_sec=None, words=(), pictures=()) -> Path` (a video is reduced to its best frame first; JPEG under `MAX_BYTES` = 2 MB). With `words` the background is the original's own cover, its words redrawn ([DUBBING.md](DUBBING.md), section 5).
* `render_pack(background, output_dir, lines, timestamp_sec=None) -> dict[str, Path]`: all four platforms in one batch, `<output_dir>/thumbnail_<platform>.jpg`.

**`src.remotion.subtitles`** (Still `SubtitleCard`, `studio/src/dubbing/SubtitleCard.tsx`): transparent subtitle plates.
* `card_style(layout) -> dict`: plate size, border and base font from the video's layout.
* `render_cards(cards, out_dir, layout=None) -> list[Path]`: `blank_card.png` (empty plate, seals the original subtitles) + `card_{i}.png`; same files `VideoBuilder` overlays.

**`src.dubbing.labels`** (composition `DubLabel`, `studio/src/dubbing/DubLabel.tsx`): words drawn in the original's picture, in Uzbek over it ([DUBBING.md](DUBBING.md), section 4).
* `render_labels(labels, out_dir, scale=1.0) -> list[(clip, first, last)]`: one transparent ProRes 4444 clip per label; a clip of the same words and size is used again.
* `overlay_chain(overlays, fps, first_input, before=None) -> str`: the ffmpeg filter that lays them over `[0:v]` at exactly their frames, as `[labelled]`; `VideoBuilder.build_dubbed(..., overlays=...)` uses it.

**`src.remotion.styles`** (`studio/styles.json`): `load_styles()`, every video style by its unique name (`./medialab styles`); `get_style(name)` one of them (`StyleError` for an unknown name); `render_commands(st)` how to make a video in it.

---

## 7. Module: `src.audio.audio_mixer`

Contains [`AudioMixer`](../src/audio/audio_mixer.py) for vocal assembly, broadcast mastering, dynamic sidechain ducking, and EBU R128 loudness normalization.

### `AudioMixer.assemble_vocal_track(timed_segments, total_duration, output_path, sample_rate=48000, min_gap=0.20, sequential=True)`
Constructs a master vocal track from individual segment clips: trims silence and stray breaths, levels each take to `-18.5 dB` RMS and places it. `sequential=True` puts the takes one after another with `min_gap` between them; `sequential=False` (dubbing) starts each at its own `start`, or right after the line before it if that one is still speaking.
* **Returns:** `Path`: Path to the assembled 24-bit/48kHz master vocal WAV (`uzbek_vocals.wav`).
* `assemble_vocal_track_detailed(...)` takes the same and also tells where every take was put (a dubbed video's `.srt` is made from it).

### `AudioMixer.mix(background_music_path, vocal_track_path, output_path, bg_volume=0.35, vocal_volume=1.55)`
Applies `VOCAL_MASTERING_CHAIN` (high-pass 75 Hz, warmth 220 Hz, de-mud 480 Hz, presence 3400 Hz, de-esser, air 10.5 kHz, compressor, limiter), ducks the music under the voice (`sidechaincompress`) and brings the mix to -14 LUFS, -1 dBTP with a two-pass `loudnorm`.
* **Parameters:**
  * `background_music_path` (`str | Path`): Clean instrumental stem (`no_vocals.wav`).
  * `vocal_track_path` (`str | Path`): Assembled master vocal track (`uzbek_vocals.wav`).
  * `output_path` (`str | Path`): Master mixed WAV destination (`uzbek_final_audio.wav`).
* **Returns:** `Path`: Mixed audio track path.

### Helpers
* `two_pass_loudnorm(src, dst, post_filters="") -> Path`: EBU R128 to -14 LUFS with one steady gain, so pauses do not swell.
* `silent_start(path) -> float`: seconds before a take's first word, which the assembly cuts off; captions and a filmed person's lips add them back.
* `find_internal_gaps(audio, sr, ...)` and `find_orphan_fragments(audio, sr, ...)`: silent holes inside a take, and short lone sounds with silence on both sides.

---

## 8. Module: `src.media.video_builder`

Contains [`VideoBuilder`](../src/media/video_builder.py) for hardware-accelerated video rendering.

### `VideoBuilder.build_dubbed(video_path, audio_path, output_path, video_bitrate="20000k", audio_bitrate="320k", resolution=None)`
Combines video visuals with the new localized audio track (no subtitles). Retimes background video smoothly using `setpts` if audio duration exceeds video length. Supports `resolution="4k"` for hardware Lanczos scaling to 3840x2160 at 40 Mbps.

### `VideoBuilder.embed_cover_art(video_path, thumbnail_path, output_path=None)`
Embeds a thumbnail image directly into the MP4 container as cover art / poster frame (`attached_pic`) using zero re-encoding stream copy in ~0.2s.

### `VideoBuilder.build_full(video_path, audio_path, cards_dir, output_path, cards_timing=None, video_bitrate="20000k", audio_bitrate="320k", overlay_x=None, overlay_y=None, mask_underlying=None, resolution=None)`
Combines video visuals, localized audio, and time-enabled subtitle card overlays.
* `overlay_x`, `overlay_y`: the plate's place (default: `CARD_OVERLAY_X`, `CARD_OVERLAY_Y`).
* `mask_underlying`: `True` keeps `blank_card.png` under all cards from the first frame to the last, so the original video's subtitles never show; `False` leaves it out; `None` uses it when it exists.
* Smoothly retimes video motion with `setpts` so the background never freezes.
* Encodes via Apple Silicon `h264_videotoolbox` at 20 Mbps (40 Mbps at `resolution="4k"`).

### `VideoBuilder.detect_video_flicker(video_path, reversal_threshold=9.5, mad_threshold=12.0, width=320, height=180) -> list`
Single-frame flashes of a rendered video, and a first or last frame unlike the ones beside it (reversal 0), `[(frame, second, mad, reversal)]`;
every final render must return none. `find_frame_flickers(frames, fps, ...)` is the same check on frames already in memory.

### `VideoBuilder.stray_frames(video, draft, limit=10.0) -> list | None`
Frame numbers of a render that differ from the same frame of its draft while the frames around them do not: a filmed picture that
stayed behind or is missing. A difference that lasts (a line broken elsewhere) is not one. `None`: another length.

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

`set_default_speaker(name_or_id)` makes a voice the default, `remove_speaker(name_or_id, delete_files=False)` takes one out of the registry.

---

## 10. Module: `src.dubbing.pipeline`

Turns a dubbing manifest into a finished video (`./medialab run`).

### `run_pipeline(...) -> Path`
Checks the job, then runs watermark removal, stem separation, speech, subtitle plates, mixing, the video and its cover. Returns the finished video. Give a manifest or a video that already has one (`data/jobs/<video stem>/manifest.json`).
* **Parameters** (all optional; `None` means the manifest's value):
  * `input_video` (`Path`), `manifest_path` (`Path`): What to dub.
  * `project` (`str`), `title` (`str`): One of the four projects and the finished video's title; they override the manifest.
  * `burn_subtitles` (`bool`): Lay the subtitle plates over the picture (default `False`).
  * `speaker` (`str`): Local voice profile (`"donolik_sari"`, `"najot_nur"`, `"nurli_media"`, `"afzal_rafiqov"`).
  * `emotion` (`str`), `speed` (`float`): Emotion preset (`"calm"`, `"warm"`, …) and tempo multiplier (default `1.0`).
  * `ref_wav` (`Path`): Custom reference voice WAV (overrides `speaker`).
  * `clean_watermark` (`bool`): Remove the watermark with Big-LaMa; the manifest must hold `watermark_bbox`.
  * `force_tts` (`bool`): Voice every segment again even if its take exists.
  * `output_path` (`Path`): Write the video there instead of the project's folder.
  * `job_dir` (`Path`): Another working folder (default `data/jobs/<video stem>/`).
  * `resolution` (`str`): `"4k"` / `"2160p"` upscales the picture.
  * `qc_check` (`bool`): Score every take with the Uzbek ASR (default `True`).
  * `tts_engine`, `tts_voice` (`str`): Another engine and voice than the manifest's.
* Missing `input_video`, empty translations or a watermark without its box raise `ValueError` before any work starts.

### Helpers
* `job_project(manifest) -> Project`: the job's project, once its title and cover texts keep the project's rules (`SystemExit` otherwise).
* `output_file(manifest, vertical) -> Path`: `<project>/<title>/<title>.mp4` in Downloads; a vertical video is a Short: `<project>/shorts/<title>/<title>.mp4`.
* `cover_plan(manifest, visual_video) -> (picture, lines, sizes)`: the cover from the manifest's `thumbnail` block, else from the video and its title.
* `subtitle_file(manifest, placed, total, video, latin) -> Path`: a dubbed long video's `<title>.srt` for YouTube, each segment where the mixer put it.

---

## 11. Module: `src.core.manifest`

The dubbing job as data. Schema: [DUBBING.md, §2](DUBBING.md#2-manifest-schema-specification).

### Classes:
* **`SpeechSegment`**: Represents an audio segment with `start`, `end`, `text` (Uzbek), `source_text` (original), `speed`, `seed`, `emotion`.
* **`SubtitleCard`**: Represents a lower-third subtitle plate with `start`, `end`, and `lines` (`list[str]`).
* **`JobManifest`**: `name`, `input_video`, `project`, `title`, `speaker`, `default_emotion`, `clean_watermark`, `watermark_bbox`, `watermark_mask`, `layout`, `thumbnail`, `tts_engine`, `tts_voice`, `speech_segments`, `subtitle_cards`:
  * `load(path) -> JobManifest`: Reads manifest from JSON (`ValueError` without `input_video`).
  * `save(output_path)`: Writes manifest to JSON.
  * `auto_generate_subtitle_cards(max_chars_per_line=26)`: Automatically generates subtitle cards from speech segments with balanced timings.

---

## 12. Module: `src.media.video_analyzer`

Provides video container inspection and responsive subtitle geometry calculation.

### `VideoAnalyzer.probe(video_path) -> VideoMetadata`
Uses `ffprobe` to extract width, height, duration, fps, aspect ratio (9:16, 16:9, 1:1, etc.), and audio properties.

### `VideoAnalyzer.frame_times(video_path) -> list[float]`
The second at which every picture begins. A phone takes them unevenly, so never reckon them from the frame rate.

### `VideoAnalyzer.calculate_layout(meta: VideoMetadata) -> SubtitleLayout`
Computes proportional subtitle plate dimensions (`card_width`, `card_height`, `overlay_x`, `overlay_y`, `border_thickness`, `base_font_size`) tailored for vertical (Shorts/Reels) or horizontal (widescreen) videos.

---

## 13. Module: `src.dubbing.transcriber`

Automates foreign speech transcription and initial job manifest generation.

### `AudioTranscriber(model_size=None, device=None)`
Loads OpenAI Whisper onto Apple Silicon MPS or CPU (default model: slot `transcriber`, `small`).

### `AudioTranscriber.transcribe(media_path, language=None) -> list[SpeechSegment]`
Transcribes audio/video speech into timestamped `SpeechSegment` objects.

### `AudioTranscriber.create_manifest_from_video(video_path, manifest_output_path, speaker="donolik_sari", transcribe=True, whisper_model=None, language=None, clean_watermark=False, project="", title="") -> JobManifest`
Probes video, calculates layout, transcribes foreign speech, and writes an editable manifest (`./medialab init`).

---

## 14. Package: `src.cli`

`./medialab` = `python -m src.cli` = `medialab` console script (`src.cli:main`). `app.py` builds the parser and dispatches;
the handlers live in `commands/`: `system` (status, formats), `media` (download, probe, video, audio, image, subtitles),
`dubbing` (transcribe, init, auto-subtitles, run, cover), `voice` (voices, models, global `--tts-*` / `--use-model` flags),
`films` (article, remotion), `media` also holds `refs` and `styles`.

* `status`: Audits system health, neural models and voices; lists the jobs in work and each project's finished videos.
* `styles`: Every video style by its unique name (`studio/styles.json`), or one style and how to render it.
* `refs`: Style references (`list`, `frames`, `pinterest`, `youtube`), see §26.
* `formats`: Displays canonical YouTube (`16:9` / `9:16`) and Instagram (`9:16` / `4:5` / `1:1`) specifications.
* `download`: Downloads YouTube videos in 4K or best available quality via `yt-dlp`.
* `probe`: Inspects video resolution, orientation, and calculated subtitle layout.
* `transcribe`: Transcribes foreign audio via Whisper into timestamps.
* `init`: Sets up workspace and manifest for a new video (`./medialab init <video> --project P --title T`).
* `auto-subtitles`: Regenerates subtitle plates from segments.
* `run`: Executes full dubbing and localization from a manifest or video file (`--project`, `--title` override the manifest).
* `voices`: Manages speaker voice profiles (`./medialab voices list|add|from-video|default|test`).
* `video`: probe, trim, extract-audio, extract-frame, extract-candidates, compress, upscale-ai, broll, jumpcut, concat, grade, speed, reframe.
* `audio`: separate, transcribe, synthesize, master, enhance, fade.
* `article`: a clinic article to a draft DocFilm `shots.json` (`--project` required; `src.films.article`).
* `cover` (alias `thumbnail`): Remotion `DubCover` (`--platform youtube|instagram|reels|feed|all`, `--title` or `--text1..3`, `--timestamp`, `--candidates`, `--output`). A video's cover goes beside it and into it; a picture needs `--output`.
* `image`: optimize, crop (social aspect ratios), upscale-ai.
* `subtitles`: Domain engine for exporting manifest to SRT and WebVTT.
* `models`: Engine/voice/model selection and model slots (`list|use|voices|add-voice|test|slots|set|reset`).
* `remotion`: Remotion MedKit (`icons` lists the SVG pictograms, `export`, `render --project P --title T [--draft|--frames|--lambda]`, `lambda-deploy`, `publish`, `thumbnail`), see §25.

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

#### `VideoEngine.inpaint(video_path: str | Path, output_path: str | Path, bbox: Sequence[int], mask_path: str | Path | None = None, preserve_audio: bool = True) -> Path`
Removes hardcoded text, watermarks, or titles inside `bbox` (`x0, y0, x1, y1` in the video's pixels) using Big-LaMa neural large mask inpainting (§2).

#### `VideoEngine.dub(video_path: str | Path, audio_path: str | Path, output_path: str | Path, video_bitrate: str = "20000k", resolution: str | None = None) -> Path`
Muxes master visual track with localized audio track into high-bitrate MP4 with zero burned-in subtitles. Supports `resolution="4k"` for hardware Lanczos scaling at 40 Mbps.

#### `VideoEngine.upscale_ai(video_path: str | Path, output_path: str | Path, scale: int = 2, model_name: str | None = None, audio_path: str | Path | None = None, bitrate: str = "35000k", start_sec: float | None = None, duration_sec: float | None = None) -> Path`
Upscales video to 4K Ultra HD using Tencent ARC Lab's Real-ESRGAN neural network on Apple Silicon GPU/Metal via Vulkan (default model: slot `upscaler`). Extracts frames, applies super-resolution, and multiplexes into broadcast-grade 4K MP4 with master audio.

---

## 16. Module: `src.audio.audio_engine`

Comprehensive neural audio processing engine for separation, Whisper transcription, Navoiy-TTS voice synthesis, and broadcast mastering.

### Class: `AudioEngine`

#### `AudioEngine.separate(media_path: str | Path, output_dir: str | Path | None = None) -> tuple[Path, Path]`
Isolates vocal stem and clean instrumental background music using Meta Demucs (`htdemucs`). Returns `(no_vocals_path, vocals_path)`.

#### `AudioEngine.transcribe(media_path: str | Path, model_size: str | None = None, language: str | None = None) -> list[SpeechSegment]`
Transcribes speech from audio/video file with timestamps using OpenAI Whisper (default model: slot `transcriber`).

#### `AudioEngine.synthesize(text: str, speaker: str | None = None, output_path: str | Path | None = None, emotion: str = "calm", speed: float = 1.0, seed: int = 1986, qc_check: bool = False, engine: str | None = None, voice: str | None = None) -> Path`
Synthesizes native Uzbek speech with the selected TTS engine (`engine`/`voice` override it: `navoiy`, `elevenlabs`, `voicelab`). The engine instance is cached per engine+voice (`AudioEngine.get_tts_engine`, `unload_tts_engine`).

#### `AudioEngine.master(background_path: str | Path, vocals_path: str | Path, output_path: str | Path, bg_volume: float = 0.35, vocal_volume: float = 1.55) -> Path`
Masters vocal and background stems into broadcast-grade EBU R128 (-14 LUFS) audio track with dynamic sidechain ducking (`AudioMixer.mix`).

#### `AudioEngine.trim_silence(audio_path: str | Path, output_path: str | Path) -> Path`
Trims leading and trailing silence and breath artifacts from audio clips.

---

## 17. Module: `src.media.image_engine`

Tools for real pictures: social crops, compression and AI upscaling. Covers are Remotion's (`src.remotion.covers`, §6).

### Class: `ImageEngine`

#### `ImageEngine.optimize(image_path: str | Path, output_path: str | Path, max_width: int = 1920, quality: int = 90) -> Path`
Resizes image to max_width preserving aspect ratio and compresses to JPEG, WebP, or PNG with EXIF orientation correction.

#### `ImageEngine.crop_social(image_path: str | Path, output_path: str | Path, aspect_ratio: str = "1:1") -> Path`
Crops image centered to exact target social media aspect ratio (`"1:1"` square, `"16:9"` landscape, `"9:16"` vertical story/reel, `"4:5"` feed portrait).

#### `ImageEngine.upscale_ai(image_path: str | Path, output_path: str | Path, scale: int = 2, model_name: str | None = None) -> Path`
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

What `./medialab status` prints: hardware acceleration (MPS/CUDA), model weights, voice profiles, the jobs in work and the finished videos.

* `jobs(folder) -> list[(name, kind, project, title)]`: every job folder, told apart by its one spec file (`shots.json`: a YouTube video, or a Short with `"format": "short"`; `manifest.json` dubbing; `storyboard.json` MedKit film).
* `finished_videos(output=OUTPUT_DIR) -> dict[str, (films, shorts)]`: how many each project has in Downloads.
* `StatusReporter.report() -> None`: prints the whole report.

---

## 20. Module: `src.media.frames`

Picks and extracts **real** frames (no drawing). Class `Frames`:
* `extract_frame(video_path, output_path, timestamp_sec=0.0) -> Path`
* `extract_best_frame(video_path, output_path=None, timestamp_sec=None) -> Path`: scores brightness balance and contrast over candidate frames.
* `extract_candidates(video_path, output_dir, count=6) -> list[tuple[float, Path]]`
* `download_thumbnail(video_or_url, output_path) -> Path`; `VIDEO_EXTENSIONS`.

**Real footage** (the blur, the round picture and the slow motion are also commands, `uv run python -m src.media.<name>`):
* **`src.media.privacy_blur`**: `blur_clip(clip, regions, out)`: a patient's face and private parts, by places written by hand. `region_at(keys, t)` is the ellipse at a second, `blur_region(frame, at, ...)` and `blur_frame(frame, regions, t)` blur one frame in place.
* **`src.media.live_voice`**: a filmed person's sentence, taken out of the room's noise and levelled.
* **`src.media.screen_view`**: `track(clip)`: where the endoscope's round picture is in every frame (`<clip>.view.json`).
* **`src.media.slow_motion`**: `slow(clip, start, end, seconds, name="")`: a short moment stretched, with pictures drawn in between.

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
ml.dub("data/jobs/clip/manifest.json", title="Jimlik kuchi")   # run_pipeline(manifest_path=..., **options), §10
ml.__version__   # "3.0.0"
```

---

## 22. Module: `src.core.platforms` (Canonical YouTube & Instagram Formats)
* `PlatformSpec` dataclass encapsulating `width`, `height`, `aspect_ratio`, `thumbnail_platform`, `resolution_preset`, bitrates, and EBU R128 `-14 LUFS` target.
* `resolve_platform(name, default="youtube") -> PlatformSpec`: Resolves `"youtube"`, `"instagram"`, `"reels"`, `"shorts"`, `"feed"`, `"square"` and ratio aliases (`"16:9"`, `"9:16"`, `"4:5"`, `"1:1"`).
* `detect_platform_from_dimensions(width, height) -> PlatformSpec`: Classifies incoming footage cleanly into `youtube`, `instagram` (`9:16`), `feed` (`4:5`), or `square` (`1:1`).

---

## 23. Long videos, Shorts and sounds: `src.films`, `src.qa.craft_check`, `src.voice.forced_align`, `src.audio.keynote_sfx`
* **`src.films.docfilm`** (CLI `uv run python -m src.films.docfilm {check,timing,stills,voice,mix,render,cover,description,subtitles,clean} <job> [--short <name>[,<name>]|all] [--k 0.5,0.9] [--only id,id] [--redo id,id] [--reserve 300] [--final] [--finished]`): `Job(name)` (spec `data/jobs/<job>/shots.json`; its `project` gives `latin`, `clinic`, the logo and the default voice; `main` is the video itself, `shorts` the Shorts cut from it, `cuts(names)` what a command works on), `Cut` (one finished video: `short`, `title`, `style`, `shots`, its compositions, props and folders), `spec_problems(job)`, `check(job)`, `pace(short, first)` (seconds before and after a line), `timing(c, takes=None)` (`c` is a `Cut`), `ready(c)` (props as the spec and takes are now), `stills(c, ks, only)`, `voice(job, redo, reserve=300)` (each line by the engine and voice of `Job.voice_of(id)`, its take at `Job.take(id)`), `mix(c)`, `render(c, final=False)`, `cover_jpg(c, jpg)`, `cover(c, video=None)`, `description(c)`, `subtitles(c, video=None)` (a film's `<title>.srt`; not written when the finished video has another length than the script and voice now), `level(mp4)` (-14 LUFS, and at most -1 dBTP measured on the encoded file: what AAC adds to the peak is taken off), `qa(path, draft=None)` (flicker, freezes, the HD colour table, no sound over full scale; with `draft` every frame beside the draft's), `TABS` (browser tabs of a draft and of a 4K final), `prepend_cover(src, png, dst)`, `leftovers(job)` (what plain `clean` removes: all of it can be made again without credits), `clean(job, finished=False)`, `standing(path, shots, short)` (a filmed picture that stopped under moving words), `style_name(name)` (a known style, or the list of them), `chapter_number_mismatches(shots)` (a chapter's numeral beside the one its voice says), `Job.has_sources`. Finals: `~/Downloads/medialab/<project>/<title>/<title>.mp4`, `.jpg`, `.txt`, `.srt`; Shorts in `<project>/shorts/<title>/`.
* **`src.films.captions`**: `pages(words)` (a Short's caption pages), `aligned_words(words, at, latin)`, `estimated_words(text, t0, t1, latin)`, `to_cyr(text)`, `latin_screen(text)`.
* **`src.films.subtitles`**: `cues(lines, total) -> [{start, end, text}]`: a long video's subtitle cues from its lines' words (`{"words": [{w, s, e}], "who": name or None}`); `LinguisticsEngine.export_srt` writes them.
* **`src.films.kit`**: what a spec may name, read from the Remotion kit: `scenes()`, `objects()`, `kinds()`, `arts()`, `icons()`, `geos()`, `style_music(style)`, `scene_params()` (what each scene takes, from the table of SCENES.md), `unknown_names(shots, covers)` (names and scene parameters the kit does not have).
* **`src.qa.craft_check`**: `craft_problems(shots, short, sources)`: the rules of the video skills a program can judge (speech per scene, first frame with an object, words on screen, how long the last part stands before the cut, empty phrases such as "bugungi kunda", variety of scenes, sources, no emoji).
* **`src.qa.source_check`** (CLI `uv run python -m src.qa.source_check {search "<words>" [--max N], show <pmid,…>, check <job | spec.json> …}`): the papers a video cites, asked from PubMed's open service. `check(*specs)` returns 0 when every PMID in `sources` and `RESEARCH.md` exists, carries the author, year and title we wrote and is not retracted; it prints `[read]` for a number of ours that the abstract does not have and `[open]` for a page without a PMID. `fetch(pmids)`, `records(medline)`, `citation_problems(text, known)`, `unseen_numbers(fact, abstract)`, `facts(research)`. An unreachable service is "not checked", never "fine".
* **`src.films.article`** (`./medialab article`): `read_article(source)`, `build_shots(article, project, name=None, max_words=450, max_chapters=6)`, `write_job(article, shots, jobs_dir=None, force=False)`: a clinic article as a draft `shots.json` in the project's script.
* **`src.films.templates`** (CLI `uv run python -m src.films.templates {build,index} [--only <style>] [--kind youtube|shorts]`): every style as a long video and as a Short in `templates/`: `spec(kind, style)`, `job(kind, style)`, `build(kind, style)`, `index()` (writes `templates/README.md`: change that page there, not by hand). A rejected sample stays in `data/jobs/remotion/template_<kind>_<style>/` to be looked at; the others are built all the same and the command ends with an error naming it.
* **`src.voice.forced_align`**: `align(wav, text, local=False) -> list[Word]` (`Word(text, start, end)`): ElevenLabs forced alignment of the known text, cached beside the take as `.align.json`; one aligned word per written word, a dash joins the word before it. `local=True` finds the times with the Uzbek Whisper on this computer (filmed people's words, a film's subtitles); such an answer is marked `"local": true` and a Short asks for the exact one.
* **`src.audio.keynote_sfx`** (CLI `uv run python -m src.audio.keynote_sfx [--music [ID …]] [--audition]`): the kit's sounds from Mixkit (`build_pack()` → `studio/public/sfx/keynote/`), music (`fetch_music(i)` → `studio/public/music/`, `style_tracks()` = every style's own), downloads cached in `data/cache/mixkit/`; `peak_at(f)` = seconds to a sound's loudest moment, kept for every role in `SOURCES.json` (`write_sources()`), so that `sound.tsx` starts a swell early enough to be loudest when its picture lands; `build_audition()` writes a listening page to `data/jobs/sfx_audition/`.
* **TypeScript (`studio/src/docfilm/`)**: `LOOKS`, `DOC_STYLES`, `face` (`looks.ts`); `look`, `pal`, `F` (`theme.ts`); `Video`, `loadVideo` (`video.tsx`, shared by both formats); `DocFilm`, `DocShort`, `DocCover`; `scenes/` (one file per family of scenes, registered in `scenes/index`; `footage.tsx` shows filmed clips; `art.tsx` and `art_<topic>.tsx` are the drawings: a new disease gets a file of its own), `planCut` (`cuts.tsx`), `soundMoments`, `STYLE_MUSIC` (`sound.tsx`).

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
* `job_props(name, project=None) -> (path, props)`: the exported props with the project's script and branding: the clinic's end card closes the clinic's films only.
* `render_job(name, output, scale=2.0, draft=False, concurrency=None, frames=None, timeout_ms=120000, composition=COMPOSITION_ID, project=None) -> Path`: local `npx remotion render --muted` (master: CRF 16 `slow`; draft: 1080p CRF 23 `veryfast`), then `mux_audio`.
* `render_job_lambda(name, output, scale=2.0, frames_per_lambda=None, region=LAMBDA_REGION, site=LAMBDA_SITE, max_lambdas=9, project=None) -> Path`: same on Remotion Lambda; props go up with `audio: null`, the audio is muxed locally.
* `deploy_lambda_site(region=LAMBDA_REGION, site=LAMBDA_SITE)`: uploads the studio bundle without `public/jobs/`.
* `work_dir(name) -> Path`: `data/jobs/remotion/<name>/`, home of pending/REJECTED/draft renders and temp stills.
* `default_video_output(folder) -> Path`: `<folder>/<title>.mp4` for a film folder (`Project.film_dir(title)`, §27), or `<title> (new).mp4` if taken; `in_output_dir(path) -> bool`; `has_audio(path) -> bool`.
* `cover_path(film) -> Path`: the film's cover beside it (`<title>.jpg`).
* `embed_cover(cover, videos) -> None`: embeds the cover (stream copy) into the given films; raises if the audio packets change.
* `render_thumbnail(output, variant="question", scale=2.0, brand_name=None, tag=None, quality=92) -> Path`: the film's one cover. Renders the `MedThumbnail` still at frame `THUMB_FRAME` (59), saves a 3840x2160 JPG and lowers quality until it is ≤ `THUMB_MAX_BYTES` (2 MB). `variant` ∈ `THUMB_VARIANTS = ("question", "solution", "recovery", "process")` (kept equal to the TS list by a test); raises `ValueError` otherwise.
* `mux_audio(picture, audio, output) -> Path`: `-c:v copy -c:a copy` (AAC/M4A), no `-shortest`.
* `audio_packets_md5(path) -> str`: MD5 of the first audio stream's packets (identity check).
* `freeze_spans(path, min_sec=4.0, part="scale=640:-2", noise=0.001) -> list[(start, end)]`: stretches with no picture change (`freezedetect`), in the whole frame or in the `part` an ffmpeg filter cuts out.
* `hd_colours(path) -> bool`: the picture is tagged bt709; `true_peak(path) -> float`: the sound's true peak in dBTP. DocFilm's gate uses all three.
* `publish(pending, final, audio_source=None, cover=None, allow_freeze=False) -> dict`: QA gate (flicker audit, freezes, `hd_colours()`: tagged bt709, audio MD5 == source) → cover art → move to `final`; on failure `*.REJECTED.mp4`, report `passed: False`.

**TypeScript side (`studio/src/medkit/`)**: `MedExplainer` + `medCalculateMetadata` (`MedExplainer.tsx`), `TEMPLATES` (`scenes/templates.tsx`), `HERO_ART` / `HeroArt` (`art/heroes.tsx`), `T`, `ART`, `FONT_HEAD`, `FONT_BODY` (`theme.ts`), `EASE`, `QUICK`, `STANDARD`, `SLOW`, `useScene`, `useReveal`, `useFocus`, `usePop`, `Backdrop`, `Header`, `Card`, `FocusTitle`, `Pictogram`, `Tag` (`ui/kit.tsx`), `transitionFor` (`push|rise|split|iris`), `MedThumbnail` / `THUMB_VARIANTS` (`Thumbnail.tsx`, the cover), `ClinicCard` / `ClinicEndCard` / `filmFrames` (a video's length in frames, card included) / `loadClinicTiming` / `clinicCalculateMetadata` (`ClinicCard.tsx`, the contact end card; themes `light|navy`; voice-synced from `public/jobs/clinic_card/timing.json`; both film compositions take `clinic?: boolean`, `clinicTiming`, `script`). Python: `src.films.clinic_card` (`LINES`, `take_path(i)`, `voice()`, `export()`, `card_start(film_sec)`, `timeline()`, `total_sec(film_sec)`, `extend_vocals(film_vocals, film_sec, out, film_segments=None)`, `extend_music(src, total, out, cut_at, loop_from=20, xfade=3)`), `CLINIC` / `CLINIC_LATIN` / `CLINIC_DESCRIPTION` (`brand.ts`). `render_job(..., composition=…)` renders any registered composition.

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

---

## 27. Projects and text checks: `src.core.projects`, `src.qa.spec_check`

**`src.core.projects`**: the four projects, from `projects/<name>/project.json` (`{"script": "latin" | "cyrillic", "clinic": true | false}`).
* `load_projects(root=PROJECTS_DIR) -> dict[str, Project]`; `get_project(name, where="the spec") -> Project` (`SystemExit` naming the four when the name is missing or unknown).
* `Project`: `name`, `script`, `clinic`, `latin` (bool), and its folders in Downloads: `folder()`, `film_dir(title)` = `<project>/<title>/`, `short_dir(title)` = `<project>/shorts/<title>/`, `input_dir()` = `<project>/input/`, the owner's own videos, only read (each takes another `output` folder).

**`src.qa.spec_check`**: the rules every video keeps, checked before credits are spent or anything is published. Each function returns the problems it finds, worded for the person who fixes them.
* `title_problems(title)`: a missing title, more than `TITLE_MAX` (50) characters, `:` `/` `|`, or something added after a dash.
* `screen_texts(value, place)`: every string inside nested parameters, with its place.
* `script_problems(texts, project)`: texts in the wrong script. Latin project: any Cyrillic letter. Cyrillic project: a Latin word, or a Latin look-alike letter inside a Cyrillic word (Roman numerals, `VS`, links and one-word settings are fine).
* `spelling_problems(texts, screen=True)`: the state's spelling rules a program can judge: `o‘ g‘` and the tutuq sign (strict on screen, any apostrophe in typed texts), `-ka`/`-qa` after k and q, `2024-yil`, `XX asr`, a joined `-mi`. The rules themselves are in the `uzbek-writing` skill.
* `description_problems(text, title, project)`: a Short's text: its `HEADINGS` in order, its title equal to the Short's, no hashtags.

---

## 28. Behind the pipelines: scoring, scores and shared helpers

Modules the workflows above use by themselves; call them directly only for a check or an experiment.

**`src.voice.uzbek_asr`**: can an Uzbek listener understand the take? Vanilla Whisper cannot read Uzbek, so the judge is `navai-uz/whisper-small-uzbek` (slot `uzbek_asr`).
* `UzbekASR().score(audio, expected_text, sr=None) -> AsrScore` (`AsrScore.intelligible`: CER at most 0.12 and no word missing), `.transcribe(audio, sr=None, num_beams=1)`, `UzbekASR.unload()` frees the memory.
* `error_rates(reference, hypothesis) -> (CER, WER)`, `word_diff(reference, hypothesis)` (words not heard, words that were not there), `normalize_for_scoring(text)`.
* `find_internal_pauses(audio, sr, min_pause_sec=0.3)`, `allowed_pause_count(text)`, `find_unnatural_pauses(audio, sr, text, min_pause_sec=0.3)`: pauses beyond what the punctuation allows, each a `PauseFinding(at_sec, dur_sec)`.
* `count_syllables(text)`, `articulation_rate(audio, sr, text, max_gap_sec=0.12)`: tempo in syllables per second; the silent draft's timing is estimated from the syllables.

**`src.voice.word_aligner`**: `WordAligner.align_segment(audio_path, canonical_text, segment_start, segment_end, use_whisper=True, whisper_model=None, language="uz")` and `proportional_align(text, segment_start, segment_end)` -> `WordTiming` per word; `check_uzbek_qc(transcript, expected_text=None)` finds foreign script in a take. DocFilm's captions use `forced_align` (§23) instead.

**`src.voice.spoken_words`**: `as_spoken(text) -> str` writes loanwords as an Uzbek speaker says them (`data/lexicon/uz_spoken_words.json`), used by `NavoiyTTSEngine.synthesize` only; `spoken_stems()` is the list.

**`src.voice.letter_judge`**: `LetterJudge().compare(audio, text, sr=None) -> (letters heard, error rate, fit)`, `heard(audio)`: what was said letter by letter, without the official spelling; `faint(audio, text, sr=None, letter="r", below=2.0)`: the words whose `r` is hardly heard.

**`src.voice.word_base`** (CLI `uv run python -m src.voice.word_base {new <manifest>, learn <words>, set <word>=<spelling>}`): the word base that grows with every dub. `new_words(texts)`, `learn(words, speaker)`, `add_proven(words)`, `candidates(word)`, `choose(official, scores)`.

**`src.dubbing.sync`**: the words of a dub at their picture ([DUBBING.md](DUBBING.md), step 2c). `at_their_picture(segs, takes, total, folder) -> [Piece(text, start, end, path)]` cuts each take in the pauses before its `cues` and places the pieces for the mixer; `heard_cuts(y, sr, parts, off)` finds those pauses by ear (kept in the take's `.qc.json`), `cue_pauses(y, sr, parts)` by syllables and length where nothing was heard, `shorter_pauses(y, sr, over_sec)` takes silence out of a take that is too long and says where, `starts(...)` decides when each phrase begins. No stretching, no cut in a word.

**`src.dubbing.voice_lines`** (CLI `uv run python -m src.dubbing.voice_lines <manifest> [--lines 3,7,10-14]`): voices all lines of a dub, judges, tries weak ones again. `run(manifest_path, lines) -> list[int]` (lines still weak), `penalty(report, slot_sec, own_median_hz)`, `model_text(text)`.

**`src.voice.tts_lexicon`** (CLI `uv run python -m src.voice.tts_lexicon {check <manifest | storyboard | text>, update}`): words the local voice garbles, `data/lexicon/uz_tts_hard_words.json`. `find_hard_words(text, min_fail_rate=0.4) -> list[HardWord]`, `warn_hard_words(text, where="")`, `load_lexicon()`, `update_from_reports()` (fail rates again from every `.qc.json`).

**`src.voice.voice_match`** (CLI `… voice_match build <speaker> take1.wav …`): a local clone's tone moved onto the real speaker's. `load(speaker_wav)` (the profile `match.json`, or `None`), `apply_to_file(path, profile)`, `build(speaker_wav, prompt_text, takes, …)`, `SpeakerEmbedder.similarity(audio, reference)`.

**`src.audio.audio_score`**: `AmbientScoreGenerator.generate(duration_sec, output_path, sample_rate=48000, chord_duration_sec=4.0, seed=42)`: a film's own calm score, made by calculation, so nobody else holds rights to it.

**`src.qa.visual_qa`**: every frame of a localized video whose original text is covered by plates. `audit_overlay_video_all_frames(rendered_video, slides, …)` (`SlideMaskSpec` = a plate and its time; flicker included), `detect_perimeter_leaks_on_frames(...)`, `summarize_leaks(findings)` (`FrameLeakFinding` lists as one line per stretch).

**`src.core.media_utils`**: `run_checked(cmd, *, cwd=None, label="Subprocess")` (a failed program's own words reach the user), `detect_h264_encoder()`, `build_h264_encode_args(bitrate="20000k", *, is_4k=False)` (VideoToolbox, NVENC or libx264), `resolve_realesrgan_binary(root_dir=None)`, `release_torch_memory()`, `AAC` (the encoder flags every sound uses).
