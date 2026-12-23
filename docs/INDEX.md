# medialab documentation

Start with the [README](../README.md): the four projects, what medialab makes, where everything lives. Every document is
in English; only what the audience sees or hears (titles, on-screen text, narration, descriptions) is Uzbek.

| Document | What it covers |
| :--- | :--- |
| [DEVELOPER_MANUAL.md](DEVELOPER_MANUAL.md) | The main manual for developers and AI agents: codebase map, rules, workflows (DocFilm, Shorts, MedKit, dubbing, references), quality checks |
| [ARCHITECTURE.md](ARCHITECTURE.md) | Layers, the dubbing pipeline stages, inpainting maths, the Remotion picture side, Remotion Lambda |
| [CLI_AND_WORKFLOWS.md](CLI_AND_WORKFLOWS.md) | Every `./medialab` command and step-by-step production recipes |
| [API_REFERENCE.md](API_REFERENCE.md) | Python modules and the SDK (`from src import sdk as ml`), the viral template spec |
| [DUBBING.md](DUBBING.md) | Dubbing jobs: translate a video in three steps, manifest schema, voice profiles |
| [TTS_AND_VOICE_CLONING.md](TTS_AND_VOICE_CLONING.md) | Speech synthesis: ElevenLabs for the clinic, local Navoiy-TTS (CosyVoice2) voices, Uzbek QC |
| [MODEL_SELECTION.md](MODEL_SELECTION.md) | Choosing the TTS engine, voice and every other model slot |
| [UZBEK_TTS_MODELS_BENCHMARK.md](UZBEK_TTS_MODELS_BENCHMARK.md) | Benchmark of Uzbek TTS models |
| [INSTALLATION_AND_HARDWARE.md](INSTALLATION_AND_HARDWARE.md) | Installing on Apple Silicon or Linux/CUDA; Remotion, ElevenLabs, Claude Code skills, optional AWS |
| [TROUBLESHOOTING_AND_FAQ.md](TROUBLESHOOTING_AND_FAQ.md) | Common errors and their fixes |
| [CI_CD.md](CI_CD.md) | The GitHub Actions checks, reproducing failures, why there is no automatic deploy |
| [research/short-form-trends-2026.md](research/short-form-trends-2026.md) | Short-form video research (hooks, captions, transitions, sound, clinic rules) with the prioritised list; notes per topic in `research/short-form-trends-2026/` |
| [superpowers/specs/](superpowers/specs/) | Design records of past decisions (four projects) |

Next to the code:

| Document | What it covers |
| :--- | :--- |
| [studio/src/viral/TEMPLATES.md](../studio/src/viral/TEMPLATES.md) | The 7 viral templates, the Keynote look, motion, sounds, captions; how to make and publish a Short |
| [studio/src/docfilm/CATALOG.md](../studio/src/docfilm/CATALOG.md) | DocFilm shot kinds and their parameters |
| [projects/README.md](../projects/README.md) | The four projects: script, clinic branding, titles, where finished videos go |
| [templates/README.md](../templates/README.md) | Every style by its unique name, with its sample |
| [references/README.md](../references/README.md) | Style references folder |
| [.claude/skills/medialab-video/SKILL.md](../.claude/skills/medialab-video/SKILL.md) | Claude Code skill: how to make or change any video here |
| [.claude/skills/docfilm/SKILL.md](../.claude/skills/docfilm/SKILL.md) | Claude Code skill: a new DocFilm |
