# 📜 Project Rules & Standards: Professional Uzbek AI Video Dubbing

> **MANDATORY INVARIANTS FOR ALL AGENTS AND DEVELOPERS IN THIS REPOSITORY.**
> These rules have been formulated based on strict user requirements and project invariants. Compliance across all present and future development tasks is absolute and mandatory with zero exceptions.

---

## 🚫 1. Strict Prohibition of `edge-tts` (Zero Cloud Fallback)
* **Rule:** The usage of `edge-tts` (Microsoft Edge TTS / Azure online cloud speech services) is **strictly prohibited**.
* **Rationale:** Cloud and synthetic voices lack authentic human emotional depth, exhibit robotic pacing, and violate the project's requirement for a 100% offline, privacy-safe, and self-hosted neural architecture.
* **Solution:** Speech synthesis and voice cloning must exclusively use the local **Navoiy-TTS (CosyVoice2 0.5B + Aisha Group 600h studio `emotion_600h_joint.pt`)** neural network along with registered human voice profiles (`donolik_sari`, `najot_nur`, `nurli_media`).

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
  1. `data/output/video_uzbek_full.mp4` — The complete professional Uzbek master video (with embedded 4K cover art).
  2. `data/output/thumbnail.jpg` — The standalone Ultra HD master cover art image.
* **Strict Prohibition:** No intermediate folders (such as `thumbnails/`), temporary clips, or stray files may exist in `data/output/`. All workflows must automatically prune transient artifacts upon completion.

---

## 🔍 6. Automated Whisper Quality Control Loop
* **Rule:** Every synthesized speech segment must pass an automated speech-to-text audit using OpenAI Whisper before final audio mastering.
* **Evaluation Criteria:**
  * Whisper transcription must match authentic Uzbek phonetic syntax.
  * Zero foreign language leaks (English, Chinese, Arabic, Urdu, Hebrew characters) are permitted.
  * Any detected anomaly triggers automatic re-synthesis using alternate seeds or adjusted phonetic orthography.

---

## 🎚️ 7. Broadcast Audio & Video Mastering Standards (Max Quality / Zero Loss)
* **Vocal & Background Balance:**
  * Clean instrumental background music is isolated via Meta Demucs (`htdemucs`) with 100% voice removal.
  * Vocal tracks are mastered to international broadcast standard EBU R128 (-14 LUFS).
  * Equalization profile: 75 Hz high-pass filter, 220 Hz warm chest resonance, 3400 Hz vocal presence, and 10500 Hz air sparkle.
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
  * The master thumbnail must be embedded directly into [`data/output/video_uzbek_full.mp4`](file:///Users/shakhzodtojiev/Downloads/Dev/medialab/data/output/video_uzbek_full.mp4) as official container cover art (`attached_pic`).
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
