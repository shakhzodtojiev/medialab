# 📚 Medialab Documentation Index

Welcome to the comprehensive technical documentation for **Medialab Super App**.

All documents are interlinked and kept up to date:

| Document | Description | Focus Area |
| :--- | :--- | :--- |
| **[`DEVELOPER_MANUAL.md`](file:///Users/shakhzodtojiev/Downloads/Dev/medialab/docs/DEVELOPER_MANUAL.md)** | ⭐ **Master Developer & AI Agent Manual (Qomusiy Qo'llanma)** | Codebase map, invariants, CLI and SDK, viral templates, DocFilm, Remotion MedKit, 4K Super-Resolution, and troubleshooting. |
| **[`ARCHITECTURE.md`](file:///Users/shakhzodtojiev/Downloads/Dev/medialab/docs/ARCHITECTURE.md)** | **System Architecture & Technical Design** | Layered architecture, dubbing pipeline stages, Big-LaMa 1:1 inpainting math, Remotion picture side (viral templates, DocFilm, MedKit) and Remotion Lambda. |
| **[`API_REFERENCE.md`](file:///Users/shakhzodtojiev/Downloads/Dev/medialab/docs/API_REFERENCE.md)** | **Complete API & SDK Reference** | Python modules (`core`, `voice`, `audio`, `films`, `media`, `dubbing`), viral template TS API, and SDK (`from src import sdk as ml`). |
| **[`CLI_AND_WORKFLOWS.md`](file:///Users/shakhzodtojiev/Downloads/Dev/medialab/docs/CLI_AND_WORKFLOWS.md)** | **CLI Reference & Production Recipes** | Step-by-step guides for `./medialab`, domain groups, 4K upscaling, and 20 recipes (15: viral templates, 16: DocFilm, 19: motion toolkit, 20: MedKit + Lambda). |
| **[`DUBBING.md`](DUBBING.md)** | **Dubbing Jobs** | Translate any video in 3 steps, manifest schema, voice profiles. |
| **[`studio/src/viral/TEMPLATES.md`](../studio/src/viral/TEMPLATES.md)** | **10 Viral Templates** | Styles, beats, sound and FX per template, render commands. |
| **[`TTS_AND_VOICE_CLONING.md`](file:///Users/shakhzodtojiev/Downloads/Dev/medialab/docs/TTS_AND_VOICE_CLONING.md)** | **TTS & Voice Synthesis Architecture** | In-depth analysis of CosyVoice2 0.5B, Aisha Group 600h Navoiy-TTS weights, and voice cloning. |
| **[`MODEL_SELECTION.md`](file:///Users/shakhzodtojiev/Downloads/Dev/medialab/docs/MODEL_SELECTION.md)** | **Model Selection (Model-Agnostic)** | Pick the TTS engine (navoiy / elevenlabs / voicelab / new) and every other model slot (STT, aligner, Uzbek ASR, separator, upscaler, inpaint) at any time. |
| **[`UZBEK_TTS_MODELS_BENCHMARK.md`](file:///Users/shakhzodtojiev/Downloads/Dev/medialab/docs/UZBEK_TTS_MODELS_BENCHMARK.md)** | **Ecosystem Benchmark of Uzbek TTS Models** | Empirical benchmark comparing Navoiy-TTS, Sayro-TTS 1.7B, Silero v4/v5, Meta MMS, and Piper. |
| **[`INSTALLATION_AND_HARDWARE.md`](file:///Users/shakhzodtojiev/Downloads/Dev/medialab/docs/INSTALLATION_AND_HARDWARE.md)** | **Hardware Deployment & Installation** | Apple Silicon (M1/M2/M3/M4 MPS) and Linux/NVIDIA CUDA hardware setup and dependencies; Remotion studio, Claude Code skills/MCP and optional AWS (Remotion Lambda) setup. |
| **[`TROUBLESHOOTING_AND_FAQ.md`](file:///Users/shakhzodtojiev/Downloads/Dev/medialab/docs/TROUBLESHOOTING_AND_FAQ.md)** | **Troubleshooting & FAQ** | Resolutions for common runtime errors (TorchCodec, MPS out-of-memory, phonetic drifts, audio drift) and Remotion/MedKit/Lambda issues. |
| **[`CI_CD.md`](file:///Users/shakhzodtojiev/Downloads/Dev/medialab/docs/CI_CD.md)** | **CI/CD: Continuous Integration & Delivery** | GitHub Actions workflow (`studio-typecheck`, `python-tests`), what CI runs and skips, reading and reproducing failures, common fixes, changing the pipeline, why there is no CD and what a safe future Lambda-site deploy would need, security of the public repo. |
| **[`.claude/skills/medialab-video/SKILL.md`](file:///Users/shakhzodtojiev/Downloads/Dev/medialab/.claude/skills/medialab-video/SKILL.md)** | **Claude Code skill for video work** | Renderer choice, MedKit fast path, Remotion rules, Lottie/creator-mcp, pre-delivery QA. |
