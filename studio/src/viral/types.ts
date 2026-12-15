/**
 * One viral video spec (JSON-friendly). The same spec renders three ways: reel 9:16, film 16:9 and the covers.
 * On-screen text: wrap a word in *stars* to highlight it in the template's way (box, marker, glow…).
 * `say` is the narration for the voice (not shown); `dur` is seconds (filled from the voice takes later;
 * without it the length is estimated from the text).
 */
export type Art = {
  /** any DocFilm catalogue kind (studio/src/docfilm/CATALOG.md), drawn on its 1600 x 700 stage */
  kind: string;
  p?: Record<string, any>;
  /** zoom inside the panel (default 1) and nudge in stage px */
  zoom?: number; x?: number; y?: number;
};

export type Side = { label: string; text?: string; items?: string[]; art?: Art; tone?: "good" | "bad" };

export type Beat = {
  type:
    | "hook" // big kinetic question
    | "point" // numbered item (top list / mistake / sign)
    | "stat" // a number counts up (+ person grid)
    | "myth" // claim gets stamped АФСОНА
    | "fact" // ҲАҚИҚАТ answer
    | "split" // before / after, two sides
    | "slider" // before / after slider over two objects (left / right with art)
    | "versus" // two columns + scored rows
    | "chat" // messenger bubbles
    | "time" // clock time + what happens
    | "quiz" // yes / no question card
    | "result" // quiz score + verdict
    | "art" // a DocFilm object with a headline
    | "cta"; // clinic call card
  dur?: number;
  say?: string;
  text?: string;
  sub?: string;
  n?: number;
  icon?: string;
  art?: Art;
  /** stat */
  value?: number; prefix?: string; suffix?: string; grid?: { total: number; mark: number };
  /** split / versus */
  left?: Side; right?: Side;
  rows?: { label: string; l: string; r: string; win?: "l" | "r" }[];
  /** chat */
  messages?: { who: "q" | "a"; text: string }[];
  /** time */
  time?: string; night?: boolean;
  /** quiz / result */
  of?: number; yes?: boolean; score?: number;
  /** cta */
  phone?: string; name?: string; address?: string;
  /** cta: one soft line asking to pass the video on ("Бу видеони отангизга юборинг"): sends reach new viewers */
  share?: string;
  /** a die-cut emoji sticker on the beat (vfx "stickers") */
  sticker?: string;
  /** research source for the description; never shown */
  src?: string;
};

export type CoverSpec = {
  /** huge lines; the line at `accent` (default last) gets the template's accent */
  lines: string[];
  accent?: number;
  /** small kicker above / badge on the art */
  kicker?: string;
  badge?: string;
  art?: Art;
  /** big signature mark: "?" "3" "50%" "VS" … (template decides how it looks) */
  mark?: string;
};

/** one caption page: 2-3 words with their spoken times (s from the start of the video) */
export type CaptionChunk = { start: number; end: number; words: { w: string; s: number; e: number }[] };

export type ViralSpec = {
  /** unique style name that picks the template: neon, paper, messenger, dusk, hazard, arena, confetti
   *  (catalogue: studio/styles.json, `./medialab styles`) */
  style?: string;
  /** older specs: the style id they were written with (also the pre-2026-12-13 ids); used only when `style` is missing */
  template?: string;
  title: string;
  /** pill at the top (e.g. channel name); omit for none */
  brand?: string;
  fps?: number;
  beats: Beat[];
  cover: CoverSpec;
  /** voice and music files in studio/public (optional) */
  audio?: string | null;
  /** captions synced to the voice, word by word (written by `python -m src.films.viral_voice mix`; a silent
   *  `preview` writes estimated ones). With captions the beats shrink to 0.9 to keep the band below them free. */
  captions?: CaptionChunk[];
  music?: string | null;
  musicVolume?: number;
  /** QC only: tint the areas the apps cover (reel) or Instagram's grid crops (reel cover) */
  safeZones?: boolean;
  /** sound effects on animation events (default on; quieter under a voice) and their level */
  sfx?: boolean;
  sfxVolume?: number;
  /** visual effects: shake, rings, bursts, confetti, flashes (default on); `false` also calms the cuts (no shake
   *  or white flash). The clinic's videos use `false`: the owner finds jolting effects unpleasant. */
  fx?: boolean;
  /** "keynote" (default): the clean Apple look (black stage, Inter, widget cards) over the chosen template, which
   *  keeps its story format; "classic": the template's own older look. `accent` / `accent2` = the key colour and
   *  its gradient partner (default: the template's pair, styles.ts KEY). */
  look?: "keynote" | "classic";
  accent?: string;
  accent2?: string;
  /** modern motion over the keynote look (vfx.tsx): all on by default; `false` for none, or a pick of words,
   *  marker, paper, moves, parallax, light, punch, stickers */
  vfx?: false | "all" | Partial<Record<"words" | "marker" | "paper" | "moves" | "parallax" | "light" | "punch" | "stickers", boolean>>;
  /** JSON in studio/public with the spec (used by the CLI) */
  propsFile?: string;
};
