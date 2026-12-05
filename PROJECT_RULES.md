# 📜 Project Rules & Standards: Professional Uzbek AI Video Dubbing

> **MANDATORY INVARIANTS FOR ALL AGENTS AND DEVELOPERS IN THIS REPOSITORY.**
> These rules have been formulated based on strict user requirements and project invariants. Compliance across all present and future development tasks is absolute and mandatory with zero exceptions.

---

## 🚫 1. Strict Prohibition of `edge-tts`; Pluggable, Quality-Gated TTS Engines
* **Rule 1.1:** The usage of `edge-tts` (Microsoft Edge TTS / Azure online speech) is **strictly prohibited**: robotic pacing, no Uzbek quality control.
* **Rule 1.2 (Model-agnostic):** Speech engines are pluggable through `src/tts/registry.py` (see [docs/MODEL_SELECTION.md](docs/MODEL_SELECTION.md)). Allowed engines: **Navoiy-TTS** (local, offline, default; CosyVoice2 0.5B + `emotion_600h_joint.pt`, cloning registered voice profiles), **ElevenLabs** `eleven_v4` and **VoiceLab** `lison`/`lison-v2` (cloud, chosen by the owner on 2026-12-05). Code never instantiates an engine class directly; it calls `create_tts_engine()` so the model can be switched at any time (`medialab models use`, `--tts-engine`, project `tts_engine`).
* **Rule 1.2.1 (Model slots):** Non-TTS models (STT, aligner, Uzbek ASR judge, stem separator, upscaler, inpainter) are read through `src.model_settings.model_for(slot)`, never hard-coded at the call site. The Uzbek ASR judge must remain an Uzbek-trained model.
* **Rule 1.3:** Every engine, local or cloud, passes the same Uzbek-ASR QC loop (Rule 6). Takes are kept per engine/voice and reused only when text, engine and voice match.

---

## 🗣️ 2. Authentic Native Uzbek Spoken Speech & Phonetics
* **Rule:** Every word must be pronounced naturally and colloquially as native Uzbek speakers talk in real life. Distortions originating from Russian reductions, English phonemes, or robotic cadence are strictly prohibited.
* **Special Terminology Phonetic Rules:**
  * **"al-Xorazmiy"**: Use clean hyphenated spelling `al-Xorazmiy` (matching natural Uzbek syllabification).
  * **"Xorazm"**: Keep inside a natural syntactic phrase (e.g. *"Bu ilmiy kashfiyot Xorazm diyoridan..."*) rather than chunk-initial position (`Xorazm ...`), where Qwen2 pinyin priors soften leading capital `X` toward `sh`.
  * **"algebra"**: NEVER inject space-separated pseudo-syllables like `al geb ra` (which causes mid-word breaks and choppy synthesis in Navoiy-TTS), and avoid `/l/` liquid assimilation right before/after `algebra` (`bilan algebraga yo'l` -> `algebla`). Prefer crisp `/r/` priming like `"Shu tariqa, algebraning asosini yaratdi"` or `"algebraning"` (`['al', 'ge', 'br', 'aning']`), which enforces hard `/g/` and clear `/r/`.
  * **Render Stability (Zero Flicker)**: Remotion 4K Chrome renders must disable POSIX shared-memory capture (`--disable-shared-memory-capture`) and use deterministic ANGLE (`--gl angle`) on macOS, verified post-render by `VideoBuilder.detect_video_flicker` so compositor tiling glitches never ship.
  * **"algoritm"**: Follows standard Uzbek phonetic harmony with crisp, resonant pronunciation.
* **Neural Generation Configuration:**
  * Artificial penalty over-tuning (excessive repetition penalty) is forbidden to prevent cross-lingual token bleeding (into Hebrew, Urdu, Chinese, or English).
  * Multi-seed deterministic search is enforced for every segment: `seeds = [1986, 2024, 42, 100, 777, 314, 555]`.

---

## ⏱️ 3. Visual Scene Synchronization (Frame Anchor ADR Lock)
* **Rule:** Spoken dialogue must align precisely with visual scene cuts as in the original source video. Cumulative drift (audio lagging or preceding visuals) is unacceptable.
* **Zero Speedup Constraint:** *"Speech must not be unnaturally accelerated; it must sound relaxed, natural, and identical in pacing to professional broadcast dubs."*
* **Professional ADR & Dubbing Methodology:**
  1. **Dramaturgic Text Adaptation:** Instead of literal, wordy translations that stretch syllables, adapt dialogue into concise, literary Uzbek that naturally fits the exact duration of the visual scene.
  2. **Frame Anchor Locking:** Every speech segment start is hard-locked to the exact scene timestamp (`seg.start`). The duration of one segment must never cascade into or displace subsequent segments.
  3. **Vocal Buffer & Silence Cleaning:** Pre- and post-speech acoustic silences are automatically stripped via `trim_silence`. Each sentence concludes with natural breath pacing 0.3 – 0.8 seconds before the visual scene transition.

---

## 🚫 4. Clean Canvas & Concise Narration Policy (No Unsolicited Subtitles or Subscribe CTAs)
* **Rule:** Unless explicitly requested by the user, **no subtitles or live caption bars may be burned onto the video canvas** across any pipeline (`showCaptions: false` by default), AND **no filler calls-to-action** (*"Obuna bo'ling!"*, *"Obuna bo'lishni unutmang!"*, *"Layk bosing!"*, *"Qo'ng'iroqchani bosing!"*) may appear in narration or outro visuals.
* **Outcome:** The master video delivers pure, focused educational storytelling and clean centered motion graphics without clutter.

---

## 📁 5. Single Output Guarantee (Strict Master Output Integrity)
* **Rule:** The `data/output/` directory must strictly contain **only 2 final master files**:
  1. `data/output/video.mp4` — The complete professional Uzbek master video (with embedded 4K cover art).
  2. `data/output/thumbnail.jpg` — The standalone Ultra HD master cover art image.
* **Owner-approved variants:** Alternate finished versions the owner explicitly asked to keep may sit beside the master, named `video_<variant>.mp4` (2026-12-06: `video_elevenlabs.mp4` = ElevenLabs George voice, `video_toliq_rustamjon.mp4` = complete standalone animated version). A pipeline run still writes one master and never adds variants on its own.
* **Strict Prohibition:** No intermediate folders (such as `thumbnails/`), temporary clips, or stray files may exist in `data/output/`. All workflows must automatically prune transient artifacts upon completion.

---

## 🔍 6. Automated Uzbek STT Quality Control Loop (Best-of-N)
* **Rule 6.1 (Uzbek-native judge):** Vanilla Whisper cannot read Uzbek (Whisper-medium hears "va barcha qon tomirlari yopiladi" as "va barche kontomr lari o ple de"), so it may only be used for foreign-script leak checks and word timestamps. Intelligibility is judged by the Uzbek fine-tuned ASR `navai-uz/whisper-small-uzbek` (Apache-2.0, local copy in `pretrained_models/whisper-small-uzbek/`) via [`src/uzbek_asr.py`](file:///Users/shakhzodtojiev/Downloads/Dev/medialab/src/uzbek_asr.py).
* **Rule 6.2 (Every take is scored):** `NavoiyTTSEngine.synthesize_with_qc` scores each seed take on CER against the script, missing words, hard silence gaps (>= 0.45 s), unnatural mid-phrase pauses (>= 0.30 s beyond what commas/dashes license), foreign-script leaks, and overflow past the scene slot. It stops on a fully clean take (CER <= 5 %, zero missing words, no pauses/gaps/leaks, fits slot); otherwise the **lowest-penalty** take wins, never merely the last one. Each segment gets a `navoiy_seg_N.qc.json` report.
* **Rule 6.2.1 (Seed escalation & hard loanwords):** If none of the 7 base seeds is clean, 7 escalation seeds run automatically (`QC_ESCALATION_SEEDS`). Seeds already scored for the same text (history in `.qc.json`) are never re-rendered. Respelling loanwords (`katetr`, `ka-teter`, `rezek-toskop`, apostrophes) was measured and does **not** help: the outcome depends on sampling, not spelling. If a term still fails after 14 seeds, split a long sentence into two short ones (meaning unchanged): short sentences carry loanwords better.
* **Rule 6.4 (One even tempo):** All narration of a film is held to one articulation rate (syllables per second of actual speech, pauses excluded; `MEDIALAB_TARGET_SYL_RATE`, donolik_sari ≈ 5.75). An off-pace take is time-stretched with pitch-preserving WSOLA (full step, then half step) and kept only if its ASR score does not get worse. Re-rendering with the model `speed` is not used: it changes the sampled tokens. Accuracy beats tempo.
* **Rule 6.5 (On-screen script):** On-screen text follows the job's script. For Cyrillic jobs, convert with `src.uzbek_normalizer.latin_to_cyrillic` (ў қ ғ ҳ, э/е, ъ, кция). TTS always reads the Latin narration.
* **Rule 6.6 (Voice mode):** donolik_sari narrates in zero-shot clone mode (`emotion: "clone"` + `prompt_text`), which copies the speaker's delivery and not only the timbre (instruct mode "calm" does not). Zero-shot ends sentences early; `ZERO_SHOT_TAIL` (" ... Ha.") is appended after sentence-final chunks and cut off again (`cut_sacrificial_tail`). The reference clip is padded with 150 ms lead-in and 450 ms tail silence.
* **Rule 6.7 (Speed, measured):** (a) TTS runs on CPU. Apple-GPU (MPS) was measured 2-8x slower (75-330 s per sentence vs 30-40 s), so `MEDIALAB_TTS_DEVICE` defaults to CPU. (b) Fewer takes: a near-clean take (no lost word, CER <= 3 %, at most one extra pause <= 0.4 s) is accepted after 3 new takes (`MEDIALAB_QC_ACCEPT_AFTER`), and the 7-seed escalation wave runs only when the first wave's best penalty is above 4 (`MEDIALAB_QC_ESCALATE_ABOVE`). (c) Hard words: `python -m src.tts_lexicon check <manifest|storyboard>` before voicing; `data/lexicon/uz_tts_hard_words.json` holds fail rates learned from every QC report (`python -m src.tts_lexicon update`) and rewording tips; `synthesize_with_qc` prints the same warnings. (d) Visual-only changes never re-voice: `prepare_audio_and_timeline(reuse_voiced=True)` reuses a scene's QC'd take when its text is unchanged and does not load the TTS model. (e) Drafts: `MEDIALAB_DRAFT=1` (or `rebuild_visuals.py --draft`) renders a 1080p preview that is never QA'd or published; only the final pass renders 4K.
* **Rule 6.8 (Cloud engines):** ElevenLabs `eleven_v4` and VoiceLab speak Uzbek and share `CloudTTSEngine`'s QC loop (best-of-3, a 0.45-0.9 s breath at each inner sentence end is natural, credit reserve so retries never leave scenes unvoiced). Voice cloning of a real person needs that person's consent. Takes made on a free plan carry no commercial rights: re-voice them on a paid plan before monetizing. Third-party footage needs the owner's permission before publishing.
* **Rule 6.3 (Source STT):** Source-language transcription defaults to Whisper `small` (beam 5, no previous-text conditioning, hallucination/repeat filtering); `tiny`/`base` mis-hear technical terms.

---

## 🎚️ 7. Broadcast Audio & Video Mastering Standards (Max Quality / Zero Loss)
* **Vocal & Background Balance:**
  * Clean instrumental background music is isolated via Meta Demucs (`htdemucs`) with 100% voice removal.
  * Vocal tracks are mastered to international broadcast standard EBU R128 (-14 LUFS).
  * Equalization profile: 75 Hz high-pass filter, 220 Hz warm chest resonance, 3400 Hz vocal presence, and 10500 Hz air sparkle.
  * No harmonic exciter and no short (<50 ms) echo on TTS vocals: they add vocoder buzz and comb-filter (metallic) coloration.
  * Loudness is normalized with **two-pass linear** `loudnorm` (one static gain, -14 LUFS / -1 dBTP); single-pass dynamic loudnorm pumps room tone and music between phrases.
  * **Audio Stream Bitrate:** Maximum **320 kbps Studio AAC (48,000 Hz Stereo)** — acoustically transparent and lossless to human hearing.
* **Maximum Video Quality (Ultra Broadcast Standard):**
  * Target resolution: **`3840x2160` (4K Ultra HD)**.
  * Bitrate: **38,000–40,000 kbps (38–40 Mbps)** encoded via hardware-accelerated Apple Silicon VideoToolbox (`h264_videotoolbox`).
  * 16x higher bitrate than typical YouTube 1080p source streams (2.4 Mbps), eliminating all compression banding, macroblocking, and noise.

---

## 🖼️ 8. Automated Video-Derived Multi-Platform Thumbnails & MP4 Cover Art
* **Rule 8.1 (Autonomous Thumbnail Generation):** Never require manual image sourcing. The system extracts the optimal keyframe directly from the video using intelligent brightness and contrast scoring.
* **Rule 8.2 (Primary Source Hierarchy):** When a user-approved high-resolution source image exists (such as `data/input/thumbnail_maxres.jpg`), it serves as the primary base.
* **Rule 8.3 (MP4 Cover Art Integration):**
  * The master thumbnail must be embedded directly into [`data/output/video.mp4`](file:///Users/shakhzodtojiev/Downloads/Dev/medialab/data/output/video.mp4) as official container cover art (`attached_pic`).
  * Enables instant visual preview in macOS Finder, Windows Explorer, Telegram, iPhone, and Android without playing the file.
* **Rule 8.4 (Multi-Platform Canvas & Remotion Cover Standards):**
  * **YouTube (16:9):** `1920x1080` (1080p) / `3840x2160` (4K UHD) with `ViralThumbnail4K` cover art or 3-line localized headline plates (`thumbnail.py` -> `youtube`).
  * **Instagram Reels / YouTube Shorts (9:16):** `1080x1920` (optional `2160x3840` 4K) vertical canvas with native `ViralThumbnail9x16` stacked cover art and mobile UI safe zones (`bottom >= 168px` HUD offset, `"16%"` captions, `"11%"` right margin).
  * **Instagram Portrait Feed (4:5):** `1080x1350` vertical canvas with native `ViralThumbnail4x5` cover art.
  * **Instagram Square Post (1:1):** `1080x1080` square canvas with native `ViralThumbnail1x1` cover art.
* **Rule 8.5 (Directory Cleanliness):** No `thumbnails/` folder in `data/output/`. Transient social platform packs reside in `data/input/.social_thumbnails/` or system temp storage.

---

## 🚀 9. Neural & Broadcast 4K Super-Resolution Standards (Real-ESRGAN & VideoToolbox)
* **Rule 9.1 (Dual-Track 4K Strategy):**
  * **Track A — Real-Time Broadcast 4K (Apple VideoToolbox + Lanczos):** Renders a 3-minute video to `3840x2160` (4K UHD) in ~85 seconds at 38–40 Mbps with 320 kbps Studio AAC. Intended for fast daily uploads and immediate publishing.
  * **Track B — Deep Neural AI 4K (Tencent ARC Lab Real-ESRGAN):** Frame-by-frame convolutional/transformer super-resolution. Executes in ~2.2 hours on Apple Silicon M2 GPU (~1.7s per 1080p frame) or 3–4 minutes on cloud GPU servers (NVIDIA RTX 4090).
* **Rule 9.2 (YouTube 4K Codec Allocation — VP09 / AV01 vs AVC1):**
  * Videos uploaded to YouTube in 1080p receive YouTube's lowest-quality, heavily compressed `avc1` (H.264) codec, resulting in pixelation and softness.
  * By exporting in `3840x2160` (4K UHD), Medialab forces YouTube to assign its **premium, high-bitrate VP09 / AV01 codec stream** with a `2160p 4K` badge, guaranteeing razor-sharp playback even when downsampled on 1080p screens.
* **Rule 9.3 (YouTube Immutable Video Stream Policy):**
  * YouTube strictly prohibits replacing the video file of an already published video (retaining URL, views, and comments).
  * If a video is published in hardware 4K, any future Real-ESRGAN AI re-render will be an entirely new video upload. Creators should either publish the hardware 4K master immediately or upload as "Unlisted / Scheduled" while awaiting deep AI rendering.
* **Rule 9.4 (Master Thumbnail 4K AI Standard):**
  * `data/output/thumbnail.jpg` is always upscaled to **3840x2160 (4K UHD)** using Real-ESRGAN neural super-resolution and embedded into the master MP4.
* **Rule 9.5 (Cloud GPU Server Offloading):**
  * For tight production deadlines, Real-ESRGAN inference can be offloaded to cloud NVIDIA RTX 4090 / A100 GPU servers (RunPod, Vast.ai), completing 4,700 frames in 3–4 minutes at ~$0.03 per video.

---

## 🔊 10. Animation-Locked SFX Choreography & Audio-Visual Synchronization
* **Rule 10.1 (Post-Quantization Frame Lock — Zero Arbitrary `sfx_offsets`):**
  * Never schedule SFX cues inside TTS synthesis loops using pre-quantization float cursors or hardcoded static `sfx_offsets` lists (`[0.25, 1.4]`, `[0.2, 1.2]`).
  * All sound effects MUST be generated **after** scene boundaries are quantized to exact Remotion frames (`startSec = entry["startFrame"] / fps`, `durSec = entry["durationFrames"] / fps`) via `choreograph_timeline_sfx` ([`src/animation/sfx_choreography.py`](file:///Users/shakhzodtojiev/Downloads/Dev/medialab/src/animation/sfx_choreography.py)).
  * Opening Scene 0 visually starts at `frame = 0` (`startSec = 0.0`); its SFX MUST anchor to `startFrame / fps = 0.0`, never shifted by vocal leading padding.
* **Rule 10.2 (Exact TSX Spring & Progress Curve Parity + Envelope Peak Alignment):**
  * Built-in `STUDIO_SCENE_TYPES` scenes derive cues directly from exact React/Remotion animation timings: frame springs (`delayFrames / fps`), scene progress `p = frame / durationFrames` ramps (`HookScene` heart `0.36`, path `0.48`, Xorazm `0.68`; `NumeralClashScene` `X`-slash `0.42..0.52`, Al-Jabr `0.62`; `RouteMapScene` stops `[0.42, 0.64, 0.78]`; `TuringBinaryScene` `76 / (2.2 * fps)` bit ticks; `ModernAppsScene` Maps/Search/AI `0.08..0.76`; `OutroScene` resolve `0.58`), `StatChartScene` bar completions, and `CodeDemoScene` line typing/output reveals.
  * Envelope-shaped transitions align their **acoustic peak**, not file start, to visual motion: `riser` crests (`+0.677s`) at `t_cut`, `whoosh` peaks (`+0.185s`) at `t_cut + (SLIDE_TRANSITION_FRAMES / 2) / fps` (exact `SLIDE_FRAMES = 12` slide midpoint in [`ViralExplainer.tsx`](file:///Users/shakhzodtojiev/Downloads/Dev/medialab/studio/src/compositions/ViralExplainer.tsx)), and `_jcut_anticipation_spec()` schedules a subtle J-Cut audio pre-roll cue (`page_flip` / `shimmer` / `tick`) ~`0.20s–0.26s` before incoming scene transitions.
* **Rule 10.3 (Stereo Spatial Panning & Intelligibility Headroom):**
  * Horizontal screen placement mirrors stereo `pan` (`-0.55 .. +0.55`, left -> center -> right).
  * Keep rapid repetitive mechanical/typing `tick` cues subtle (`gain <= 0.28`) so Uzbek speech stays crystal clear, never stack identical SFX kinds within `60ms`, and stop tape ticks before transition `riser` swells (`total_duration_sec - 0.14` clip guard).
* **Rule 10.4 (Future Scene Contract, SFX Templates & Mandatory Verification):**
  * Every future scene added to Remotion MUST either register its formula-matched choreographer in `src/animation/sfx_choreography.py` (like `_choreograph_concept` for `concept` scenes) OR declare normalized progress/frame `sfx_events` (`{"p" | "frame" | "offset", "kind", "gain", "pan"}`) validated by `validate_storyboard()`.
  * Procedural and custom WAV sound effects are governed by [`src/animation/sfx.py`](file:///Users/shakhzodtojiev/Downloads/Dev/medialab/src/animation/sfx.py) (14 studio sounds, 48 kHz stereo) and [`src/animation/sfx_templates.py`](file:///Users/shakhzodtojiev/Downloads/Dev/medialab/src/animation/sfx_templates.py) (`collage_studio`, `brand_cinema`, `editorial_minimal`, `cyber_hud`, `documentary_warm`, `viral_punch`, `silent`), paired automatically to designs via `DEFAULT_SFX_BY_DESIGN` with drop-in WAV override support in `templates/sfx/`.
  * Export `sfxCues` metadata in `timeline.json` for auditability and keep [`tests/test_remotion_studio.py`](file:///Users/shakhzodtojiev/Downloads/Dev/medialab/tests/test_remotion_studio.py) and [`tests/test_sfx_templates.py`](file:///Users/shakhzodtojiev/Downloads/Dev/medialab/tests/test_sfx_templates.py) verifying every `STUDIO_SCENE_TYPES` choreography curve, SFX pack asset, and slide-midpoint peak alignment.

---

## 📐 11. Canonical YouTube & Instagram Format Standards
* **Rule 11.1 (Single Source of Truth — `src/platforms.py`):**
  * All platform aliases, pixel dimensions, aspect ratios, Remotion compositions, cover-art stills, bitrates, and EBU R128 `-14 LUFS` audio targets MUST resolve through `resolve_platform()` and `detect_platform_from_dimensions()` in [`src/platforms.py`](file:///Users/shakhzodtojiev/Downloads/Dev/medialab/src/platforms.py).
  * Supported formats: `youtube` (`16:9` -> `ViralExplainer16x9` + `ViralThumbnail4K`), `instagram` / `reels` / `shorts` (`9:16` -> `ViralShorts9x16` + `ViralThumbnail9x16`), `feed` (`4:5` -> `InstagramFeed4x5` + `ViralThumbnail4x5`), and `square` (`1:1` -> `InstagramSquare1x1` + `ViralThumbnail1x1`).
* **Rule 11.2 (Orientation-Matched Cover Embedding):**
  * Never embed a `16:9` widescreen cover inside a vertical `9:16` or portrait `4:5` / square `1:1` export. Both Remotion pipelines (`remotion_bridge.py`, `designs.py`, `video_overlay.py`) and dubbed pipelines (`pipeline.py`) MUST select the matching aspect cover composition/preset automatically.

---

## 🎨 12. Modular Motion Designs, Video Overlays & Semantic Objects
* **Rule 12.1 (Python ↔ TSX Design Registry Parity):**
  * Every UI/UX design template (`tech_neon`, `editorial_gold`, `corporate_clean`, `viral_kinetic`, `apple_keynote`, `emerald_heritage`, `editorial_white`, `brand_story`, `crimson_collage`) MUST stay synchronized across [`studio/src/themes.ts`](file:///Users/shakhzodtojiev/Downloads/Dev/medialab/studio/src/themes.ts), [`src/animation/designs.py`](file:///Users/shakhzodtojiev/Downloads/Dev/medialab/src/animation/designs.py), [`src/animation/primitives.py`](file:///Users/shakhzodtojiev/Downloads/Dev/medialab/src/animation/primitives.py), [`src/animation/toolkit.py`](file:///Users/shakhzodtojiev/Downloads/Dev/medialab/src/animation/toolkit.py), and [`templates/designs/`](file:///Users/shakhzodtojiev/Downloads/Dev/medialab/templates/designs/), verified by [`tests/test_designs.py`](file:///Users/shakhzodtojiev/Downloads/Dev/medialab/tests/test_designs.py).
* **Rule 12.2 (Semantic Visual Objects & Video-to-Motion Overlays):**
  * Spoken concepts analyzed by `TranscriptMotionAnalyzer` in [`src/animation/video_overlay.py`](file:///Users/shakhzodtojiev/Downloads/Dev/medialab/src/animation/video_overlay.py) resolve statistics (`stat_chart`), technical/AI flows (`code_demo`), comparisons (`comparison`), timelines (`timeline`), and the 12 semantic vector objects (`mind`, `idea`, `money`, `growth`, `strategy`, `audience`, `time`, `problem`, `success`, `camera_media`, `security`, `rocket_launch`) registered in [`src/animation/semantic_objects.py`](file:///Users/shakhzodtojiev/Downloads/Dev/medialab/src/animation/semantic_objects.py) -> rendered by [`ConceptScene.tsx`](file:///Users/shakhzodtojiev/Downloads/Dev/medialab/studio/src/scenes/ConceptScene.tsx), [`SemanticObjectSvg.tsx`](file:///Users/shakhzodtojiev/Downloads/Dev/medialab/studio/src/components/SemanticObjectSvg.tsx), and [`VideoOverlayHud.tsx`](file:///Users/shakhzodtojiev/Downloads/Dev/medialab/studio/src/components/VideoOverlayHud.tsx), verified by [`tests/test_semantic_objects.py`](file:///Users/shakhzodtojiev/Downloads/Dev/medialab/tests/test_semantic_objects.py).
* **Rule 12.3 (Clean Working Workspace & Shared TTS Cache):**
  * Keep `data/input/`, `data/jobs/`, and `data/output/` free of stale demo clips, orphan previews, or test scratch files; transient render verification belongs in system temp directories or agent scratch storage. Reusable Navoiy-TTS voice segments cache deterministically under git-ignored `data/cache/tts/` (`_tts_cache_key`) so repeated aspect renders (`16:9` <-> `9:16`) skip re-synthesis and `precache_design_tts()` frees weights before Remotion launches.
* **Rule 12.4 (B-Roll, Smart Track & Pro Video/Audio Editing Contract):**
  * Remotion storyboards (`add_broll`, `broll_video` on any scene with `fullscreen`/`pip`/`split`, or auto-matched via `overlay --broll-dir`) MUST stage B-Roll assets ephemerally in `studio/public/videos/` and remove them in `finally:`. `<OffthreadVideo>` layers apply subtle Ken Burns drift, and each theme sets an explicit `transitionStyle` (`slide`, `whip`, `fade`, `fade_blur`, `zoom_punch`, `cut`).
  * Direct NLE operations (`VideoEditor` / `VideoEngine.insert_broll`, `remove_silences`, `concat_clips`, `color_grade`, `change_speed`, `reframe(..., smart_track=...)`, `AudioEngine.enhance_voice`, `fade_audio`) preserve EBU R128 broadcast audio quality (`-14 LUFS`, 48kHz stereo) and Apple Silicon hardware encoding (`h264_videotoolbox` with `libx264` fallback). Opt-in `--captions` MUST default to `False` (`Rule 4`).

---

## 🧱 13. Zero Foreign-Text Leak: 100% Frame Mask Coverage (Localized Slides)
* **Rule 13.1 (Masks cover the whole animation, not one keyframe):** Mask boxes for localized slide text MUST be sized from every source frame of the slide window, including elastic zoom/bounce overshoot frames (typically the first/last ~0.1–0.3s of a slide, where text can scale to ~110% and reach the frame edges). A short overshoot that would force a permanent mask over a diagram uses a `timed_mask_boxes` entry active only for those frames.
* **Rule 13.2 (Pre-render source gate):** Before rendering, `audit_source_mask_coverage()` in [`src/visual_qa.py`](file:///Users/shakhzodtojiev/Downloads/Dev/medialab/src/visual_qa.py) scans 100% of source frames full-frame. Any non-white pixel outside masks, the top logo band and visually verified diagram `ignore_boxes` aborts the render.
* **Rule 13.3 (Diagram zones are not blind spots):** Diagram `ignore_boxes` never hide source text. Each spec sets `text_colors` (the original text palette); text-colored pixels within 60px of a mask edge are flagged even inside ignore boxes. Only diagram parts visually verified as non-text may be listed in `ink_exempt_boxes`.
* **Rule 13.4 (Render → QA → publish):** Masters render to `*.qa_pending.mp4` and pass `audit_overlay_video_all_frames(border_px=None)` (every frame, full frame, plus flicker) before being moved to the final path. On failure the file becomes `*.REJECTED.mp4`, any previous master becomes `*.STALE.mp4`, and nothing unverified sits at the final path. After editing masks, always re-render; never ship a master older than its render script.
* **Rule 13.5 (The published master is audited too):** The final deliverable (`data/output/video.mp4`, visuals + Uzbek audio + cover art) is rebuilt from the QA-passed visual track by the job's `build_master()` in the same run, then re-audited on 100% of frames before it replaces the old file. A master whose timestamp predates its visual track is stale and must never be watched or shipped.
