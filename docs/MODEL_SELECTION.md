# Model Selection (Model-Agnostic Architecture)

medialab does not hard-wire any model. There are two kinds of choices:

1. **The TTS engine** (navoiy / elevenlabs / voicelab / your own) plus its voice and model: sections below.
2. **Every other model slot** (speech-to-text, word aligner, Uzbek ASR judge, stem separator,
   upscaler, inpainter): see [Other model slots](#other-model-slots).

medialab does not depend on one speech model. Every pipeline asks the **TTS registry**
(`src/voice/tts/registry.py`) for "the selected engine". The engine can be changed at any time without
touching code: for one command, for one dubbing job, or as the default.

| Engine | Kind | Voice | Cost | Needs |
|---|---|---|---|---|
| `navoiy` (default) | local, offline | clones a speaker profile's reference WAV (`medialab voices`) | free, 8-13 s per take on the Apple GPU, about 20 s on the processor | `pretrained_models/navoiy-tts` + `CosyVoice2-0.5B` (`scripts/download_models.py`) |
| `elevenlabs` | cloud | catalogue voice (`eleven_v4` speaks Uzbek) | 1 credit per character | `elevenlabs` CLI signed in (`elevenlabs auth login`) |
| `voicelab` | cloud | catalogue voice (`lison-v2`, Uzbek-first) | 1.5 credits per character (`lison`: 1.0) | `VOICELAB_API_KEY` in `.env` |

Every engine is judged by the same Uzbek quality loop: Uzbek-ASR CER,
missing words, gaps, unnatural pauses, slot overflow, one even tempo, and a `.qc.json` report per take.

**DocFilm and Shorts do not follow the default.** They ask the registry for `elevenlabs` (a film may say
`"engine": "voicelab"`) with the voice of the video's project: Farruh for the clinic's two projects, the `voice` named in
the spec for the others. One take per line, in `data/jobs/<job>/audio/<engine>_<voice>/`. The selected default engine
applies to dubbing and the media tools. Ask the owner before voicing; do not change the default on your own.

## Choosing a model

```bash
./medialab models                      # list engines, show the active one
./medialab models use elevenlabs --voice farruh         # make it the default (data/config/models.json)
./medialab models use voicelab --voice amir --model lison-v2
./medialab models use navoiy           # back to the local model
./medialab models voices elevenlabs    # voice aliases of an engine
./medialab models voices voicelab --remote               # + live VoiceLab Uzbek catalogue
./medialab models add-voice elevenlabs mynarrator <voice_id>
./medialab models test --engine elevenlabs --voice farruh --text "Salom!"
```

For a single run, with **any** command, before or after the subcommand:

```bash
./medialab run data/jobs/<job>/manifest.json --tts-engine voicelab --tts-voice amir --tts-model lison
./medialab audio synthesize "Salom" --tts-engine navoiy
```

Per dubbing job (`manifest.json`):

```json
{ "name": "my_video", "tts_engine": "elevenlabs", "tts_voice": "farruh", "speech_segments": [ ... ] }
```

Per speaker profile (`data/voices/voices.json`), a speaker can name its voice on cloud engines:

```json
"donolik_sari": { ..., "voices": { "elevenlabs": "<cloned voice id>" } }
```

Python:

```python
from src.voice.tts import create_tts_engine
eng = create_tts_engine()                                  # the selected engine
eng = create_tts_engine("voicelab", voice="amir")
eng.synthesize_with_qc(text, speaker_wav, "out.wav")       # same call for every engine
AudioEngine.synthesize("Salom", engine="voicelab", voice="amir")
```

## Precedence

| What | Order (first set wins) |
|---|---|
| Engine | explicit argument → `--tts-engine` / `MEDIALAB_TTS_ENGINE` → manifest `tts_engine` → `data/config/models.json` `tts.engine` → `navoiy` |
| Voice (cloud) | explicit argument → `--tts-voice` / `MEDIALAB_TTS_VOICE` → manifest `tts_voice` → speaker profile `voices[engine]` → `engines.<engine>.voice` |
| Model id | explicit argument → `--tts-model` / `MEDIALAB_TTS_MODEL` → `engines.<engine>.model` |

A voice may be an alias from `engines.<engine>.voices` or a raw provider voice id.
`data/config/models.json` stores only what you changed; built-in defaults live in
`src/core/model_settings.py`. API keys never go there (`.env` / Keychain only).

## Takes never mix between models

* Takes are stored per engine and voice: `audio/navoiy/` for Navoiy (legacy layout),
  `audio/tts_<engine>_<voice>/` for others. Switching models never overwrites another model's takes,
  and switching back reuses them.
* A take is reused only if its `.qc.json` says the same **text**, **engine** and **voice** made it
  (`src.voice.tts.base.take_matches`). Visual-only rebuilds therefore cost no credits and load no model.
* Re-rendering a finished film with a different **renderer** (Remotion MedKit) uses no TTS at all: the narration
  is stream-copied from the finished video (`./medialab remotion export … --audio <video>`), so no model is called
  and no credits are spent.

## Credits (cloud engines)

`char_budget` caps the credits one run may spend. Before each segment a **reserve** is computed
(credits for first takes of the remaining segments): retries never eat it, so a run never ends with
unvoiced scenes. Set per engine in `models.json`, e.g. `"engines": {"elevenlabs": {"char_budget": 12000}}`.

## Navoiy checkpoints

The local engine can load another fine-tuned checkpoint (and base model / emotion table):

```bash
./medialab models use navoiy --model pretrained_models/navoiy-tts/my_finetune.pt   # persist
./medialab run manifest.json --tts-engine navoiy --tts-model /abs/path/other.pt  # one run
```

or in `models.json`: `"engines": {"navoiy": {"checkpoint": "...pt", "base_model": "pretrained_models/CosyVoice2-0.5B", "emotions": "navoiy-tts/emotions_40h.json"}}`.
A non-stock checkpoint keeps its takes in `audio/navoiy_<checkpoint>/` (label `navoiy:<checkpoint>`),
so it never reuses takes made by the stock `emotion_600h_joint.pt`. Values that are not `.pt`/`.pth`
(e.g. a cloud model id left in `MEDIALAB_TTS_MODEL`) are ignored by Navoiy.

## Other model slots

| Slot | Default | Used by | Examples |
|---|---|---|---|
| `transcriber` | `small` | source-language STT (`transcribe`, `init`, `run`) | tiny, base, medium, large-v3 |
| `speaker_transcriber` | `tiny` | auto `prompt_text` for new voice samples | base, small |
| `aligner` | `base` | word timestamps + foreign-script leak check of TTS takes | tiny, small |
| `uzbek_asr` | `auto` | Uzbek intelligibility judge of every TTS take | HF Whisper id or local dir |
| `separator` | `htdemucs` | vocal / music stems (Demucs) | htdemucs_ft, mdx_extra |
| `upscaler` | `realesr-animevideov3` | Real-ESRGAN 4K video/image upscaling | realesrgan-x4plus |
| `inpaint` | `JosephCatrambone/big-lama-torchscript:lama.pt` | watermark/text removal | HF `repo:file` or local `.pt` |

```bash
./medialab models slots                         # current model of every slot
./medialab models set transcriber medium        # persist (models.json "models": {...})
./medialab models reset transcriber             # back to default
./medialab run manifest.json --use-model separator=htdemucs_ft --use-model aligner=small   # one run
MEDIALAB_MODEL_UPSCALER=realesrgan-x4plus ./medialab video upscale-ai ...                     # env
```

Precedence: explicit argument (e.g. `--model` of a subcommand) → `--use-model` / `MEDIALAB_MODEL_<SLOT>`
→ `models.json` `models.<slot>` → default. In code: `from src.core.model_settings import model_for`.
`uzbek_asr` must stay an Uzbek-trained model: vanilla Whisper cannot judge Uzbek.

## Adding a new engine

1. Cloud provider: subclass `CloudTTSEngine` (`src/voice/tts/base.py`) and implement only
   `_render(text, output_path, *, attempt, seed, previous_text, next_text, speed)` (write a WAV).
   The QC loop, tempo, budget, reports, word timings and `generate_all_segments` are inherited.
   Local model: implement the `TTSBackend` contract (`synthesize`, `synthesize_with_qc`,
   `generate_all_segments`) and set `name` / `kind`.
2. Register it:

```python
from src.voice.tts.registry import EngineSpec, register_engine
register_engine(EngineSpec(name="myvoice", kind="cloud", description="...",
                           factory=lambda voice_id, model_id, **kw: MyEngine(voice_id, model_id, **kw)))
```

3. Add its defaults to `DEFAULT_SETTINGS["engines"]` in `src/core/model_settings.py` (model, voice, voice aliases).
4. It is now selectable everywhere: `--tts-engine myvoice`, `models use myvoice`, `"tts_engine": "myvoice"`.
