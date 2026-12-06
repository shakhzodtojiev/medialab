# 📚 Medialab Documentation Index

Welcome to the comprehensive technical documentation for **Medialab Super App**.

All documents are interlinked and kept up to date:

| Document | Description | Focus Area |
| :--- | :--- | :--- |
| **[`DEVELOPER_MANUAL.md`](file:///Users/shakhzodtojiev/Downloads/Dev/medialab/docs/DEVELOPER_MANUAL.md)** | ⭐ **Master Developer & AI Agent Manual (Qomusiy Qo'llanma)** | Complete single source of truth for architecture, invariants, motion designs, SFX packs, semantic objects, Remotion MedKit, 4K Super-Resolution, and troubleshooting. |
| **[`ARCHITECTURE.md`](file:///Users/shakhzodtojiev/Downloads/Dev/medialab/docs/ARCHITECTURE.md)** | **System Architecture & Technical Design** | Super App architecture, pipeline flowcharts, Big-LaMa 1:1 inpainting math, Remotion Motion Studio / Overlay stages, MedKit renderer and Remotion Lambda. |
| **[`API_REFERENCE.md`](file:///Users/shakhzodtojiev/Downloads/Dev/medialab/docs/API_REFERENCE.md)** | **Complete API & SDK Reference** | Full technical reference for Python modules (`platforms`, `animation`, `video_overlay`, `semantic_objects`, `sfx_templates`, `remotion_medkit`) and SDK (`import medialab as ml`). |
| **[`CLI_AND_WORKFLOWS.md`](file:///Users/shakhzodtojiev/Downloads/Dev/medialab/docs/CLI_AND_WORKFLOWS.md)** | **CLI Reference & Production Recipes** | Step-by-step guides for `./medialab` (`formats`, `designs`, `overlay`, `sfx`, `concepts`, `models`, `remotion`), domain groups, 4K upscaling, and 22 recipes (21: motion toolkit, 22: MedKit + Lambda). |
| **[`UZBEK_DUBBING_STANDARDS_AND_RULES.md`](file:///Users/shakhzodtojiev/Downloads/Dev/medialab/docs/UZBEK_DUBBING_STANDARDS_AND_RULES.md)** | **Uzbek Dubbing Standards & Phonetics** | Mandatory rules: `edge-tts` ban, phonetic subword tuning (`al geb ra`), ADR scene lock, Whisper QC. |
| **[`TTS_AND_VOICE_CLONING.md`](file:///Users/shakhzodtojiev/Downloads/Dev/medialab/docs/TTS_AND_VOICE_CLONING.md)** | **TTS & Voice Synthesis Architecture** | In-depth analysis of CosyVoice2 0.5B, Aisha Group 600h Navoiy-TTS weights, and voice cloning. |
| **[`MODEL_SELECTION.md`](file:///Users/shakhzodtojiev/Downloads/Dev/medialab/docs/MODEL_SELECTION.md)** | **Model Selection (Model-Agnostic)** | Pick the TTS engine (navoiy / elevenlabs / voicelab / new) and every other model slot (STT, aligner, Uzbek ASR, separator, upscaler, inpaint) at any time. |
| **[`UZBEK_TTS_MODELS_BENCHMARK.md`](file:///Users/shakhzodtojiev/Downloads/Dev/medialab/docs/UZBEK_TTS_MODELS_BENCHMARK.md)** | **Ecosystem Benchmark of Uzbek TTS Models** | Empirical benchmark comparing Navoiy-TTS, Sayro-TTS 1.7B, Silero v4/v5, Meta MMS, and Piper. |
| **[`INSTALLATION_AND_HARDWARE.md`](file:///Users/shakhzodtojiev/Downloads/Dev/medialab/docs/INSTALLATION_AND_HARDWARE.md)** | **Hardware Deployment & Installation** | Apple Silicon (M1/M2/M3/M4 MPS) and Linux/NVIDIA CUDA hardware setup and dependencies; Remotion studio, Claude Code skills/MCP and optional AWS (Remotion Lambda) setup. |
| **[`TROUBLESHOOTING_AND_FAQ.md`](file:///Users/shakhzodtojiev/Downloads/Dev/medialab/docs/TROUBLESHOOTING_AND_FAQ.md)** | **Troubleshooting & FAQ** | Resolutions for common runtime errors (TorchCodec, MPS out-of-memory, phonetic drifts, audio drift) and Remotion/MedKit/Lambda issues. |
| **[`PROJECT_RULES.md`](file:///Users/shakhzodtojiev/Downloads/Dev/medialab/PROJECT_RULES.md)** | **Mandatory Project Rules** | Rule 0 (picture, motion and covers = Remotion only; Python = voice, timing, mix, QA), Rules 1-14: TTS engines, Uzbek QC, output integrity, 100 % frame QA, and §14 Remotion MedKit (original narration, templates per scene type, motion identity, QA gate, Lambda privacy). |
| **[`.claude/skills/medialab-video/SKILL.md`](file:///Users/shakhzodtojiev/Downloads/Dev/medialab/.claude/skills/medialab-video/SKILL.md)** | **Claude Code skill for video work** | Renderer choice, MedKit fast path, Remotion rules, Lottie/creator-mcp, pre-delivery QA. |
