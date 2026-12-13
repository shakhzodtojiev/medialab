# Viral templates (10)

Each template is one look + one story format, and each has its own **unique style name**. Choose a look by that
name only: `"style": "neon"` in the spec, Studio ids `neon-reel` … The names of every style of the project
(DocFilm's `golden` too) are in `studio/styles.json`; `./medialab styles` lists them, `./medialab styles <name>`
shows one with its render commands. Old specs with `"template": "top3"` still render; an unknown name stops the
render with the list of names.

One spec (`ViralSpec`, see `types.ts`) renders four ways:

| Studio id | what | size (render with `--scale 2` for 4K) |
|---|---|---|
| `<name>-reel` | vertical video (Instagram, Shorts, TikTok) | 1080×1920 → 2160×3840 |
| `<name>-film` | horizontal video (YouTube) | 1920×1080 → 3840×2160 |
| `<name>-cover` | YouTube cover | 1920×1080 → 3840×2160 |
| `<name>-reelcover` | reel cover | 1080×1920 → 2160×3840 |

| nn | style name | internal id | title | look | signature beats |
|---|---|---|---|---|---|
| 01 | **sunburst** | savol | Катта савол | black + yellow sun rays, Montserrat, words pop, yellow box highlight, punch cut | `hook` with a giant “?”, `point`, `art` |
| 02 | **neon** | top3 | Топ-3 | synthwave grid + neon sun, Tektur, cyan/magenta gradient, whip cut | `point` with `n` 3→2→1 = giant neon numerals |
| 03 | **paper** | afsona | Афсона ва ҳақиқат | paper + halftone, Onest, marker highlight, stamp words, slam cut | `myth` (АФСОНА stamp) → `fact` (green tick) |
| 04 | **glitch** | raqam | Рақам-шок | black + red scanlines, Roboto Condensed, glitch words and cut | `stat` (number counts up + 100-person grid) |
| 05 | **bokeh** | oldinKeyin | Олдин / кейин | cold-to-warm bokeh, Montserrat Alternates, wipe cut | `split` (grey “before” half, golden “after” half) |
| 06 | **messenger** | chat | Бемор сўрайди | messenger, Inter, bubbles type in, typing dots | `chat` (`messages` q/a) |
| 07 | **dusk** | kun | Бир кун | sky that turns to night, Golos, underline, dissolve | `time` (flipping clock; `night: true` = night sky) |
| 08 | **hazard** | xato | 3 хато | hazard tape, Oswald, slam words, tape highlight, white flash | `point` with `n` = “ХАТО №n” + red ✕ |
| 09 | **arena** | versus | А ёки Б | red/blue diagonal, Exo 2 italic, VS badge, flash | `versus` (columns + rows, winner glows) |
| 10 | **confetti** | test | Ўзингизни текширинг | purple→pink + confetti, Nunito, bounce cut | `quiz` (ҲА/ЙЎҚ, timer) → `result` (gauge) |

Every beat type works in every template (the look follows the template), and every video ends with `cta`
(phone and address from `medkit/brand.ts`). Any DocFilm object (`docfilm/CATALOG.md`) can be put in a beat as
`art: { kind, p, zoom }`.

## Make a new video
1. Copy a sample from `samples.ts` into `studio/public/viral/<name>.json`, set `style` to the look you want and change
   `title`, `beats`, `cover`.
   `*word*` = highlighted word. `dur` (seconds) per beat comes from the voice later; without it it is estimated.
   Pick the video's voice in `tts` (`{"engine": "voicelab", "voice": "amir"}`, `{"engine": "navoiy", "speaker": "…"}`;
   default ElevenLabs Farruh), then `uv run python -m src.films.viral_voice <name> [--dry]` voices every `say`, fills
   each beat's `dur` from its take and writes the voice track to `audio` (flags `--engine/--voice/--speaker` pin it).
   Optional `audio` / `music` = files in `studio/public`.
2. Preview: `npx remotion studio` (folder Viral-NN-<name>), or `node scripts/viral-preview.mjs <out-dir> <name>`.
3. Render (from `studio/`):
   ```
   npx remotion render src/index.ts sunburst-reel out/reel.mp4 --props=public/viral/<name>.json --scale 2
   npx remotion still  src/index.ts sunburst-reelcover out/reel.jpg --props=public/viral/<name>.json --scale 2
   ```
   The `style` name in the spec picks the look, so any composition id renders any style's spec in its orientation
   (`sunburst-reel` with `"style": "neon"` is a neon reel).

## Sound and visual effects (on by default)
Every animation event has its own sound and effect, on the same frame (`timing.ts` drives both the animation and
`fx.tsx`): intro hit, whoosh on every cut, a hit on each *highlighted* word, numeral slam, counter ticks + landing
boom, АФСОНА stamp, correct ding, error buzzer, chat ping + typing clicks, clock ticks, night pad, before/after
sweep, VS hit, comparison rows, quiz timer ticks, result fanfare + confetti, phone ring on the clinic card.

| template | sound character | visual effects |
|---|---|---|
| savol | sub booms, punchy pops | flash + shake + ring on intro and numerals, zoom pulse on words |
| top3 | lasers, synth sweeps | neon light streak, rings, shake on 3-2-1 |
| afsona | page flips, marker swipes, heavy stamp | paper shakes on the stamp, burst on facts |
| raqam | glitch blips, digital counter, deep boom | RGB glitch slices, shake + flash when the number lands |
| oldinKeyin | soft sweeps, warm chimes | light streak on the divider, gold burst |
| chat | notification pings, bubbles, key clicks | pulse on each message |
| kun | clock ticks, morning chime, night pad | light streak |
| xato | alarm, slams, buzzer | red alarm flash + shake on every mistake |
| versus | fighting-game hits | white flash + shake + ring on VS, pulse per row |
| test | game-show dings, ticks, fanfare | confetti on intro and result |

Sounds are synthesised (no samples, no licences): `uv run python -m src.audio.viral_sfx` writes
`studio/public/sfx/viral/<template>/<role>.wav`. In the spec: `sfx: false` / `fx: false` turn them off,
`sfxVolume` sets the level (default 1, 0.55 under a voice).

## Fonts
Every font was checked for Uzbek Cyrillic letters Қ Ғ Ҳ Ў. Unbounded, Rubik, Manrope, Jura and Comfortaa lack
some of them: do not use them for on-screen text.
