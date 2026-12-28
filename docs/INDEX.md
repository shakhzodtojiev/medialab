# medialab documentation

The owner's rules come before everything: [RULES.md](../RULES.md) for all projects, and each project's own
`projects/<project>/RULES.md` ([list](../projects/README.md#rules)). Then the [README](../README.md): the four projects, what medialab makes, where everything lives. Every document is
in English; only what the audience sees or hears (titles, on-screen text, narration, descriptions) is Uzbek.

| Document | What it covers |
| :--- | :--- |
| [DEVELOPER_MANUAL.md](DEVELOPER_MANUAL.md) | The main manual for developers and AI agents: codebase map, rules, workflows (long videos and Shorts, styles and templates, MedKit, dubbing, references), quality checks |
| [ARCHITECTURE.md](ARCHITECTURE.md) | Layers, the dubbing pipeline stages, inpainting maths, the Remotion picture side, Remotion Lambda |
| [CLI_AND_WORKFLOWS.md](CLI_AND_WORKFLOWS.md) | Every `./medialab` command and step-by-step production recipes |
| [API_REFERENCE.md](API_REFERENCE.md) | Python modules and the SDK (`from src import sdk as ml`), the DocFilm pipeline |
| [DUBBING.md](DUBBING.md) | Dubbing jobs: translate a video in three steps, manifest schema, voice profiles |
| [TTS_AND_VOICE_CLONING.md](TTS_AND_VOICE_CLONING.md) | Speech synthesis: ElevenLabs for the clinic, local Navoiy-TTS (CosyVoice2) voices, Uzbek QC |
| [MODEL_SELECTION.md](MODEL_SELECTION.md) | Choosing the TTS engine, voice and every other model slot |
| [UZBEK_TTS_MODELS_BENCHMARK.md](UZBEK_TTS_MODELS_BENCHMARK.md) | Benchmark of Uzbek TTS models |
| [SKILLS.md](SKILLS.md) | The Claude Code skills: what each is for, at which step and where it is used, sources, adding one |
| [INSTALLATION_AND_HARDWARE.md](INSTALLATION_AND_HARDWARE.md) | The computer in use (hardware, versions, settings, measured speed); installing on Apple Silicon or Linux/CUDA; Remotion, ElevenLabs, Claude Code skills, optional AWS |
| [TROUBLESHOOTING_AND_FAQ.md](TROUBLESHOOTING_AND_FAQ.md) | Common errors and their fixes |
| [CI_CD.md](CI_CD.md) | The GitHub Actions checks, reproducing failures, why there is no automatic deploy |
| [research/short-form-trends-2026.md](research/short-form-trends-2026.md) | Short-form video research (hooks, captions, transitions, sound, clinic rules) with the prioritised list; notes per topic in `research/short-form-trends-2026/` |
| [superpowers/specs/](superpowers/specs/) | Design records of past decisions (four projects) |

Next to the code:

| Document | What it covers |
| :--- | :--- |
| [studio/src/docfilm/SCENES.md](../studio/src/docfilm/SCENES.md) | Every scene, illustration, icon and map a video can use, in both formats |
| [studio/src/docfilm/CATALOG.md](../studio/src/docfilm/CATALOG.md) | The kit's objects and their parameters; the shot and top-level fields of a spec |
| [projects/README.md](../projects/README.md) | The four projects: script, clinic branding, titles, where finished videos go |
| [templates/README.md](../templates/README.md) | Every style by its unique name, as a long video and as a Short |
| [references/README.md](../references/README.md) | Style references folder |
| [TODO.md](../TODO.md) | Hand-off between the cloud session and the Mac: who does what, what is open, what is done |
| [.claude/skills/medialab-video/SKILL.md](../.claude/skills/medialab-video/SKILL.md) | Claude Code skill: how to make or change any video here |
| [.claude/skills/docfilm/SKILL.md](../.claude/skills/docfilm/SKILL.md) | Claude Code skill: a new DocFilm |
