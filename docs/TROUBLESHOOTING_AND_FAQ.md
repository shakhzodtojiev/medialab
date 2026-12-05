# Troubleshooting & Frequently Asked Questions (FAQ)

This guide documents resolutions for common runtime issues, environment errors, hardware constraints, and architectural questions encountered during development and deployment of the AI Video Dubbing & Localization pipeline.

---

## 1. Troubleshooting Inpainting & Video Quality

### Issue 1: Blur in the Inpainted Watermark / Title Region
* **Symptom:** The text was removed, but the top portion of the video appeared fuzzy, soft, or noticeably lower resolution than the rest of the 1080p video.
* **Root Cause:** The initial inpainting implementation cropped a $1080 \times 540$ box, downsampled it to $512 \times 512$, ran Big-LaMa, and upscaled it back with bilinear interpolation. This caused a loss of over 50% of horizontal detail.
* **Resolution:** In [`src/ai_inpaint.py`](file:///Users/shakhzodtojiev/Downloads/Dev/medialab/src/ai_inpaint.py), processing is locked to **1:1 Native Resolution**:
  - Exact native window: $X \in [156, 924]$ ($W = 768\text{ px}$), $Y \in [95, 255]$ ($H = 160\text{ px}$).
  - Zero downscaling and zero upscaling; Big-LaMa processes the native pixels directly, preserving 100% of native camera sharpness.

---

### Issue 2: Flickering / Shimmer Between Video Frames
* **Symptom:** Inpainted pixels flickered, jittered, or changed texture from frame to frame.
* **Root Cause:** 
  1. A giant bounding box ($750 \times 120\text{ px}$) was masked out. Because 80% of the box was empty space, the neural model hallucinated random per-frame noise.
  2. Running frame-by-frame without temporal stabilization allowed subtle sensor noise to cause divergent predictions.
* **Resolution:**
  1. **Tight Dilated Character Mask:** The mask (`src/assets/watermark_mask.png`) covers **only the letter glyphs (27.9% of the area)**, leaving **72.1% of the native surrounding background untouched**.
  2. **1.5px Gaussian Feathering:** The alpha blending boundary is softened using a Gaussian filter, preventing hard edge lines.
  3. **Adaptive Temporal Stabilizer:** Blends consecutive steady frames ($\gamma = 0.85$), reducing frame-to-frame difference down to **$0.12 - 0.36$**, which is lower than natural camera sensor noise.

---

### Issue 3: Ghost Trails on Moving Trees & Across Scene Cuts
* **Symptom:** When the camera moved through the gorge (at $t \approx 21\text{s}$), a faint white imprint of past letters appeared on the dark trees.
* **Root Cause:** A fixed temporal smoothing filter with high persistence held onto the bright sky from earlier frames and bled it onto dark moving foreground objects.
* **Resolution:**
  - Added **Adaptive Motion & Scene Cut Detection** in [`src/ai_inpaint.py`](file:///Users/shakhzodtojiev/Downloads/Dev/medialab/src/ai_inpaint.py):
    $$\text{is\_cut} = (\text{frame} \in \mathcal{K}) \lor (\text{context\_diff} \ge 2.0)$$
    $$\gamma = \begin{cases} 1.0 & \text{if } \text{is\_cut} \lor \text{history is None (Instant tracking, zero ghosting)} \\ 0.85 & \text{if steady shot } (\text{context\_diff} < 2.0) \end{cases}$$
  - Whenever camera movement is detected or a scene cut occurs, temporal history is immediately refreshed ($\gamma = 1.0$), ensuring zero ghost trails.

---

## 2. Hardware Constraints & Memory FAQ

### Q1: Can we use ProPainter on an 8 GB Apple Silicon Mac?
**No, it is not recommended.**
* **Why:** ProPainter computes optical flow completion (via RAFT) across multiple frames simultaneously and stores recurrent spatio-temporal attention features. For 1080p video, ProPainter requires **8 to 14 GB+ of dedicated memory**.
* On an 8 GB Unified Memory Mac (e.g. MacBook Pro M2 with 8 GB RAM), macOS system processes already consume 3–4 GB. Running ProPainter triggers severe swap thrashing, system freezes, and `OutOfMemoryError` crashes.
* **Why Big-LaMa is better here:** Big-LaMa processes frames in streaming batches of 4 via FFmpeg pipes, consuming **only ~1.5 GB RAM**, while running at **~5.7 fps** on Apple Silicon MPS. With our tight character mask and Gaussian feathering, the visual output is clean, sharp, and imperceptible without risking system memory exhaustion.

---

### Q2: Why is there only one video in `data/output/`?
The pipeline strictly enforces a **single master localized output** policy:
* Target: `data/output/video.mp4` (+ `thumbnail.jpg`). Alternate versions the owner chose to keep are named `video_<variant>.mp4` (e.g. `video_elevenlabs.mp4`).
* At the conclusion of every pipeline execution, any intermediate or redundant `.mp4` files are automatically pruned to prevent confusion and save disk space.

---

## 3. Troubleshooting Speech & Audio

### Issue 4: Trailing Laughter or "Ih" Breath Sounds at End of Speech
* **Symptom:** The synthesized speaker made an unnatural breath release ("ih") or chuckling sound at the very end of the video.
* **Root Cause:** Neural TTS models occasionally misinterpret trailing ellipses, punctuation, or emotion prompt embeddings, outputting vocal release artifacts.
* **Resolution:** Handled via [`UzbekNormalizer`](file:///Users/shakhzodtojiev/Downloads/Dev/medialab/src/uzbek_normalizer.py):
  1. Removes trailing question-punctuation clusters that induce nervous intonation.
  2. Runs `filter_laughter_and_fillers` to silence acoustic trailing artifacts.
  3. Uses continuous synthesis mode to maintain calm, authoritative delivery.

---

### Issue 5: Mispronunciation of Words like "Halovat"
* **Symptom:** Foreign loan words or specific Uzbek terms were pronounced with incorrect vowels (e.g. "halavat" instead of "halovat").
* **Root Cause:** Standard English-oriented phonemizers or unstressed vowel reduction.
* **Resolution:** [`UzbekNormalizer.fix_pronunciations`](file:///Users/shakhzodtojiev/Downloads/Dev/medialab/src/uzbek_normalizer.py) applies phonetic mapping rules, guaranteeing exact Uzbek orthographic pronunciation.

---

### Issue 6: `ImportError: TorchCodec is required for load_with_torchcodec`
* **Symptom:** `torchaudio.load()` or `torchaudio.save()` fails with `ModuleNotFoundError: No module named 'torchcodec'`.
* **Root Cause:** In Torchaudio 2.5+, macOS builds default to TorchCodec (an experimental C++ library that lacks stable prebuilt wheels for ARM64 macOS).
* **Fix:** The codebase automatically routes calls through `soundfile` in [`src/tts/navoiy_engine.py`](file:///Users/shakhzodtojiev/Downloads/Dev/medialab/src/tts/navoiy_engine.py):
  ```python
  import soundfile as sf
  import torchaudio

  def _patched_torchaudio_load(filepath, **kwargs):
      data, samplerate = sf.read(filepath)
      tensor = torch.from_numpy(data).float().T
      return tensor, samplerate
  torchaudio.load = _patched_torchaudio_load
  ```

---

### Issue 7: Model Initialization Takes 4 Minutes on macOS
* **Symptom:** `NavoiyVoice2` hangs at `Loading Navoiy-TTS weights: emotion_600h_joint.pt`.
* **Root Cause:** PyTorch 2.6 default `weights_only=True` performs recursive byte-by-byte AST opcode parsing on the 2.02 GB file.
* **Fix:** Use zero-copy memory mapping (`mmap=True`):
  ```python
  torch.load(ckpt_path, map_location="cpu", weights_only=False, mmap=True)
  ```
  **Result:** Cold start initialization drops from 240 seconds to **0.04 seconds**.

---

### Issue 8: Subtitle Leakage / Underlying English Text Flashing
* **Symptom:** Original English subtitle text (such as *"silence is power."*) briefly flashed at `34.5s` at the end of the video or during card transitions.
* **Root Cause:**
  1. Card 16 previously ended at `34.50s` while the retimed video played until `34.72s`, leaving a 0.22s (7 frames) window where the subtitle plate disappeared, exposing the background video.
  2. Card 0 started at `0.12s`, leaving the first 4 frames (`0.00s` to `0.12s`) of the original English text uncovered.
* **Resolution:**
  1. **Permanent Blank Base Layer (`blank_card.png`):** [`SubtitleCardRenderer`](file:///Users/shakhzodtojiev/Downloads/Dev/medialab/src/subtitle_cards.py) renders a dedicated empty card plate (exact dimensions, rounded corners, grey border `#D2CBCE`, and dark fill `#21191A`). In [`src/video_builder.py`](file:///Users/shakhzodtojiev/Downloads/Dev/medialab/src/video_builder.py), this plate is composited continuously across `t=0` to `t=99999` under all subtitle cards. Even if a card transition has a micro-gap, zero English pixels can ever be seen.
  2. **Boundary Time Alignment:** Card 0 starts strictly at `0.00s`, and Card 16 extends to `999.00s` so it remains active through the video fadeout.

---

### Issue 9: Speech Drift or Dropped Words in Qwen Autoregressive LLM
* **Symptom:** Long compound sentences synthesized with CosyVoice2 / Navoiy-TTS dropped words or drifted in pitch.
* **Root Cause:** The underlying Qwen 0.5B autoregressive LLM exhibits attention drift when synthesizing single-prompt sentences exceeding 10 words.
* **Resolution:** Phrasing in [`src/config.py`](file:///Users/shakhzodtojiev/Downloads/Dev/medialab/src/config.py) was structured into 12 short clauses (max 6-7 words each) with pinned deterministic seeds (`seed: 1986`, `seed: 2026`). Every segment renders consistently without hallucination, dropped words, or pitch drift.

---

## 4. Model Selection & Cloud TTS

### Issue 10: Which model is being used? How do I switch?
* `./medialab models` (or `./medialab status`, line "Active TTS engine") shows the engine, voice, model and every model slot.
* Switch persistently with `./medialab models use <engine> [--voice ..]` / `./medialab models set <slot> <model>`, or for one run with `--tts-engine`, `--tts-voice`, `--tts-model`, `--use-model slot=model`.
* A project's `"tts_engine"` beats `models.json` but loses to the command-line flag. Full precedence: [MODEL_SELECTION.md](MODEL_SELECTION.md).

### Issue 11: Switching engines re-voiced (or did not re-voice) my scenes
* Takes are stored per engine and voice (`audio/navoiy/`, `audio/tts_<engine>_<voice>/`, `audio/navoiy_<checkpoint>/`). A take is reused only when its `.qc.json` has the same text, engine and voice. Switching back to an earlier engine reuses its takes for free.

### Issue 12: ElevenLabs `HTTP 400` mentioning `seed`
* `eleven_v4` rejects the `seed` parameter; the engine already omits it for v4. If you add another model id that rejects it, extend the check in `src/tts/elevenlabs_engine.py`.

### Issue 13: Cloud credits run out mid-film
* Set `"char_budget"` under `engines.<engine>` in `data/config/models.json`. The engine keeps a reserve for the first take of every remaining scene, so retries never leave scenes unvoiced; it raises `CreditBudgetExceeded` before overspending. Check the balance with `ElevenLabsTTSEngine.credits_left()` (the provider counter can lag by several minutes).

### Issue 14: VoiceLab `401` / OAuth login fails
* The VoiceLab MCP OAuth flow can fail on the provider side ("Failed to create authorization code"). The engine does not need it: put `VOICELAB_API_KEY=...` in `.env` (gitignored). Never commit or print the key.

### Issue 15: A natural pause between sentences was flagged as a gap
* One breath (up to ~0.9 s) is licensed at each inner sentence end; longer silences or pauses inside a phrase still count. If a word keeps failing on every take, rephrase it (e.g. `to'qima` → `bo'laklar`) and check with `python -m src.tts_lexicon check <storyboard>`.

