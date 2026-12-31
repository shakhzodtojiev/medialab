# Speech synthesis and voice cloning

How medialab makes speech: which engine is used for which video, why CosyVoice is in the repository, how the local
Navoiy-TTS clones work, how text is normalized and how the voice is mastered.

## Which voice is used where

| Video | Engine and voice | Why |
|---|---|---|
| The clinic's projects (`yangizamonurologiya`, `prostataadenomasi`): DocFilm, Shorts, clinic end card | ElevenLabs `eleven_v4`, voice Farruh (`9TwIsobDB8LwfbmaVTlt`); a film may use the same speaker on VoiceLab (`"engine": "voicelab"`) when the ElevenLabs credits run out, and one line may name its own `engine` and `voice` (credits about to expire are used up first) | The owner's rule: the clinic has one voice. Captions are timed by ElevenLabs forced alignment. Voiced last, after the silent cut is approved. |
| The other projects (`shakhzodtojiev`, `tizimmuhandisi`): DocFilm, Shorts | The `voice` the spec names; voicing stops without one | Farruh is the clinic's voice. |
| Dubbing foreign videos | Navoiy-TTS clone (`donolik_sari` by default) or any engine chosen with `models` | Free and offline; each job can pick its engine. |

Ask which engine and voice before voicing a video; the default is not changed without the owner. The four local
voices copy real people's voices from YouTube clips the owner picked, so they are not used in published clinic
videos without consent. Each voice folder holds a listening pair, `sample_original.wav` (the real speaker) and
`sample_clone.wav` (the clone), for the owner to judge by ear.

> [!CAUTION]
> **Strict Prohibition of Edge-TTS:**
> `edge-tts` is not supported. Allowed engines are the local Navoiy-TTS (human speaker profiles) and the cloud engines ElevenLabs `eleven_v4` and VoiceLab `lison-v2`, all gated by the same Uzbek-ASR QC.

> [!TIP]
> **Choosing the engine:** speech synthesis is model-agnostic. Pick the engine, voice and model at any time with `./medialab models use <engine> [--voice ...]`, per run with `--tts-engine/--tts-voice/--tts-model`, or per project with `"tts_engine"` / `"tts_voice"`. Full guide: **[`docs/MODEL_SELECTION.md`](../docs/MODEL_SELECTION.md)**. This document details the local Navoiy engine.

> [!NOTE]
> For an exhaustive, ecosystem-wide research benchmark covering all available offline Uzbek TTS models (*Navoiy-TTS, Sayro-TTS 1.7B, Silero TTS v4/v5, Meta MMS, and Piper*), see the dedicated report: **[`docs/UZBEK_TTS_MODELS_BENCHMARK.md`](../docs/UZBEK_TTS_MODELS_BENCHMARK.md)**.

---

## 1. Why Do We Need CosyVoice?

### The Core Reason: Foundation Runtime for Navoiy-TTS
**CosyVoice is not a standalone app in this repo; it is the underlying neural engine required to run the Uzbek Navoiy-TTS model.**

The Aisha Group trained their 600-hour Uzbek text-to-speech checkpoint (`emotion_600h_joint.pt`) specifically as fine-tuned weights for Alibaba’s **CosyVoice2-0.5B** generative architecture. Navoiy-TTS does not include its own standalone neural network code or vocoder—it only provides the fine-tuned LLM weights. 

To execute Navoiy-TTS, the pipeline requires CosyVoice’s four neural subsystems:
1. **Qwen LLM Backbone:** Predicts discrete quantized acoustic tokens from text and emotion prompts.
2. **Conditional Flow Matching (CFM, `flow.pt`):** A continuous normalizing flow decoder that diffuses Gaussian noise into 80-channel mel-spectrogram frames conditioned on the speech tokens and speaker embedding.
3. **HiFT Neural Vocoder (`hift.pt`):** A multi-band neural vocoder converting mel-spectrograms into 24 kHz high-fidelity audio waveforms.
4. **CampPlus ONNX (`campplus.onnx`):** Extracts 192-dimensional speaker timbre embeddings from reference audio clips (`reference.wav`) to perform zero-shot voice cloning.

```mermaid
flowchart TD
    subgraph Upstream_CosyVoice["CosyVoice2 Runtime Components"]
        Camp["campplus.onnx<br/>(Speaker Timbre Embedding)"]
        Tokenizer["speech_tokenizer_v2.onnx<br/>(Acoustic Quantizer)"]
        Flow["flow.pt<br/>(Flow Matching Mel Diffusion)"]
        HiFT["hift.pt<br/>(24kHz Neural Vocoder)"]
    end

    subgraph Navoiy_Checkpoint["Aisha Group Uzbek Weights"]
        Weights["emotion_600h_joint.pt<br/>(600h Uzbek Studio LLM)"]
        Norm["UzbekNormalizer<br/>(Linguistic Normalization)"]
    end

    Text["Uzbek Script"] --> Norm
    RefAudio["Reference Speaker WAV"] --> Camp
    RefAudio --> Tokenizer
    Norm --> Weights
    Camp --> Weights
    Weights --> Flow
    Camp --> Flow
    Flow --> HiFT
    HiFT --> OutWav["Synthesized Uzbek Voice"]
```

Without the `CosyVoice/` runtime repository and base model assets (`pretrained_models/CosyVoice2-0.5B/`), **Navoiy-TTS cannot be loaded or executed.** How to get both: [INSTALLATION_AND_HARDWARE.md, §4.3](INSTALLATION_AND_HARDWARE.md#43-download-model-weights-only-if-using-navoiy-tts).

---

## 2. Navoiy-TTS Engine Architecture

The local engine `navoiy` is **CosyVoice2 / Navoiy-TTS (`NavoiyTTSEngine` in `src/voice/tts/navoiy_engine.py`)**: zero-shot voice cloning and speech synthesis. Pipelines never construct it directly; they call `create_tts_engine()` (`src/voice/tts/registry.py`), which returns it when `navoiy` is the selected engine. Another checkpoint can be selected with `--tts-model path/to/ckpt.pt` (takes then go to `audio/navoiy_<ckpt>/`).

### Key Capabilities

* **Architecture:** Qwen 0.5B LLM + Conditional Flow Matching (`flow.pt`) + HiFT Vocoder (`hift.pt`).
* **Uzbek Language Quality:** Trained on 600 hours of studio-recorded Uzbek speech by Aisha Group.
* **Speaker Voice Cloning:** Zero-shot timbre transfer from reference audio clips (e.g. Donolik Sari).
* **Emotion Modulation:** 10 expressive presets (`calm`, `warm`, `happy`, `sad`, `angry`, `whispers`, etc.).
* **Text Normalization:** medialab's own [`UzbekNormalizer`](../src/voice/uzbek_normalizer.py) (it takes the place of the model's `uztts.normalize`).
* **Offline Operation:** 100% local, self-contained offline execution (cloud engines are optional alternatives).
* **Speed:** 8-13 s per take on the Apple GPU (MLX, below), about 20 s on the processor of an M2 (PyTorch on MPS measured 2-8x slower). Cloud engines take 4-7 s.

### On the Apple GPU (MLX): about three times faster

Once installed it is used by itself (`MEDIALAB_TTS_DEVICE=cpu` goes back to the processor; a checkpoint other than the stock
one always runs there). It moves the model's work to the GPU; everything around it (text, reference voice, tail cut,
stitching, judging) stays the same code. On an M2 with 8 GB, ten lines of a real dub took 1.3 s of work per second of
speech against 3.6 on the processor, with the same share of wrong letters (4.9 % and 5.5 %) and nearly the same likeness
to the speaker (0.77 and 0.79). Once per computer:

```bash
uv venv .venv-mlx --python 3.12
uv pip install --python .venv-mlx/bin/python mlx==0.33.0 mlx-audio-plus==0.1.8
uv run python -m src.voice.tts.navoiy_mlx_convert      # weights -> pretrained_models/navoiy-mlx/ (1.8 GB)
```

MLX has an environment of its own, so its packages never meet the kit's. The worker (`navoiy_mlx_worker.py`) is a separate
process and `navoiy_mlx.py` talks to it. The same seed gives the same take, but not the processor's take of that seed.
Keep the environment inside the repo folder (git-ignored): the system's temporary folders are emptied at a restart.

### Cloud engines (summary)

| Engine | Model | Voices | Credits | Auth |
|---|---|---|---|---|
| `elevenlabs` | `eleven_v4` (no `seed`; uses neighbour-sentence context) | farruh (default), abror, farrukh, mirzaev, davronbek, george | 1 / char | `elevenlabs auth login` (Keychain) |
| `voicelab` | `lison-v2` (1.5 / char) or `lison` (1 / char) | amir (default), jasur, farruh | see model | `VOICELAB_API_KEY` in `.env` |

Both share `CloudTTSEngine` (`src/voice/tts/base.py`): best-of-3 takes scored by the Uzbek ASR, natural breath allowed at each inner sentence end, one even tempo, a credit budget with a reserve. Add a voice: `./medialab models add-voice <engine> <alias> <voice_id>`. A speaker profile may map engines to voices (`"voices": {"elevenlabs": "<id>"}` in `voices.json`).

---

## 3. Text normalization and pronunciation

Raw text makes a neural voice misread numbers, dates and quotes, so every line goes through
[`UzbekNormalizer.normalize`](../src/voice/uzbek_normalizer.py) first. In order:

1. **Punctuation:** quotation marks are removed; long dashes (`–`, `—`) become commas.
2. **Apostrophes:** every variant (`‘`, `ʻ`, `ʼ`, `’`, `` ` ``) becomes the plain `'`: `o‘g‘il` -> `o'g'il`.
3. **Script:** Cyrillic becomes Latin. The cloud engines get Latin only as well (`voice_text` in `src/voice/tts/base.py`), in
   the Cyrillic project too: a voice model reads Uzbek Cyrillic wrong.
4. **Colloquial forms** become written ones: `ketvotti` -> `ketyapti`.
5. **Numbers, dates, times, currencies, fractions, Roman numerals and abbreviations** become words:

   | Text | Spoken |
   |---|---|
   | `2024` | `ikki ming yigirma to'rt` |
   | `2024-yilda` | `ikki ming yigirma to'rtinchi yilda` |
   | `50%` | `ellik foiz` |
   | `$100` | `bir yuz dollar` |

6. **Orthoepy:** words are spelled the way they sound: `shanba` -> `shamba`, `aytgan` -> `aytkan`.
7. **Loanwords (local voice only):** an Uzbek speaker says the unstressed `o` of a loanword as `a`: `kampyutir`,
   `algaritm`, `prafessor`, `texnalogiya` (owner, 2026-12-28; spelled with `o'` they sounded foreign). The stressed `o`
   stays (`ro'bot`, `ko'd`, `telefon`). `src/voice/spoken_words.py` writes the stems of `data/lexicon/uz_spoken_words.json`
   that way just before the model. The manifest, the screen and the subtitles keep the official spelling; the judges take
   both readings as right. A new loanword: `uv run python -m src.voice.word_base set <word>=<as said>`. A clear Uzbek `a` that comes
   out dark, like an `o`, is written with an `e`: `virtual` had its last vowel at a second formant of about 1000 Hz, spelled
   `virtuel` at 1300 to 1500, and both recognisers heard "virtual". `learn` tries the
   spellings by ear of the letter judge, which leans to the official `o`: use it only where the stress leaves a doubt.

The model says every sentence as a whole, so the same word is made anew in each one and does not always come out equally
well. Another spelling did not cure that for `algoritm` (four were tried in five sentences each); the choice between takes
does: `voice_lines` counts every wrong letter of a loanword beyond the first and voices such a line again.

DocFilm and Shorts scripts are stricter: `check` stops digits in the voice text, so the writer decides how a number is
said.

**Words the local voice gets wrong.** `data/lexicon/uz_tts_hard_words.json` lists words Navoiy-TTS often garbles, with
the fail rate and a suggestion. `check` stops a DocFilm or Shorts script that uses one; reword the sentence instead of
respelling the word (loanwords are the exception, step 7 above). Recompute the list from every `.qc.json` report with `uv run python -m src.voice.tts_lexicon update`.

* **Xorazm:** long suffixes (`Xorazmdan`) slur; rephrase: «Xorazm diyoridan ekanini bildiradi».
* **al-Xorazmiy:** the hyphen disturbs the model; write it without one.
* **algebra:** may come out as "aljebra"; the quality check marks such a take down.

**Sampling (Navoiy).** `top_p` 0.68-0.75 and `top_k` 16-20, by the emotion's stability; a guard stops only truly stuck
tokens, because punishing short repeats cuts sounds inside words. Each line is tried with the seeds `[1986, 2024, 42,
100, 777, 314, 555]`, and seven more when none of them is clean.

**Letter judge.** `src/voice/letter_judge.py` (`sarahai/uzbek-stt-3`, wav2vec2 CTC, Apache-2.0, 1.3 GB, pinned revision,
downloaded on first use) writes the letters it hears, without knowing the language's spelling. The Whisper judge below
wrote "informatika" for a take that said "informetika"; this one does not. Its own noise is about 4 % of the letters, and
o'/o, g'/g are its weak pair, so it compares takes and spellings and never condemns one alone. `faint` asks about one
letter, the `r` by default: how much better does the sound fit the text with it than without? A clear one has 5 to 9
(log), in the reference recordings of real speakers too; under 2 it is faint, under 0 swallowed. Used by `word_base` and
`src.dubbing.voice_lines`.

**Quality check.** Every take is transcribed by the Uzbek ASR judge (`navai-uz/whisper-small-uzbek`, slot `uzbek_asr`)
and scored for character error rate, missing words, odd pauses, stray short sounds and foreign script. The take with the
lowest penalty is kept and its scores go to `<take>.qc.json`.

---

## 4. How speech is placed on the timeline

`AudioMixer.assemble_vocal_track(segments, total_duration, output_path, sequential=…)` joins the takes:

* **`sequential=False`** (dubbing, DocFilm, the clinic card): every segment starts at its own scene time. If the one
  before it is still speaking, it starts right after it and a warning is printed; another warning says when a segment runs
  past the end of its scene. So one long line never shifts the rest of the video.
* **`sequential=True`** (the function's default): segments follow each other with `min_gap` seconds between them.

DocFilm works the other way round, long videos and Shorts alike: the picture follows the voice. Each scene lasts as long as
its line plus a short lead and rest (`pace()` in `src/films/docfilm.py`).

`AudioMixer.trim_silence` cuts dead air, clicks and breaths at both ends of a take, and the segments are levelled to about
the same loudness (-18.5 dB RMS).

**The voice is not sped up to fit a scene.** A dubbed sentence is written short enough to fit at a natural pace. DocFilm
and Shorts even out the tempo between takes: a take far from the target rate is stretched with its pitch kept, and the
stretched version is used only if the ASR understands it as well as before. The stretch is at most 1.2 times, and a line under
1.2 seconds keeps its own pace: a word said alone is always slower than a sentence (`tempo_factor` in `src/voice/tts/base.py`).

**A clone that sounds like a child** (heard by the owner twice). Two causes were measured on 2026-12-28 with `najot_nur`:
* An exclamation mark or a lone greeting lifts the voice: «Salom, dunyo!» came out at 180-210 Hz, the speaker's median is
  about 120. Give the voice a full stop.
* The clone copies the melody of its reference clip. The clip begins with an excited sentence (up to 260 Hz) and the lines
  came out at a median of 136 Hz; with only the calm seven seconds of the same clip, 117 Hz. Pass a calm part of the clip
  and its own words as `speaker_wav` and `prompt_text`, with the voice's `match.json` beside it.

**Speed on a small computer.** With the voice model alone in 8 GB of memory a line takes 20-30 s, with the judges (Uzbek ASR,
Whisper, speaker likeness) beside it 100 s and more, because everything is swapped to the disk. For a long dub make the raw takes
first and judge them afterwards.

---

## 5. Mastering and mixing

[`AudioMixer.mix`](../src/audio/audio_mixer.py) masters the voice, ducks the music under it and brings the result to
-14 LUFS.

**Voice** (`VOCAL_MASTERING_CHAIN`):

| Step | Value | Why |
|---|---|---|
| High-pass | 75 Hz | Removes rumble, keeps the chest |
| EQ | 220 Hz, +2.2 dB | Warmth |
| EQ | 480 Hz, -2.2 dB | Clears mud |
| EQ | 3400 Hz, +1.6 dB, wide | Clear consonants |
| De-esser | `i=0.22` | Softens sharp s, sh, ch |
| EQ | 10500 Hz, +1.4 dB | Air |
| Compressor | -19 dB, 2.6:1 | Even level |
| Limiter | -0.8 dB | No clipping |

There is no exciter (it amplifies the vocoder's buzz) and no short echo (it makes the voice metallic). Do not add them
back.

**Music:** looped to the length of the speech, ducked by the voice (`sidechaincompress`, threshold 0.025, ratio 4.5:1)
and faded out at the end. Sound effects are not ducked.

**Loudness:** `two_pass_loudnorm` measures the mix first and then applies one constant gain (EBU R128, -14 LUFS, true
peak -1 dB). A single pass rides the gain and makes pauses swell.

---

## 6. Multi-Speaker Voice Cloning Library (`SpeakerManager`)

In production, localizing content requires having access to distinct character and narrator voices. medialab provides a multi-speaker profile manager in [`src/voice/speaker_manager.py`](../src/voice/speaker_manager.py) and a permanent library in `data/voices/`.

### Speaker Registry Structure
```text
data/voices/
├── voices.json               # Master registry of all registered speakers
├── donolik_sari/             # Default narrator voice (Donolik Sari)
│   ├── reference.wav         # 18.6s 24kHz mono normalized reference speech prompt
│   └── match.json            # Voice match profile (see below)
├── najot_nur/                # Conversational voice (Najot Nur)
│   ├── reference.wav         # 12.5s 24kHz mono normalized reference speech prompt
│   └── match.json
├── nurli_media/              # Philosophical voice (Nurli Media)
│   ├── reference.wav         # 12.9s 24kHz mono normalized reference speech prompt
│   └── match.json
└── afzal_rafiqov/            # Solemn reader (Afzal Rafiqov)
    ├── reference.wav         # 6.6s 24kHz mono normalized reference speech prompt
    └── match.json
# a voice folder may also hold sample_original.wav + sample_clone.wav (listening pair, git-ignored)
```

### Registered Speaker Profiles
* **Donolik Sari (`donolik_sari`):**
  * **Role:** Primary default narrator voice.
  * **Source:** *Donolik Sari* YouTube channel, video `Mq6UN4GQIXA`.
  * **Characteristics:** Deep, authoritative, calm, contemplative monologue.
  * **Default Emotion:** `clone`
  * **Audio Specs:** 18.6s mono PCM WAV resampled to 24000 Hz, peak-normalized to -1.0 dB.

* **Najot Nur (`najot_nur`):**
  * **Role:** Modern conversational voice.
  * **Source:** *Najot Nur* YouTube channel, video `ZXiFPQw2-rM`.
  * **Characteristics:** Clear, resonant, articulate speech.
  * **Default Emotion:** `clone`
  * **Audio Specs:** 12.5s mono PCM WAV resampled to 24000 Hz, peak-normalized to -1.0 dB.

* **Nurli Media (`nurli_media`):**
  * **Role:** Narrative wisdom voice.
  * **Source:** *Nurli Media* YouTube channel, video `Zu7xMI6A8hs` (no music).
  * **Characteristics:** Measured, reflective, philosophical cadence.
  * **Default Emotion:** `clone`
  * **Audio Specs:** 12.9s mono PCM WAV resampled to 24000 Hz, peak-normalized to -1.0 dB.

* **Afzal Rafiqov (`afzal_rafiqov`):**
  * **Role:** Calm, solemn reading voice.
  * **Source:** YouTube video `TIw_vvm2PqQ` (Fotiha surasi translation), its music-free first 6.6 s. Longer cuts (with the music removed by `htdemucs`) sounded closer but the clone then swallowed words (CER 0.11-0.30 vs 0.01).
  * **Characteristics:** Slow, measured, solemn.
  * **Default Emotion:** `clone`
  * **Audio Specs:** 6.6s mono PCM WAV, 24000 Hz.

### Voice match: making a local clone sound like the real speaker
Measured on `donolik_sari` (2026-12-13): the raw Navoiy clone keeps the reference's pitch (~90 Hz) and
formants, but lacks the reference's chest resonance (~200 Hz) and presence (3 kHz+), and speaks ~35%
faster (5.9 vs 4.4 syllables/s). Listeners hear that as a thin, young voice. `src/voice/voice_match.py`
applies a per-voice profile, `data/voices/<id>/match.json` (beside `reference.wav`):

| Field | Effect |
| :--- | :--- |
| `eq` | Matching EQ (1/6-octave bands): moves every take onto the reference's long-term spectrum. Level-neutral, +-12 dB. |
| `match_pace` | Off by default. In the owner's A/B test the EQ alone at the model's own pace sounded best; slowing the clone to the real pace (`render_speed` 0.81) sounded worse. When on, the model renders at `render_speed` and `syl_rate` is the QC tempo target. |
| `max_pause_sec` | Pauses inside a line longer than this (default 0.55 s) are shortened. |

In QC every line gets at least two fresh takes, each scored for CAM++ speaker similarity to the
reference; among equally intelligible takes (penalty within 1.0) the most similar one is kept (`sim=` in the
log, `similarity` in `.qc.json`). `MEDIALAB_VOICE_MATCH=0` turns the profile off. Rebuild it from raw takes
(rendered with `MEDIALAB_VOICE_MATCH=0`) after changing the reference recording:

```bash
uv run python -m src.voice.voice_match build donolik_sari take1.wav take2.wav take3.wav
```

Breaks between sentences. Navoiy voices every sentence on its own, with a throw-away ` ... Ha.` tail
that is cut off again. These things were heard as breaks and are now handled (the first and the last: owner, 2026-12-13):
* a tail left as a lone short sound after the last word (breath + "a"): the cut joins sounds less than
  60 ms apart and also drops a short leftover (<= 0.25 s after >= 0.18 s of silence), if it stands nearer
  to the tail than to the sentence;
* the other way round (found 2026-12-28 by the letter judge): a last syllable after a stop («yoq-ibdi») was
  taken for the tail and cut off. The pause before the tail must be >= 0.24 s; measured on real takes it is
  0.5-1.3 s, a stop inside a word 0.1-0.2 s;
* a sentence the model stopped mid-word (it still sounds in its last 20 ms): that sentence is rendered
  again, up to 2 times (`CUT_OFF_RETRIES`; same seed, so reproducible).

QC also counts any short sound with >= 0.15 s of silence on both sides (`fragments=` in the log,
`orphan_fragments` in `.qc.json`, penalty 25 like a gap): it splits one long gap into two short ones, so the
gap check alone missed it.

All four voices have a profile, built from three raw `clone` takes each.

**Reference recordings (2026-12-13).** The first references were 4-8 s clips. They were replaced by 12-19 s of
clean speech from one video per channel (owner's choice), picked like this: `yt-dlp` audio -> `htdemucs`
vocals -> utterances split at pauses -> spans of 12-22 s that start and end in a pause, ranked by
vocals-to-music level and CAM++ similarity -> Uzbek ASR transcript, corrected by hand into `prompt_text`.
Judged by speaker similarity to a different clip of the same video (not the reference itself), the clones
went from 0.55-0.61 to 0.78-0.81 (donolik_sari, najot_nur); nurli_media, from a music-free video, 0.73-0.76 -> 0.83-0.84.
Prefer a source without background music: separation leaves residue, and a long, edited, solemn clip
(afzal_rafiqov) made the clone swallow words, so a short clean clip won there.
A reference must end on a finished word: a clip that stopped inside "bo'ldi" made the clone add "bo'ldi"
after every sentence. `prompt_text` must match the clip word for word.

What it cannot fix: the speaking style the Navoiy LLM learned from its own training speakers.

**Rejected by ear (do not retry).** Shifting the vocoder pitch toward the real speaker made the voice sound broken,
and fine-tuning the flow decoder on the reference made it slurred ("chewed"). Both looked better on the similarity
metrics; the owner's ears decide.

### How Speaker Selection Works in the Pipeline
When the pipeline runs with `--speaker <name>`:
```python
speaker_profile = SpeakerManager.get_speaker(speaker)
active_ref = speaker_profile.resolved_audio_path
```
During synthesis, `NavoiyVoice2` uses `active_ref` to compute speaker embeddings via `campplus.onnx`, cloning that speaker's vocal characteristics across the synthesized Uzbek speech.
