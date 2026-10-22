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

## 2. Module: `src.vocal_separator`

Contains the [`VocalSeparator`](file:///Users/shakhzodtojiev/Downloads/Dev/ai-video-dubbing/src/vocal_separator.py#L9-L72) class responsible for audio extraction and source separation using the Demucs neural network.

### `VocalSeparator.extract_audio(video_path, output_audio_path)`
Extracts the raw uncompressed audio stream from an MP4 container.
* **Parameters:**
  * `video_path` (`str | Path`): Path to source MP4 video.
  * `output_audio_path` (`str | Path`): Target WAV path (44.1 kHz, 16-bit PCM).
* **Returns:** `Path`: Resolved path to the written WAV audio.

### `VocalSeparator.separate(video_path, output_dir, model_name="htdemucs")`
Runs source separation on the input video, combining `drums + bass + other` into an instrumental background score while saving dry vocals separately.
* **Parameters:**
  * `video_path` (`str | Path`): Path to input MP4.
  * `output_dir` (`str | Path`): Directory to store separated stems.
  * `model_name` (`str`, default `"htdemucs"`): Pretrained Demucs model architecture.
* **Returns:** `tuple[Path, Path]`: `(no_vocals_wav, vocals_wav)`.

### `VocalSeparator.extract_reference_clip(vocals_path, start_sec, duration_sec, output_path)`
Extracts a clean, high-SNR vocal slice from the isolated vocal track to serve as the reference speaker prompt for voice cloning.
* **Parameters:**
  * `vocals_path` (`str | Path`): Path to Demucs `vocals.wav`.
  * `start_sec` (`float`): Offset in seconds (e.g. `12.5`).
  * `duration_sec` (`float`): Window duration in seconds (e.g. `6.0`).
  * `output_path` (`str | Path`): Output destination for the speaker slice.
* **Returns:** `Path`: Resolved path to `ref_speaker.wav`.

---

## 3. Module: `src.navoiy_engine`

Contains [`NavoiyVoice2`](file:///Users/shakhzodtojiev/Downloads/Dev/ai-video-dubbing/src/navoiy_engine.py#L48-L161) and [`NavoiyTTSEngine`](file:///Users/shakhzodtojiev/Downloads/Dev/ai-video-dubbing/src/navoiy_engine.py#L164-L280), the primary production voice synthesis modules.

### `NavoiyVoice2`
Direct subclass of CosyVoice2 with zero-copy memory mapping (`mmap=True`) and direct checkpoint injection without requiring original Chinese/English model files.

```python
class NavoiyVoice2(CosyVoice2):
    def __init__(
        self,
        base_model_dir: str | Path,
        checkpoint_path: str | Path,
        device: Optional[str] = None
    )
```
* **Parameters:**
  * `base_model_dir`: Directory containing `cosyvoice2.yaml`, `campplus.onnx`, `speech_tokenizer_v2.onnx`, `flow.pt`, and `hift.pt`.
  * `checkpoint_path`: Path to `emotion_600h_joint.pt`.
  * `device`: Computation target (`"cpu"`, `"mps"`, or `"cuda"`).

### `NavoiyTTSEngine`
High-level orchestrator managing emotion lookup, text normalization, and audio synthesis.

#### `__init__(base_model_dir=None, checkpoint_path=None, emotions_file=None, seed=1986)`
Initializes the model on the available device with 8-core CPU thread pooling.

#### `synthesize(text, speaker_wav, output_path, emotion="calm", speed=1.0)`
Synthesizes a single text phrase conditioned on a reference speaker WAV.
* **Parameters:**
  * `text` (`str`): Raw Uzbek Latin text.
  * `speaker_wav` (`str | Path`): Reference audio prompt (24 kHz).
  * `output_path` (`str | Path`): Output destination for generated WAV.
  * `emotion` (`str`, default `"calm"`): Emotion name or tag from `emotions_40h.json`.
  * `speed` (`float`, default `1.0`): Speech tempo multiplier.
* **Returns:** `Path`: Path to the generated 24 kHz audio WAV.

#### `generate_all_segments(segments_data, speaker_wav, out_dir, emotion="calm", speed=1.0)`
Iterates over a timeline schedule, calculating segment rates automatically, synthesizing speech, and returning timing offsets.
* **Parameters:**
  * `segments_data` (`list[dict]`): List of segments containing `"start"`, `"end"`, `"text"`, and optional `"rate"`.
  * `speaker_wav` (`str | Path`): Reference speaker WAV.
  * `out_dir` (`str | Path`): Directory to write individual segment WAVs.
* **Returns:** `list[tuple[float, Path]]`: List of `(start_offset_seconds, segment_wav_path)`.

---

## 4. Module: `src.subtitle_cards`

Contains [`SubtitleCardRenderer`](file:///Users/shakhzodtojiev/Downloads/Dev/ai-video-dubbing/src/subtitle_cards.py#L12-L85) for rendering PNG card plates with rounded corners and centered typography.

### `SubtitleCardRenderer.render_card(text_lines, output_path)`
Renders a single subtitle card plate with transparent background.
* **Parameters:**
  * `text_lines` (`list[str]`): Lines of text to display on the card (1 to 3 lines).
  * `output_path` (`str | Path`): Target PNG destination path.
* **Returns:** `Path`: Path to the rendered transparent PNG.

### `SubtitleCardRenderer.render_all(cards_data, output_dir)`
Renders an entire sequence of subtitle cards based on timeline timing definitions.
* **Parameters:**
  * `cards_data` (`list[tuple[float, float, list[str]]]`): List of `(start_time, end_time, [lines])`.
  * `output_dir` (`str | Path`): Directory to store `card_0.png` through `card_n.png`.
* **Returns:** `list[Path]`: List of written image paths.

---

## 5. Module: `src.audio_mixer`

Contains [`AudioMixer`](file:///Users/shakhzodtojiev/Downloads/Dev/ai-video-dubbing/src/audio_mixer.py#L5-L67) for precise timeline synchronization and dynamic track ducking.

### `AudioMixer.assemble_vocal_track(timed_segments, total_duration, output_path)`
Constructs a single unbroken vocal track by applying FFmpeg `adelay` filters to each segment and summing them using `amix`.
* **Parameters:**
  * `timed_segments` (`list[tuple[float, str | Path]]`): Start delays and audio paths.
  * `total_duration` (`float`): Total length in seconds to cap the audio track.
  * `output_path` (`str | Path`): Target WAV destination.
* **Returns:** `Path`: Path to the assembled vocal track.

### `AudioMixer.mix(background_music_path, vocal_track_path, output_path, bg_volume=0.85, vocal_volume=1.35)`
Blends the background score and vocal track with custom volume weighting.
* **Parameters:**
  * `background_music_path` (`str | Path`): Clean instrumental stem.
  * `vocal_track_path` (`str | Path`): Assembled master vocal track.
  * `output_path` (`str | Path`): Master mixed WAV destination.
  * `bg_volume` (`float`, default `0.85`): Background score volume multiplier.
  * `vocal_volume` (`float`, default `1.35`): Speech vocal boost multiplier.
* **Returns:** `Path`: Mixed audio track path.

---

## 6. Module: `src.video_builder`

Contains [`VideoBuilder`](file:///Users/shakhzodtojiev/Downloads/Dev/ai-video-dubbing/src/video_builder.py#L9-L85) for final multiplexing and hardware-accelerated video rendering.

### `VideoBuilder.build_dubbed(video_path, audio_path, output_path)`
Combines original video visuals with the new localized audio track (no subtitles).
* **Parameters:**
  * `video_path` (`str | Path`): Source video.
  * `audio_path` (`str | Path`): Final mixed audio track.
  * `output_path` (`str | Path`): Output MP4 file path.
* **Returns:** `Path`: Resolved path to the dubbed video.

### `VideoBuilder.build_full(video_path, audio_path, subtitle_cards_dir, output_path, cards_data)`
Combines video visuals, localized audio, and time-enabled subtitle card overlays.
* **Parameters:**
  * `video_path` (`str | Path`): Source video.
  * `audio_path` (`str | Path`): Final mixed audio track.
  * `subtitle_cards_dir` (`str | Path`): Folder containing rendered PNG subtitle plates.
  * `output_path` (`str | Path`): Target MP4 file path.
  * `cards_data` (`list`): Timeline timing definitions for overlay filters.
* **Returns:** `Path`: Resolved path to the complete localized video.

---

## 7. Module: `src.pipeline`

The primary CLI orchestrator and entry point.

### `run_pipeline(input_video, mode="all", engine="edge", voice="uz-UZ-SardorNeural", emotion="calm", speed=1.0)`
Executes the full pipeline according to specified arguments.
* **Parameters:**
  * `input_video` (`Path`): Path to input video file.
  * `mode` (`str`): Execution mode (`"all"`, `"separate"`, `"subtitles"`, `"dubbed"`).
  * `engine` (`str`): TTS engine (`"navoiy"`, `"edge"`, or `"xtts"`).
  * `voice` (`str`): Azure voice name (when `engine="edge"`).
  * `emotion` (`str`): Navoiy emotion preset (when `engine="navoiy"`).
  * `speed` (`float`): Global tempo multiplier.
