---
name: voice-direction
description: "Directing and checking synthetic voices, ElevenLabs v4 first. Matches the writing, model, settings and tags to the feeling wanted (warm, trustworthy, calm, documentary, conversational), and tells how to judge a take without ears (hiss, breath, loudness, speech-to-text with repeats). Use it when a voiceover is prepared, chosen, fixed or judged, or when a voice sounds breathy, robotic, noisy or foreign."
---

> **In medialab**: for the voice step, after the owner approved the silent draft and chose engine and voice. Take from it: change the
> sentence before a setting, the stressed word at the end of the sentence, a full stop and not "!", what a take is listened to
> for (hiss, breath, a swallowed or added word), a miss counts only when it repeats, the matrix of feelings (clinic: warm and
> trustworthy; science: documentary or conversational).
> Our rules win where they differ:
> * No casting and no cloning on your own: the owner names the engine and the voice before every video, the clinic's is Farruh.
> * Takes are made only by `docfilm voice` (best of 3, judged by the Uzbek ASR, neighbouring sentences sent as context). It
>   sends no audio tags, no stability and no IPA: a tag in `narration` would be read by the judge as a missing word.
> * No pitch shift (the owner heard it and said no); the pipeline evens the tempo itself. A line that is too long is written
>   shorter.
> * `[beat]` and pauses are the shot's timing, not words in the text.
> * The figures are for Spanish and English; for Uzbek the judge's scores in `<take>.qc.json` and the owner's ears decide.

# Voice direction

Cast first, then direct, then verify with measurements, because you can't hear. Product voice docs (for example a repo's
`AUDIO.md`) override this skill's defaults.

## Files

Read the one a step needs.

| Topic | File |
|---|---|
| Models, settings, tags, pronunciation, context framing, the feeling matrix, accents and register | `references/direction.md` |
| Static and noise gates, verification without ears, casting tests, children's voices | `references/quality.md` |

## Ten rules

1. **Cast first, then direct.** The voice's own recordings limit what a tag or setting can do.
2. On `eleven_v4` only **stability** and **similarity** exist; `style`, `speed` and SSML are ignored (a shipped film's speed
   setting was silently ignored). Pace comes from the script, `[slowly]`/`[rushed]` tags, then `atempo` within 0.95 to 1.08.
3. Direct with inline audio tags: English, square brackets, before the words they shape, on the shifts only. Describe the
   voice, not a sound (`[low, gravelly voice]`), because v4 also knows sound effects.
4. Always set the language, and cast a voice **native to the target language and accent**. A non-native voice on v4 drifts
   to a generic accent; short words that are also English words get an American accent when sent bare.
5. Unspoken context in `previous_text`/`next_text` says who speaks, to whom and how, in the target language. It fixed
   breathy and suggestive reads and English accents. Watch for syllables leaking from it into the take.
6. Write a spoken layer separate from captions: numbers, URLs and brands as they should be said.
7. One file per line, 2 takes per line (3 for the hero line and the CTA), `/with-timestamps`, seed and provenance logged.
8. **Screen every voice and every take for static**: noise floor ≤ −62 dB per take, ≤ −65 dB on two probes per voice
   (static measured −50 to −60, clean −66 to −76). Quiet-at-source takes (−24 to −32 LUFS) are breathy: re-record.
9. Never trust one absolute score from an audio-model judge (30 film takes all scored 8 to 10 and all were called the right
   accent). Use speech-to-text with repeats, measurements, pairwise and blind comparisons with a decoy, then human ears on
   hero lines.
10. At most 2 requests in flight (a ~27-request burst got an account flagged). Archive the audio: the same request may not
    give the same audio next month.

## Pace

In a film, the voice is the clock: never squeeze a line by speeding it more than ~8%; rewrite the line.
