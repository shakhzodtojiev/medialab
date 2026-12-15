# Speech synthesis and voice cloning

How medialab makes speech: which engine is used for which video, why CosyVoice is in the repository, how the local
Navoiy-TTS clones work, how text is normalized and how the voice is mastered.

## Which voice is used where

| Video | Engine and voice | Why |
|---|---|---|
| Clinic videos: DocFilm, Shorts, MedKit, clinic end card | ElevenLabs `eleven_v4`, voice Farruh (`9TwIsobDB8LwfbmaVTlt`) | The owner's rule: ElevenLabs only for the clinic, for narration and for caption timing (forced alignment). Voiced last, after the silent cut is approved. |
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
4. **CampPlus ONNX (`campplus.onnx`):** Extracts 192-dimensional speaker timbre embeddings from reference audio clips (`ref_speaker.wav`) to perform zero-shot voice cloning.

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
        Norm["UzbekNormalizer + uztts.normalize<br/>(Linguistic Normalization)"]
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

Without the `CosyVoice/` runtime repository and base model assets (`pretrained_models/CosyVoice2-0.5B/`), **Navoiy-TTS cannot be loaded or executed.**

---

## 2. Navoiy-TTS Engine Architecture

The local engine `navoiy` is **CosyVoice2 / Navoiy-TTS (`NavoiyTTSEngine` in `src/voice/tts/navoiy_engine.py`)**: zero-shot voice cloning and speech synthesis. Pipelines never construct it directly; they call `create_tts_engine()` (`src/voice/tts/registry.py`), which returns it when `navoiy` is the selected engine. Another checkpoint can be selected with `--tts-model path/to/ckpt.pt` (takes then go to `audio/navoiy_<ckpt>/`).

### Key Capabilities

* **Architecture:** Qwen 0.5B LLM + Conditional Flow Matching (`flow.pt`) + HiFT Vocoder (`hift.pt`).
* **Uzbek Language Quality:** Trained on 600 hours of studio-recorded Uzbek speech by Aisha Group.
* **Speaker Voice Cloning:** Zero-shot timbre transfer from reference audio clips (e.g. Donolik Sari).
* **Emotion Modulation:** 10 expressive presets (`calm`, `warm`, `happy`, `sad`, `angry`, `whispers`, etc.).
* **Text Normalization:** `uztts.normalize` + [`UzbekNormalizer`](../src/voice/uzbek_normalizer.py).
* **Offline Operation:** 100% local, self-contained offline execution (cloud engines are optional alternatives).
* **Speed:** CPU, ~30-40 s per sentence (Apple MPS measured 2-8x slower). Cloud engines take 4-7 s.

### Cloud engines (summary)

| Engine | Model | Voices | Credits | Auth |
|---|---|---|---|---|
| `elevenlabs` | `eleven_v4` (no `seed`; uses neighbour-sentence context) | farruh (default), abror, farrukh, mirzaev, davronbek, george | 1 / char | `elevenlabs auth login` (Keychain) |
| `voicelab` | `lison-v2` (1.5 / char) or `lison` (1 / char) | amir (default), jasur, farruh | see model | `VOICELAB_API_KEY` in `.env` |

Both share `CloudTTSEngine` (`src/voice/tts/base.py`): best-of-3 takes scored by the Uzbek ASR, natural breath allowed at each inner sentence end, one even tempo, a credit budget with a reserve. Add a voice: `./medialab models add-voice <engine> <alias> <voice_id>`. A speaker profile may map engines to voices (`"voices": {"elevenlabs": "<id>"}` in `voices.json`).

---

## 3. Linguistic Normalization & Dialectal Phonetic Polish

Raw text fed directly into neural TTS often yields phonetic glitches, unnatural intonation, or misread punctuation. The pipeline routes all text through [`UzbekNormalizer`](../src/voice/uzbek_normalizer.py):

### 1. Apostrophe Canonicalization
Standardizes varying typographical quotes, accents, and modifiers:
* Converts `o‘`, `o'`, `o` + `\u02bb`, `g‘`, `g'`, etc., into uniform Unicode representations (`o‘`, `g‘`, `sh`, `ch`).
* Prevents neural tokenizers from splitting syllables or mispronouncing modified vowels.

### 2. Phonetic Pronunciation Fixes
Fixes common loan words and dialectal misreadings:
* Example: Protects `"halovat"` from being misread as `"halavat"`, ensuring the open back vowel `/o/` is accurately pronounced.

### 3. Number, Date, and Currency Expansion
Converts numerical characters into spelled-out Uzbek words:
* `2024` $\to$ `"ikki ming yigirma to‘rtinchi"`
* `50%` $\to$ `"ellik foiz"`
* `$100` $\to$ `"yuz dollar"`

### 4. Acoustic Artifact & Laughter Filter
Neural models occasionally hallucinate trailing chuckles, giggles, or audible breath releases ("ih" sounds) when encountering certain punctuation clusters. [`UzbekNormalizer.filter_laughter_and_fillers`](../src/voice/uzbek_normalizer.py) cleans text prompts and trims audio waveforms to guarantee calm, authoritative broadcast delivery.

### 5. Specialized Phonetic Subword Tokenization & Dialectal Rules
To ensure 100% natural Uzbek spoken speech without foreign tokenization artifacts:
* **«Xorazm»**: Avoid agglutinated suffixes like `Xorazmdan`, which can collapse the `zmd` consonant cluster into slurred sounds (`haramden`). Phrase naturally: *«Xorazm diyoridan ekanini bildiradi»*.
* **«algebra»**: Qwen2 tokenizes standard text as `['al', 'gebra']`, triggering an English voiced affricate /dʒ/ («aljebra») or Arabic distortion. Phrasing as `al geb ra` forces discrete tokens `[278, 29167, 15122]`, ensuring the authentic hard stop /ɡ/ sound.
* **«al-Xorazmiy»**: Hyphens like `'-X'` disrupt LLM token prediction. Write without hyphens or space cleanly.
* **Anti-Stutter Nucleus Sampling:** Over-penalizing repeated tokens within short windows forces Qwen2 into foreign token spaces (Hebrew, Urdu, Chinese, English). Use stable nucleus sampling (`top_p = 0.85, temperature = 0.75`) with multi-seed search (`[1986, 2024, 42, 100, 777, 314, 555]`).
* **Uzbek ASR QC:** every synthesized segment is transcribed by the Uzbek ASR judge (`navai-uz/whisper-small-uzbek`, slot `uzbek_asr`) and scored for character error rate, missing words, odd pauses and foreign script before assembly.

---

## 4. Continuous Monologue vs. Visual Frame-Locked Delivery

The pipeline supports two distinct speech assembly architectures:

### Mode A: Continuous Unbroken Speech (`continuous=True`)
* **How it works:** The entire text script is synthesized as a single unbroken passage.
* **Best for:** Fast vertical Shorts/Reels where the voiceover is a continuous philosophical monologue.

### Mode B: Visual Scene-Locked Synchronization (`continuous=False`, Production Dubbing)
* **How it works:** Each speech segment is anchored directly to its visual scene timestamp (`seg.start`).
* **Natural Pacing Without Speedup:**
  Unlike naive `atempo` filters that distort human speech into unnatural speeds, professional ADR dubbing uses:
  1. **Dramaturgic Text Adaptation:** The Uzbek script is adapted concisely so its syllable count matches the video scene duration at a natural 1.0x human speaking rate.
  2. **Frame Anchor Locking:** Each segment begins precisely at `seg.start`, completely eliminating cumulative drift and visual lag.
  3. **Silence Trimming:** `AudioMixer.trim_silence` strips leading and trailing dead air, leaving a comfortable 0.3s–0.8s breathing buffer before each scene transition.

---

## 5. Broadcast Vocal Mastering & Dynamic Ducking

In [`src/audio/audio_mixer.py`](../src/audio/audio_mixer.py), the Demucs instrumental background score and synthesized dialogue pass through an 8-stage broadcast mastering chain and dynamic sidechain ducking:

```python
# 1. Studio Mastering Chain:
vocal_mastering = (
    "highpass=f=75,"
    "equalizer=f=220:t=q:w=1.2:g=2.6,"   # Chest warmth
    "equalizer=f=480:t=q:w=1.4:g=-2.0,"  # De-mud clarification
    "equalizer=f=3400:t=q:w=1.2:g=3.2,"  # Consonant presence
    "equalizer=f=10500:t=h:w=1.0:g=2.5," # Air & brilliance
    "aexciter=level_in=1:level_out=1:amount=1.6:drive=2.0:freq=3200:ceil=14000,"
    "acompressor=threshold=-18dB:ratio=3.2:attack=12:release=120:makeup=2.8dB,"
    "alimiter=limit=-0.8dB:attack=3:release=40:asc=1"
)

# 2. Dynamic Sidechain Ducking & EBU R128 Normalization:
mix_filter = (
    f"[1:a]{vocal_mastering},volume={vocal_volume},asplit=2[vox_sc][vox_mix];"
    f"[0:a]aloop=loop=-1:size=2e+09,atrim=0:{v_dur + 0.8},afade=t=out:st={max(0.0, v_dur - 1.5)}:d=2.0[bg_looped];"
    f"[bg_looped][vox_sc]sidechaincompress=threshold=0.025:ratio=4.5:attack=25:release=300[bg_ducked];"
    f"[bg_ducked]volume={bg_volume}[bg];"
    f"[bg][vox_mix]amix=inputs=2:duration=longest:dropout_transition=0:weights=1 1,"
    f"loudnorm=I=-14.0:TP=-0.8:LRA=6.0,"
    f"aformat=sample_rates=48000:channel_layouts=stereo[out]"
)
```

This delivers clear, warm, punchy dialogue with musical ducking tailored for mobile speakers (Reels, TikTok, Shorts).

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
# every voice folder also holds sample_original.wav + sample_clone.wav (listening pair)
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
that is cut off again. Two things were heard as breaks (owner, 2026-12-13) and are now handled:
* a tail left as a lone short sound after the last word (breath + "a"): the cut joins sounds less than
  60 ms apart and also drops a short leftover (<= 0.25 s after >= 0.18 s of silence);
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
