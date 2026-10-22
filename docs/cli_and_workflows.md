# CLI Reference & Production Workflows

This document provides a guide to the command-line interface (CLI) and step-by-step workflow recipes for localizing videos with the pipeline.

---

## 1. CLI Arguments & Flags

The pipeline entrypoint is located at [`src/pipeline.py`](file:///Users/shakhzodtojiev/Downloads/Dev/ai-video-dubbing/src/pipeline.py):

```bash
python src/pipeline.py [OPTIONS]
```

### Options Reference

| Argument | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| **`--input`** | `Path` | `data/input/video.MP4` | Path to the source MP4 video file to be localized. |
| **`--mode`** | `str` | `all` | Pipeline execution mode (`all`, `separate`, `subtitles`, `dubbed`). |
| **`--engine`** | `str` | `edge` | Synthesis engine (`navoiy`, `edge`, `xtts`). |
| **`--voice`** | `str` | `uz-UZ-SardorNeural` | Voice name when using `--engine edge` (`uz-UZ-SardorNeural`, `uz-UZ-MadinaNeural`). |
| **`--emotion`** | `str` | `calm` | Emotion preset for Navoiy-TTS (`calm`, `warm`, `happy`, `sad`, `angry`, `surprised`, `whispers`). |
| **`--speed`** | `float` | `1.0` | Global speech speed multiplier (e.g. `1.15` for 15% faster speech). |

---

## 2. Common Workflow Recipes

### Recipe 1: Production Native Uzbek Dubbing (Recommended)
Executes the full pipeline using Navoiy-TTS with calm emotional delivery and synchronized subtitle card overlays:
```bash
python src/pipeline.py --engine navoiy --emotion calm
```
* **Output:**
  * Full video with subtitles: `data/output/video_uzbek_full_navoiy.mp4`
  * Dubbed video only: `data/output/video_uzbek_dubbed_navoiy.mp4`

---

### Recipe 2: Warm & Friendly Agent Tone
Synthesizes speech using the `warm` emotion preset (ideal for educational, corporate, or welcoming content):
```bash
python src/pipeline.py --engine navoiy --emotion warm
```

---

### Recipe 3: High-Energy / Inspirational Tone
Synthesizes speech with a brisk pace and energetic inflection:
```bash
python src/pipeline.py --engine navoiy --emotion happy --speed 1.15
```

---

### Recipe 4: Fast Cloud Synthesis (Edge TTS)
Ideal when running on lightweight laptops without waiting for local neural model computation:
```bash
# Male voice (Sardor)
python src/pipeline.py --engine edge --voice uz-UZ-SardorNeural

# Female voice (Madina)
python src/pipeline.py --engine edge --voice uz-UZ-MadinaNeural
```
* **Execution Time:** ~5 seconds total.
* **Output:** `data/output/video_uzbek_full.mp4`.

---

### Recipe 5: Demucs Stem Separation Only
Isolates the background instrumental music and dry vocals from a new video without synthesizing speech:
```bash
python src/pipeline.py --mode separate --input path/to/new_video.mp4
```
* **Outputs in `data/audio/stems/`:**
  * `no_vocals.wav` (Clean instrumental score).
  * `vocals.wav` (Isolated original actor vocals).
  * `ref_speaker.wav` (6-second reference audio slice).

---

### Recipe 6: Localizing a Custom New Video
To process a brand-new video from scratch:

1. Place the new video inside `data/input/my_video.mp4`.
2. Update the transcription segments in [`src/config.py`](file:///Users/shakhzodtojiev/Downloads/Dev/ai-video-dubbing/src/config.py#L37-L48) to match the timing of the new video.
3. Update subtitle timings in `SUBTITLE_CARDS_DATA` in `src/config.py`.
4. Run the pipeline targeting the new video:
   ```bash
   python src/pipeline.py --input data/input/my_video.mp4 --engine navoiy --mode all
   ```

---

### Recipe 7: Batch Processing Multiple Videos
For batch dubbing an entire folder of vertical videos, use a simple shell loop:

```bash
#!/bin/bash
for video in data/input/*.mp4; do
    echo "Processing $video..."
    python src/pipeline.py \
        --input "$video" \
        --engine navoiy \
        --emotion calm
done
```
