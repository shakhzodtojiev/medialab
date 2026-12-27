# Troubleshooting and FAQ

Known problems in medialab, why they happen and how they were fixed or are avoided: inpainting, memory, speech,
models, Remotion, Shorts and style references.

---

## 1. Troubleshooting Inpainting & Video Quality

### Issue 1: Blur in the Inpainted Watermark / Title Region
* **Symptom:** The text was removed, but the top portion of the video appeared fuzzy, soft, or noticeably lower resolution than the rest of the 1080p video.
* **Root Cause:** The initial inpainting implementation cropped a $1080 \times 540$ box, downsampled it to $512 \times 512$, ran Big-LaMa, and upscaled it back with bilinear interpolation. This caused a loss of over 50% of horizontal detail.
* **Resolution:** In [`src/media/ai_inpaint.py`](../src/media/ai_inpaint.py), processing is locked to **1:1 Native Resolution**:
  - The crop window is the video's own `watermark_bbox` plus 16 px of surroundings, grown to a multiple of 32 px.
  - Zero downscaling and zero upscaling; Big-LaMa processes the native pixels directly, preserving 100% of native camera sharpness.

---

### Issue 2: Flickering / Shimmer Between Video Frames
* **Symptom:** Inpainted pixels flickered, jittered, or changed texture from frame to frame.
* **Root Cause:** 
  1. A giant bounding box was masked out. Because most of the box was empty space, the neural model hallucinated random per-frame noise.
  2. Running frame-by-frame without temporal stabilization allowed subtle sensor noise to cause divergent predictions.
* **Resolution:**
  1. **Tight mask:** keep `watermark_bbox` close to the text. If it still shimmers, give `watermark_mask` in the manifest: a picture of the crop window, white where the letters are (a few pixels wider than the strokes), so that only the letters are repainted.
  2. **1.5px Gaussian Feathering:** The alpha blending boundary is softened using a Gaussian filter, preventing hard edge lines.
  3. **Adaptive Temporal Stabilizer:** Blends consecutive steady frames ($\gamma = 0.85$), reducing frame-to-frame difference down to **$0.12 - 0.36$**, which is lower than natural camera sensor noise.

---

### Issue 3: Ghost Trails on Moving Trees & Across Scene Cuts
* **Symptom:** When the camera moved, a faint white imprint of past letters appeared on dark trees.
* **Root Cause:** A fixed temporal smoothing filter with high persistence held onto the bright sky from earlier frames and bled it onto dark moving foreground objects.
* **Resolution:**
  - Added **Adaptive Motion & Scene Cut Detection** in [`src/media/ai_inpaint.py`](../src/media/ai_inpaint.py):
    $$\text{is\_cut} = (\text{context\_diff} \ge 2.0) \lor (\text{frame\_diff} \ge 18.0)$$
    $$\gamma = \begin{cases} 1.0 & \text{if } \text{is\_cut} \lor \text{history is None (Instant tracking, zero ghosting)} \\ 0.85 & \text{if steady shot} \end{cases}$$
    `context_diff` is measured around the mask, `frame_diff` over the whole picture.
  - Whenever camera movement is detected or a scene cut occurs, temporal history is immediately refreshed ($\gamma = 1.0$), ensuring zero ghost trails.

---

## 2. Hardware Constraints & Memory FAQ

### Q1: Can we use ProPainter on an 8 GB Apple Silicon Mac?
**No, it is not recommended.**
* **Why:** ProPainter computes optical flow completion (via RAFT) across multiple frames simultaneously and stores recurrent spatio-temporal attention features. For 1080p video, ProPainter requires **8 to 14 GB+ of dedicated memory**.
* On an 8 GB Unified Memory Mac (e.g. MacBook Pro M2 with 8 GB RAM), macOS system processes already consume 3–4 GB. Running ProPainter triggers severe swap thrashing, system freezes, and `OutOfMemoryError` crashes.
* **Why Big-LaMa is better here:** Big-LaMa processes frames in streaming batches of 4 via FFmpeg pipes, consuming **only ~1.5 GB RAM**, while running at **~5.7 fps** on Apple Silicon MPS. With a tight mask and Gaussian feathering, the visual output is clean and sharp without risking system memory exhaustion.

---

### Q2: Where are the finished videos?
* In `~/Downloads/medialab/<project>/`: a film or a dubbed video in `<title>/`, every Short in `shorts/<title>/`, every file named by the title only.
* A MedKit film that would replace an existing file is written beside it as `<title> (new).mp4` until the owner picks one. DocFilm and Shorts replace their own finished file: they are rendered from the same spec.
* Drafts, pending and rejected renders stay in `data/jobs/`. The code never cleans or deletes anything in the Downloads folder.
* One that is missing there was uploaded and then deleted by the owner. That is normal: nothing to look for or restore.

### Q3: `[project] …: "project" is None, it must be one of …`
* Every video names its project: `"project"` in `shots.json` or `manifest.json`, or `--project`. The four are in [projects/README.md](../projects/README.md).

### Q4: The check stops my title or my text
* **Title:** the topic alone, at most 50 characters, no `:`, `/`, `|` and nothing added after a dash: «Buyrak toshi va siydik rangi».
* **"is not in <project>'s script":** a Latin project has a Cyrillic letter in a text, or a Cyrillic project has a Latin word or a look-alike letter (a Latin `a`, `o` or `c` inside a Cyrillic word). Retype the word in the project's script. The voice text stays Latin in every project.

---

## 3. Troubleshooting Speech & Audio

### Issue 4: Trailing Laughter or "Ih" Breath Sounds at End of Speech
* **Symptom:** The synthesized speaker made an unnatural breath release ("ih") or chuckling sound at the very end of the video.
* **Root Cause:** Neural TTS models occasionally misinterpret trailing ellipses, punctuation, or emotion prompt embeddings, outputting vocal release artifacts.
* **Resolution:**
  1. `AudioMixer.trim_silence` cuts a short stray sound at the start or the end of a take when silence separates it from the speech.
  2. `UzbekNormalizer.sanitize_speech_punctuation` removes quotation marks and turns dashes into comma pauses before synthesis.
  3. The Uzbek ASR check reports words that do not belong to the text, and the take is voiced again.

---

### Issue 5: Mispronunciation of Words like "Halovat"
* **Symptom:** Foreign loan words or specific Uzbek terms were pronounced with incorrect vowels (e.g. "halavat" instead of "halovat").
* **Root Cause:** Standard English-oriented phonemizers or unstressed vowel reduction.
* **Resolution:** [`UzbekNormalizer.apply_orthoepy`](../src/voice/uzbek_normalizer.py) respells such words for the local model.

---

### Issue 6: `ImportError: TorchCodec is required for load_with_torchcodec`
* **Symptom:** `torchaudio.load()` or `torchaudio.save()` fails with `ModuleNotFoundError: No module named 'torchcodec'`.
* **Root Cause:** In Torchaudio 2.5+, macOS builds default to TorchCodec (an experimental C++ library that lacks stable prebuilt wheels for ARM64 macOS).
* **Fix:** The codebase automatically routes calls through `soundfile` in [`src/voice/tts/navoiy_engine.py`](../src/voice/tts/navoiy_engine.py):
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
* **Symptom:** With `--burn-subtitles`, the original video's subtitles briefly flashed at the start, at the end or during card transitions.
* **Root Cause:** The last card ended before the retimed video did, and the first one started a few frames late, so the original text was uncovered for a moment.
* **Resolution:**
  1. **Permanent Blank Base Layer (`blank_card.png`):** Remotion's `SubtitleCard` (`src/remotion/subtitles.py`) renders an empty plate; with `clean_watermark` in the manifest, [`src/media/video_builder.py`](../src/media/video_builder.py) keeps it under all cards from the first frame to the last.
  2. **Boundary Time Alignment:** `auto-subtitles` starts the first card at `0.00s` and keeps the last one until the end.

---

### Issue 9: Speech Drift or Dropped Words in Qwen Autoregressive LLM
* **Symptom:** Long compound sentences synthesized with CosyVoice2 / Navoiy-TTS dropped words or drifted in pitch.
* **Root Cause:** The underlying Qwen 0.5B autoregressive LLM exhibits attention drift when synthesizing single-prompt sentences exceeding 10 words.
* **Resolution:** Write short clauses in the manifest (6-7 words each) and keep each segment's `seed`. A take that loses a word fails the Uzbek ASR check and is voiced again.

---

## 4. Model Selection & Cloud TTS

### Issue 10: Which model is being used? How do I switch?
* `./medialab models` (or `./medialab status`, line "Active TTS engine") shows the engine, voice, model and every model slot.
* Switch persistently with `./medialab models use <engine> [--voice ..]` / `./medialab models set <slot> <model>`, or for one run with `--tts-engine`, `--tts-voice`, `--tts-model`, `--use-model slot=model`.
* A manifest's `"tts_engine"` beats `models.json` but loses to the command-line flag. Full precedence: [MODEL_SELECTION.md](MODEL_SELECTION.md).

### Issue 11: Switching engines re-voiced (or did not re-voice) my scenes
* Takes are stored per engine and voice (`audio/navoiy/`, `audio/tts_<engine>_<voice>/`, `audio/navoiy_<checkpoint>/`). A take is reused only when its `.qc.json` has the same text, engine and voice. Switching back to an earlier engine reuses its takes for free.

### Issue 12: ElevenLabs `HTTP 400` mentioning `seed`
* `eleven_v4` rejects the `seed` parameter; the engine already omits it for v4. If you add another model id that rejects it, extend the check in `src/voice/tts/elevenlabs_engine.py`.

### Issue 13: Cloud credits run out mid-film
* Set `"char_budget"` under `engines.<engine>` in `data/config/models.json`. The engine keeps a reserve for the first take of every remaining scene, so retries never leave scenes unvoiced; it raises `CreditBudgetExceeded` before overspending. Check the balance with `ElevenLabsTTSEngine.credits_left()` (the provider counter can lag by several minutes).

### Issue 14: VoiceLab `401` / OAuth login fails
* The VoiceLab MCP OAuth flow can fail on the provider side ("Failed to create authorization code"). The engine does not need it: put `VOICELAB_API_KEY=...` in `.env` (gitignored). Never commit or print the key.

### Issue 15: A natural pause between sentences was flagged as a gap
* One breath (up to ~0.9 s) is licensed at each inner sentence end; longer silences or pauses inside a phrase still count. If a word keeps failing on every take, rephrase it (e.g. `to'qima` → `bo'laklar`) and check with `python -m src.voice.tts_lexicon check <storyboard>`.

---

## 5. Remotion, MedKit & Remotion Lambda

### FAQ: Can I add a motion effect, overlay or thumbnail in Python?
* No. Everything you see is made in Remotion (`studio/`); Python only voices, times, mixes, exports props, muxes and QA-checks. `tests/test_remotion_only.py` fails if Python starts drawing (PIL drawing, OpenCV drawing, MoviePy, matplotlib, ffmpeg text or transitions).

### Issue 16: First Remotion render times out ("delayRender ... 30000ms")
* Fonts and the bundle load on the first frame. Pass `--timeout=60000` or more (MedKit passes 120000-180000).

### Issue 17: Uzbek letters `ҳ ғ қ ў` render in a fallback font
* Load Google fonts with `subsets: ["cyrillic", "cyrillic-ext", "latin"]` (`studio/src/medkit/theme.ts`). Check a rendered still before a full render.

### Issue 18: The muxed audio is not identical to the source (MD5 differs)
* `ffmpeg -shortest` drops the final AAC packet. `remotion_medkit.mux_audio` stream-copies without it. The picture ends on the last frame of the last thing it shows (`filmFrames`), the sound may run a few milliseconds longer. Verify with `remotion_medkit.audio_packets_md5()`.

### Issue 19: QA rejected the master: flicker at a scene change
* A fast, large move of high-contrast panels between frames reads as a flash. Keep transitions to the built-in set (`push` 28 % + dip crossfade, `rise`, `split`, `iris`); test a cut with `--frames A-B` and `VideoBuilder.detect_video_flicker` before a full render.
* The last frame alone (`reversal` 0): the video is longer than what is laid in it, so it ends on an empty page. Lengths are rounded like the shots, in `filmFrames` (`studio/src/medkit/ClinicCard.tsx`); never `ceil` a length by itself.

### Issue 20: QA rejected the master: frozen stretch (≥ 4 s with no change)
* Long narrated scenes with nothing moving fail `freeze_spans`. The ambient layer (backdrop drift, 2.5 % push-in, shine, pictogram float) covers it; a new template must keep one of these running.

### Issue 21: `remotion export` failed and the job audio is gone
* Fixed: export now writes the new `audio.m4a` before deleting the old one and errors if the source is missing. If a source video was renamed, point `--audio` at its new name (`~/Downloads/medialab/<project>/<title>/<title>.mp4`).

### Issue 22: Remotion Lambda says `AWS_ACCESS_KEY_ID` is not set after `aws login`
* Its pre-check only looks for keys or `~/.aws/credentials`. Run with `AWS_PROFILE=default` (the MedKit bridge does this automatically).

### Issue 23: Remotion Lambda is not faster than the Mac
* New AWS accounts allow 10 concurrent Lambdas. Check `aws lambda get-account-settings`; the increase to 1000 was requested on 2026-12-06 (Service Quotas, `L-B99A9384`). Until then keep `--max-lambdas 9` or render locally.

### Issue 24: Is my narration uploaded to AWS?
* No. `lambda-deploy` skips `studio/public/jobs/` and `render --lambda` sends props with `audio: null`; the voice is muxed locally.

### Issue 32: QA says `colours NOT TAGGED bt709`, or colours look a little off on YouTube and phones
* Remotion 4 writes the old bt601 colour table without a tag; HD players assume bt709 and shift the colours (`#2997ff` was
  shown as `#1e92ff`). `studio/remotion.config.ts` sets `Config.setColorSpace("bt709")`, and the gate rejects a file without the
  tag. Videos made before 2026-12-24 have the small shift; rendering them again removes it.

### Issue 33: QA says `sound peak … OVER FULL SCALE`, or a finished video is louder than -1 dBTP
* AAC adds up to half a decibel to the peaks, so a mix that is right before the encode is not right after it.
  `docfilm.level()` measures the encoded file and takes the excess off (up to four tries); every draft and final of
  `docfilm render` is therefore at or under -1 dBTP. If the gate still stops one, lower the loud sound's own level.

### Issue 35: QA says `beside its draft: frames unlike it […]`, or a filmed picture is missing or old for one frame
* The browser's screenshot came before the clip was on the screen. It happens when the memory is full: on 2026-12-25 a 4K film with
  7 tabs had 16 such frames in 10 929 and took three times as long as with 3. `docfilm` now opens 4 tabs for a draft and 3 for a
  4K final (`TABS`), and a frame is taken only after the browser has drawn it (`Shown` in `studio/src/docfilm/video.tsx`).
* If it comes back: close other heavy programs, put `TABS["final"]` to 2 and render again. The numbers printed are frames; look at
  them in the draft too, a fault in the draft shows up the same way.

### Issue 34: `[check] … 'grid' has no parameter …`
* The scene does not take that parameter or field: usually a slip such as `t` for `label`. What each scene takes is the table in
  [SCENES.md](../studio/src/docfilm/SCENES.md), and `check` reads that same table. Added a parameter to a scene? Add it to the
  table too.

---

### Issue 36: `No space left on device`, although the project itself is small
* **Symptom:** a render or a still stops, macOS warns about a full disk, `df -h /` shows only a few GB free.
* **Cause:** every `bundle()` of Remotion writes a whole copy of `studio/public` (up to 1 GB with a film's footage in it) into the
  temporary folder, `$TMPDIR/remotion-webpack-bundle-*`, and does not take it away. By 26.12.2026 two hundred of them held 76 GB.
* **Fix:** our scripts take their bundle from `studio/scripts/temp-bundle.cjs`, which removes it when the script ends, also after
  Ctrl-C (`tests/test_remotion_only.py` guards it). A new script uses `tempBundle()` too, never `bundle()` itself.
* Leftovers of older runs: `du -shc "$TMPDIR"/remotion-webpack-bundle-*`. They may be deleted when no render is running.

### Issue 37: The render's log is full of empty lines `[Tab 0, …react-dom.production.min.js:23]`
* **Cause:** the browser's own complaint about a drawing: a `width`, `height` or `r` in an SVG went below zero for some frames.
  Remotion prints it without its text. The picture is usually right, but the lines hide a real error.
* **Fix:** find the moment (`npx remotion render … --sequence --every-nth-frame=30 --scale=0.4 --log=info`: the line stands between
  two `Rendered n/N`), then `Math.max(0, …)` around that size in the drawing.

---

## 6. Shorts

### Issue 25: `alignment words do not match the text`
* `forced_align.align()` needs one aligned word per written word. A line whose `narration` has symbols or digits that are
  spoken as several words breaks this: write numbers and abbreviations as they are spoken. The result is cached as
  `<take>.align.json`; it is redone when the take or the text changes.

### Issue 26: A caption page splits a name or leaves one word alone
* Pages hold 2-3 words (at most 20 characters), a clause end closes a page, a lone last word joins the page before,
  and "Янги Замон" is never split (`src/films/captions.py`). Look at the silent draft (`docfilm render <job>`)
  before voicing.

### Issue 27: Text or the phone number sits under the app buttons
* Scenes keep their text inside x 80-1000, y 156-1296 of 1080×1920 by themselves; captions use the band y 1345-1505. Only a
  catalogue object can leave it: give the shot a smaller `zoom`, or `dx` / `dy`, and look at `docfilm stills <job>`.

### Issue 28: A scene feels rushed after voicing
* A scene never runs shorter than 2.6 s, and a Short's voice starts 0.25 s after the cut. `docfilm check` stops scenes that
  speak too long or show more words than can be read. If a line still feels fast, shorten the line; do not speed up the take.

### Issue 38: `[qa] the filmed picture stands still`
* The words move, the clip under them does not. Look at the clip itself at that second; if it moves there, the player was asked
  for a frame its sequence does not have (2026-12-28: a slowed clip near the end of a Short, taken from later in its file).
  `useFilmed` in `footage.tsx` asks for each picture with `trimBefore`, never with a far `Freeze` frame. A photo laid as a clip may stand.

---

## 7. Style references

### Issue 29: A YouTube reference does not play in QuickTime
* 4K YouTube streams are VP9 or AV1 with Opus audio, which QuickTime cannot play (and this M2 has no AV1 decoder).
  `refs youtube` converts them to HEVC (`hvc1`) + AAC; for an older file run
  `uv run python -c "from pathlib import Path; from src.media.references import playable; playable(Path('<clip>'))"`.

### Issue 30: Pinterest says the token is missing, expired or denied
* `PINTEREST_ACCESS_TOKEN` goes in `.env`. A token generated on developers.pinterest.com for a Trial app lasts 24
  hours and needs `boards:read` and `pins:read`; Trial access allows 1000 requests a day. `PINNER_DATA_ACCESS_DENIED`
  means the app has no access to pin data yet. Pinterest pages are never scraped instead.

### Issue 31: A reference is listed as small
* Anything under 1920 px on its long edge is flagged after a sync. Pinterest keeps video at 720p-1080p at most; for
  images the original upload is taken, so a small one was posted small.
