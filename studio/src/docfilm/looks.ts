/**
 * The 12 styles of medialab, each with its own look (names: studio/styles.json). A style is one `Look`: two palettes
 * (archive = the past or the problem, modern = the present or the answer), typefaces, and a `skin`: how its cards,
 * titles, key words, entrances and cuts look. Shorts and YouTube films use the same looks and the same scenes, so every
 * style works in both formats. The backdrop of each style is in backdrops.tsx.
 */
import { loadFont as loadPTSerif } from "@remotion/google-fonts/PTSerif";
import { loadFont as loadPTMono } from "@remotion/google-fonts/PTMono";
import { loadFont as loadInter } from "@remotion/google-fonts/Inter";
import { loadFont as loadCaveat } from "@remotion/google-fonts/Caveat";
import { loadFont as loadGolos } from "@remotion/google-fonts/GolosText";
import { loadFont as loadMerriweather } from "@remotion/google-fonts/Merriweather";
import { loadFont as loadJetBrains } from "@remotion/google-fonts/JetBrainsMono";
import { loadFont as loadOnest } from "@remotion/google-fonts/Onest";
import { loadFont as loadMontserrat } from "@remotion/google-fonts/Montserrat";
import { loadFont as loadOswald } from "@remotion/google-fonts/Oswald";
import { loadFont as loadExo } from "@remotion/google-fonts/Exo2";
import { FONT_HEAD } from "../medkit/theme";

// Uzbek Cyrillic needs ў қ ғ ҳ: the cyrillic-ext subset (Unbounded, Rubik, Manrope, Jura and Comfortaa still lack some).
const SUB = ["cyrillic", "cyrillic-ext", "latin", "latin-ext"] as const;
const BASE = ["cyrillic", "cyrillic-ext", "latin"] as const;
type Loaded = { fontFamily: string; waitUntilDone: () => Promise<unknown> };
const LOAD = {
  ptserif: () => loadPTSerif("normal", { weights: ["400", "700"], subsets: [...BASE] }),
  ptmono: () => loadPTMono("normal", { weights: ["400"], subsets: [...BASE] }),
  inter: () => loadInter("normal", { weights: ["500", "600", "700", "800", "900"], subsets: [...SUB] }),
  caveat: () => loadCaveat("normal", { weights: ["500", "600", "700"], subsets: [...SUB] }),
  golos: () => loadGolos("normal", { weights: ["500", "600", "700", "800"], subsets: [...BASE] }),
  merri: () => loadMerriweather("normal", { weights: ["400", "700", "900"], subsets: [...SUB] }),
  mono: () => loadJetBrains("normal", { weights: ["500", "700", "800"], subsets: [...BASE] }),
  onest: () => loadOnest("normal", { weights: ["500", "700", "800"], subsets: [...BASE] }),
  mont: () => loadMontserrat("normal", { weights: ["500", "700", "800", "900"], subsets: [...BASE] }),
  oswald: () => loadOswald("normal", { weights: ["500", "600", "700"], subsets: [...BASE] }),
  exo: () => loadExo("italic", { weights: ["600", "800", "900"], subsets: [...BASE] }),
} satisfies Record<string, () => Loaded>;
export type Face = keyof typeof LOAD;
const loaded = new Map<Face, Loaded>();

/** A typeface, loaded the first time a style asks for it. */
export function face(name: Face): string {
  if (!loaded.has(name)) loaded.set(name, LOAD[name]());
  return loaded.get(name)!.fontFamily;
}
/** Resolves when every face asked for so far can be measured. */
export const facesReady = () => Promise.all([...loaded.values()].map((f) => f.waitUntilDone()));

export type Pal = {
  bg0: string; bg1: string; ink: string; muted: string; faint: string; line: string;
  accent: string; red: string; green: string; gold: string; card: string; glow: string;
  /** the second accent: series B, the other side of a comparison */
  alt: string;
  tissue: string; tissueDark: string; capsule: string; metal: string; water: string;
  /** Polished gold with a moving highlight (SVG paint server, see GoldDefs in kit.tsx). SVG fill/stroke only. */
  shine: string;
};

export const DOC_STYLES = ["golden", "lumen", "notebook", "atlas", "editorial", "neon", "paper", "messenger", "dusk", "hazard", "arena", "confetti"] as const;
export type DocStyle = (typeof DOC_STYLES)[number];

/** A card, a sheet, a bubble: the surface things are written on, with its own ink (it may be light on a dark page). */
export type Surface = {
  bg: string; ink: string; muted: string; accent: string; alt: string; line: string; border: string; shadow: string; radius: number;
  red: string; green: string;
};
export type Skin = {
  /** titles: set left or centred, capitals, tracking (em), leading, how large they may get (1 = normal width) */
  align: "left" | "center"; upper: boolean; track: number; lead: number; max: number;
  /** how a *key word* is marked */
  mark: "gold" | "accent" | "marker" | "bracket" | "rule" | "gradient" | "strip" | "pill" | "warm" | "tape" | "side" | "block";
  /** how a block arrives */
  enter: "rise" | "mask" | "draw" | "type" | "drop" | "pop" | "slide" | "stamp" | "drift";
  /** how one scene gives way to the next (cuts.tsx) */
  cut: "dissolve" | "push" | "page" | "scope" | "columns" | "tiles" | "sheets" | "swipe" | "drift" | "stripes" | "halves" | "blob";
  /** the ornament a card carries (ui.tsx Card) */
  card: "gold" | "plain" | "tape" | "crop" | "press" | "ticks" | "sheet" | "bubble" | "frost" | "sign" | "skew" | "pop";
  /** what an icon sits in */
  badge: "ring" | "soft" | "ink" | "square" | "round" | "sign" | "blob";
  surface: (m: number) => Surface;
  /** big numerals */
  num: () => string; numWeight: number;
  /** the captions of a Short */
  caption: { bg: string; ink: string; hi: string; radius: number; border?: string; upper?: boolean };
};

export type Look = {
  name: DocStyle;
  archive: Pal;
  modern: Pal;
  /** fonts: `serif` = the archive-era / title face, `head` = labels and the modern era */
  fonts: { readonly serif: string; readonly head: string };
  /** label face per era (objects) and the headline face per era */
  headFont: (m: number) => string;
  titleFont: (m: number) => string;
  titleWeight: (m: number) => number;
  /** 5 stops of the moving paint server on the dark (archive) and the light (modern) era */
  grad: { dark: string[]; light: string[] };
  glow: (m: number) => string;
  /** 3D numerals: extrusion sides and face stops, dark / light era */
  side3d: { dark: [string, string]; light: [string, string] };
  rim3d: { dark: string; light: string };
  face3d: { dark: [string, string, string]; light: [string, string, string] };
  /** gradient for gradient-clipped words (cover question, reel captions) */
  textGrad: string;
  /** answer chip / phone button / reel end call button */
  chip: string;
  chipInk: string;
  /** chapter opening: the bloom the cut fades through */
  bloom: string;
  bloomBlend: "screen" | "normal" | "multiply";
  /** cover: backdrop era, ring colour, disc fill */
  coverEra: 0 | 1;
  ring: string;
  disc: string;
  /** vertical reel end card background */
  endBg: string;
  /** end card text colour on endBg */
  endInk: string;
  skin: Skin;
};

const cards = (dark: Partial<Surface>, light: Partial<Surface> = dark) => {
  const base: Surface = { bg: "#ffffff", ink: "#111111", muted: "#5b5b5b", accent: "#111111", alt: "#111111", line: "rgba(0,0,0,0.12)", border: "none", shadow: "none", radius: 24, red: "#e5383b", green: "#1a9b54" };
  const D = { ...base, ...dark }, L = { ...base, ...light };
  return (m: number) => (m < 0.5 ? D : L);
};

// ------------------------------------------------------------------ golden (the original DocFilm look)
/** Old methods: warm premium black, white type, bright polished gold; vivid object colours. */
export const ARCHIVE: Pal = {
  bg0: "#1d150a", bg1: "#060403", ink: "#ffffff", muted: "#bdb4a3", faint: "rgba(255,226,170,0.14)", line: "#968a72",
  accent: "#ffc94a", alt: "#ff9f5a", red: "#ff4d5e", green: "#2ef29a", gold: "#ffc94a", card: "#17120b", glow: "#ffd56b",
  tissue: "#ff9a7b", tissueDark: "#e2603f", capsule: "#ffb89e", metal: "#e2ddd3", water: "#3fd0ff",
  shine: "url(#dfGold)",
};

/** Laser era: warm ivory/champagne light, near-black type, rich gold; vivid object colours. */
export const MODERN: Pal = {
  bg0: "#fffaf0", bg1: "#f3e1b6", ink: "#15110a", muted: "#7c715d", faint: "rgba(90,60,10,0.11)", line: "#bba67a",
  accent: "#c98a00", alt: "#b4562a", red: "#ff2e4a", green: "#00c26e", gold: "#c98a00", card: "#ffffff", glow: "#ffc23d",
  tissue: "#ff8a66", tissueDark: "#e5533a", capsule: "#d9452b", metal: "#aaa59c", water: "#12b2ff",
  shine: "url(#dfGoldL)",
};

const GOLDEN: Look = {
  name: "golden", archive: ARCHIVE, modern: MODERN,
  fonts: { get serif() { return face("ptserif"); }, get head() { return FONT_HEAD; } },
  headFont: (m) => (m < 0.5 ? face("ptserif") : FONT_HEAD),
  titleFont: (m) => (m < 0.5 ? face("ptserif") : FONT_HEAD),
  titleWeight: (m) => (m < 0.5 ? 700 : 900),
  grad: { dark: ["#f0ad1f", "#ffd35c", "#fff8dc", "#ffd35c", "#f0ad1f"], light: ["#b97c00", "#d99a00", "#ffcc33", "#d99a00", "#b97c00"] },
  glow: (m) => {
    const a = 1 - m;
    return [
      `drop-shadow(0 0 5px rgba(255,205,90,${(0.55 * a + 0.3 * m).toFixed(3)}))`,
      `drop-shadow(0 0 22px rgba(255,190,60,${(0.28 * a + 0.22 * m).toFixed(3)}))`,
      `drop-shadow(0 10px 18px rgba(120,80,0,${(0.16 * m).toFixed(3)}))`,
    ].join(" ");
  },
  side3d: { dark: ["#5a3a00", "#8a5c00"], light: ["#7a5200", "#a87400"] },
  rim3d: { dark: "#fff3c4", light: "#ffe08a" },
  face3d: { dark: ["#f0ad1f", "#ffd35c", "#fff8dc"], light: ["#b97c00", "#e0a100", "#ffd54a"] },
  textGrad: "linear-gradient(180deg, #ffe27a 0%, #ffc94a 45%, #f0a318 100%)",
  chip: "linear-gradient(100deg, #f0ad1f, #ffd35c 50%, #e09a12)", chipInk: "#15110a",
  bloom: "radial-gradient(ellipse 70% 60% at 50% 50%, rgba(255,244,214,0.95) 0%, rgba(255,201,74,0.6) 40%, rgba(255,160,40,0) 80%)",
  bloomBlend: "screen",
  coverEra: 0, ring: "#ffc94a", disc: "radial-gradient(circle at 50% 40%, #ffffff 0%, #fffaf0 55%, #f3e1b6 100%)",
  endBg: "radial-gradient(ellipse 80% 60% at 50% 40%, #2a1e0c 0%, #0b0805 60%, #050302 100%)", endInk: "#ffffff",
  skin: {
    align: "center", upper: false, track: 0, lead: 1.1, max: 1, mark: "gold", enter: "rise", cut: "dissolve", card: "gold", badge: "ring",
    surface: cards(
      { bg: "linear-gradient(165deg, #2a1f0e 0%, #171008 100%)", ink: "#ffffff", muted: "#cfc3a6", accent: "#ffc94a", alt: "#6fc6d8", line: "rgba(255,201,74,0.2)", border: "1.5px solid rgba(255,201,74,0.42)", shadow: "0 26px 54px rgba(0,0,0,0.5)", radius: 26, red: "#ff6b78", green: "#4be3a0" },
      { bg: "#ffffff", ink: "#15110a", muted: "#6f6450", accent: "#a86f00", alt: "#22668f", line: "rgba(120,80,0,0.16)", border: "1.5px solid rgba(201,138,0,0.38)", shadow: "0 24px 48px rgba(120,80,0,0.16)", radius: 26, red: "#d41f38", green: "#0f8f55" },
    ),
    num: () => face("ptserif"), numWeight: 700,
    caption: { bg: "rgba(12,9,4,0.86)", ink: "#ffffff", hi: "#ffc94a", radius: 22, border: "2px solid rgba(255,201,74,0.5)" },
  },
};

// ------------------------------------------------------------------ lumen: clean Apple keynote, graphite -> white, blue
const LUMEN: Look = {
  name: "lumen",
  archive: {
    bg0: "#2c2c2e", bg1: "#0b0b0c", ink: "#f5f5f7", muted: "#a1a1a6", faint: "rgba(255,255,255,0.10)", line: "#6e6e73",
    accent: "#2997ff", alt: "#bf5af2", red: "#ff453a", green: "#30d158", gold: "#64d2ff", card: "#1c1c1e", glow: "#2997ff",
    tissue: "#ff9f8a", tissueDark: "#e5604a", capsule: "#ffb3a0", metal: "#d1d1d6", water: "#64d2ff", shine: "url(#dfGold)",
  },
  modern: {
    bg0: "#ffffff", bg1: "#e6ebf2", ink: "#1d1d1f", muted: "#6e6e73", faint: "rgba(0,40,120,0.08)", line: "#c7c7cc",
    accent: "#0071e3", alt: "#5e5ce6", red: "#ff3b30", green: "#1fb860", gold: "#0071e3", card: "#ffffff", glow: "#7ab8ff",
    tissue: "#ff8a6e", tissueDark: "#e5533a", capsule: "#d9452b", metal: "#aeaeb2", water: "#0a84ff", shine: "url(#dfGoldL)",
  },
  fonts: { get serif() { return face("inter"); }, get head() { return face("inter"); } },
  headFont: () => face("inter"),
  titleFont: () => face("inter"),
  titleWeight: () => 800,
  grad: { dark: ["#0a84ff", "#2997ff", "#c9e7ff", "#2997ff", "#0a84ff"], light: ["#0058b9", "#0071e3", "#5ac8fa", "#0071e3", "#0058b9"] },
  glow: (m) => `drop-shadow(0 0 14px rgba(41,151,255,${(0.22 * (1 - m)).toFixed(3)})) drop-shadow(0 14px 26px rgba(0,30,80,${(0.13 * m).toFixed(3)}))`,
  side3d: { dark: ["#003a80", "#0058b9"], light: ["#7da9d9", "#a9c8ea"] },
  rim3d: { dark: "#c9e7ff", light: "#ffffff" },
  face3d: { dark: ["#0a84ff", "#5ac8fa", "#e3f3ff"], light: ["#0058b9", "#0071e3", "#5ac8fa"] },
  textGrad: "linear-gradient(180deg, #8fd3ff 0%, #2997ff 55%, #0a6cff 100%)",
  chip: "linear-gradient(100deg, #0071e3, #2997ff 55%, #0a84ff)", chipInk: "#ffffff",
  bloom: "radial-gradient(ellipse 70% 60% at 50% 50%, rgba(255,255,255,0.95) 0%, rgba(160,205,255,0.55) 45%, rgba(120,180,255,0) 80%)",
  bloomBlend: "screen",
  coverEra: 0, ring: "#2997ff", disc: "radial-gradient(circle at 50% 40%, #ffffff 0%, #f5f8fc 60%, #e2e9f3 100%)",
  endBg: "radial-gradient(ellipse 80% 60% at 50% 40%, #2c2c2e 0%, #141416 60%, #0b0b0c 100%)", endInk: "#f5f5f7",
  skin: {
    align: "left", upper: false, track: -0.035, lead: 1.04, max: 1.04, mark: "accent", enter: "mask", cut: "push", card: "plain", badge: "soft",
    surface: cards(
      { bg: "#222224", ink: "#f5f5f7", muted: "#b0b0b6", accent: "#4ea8ff", alt: "#ffb340", line: "rgba(255,255,255,0.13)", border: "none", shadow: "0 30px 60px rgba(0,0,0,0.36)", radius: 40, red: "#ff6961", green: "#4cd964" },
      { bg: "#ffffff", ink: "#1d1d1f", muted: "#5f5f65", accent: "#0066cc", alt: "#c05a00", line: "rgba(0,30,80,0.1)", border: "none", shadow: "0 30px 70px rgba(20,50,110,0.13)", radius: 40, red: "#d70015", green: "#1a8a45" },
    ),
    num: () => face("inter"), numWeight: 800,
    caption: { bg: "rgba(29,29,31,0.94)", ink: "#f5f5f7", hi: "#6cb8ff", radius: 28 },
  },
};

// ------------------------------------------------------------------ notebook: a doctor's notebook, aged paper -> clean page
const NOTEBOOK: Look = {
  name: "notebook",
  archive: {
    bg0: "#f1e4c6", bg1: "#d8c196", ink: "#3a2a1a", muted: "#7a6448", faint: "rgba(90,60,20,0.12)", line: "#a88b62",
    accent: "#b4442c", alt: "#3a7bd5", red: "#c0392b", green: "#2e8b57", gold: "#b86e0a", card: "#fbf4e2", glow: "#e8c27a",
    tissue: "#e8907a", tissueDark: "#c4583f", capsule: "#e9a58f", metal: "#9c9488", water: "#3a7bd5", shine: "url(#dfGold)",
  },
  modern: {
    bg0: "#fffdf7", bg1: "#f2e9d4", ink: "#1f2a44", muted: "#5f6b80", faint: "rgba(31,42,68,0.08)", line: "#b9c2d3",
    accent: "#0f8b8d", alt: "#2b7de9", red: "#e4572e", green: "#2fa84f", gold: "#d17f00", card: "#ffffff", glow: "#ffe066",
    tissue: "#ff8f73", tissueDark: "#e0583d", capsule: "#d9452b", metal: "#a3a8b3", water: "#2b7de9", shine: "url(#dfGoldL)",
  },
  fonts: { get serif() { return FONT_HEAD; }, get head() { return FONT_HEAD; } }, // Caveat only for titles: handwritten digits read badly
  headFont: () => FONT_HEAD,
  titleFont: () => face("caveat"),
  titleWeight: () => 700,
  grad: { dark: ["#c4502f", "#e0673f", "#ffc2a8", "#e0673f", "#c4502f"], light: ["#0f9a9c", "#14b3b5", "#8ee8e9", "#14b3b5", "#0f9a9c"] },
  glow: () => "drop-shadow(0 8px 12px rgba(60,40,20,0.10))",
  side3d: { dark: ["#3e140a", "#5a1e10"], light: ["#032e2e", "#054443"] },
  rim3d: { dark: "#fff1e8", light: "#f0ffff" },
  face3d: { dark: ["#8c3a1e", "#b4442c", "#e8836a"], light: ["#0b6e70", "#0f8b8d", "#47c9cb"] },
  textGrad: "linear-gradient(180deg, #ffd84d 0%, #ffc21a 60%, #f0a500 100%)",
  chip: "linear-gradient(100deg, #ffd23f, #ffe066 55%, #ffcb1f)", chipInk: "#1f2a44",
  bloom: "radial-gradient(ellipse 70% 60% at 50% 50%, rgba(255,253,247,1) 0%, rgba(255,247,225,0.8) 50%, rgba(255,240,200,0) 85%)",
  bloomBlend: "normal",
  coverEra: 1, ring: "#1f2a44", disc: "radial-gradient(circle at 50% 40%, #ffffff 0%, #fffdf7 60%, #f2e9d4 100%)",
  endBg: "radial-gradient(ellipse 80% 60% at 50% 40%, #fffdf7 0%, #f6eedb 60%, #e9dcbc 100%)", endInk: "#1f2a44",
  skin: {
    align: "left", upper: false, track: 0, lead: 0.98, max: 1.24, mark: "marker", enter: "draw", cut: "page", card: "tape", badge: "ink",
    surface: cards(
      { bg: "#fdf6e4", ink: "#3a2a1a", muted: "#7a6448", accent: "#a83a22", alt: "#2f6bc0", line: "rgba(90,60,20,0.2)", border: "none", shadow: "0 16px 28px rgba(80,50,15,0.24)", radius: 5, red: "#b3321f", green: "#23784a" },
      { bg: "#ffffff", ink: "#1f2a44", muted: "#5a667c", accent: "#0b7476", alt: "#a65300", line: "rgba(31,42,68,0.16)", border: "none", shadow: "0 16px 28px rgba(60,55,40,0.17)", radius: 5, red: "#cf4420", green: "#23803d" },
    ),
    num: () => FONT_HEAD, numWeight: 900,
    caption: { bg: "#ffe371", ink: "#1f2a44", hi: "#b3321f", radius: 6 },
  },
};

// ------------------------------------------------------------------ atlas: medical atlas plate, deep navy -> pale plate, cyan
const ATLAS: Look = {
  name: "atlas",
  archive: {
    bg0: "#12264a", bg1: "#040a18", ink: "#eef5ff", muted: "#9fb3cf", faint: "rgba(120,190,255,0.12)", line: "#5b7aa6",
    accent: "#5ad1ff", alt: "#ffb454", red: "#ff5d73", green: "#3ee6a8", gold: "#5ad1ff", card: "#0c1a33", glow: "#5ad1ff",
    tissue: "#ff9a8b", tissueDark: "#e2604f", capsule: "#ffb4a5", metal: "#c9d6e8", water: "#5ad1ff", shine: "url(#dfGold)",
  },
  modern: {
    bg0: "#f7fbff", bg1: "#d6e4f3", ink: "#0c1a33", muted: "#56708f", faint: "rgba(20,80,160,0.09)", line: "#a9bdd6",
    accent: "#1474d4", alt: "#e0861a", red: "#e5384f", green: "#0fa678", gold: "#1474d4", card: "#ffffff", glow: "#8cc8ff",
    tissue: "#ff8a74", tissueDark: "#d94f38", capsule: "#d9452b", metal: "#9fb0c4", water: "#1a9cf0", shine: "url(#dfGoldL)",
  },
  fonts: { get serif() { return face("golos"); }, get head() { return face("golos"); } },
  headFont: () => face("golos"),
  titleFont: () => face("golos"),
  titleWeight: () => 800,
  grad: { dark: ["#1ea7e8", "#5ad1ff", "#e6f8ff", "#5ad1ff", "#1ea7e8"], light: ["#0d5fb0", "#1474d4", "#59b4ff", "#1474d4", "#0d5fb0"] },
  glow: (m) => [
    `drop-shadow(0 0 5px rgba(90,209,255,${(0.42 * (1 - m)).toFixed(3)}))`,
    `drop-shadow(0 0 20px rgba(90,209,255,${(0.18 * (1 - m)).toFixed(3)}))`,
    `drop-shadow(0 12px 20px rgba(10,40,90,${(0.14 * m).toFixed(3)}))`,
  ].join(" "),
  side3d: { dark: ["#0a3a63", "#0f5a8f"], light: ["#5f8fc2", "#8db3dc"] },
  rim3d: { dark: "#e6f8ff", light: "#ffffff" },
  face3d: { dark: ["#1ea7e8", "#5ad1ff", "#e6f8ff"], light: ["#0d5fb0", "#1474d4", "#59b4ff"] },
  textGrad: "linear-gradient(180deg, #c8f1ff 0%, #5ad1ff 50%, #1ea7e8 100%)",
  chip: "linear-gradient(100deg, #1ea7e8, #5ad1ff 55%, #1a9cf0)", chipInk: "#04101f",
  bloom: "radial-gradient(ellipse 70% 60% at 50% 50%, rgba(230,248,255,0.9) 0%, rgba(90,209,255,0.45) 45%, rgba(30,167,232,0) 80%)",
  bloomBlend: "screen",
  coverEra: 0, ring: "#5ad1ff", disc: "radial-gradient(circle at 50% 40%, #ffffff 0%, #f3f8fd 60%, #d6e4f3 100%)",
  endBg: "radial-gradient(ellipse 80% 60% at 50% 40%, #16305c 0%, #081530 60%, #040a18 100%)", endInk: "#eef5ff",
  skin: {
    align: "left", upper: true, track: 0.005, lead: 1.08, max: 0.92, mark: "bracket", enter: "mask", cut: "scope", card: "crop", badge: "square",
    surface: cards(
      { bg: "#0f2142", ink: "#eef5ff", muted: "#a9bdd9", accent: "#5ad1ff", alt: "#ffb454", line: "rgba(120,190,255,0.22)", border: "1.5px solid rgba(90,209,255,0.32)", shadow: "0 24px 48px rgba(0,4,16,0.42)", radius: 6, red: "#ff7b8d", green: "#4eeab1" },
      { bg: "#ffffff", ink: "#0c1a33", muted: "#4e6786", accent: "#0f62b8", alt: "#b7650a", line: "rgba(20,80,160,0.18)", border: "1.5px solid rgba(20,116,212,0.36)", shadow: "0 24px 48px rgba(20,60,120,0.14)", radius: 6, red: "#c9263c", green: "#0b7f5b" },
    ),
    num: () => face("golos"), numWeight: 800,
    caption: { bg: "#04101f", ink: "#eef5ff", hi: "#5ad1ff", radius: 6, border: "2px solid rgba(90,209,255,0.45)" },
  },
};

// ------------------------------------------------------------------ editorial: magazine print, black -> newsprint, red
const EDITORIAL: Look = {
  name: "editorial",
  archive: {
    bg0: "#1c1b19", bg1: "#060606", ink: "#f4f1ea", muted: "#a8a39a", faint: "rgba(255,255,255,0.09)", line: "#77726a",
    accent: "#ff4d4d", alt: "#f2c14e", red: "#ff4d4d", green: "#3ddc84", gold: "#f2c14e", card: "#151514", glow: "#ff8a7a",
    tissue: "#ff9a84", tissueDark: "#e2604a", capsule: "#ffb4a2", metal: "#d6d2ca", water: "#4cc3ff", shine: "url(#dfGold)",
  },
  modern: {
    bg0: "#f8f5ee", bg1: "#e7e0d0", ink: "#141414", muted: "#6b665d", faint: "rgba(0,0,0,0.07)", line: "#b5ae9f",
    accent: "#d62828", alt: "#1c5d99", red: "#d62828", green: "#22914a", gold: "#b07d0a", card: "#ffffff", glow: "#f2c94c",
    tissue: "#ff8a6e", tissueDark: "#e0533a", capsule: "#d9452b", metal: "#a7a196", water: "#1c8fdc", shine: "url(#dfGoldL)",
  },
  fonts: { get serif() { return face("merri"); }, get head() { return face("inter"); } },
  headFont: (m) => (m < 0.5 ? face("merri") : face("inter")),
  titleFont: () => face("merri"),
  titleWeight: () => 900,
  grad: { dark: ["#c41f1f", "#ff4d4d", "#ffc2b8", "#ff4d4d", "#c41f1f"], light: ["#9e1b1b", "#d62828", "#ff7a6b", "#d62828", "#9e1b1b"] },
  glow: (m) => `drop-shadow(0 8px 16px rgba(0,0,0,${(0.28 * (1 - m) + 0.1 * m).toFixed(3)}))`,
  side3d: { dark: ["#5c0d0d", "#8a1414"], light: ["#3a3a3a", "#5a5a5a"] },
  rim3d: { dark: "#ffd6cf", light: "#ffffff" },
  face3d: { dark: ["#c41f1f", "#ff4d4d", "#ffc2b8"], light: ["#141414", "#3a3a3a", "#6b6b6b"] },
  textGrad: "linear-gradient(180deg, #ff7a6b 0%, #ff4d4d 50%, #d62828 100%)",
  chip: "linear-gradient(100deg, #d62828, #ff4d4d 55%, #c41f1f)", chipInk: "#ffffff",
  bloom: "radial-gradient(ellipse 70% 60% at 50% 50%, rgba(248,245,238,1) 0%, rgba(248,245,238,0.75) 50%, rgba(248,245,238,0) 85%)",
  bloomBlend: "normal",
  coverEra: 1, ring: "#141414", disc: "radial-gradient(circle at 50% 40%, #ffffff 0%, #faf8f3 60%, #ece6d8 100%)",
  endBg: "radial-gradient(ellipse 80% 60% at 50% 40%, #232220 0%, #0e0e0d 60%, #060606 100%)", endInk: "#f4f1ea",
  skin: {
    align: "left", upper: false, track: -0.02, lead: 1.08, max: 0.96, mark: "rule", enter: "mask", cut: "columns", card: "press", badge: "square",
    surface: cards(
      { bg: "transparent", ink: "#f4f1ea", muted: "#b5b0a6", accent: "#ff5c5c", alt: "#f2c14e", line: "rgba(244,241,234,0.24)", border: "none", shadow: "none", radius: 0, red: "#ff6b6b", green: "#5fe39a" },
      { bg: "transparent", ink: "#141414", muted: "#5c574e", accent: "#c41f1f", alt: "#1c5d99", line: "rgba(20,20,20,0.22)", border: "none", shadow: "none", radius: 0, red: "#c41f1f", green: "#1b7a3d" },
    ),
    num: () => face("merri"), numWeight: 900,
    caption: { bg: "#141414", ink: "#f8f5ee", hi: "#ff7266", radius: 0 },
  },
};

// ------------------------------------------------------------------ neon: digital night, deep indigo, no glow
const NEON: Look = {
  name: "neon",
  archive: {
    bg0: "#171541", bg1: "#07061a", ink: "#f3f4ff", muted: "#a9acd8", faint: "rgba(140,150,255,0.13)", line: "#5a5ca0",
    accent: "#5ce1ff", alt: "#b197fc", red: "#ff6b81", green: "#4be3a4", gold: "#ffd166", card: "#1d1b4b", glow: "#5ce1ff",
    tissue: "#ff9f96", tissueDark: "#e0647a", capsule: "#ffb9b0", metal: "#c7c9e8", water: "#5ce1ff", shine: "url(#dfGold)",
  },
  modern: {
    bg0: "#2b2180", bg1: "#120c3d", ink: "#ffffff", muted: "#c3c0f0", faint: "rgba(190,190,255,0.15)", line: "#7b78c9",
    accent: "#7df0ff", alt: "#cbb2ff", red: "#ff7d90", green: "#5cf0b0", gold: "#ffdc7a", card: "#352a99", glow: "#7df0ff",
    tissue: "#ffa89f", tissueDark: "#e56f84", capsule: "#ffc4bc", metal: "#d5d6f2", water: "#7df0ff", shine: "url(#dfGoldL)",
  },
  fonts: { get serif() { return face("onest"); }, get head() { return face("onest"); } },
  headFont: () => face("onest"),
  titleFont: () => face("onest"),
  titleWeight: () => 800,
  grad: { dark: ["#3bb8e8", "#5ce1ff", "#e0faff", "#5ce1ff", "#3bb8e8"], light: ["#8f7bff", "#b197fc", "#ece4ff", "#b197fc", "#8f7bff"] },
  glow: () => "drop-shadow(0 14px 24px rgba(3,2,20,0.32))",
  side3d: { dark: ["#1a3a66", "#235486"], light: ["#3b2a99", "#4d3bbd"] },
  rim3d: { dark: "#dff9ff", light: "#efe8ff" },
  face3d: { dark: ["#3bb8e8", "#5ce1ff", "#d6f7ff"], light: ["#8f7bff", "#b197fc", "#ece4ff"] },
  textGrad: "linear-gradient(100deg, #5ce1ff 0%, #8fb8ff 45%, #b197fc 100%)",
  chip: "linear-gradient(100deg, #5ce1ff, #b197fc)", chipInk: "#0b0928",
  bloom: "radial-gradient(ellipse 70% 60% at 50% 50%, rgba(125,120,255,0.55) 0%, rgba(90,80,220,0.3) 45%, rgba(60,50,180,0) 80%)",
  bloomBlend: "screen",
  coverEra: 0, ring: "#5ce1ff", disc: "radial-gradient(circle at 50% 40%, #39339a 0%, #221e66 60%, #14113f 100%)",
  endBg: "radial-gradient(ellipse 80% 60% at 50% 40%, #221f5c 0%, #0f0d33 60%, #07061a 100%)", endInk: "#f3f4ff",
  skin: {
    align: "left", upper: false, track: -0.02, lead: 1.06, max: 1, mark: "gradient", enter: "type", cut: "tiles", card: "ticks", badge: "square",
    surface: cards(
      { bg: "#1d1b4b", ink: "#f3f4ff", muted: "#a9acd8", accent: "#5ce1ff", alt: "#b197fc", line: "rgba(160,165,255,0.2)", border: "1.5px solid rgba(140,150,255,0.34)", shadow: "0 26px 50px rgba(3,2,20,0.4)", radius: 18, red: "#ff6b81", green: "#4be3a4" },
      { bg: "#3a2ea6", ink: "#ffffff", muted: "#cfccf7", accent: "#7df0ff", alt: "#cbb2ff", line: "rgba(210,205,255,0.24)", border: "1.5px solid rgba(190,185,255,0.4)", shadow: "0 26px 50px rgba(10,5,50,0.36)", radius: 18, red: "#ff93a3", green: "#5cf0b0" },
    ),
    num: () => face("mono"), numWeight: 800,
    caption: { bg: "#0d0b2e", ink: "#f3f4ff", hi: "#5ce1ff", radius: 14, border: "2px solid rgba(92,225,255,0.4)" },
  },
};

// ------------------------------------------------------------------ paper: layers of cut paper, teal -> cream
const PAPER: Look = {
  name: "paper",
  archive: {
    bg0: "#22667a", bg1: "#123d4b", ink: "#fff8ea", muted: "#b9d3d6", faint: "rgba(255,248,234,0.13)", line: "#7fb0b8",
    accent: "#ffb703", alt: "#ff8f6b", red: "#ff7b6b", green: "#8fe0a4", gold: "#ffb703", card: "#2c7a90", glow: "#ffd76a",
    tissue: "#ff9f85", tissueDark: "#e0664b", capsule: "#ffb9a3", metal: "#dcd6c7", water: "#8bd3ff", shine: "url(#dfGold)",
  },
  modern: {
    bg0: "#fbf1dc", bg1: "#f0dcb2", ink: "#23303a", muted: "#6d6a5c", faint: "rgba(35,48,58,0.09)", line: "#c9b78f",
    accent: "#e4572e", alt: "#1f7a8c", red: "#d62839", green: "#2f8f5b", gold: "#d98200", card: "#fffdf6", glow: "#ffd76a",
    tissue: "#ff8f73", tissueDark: "#e0583d", capsule: "#d9452b", metal: "#a89f8c", water: "#2a90c0", shine: "url(#dfGoldL)",
  },
  fonts: { get serif() { return face("mont"); }, get head() { return face("mont"); } },
  headFont: () => face("mont"),
  titleFont: () => face("mont"),
  titleWeight: () => 900,
  grad: { dark: ["#f29a00", "#ffb703", "#fff0c2", "#ffb703", "#f29a00"], light: ["#c23f1a", "#e4572e", "#ffb39c", "#e4572e", "#c23f1a"] },
  glow: () => "drop-shadow(0 10px 0 rgba(20,30,30,0.08)) drop-shadow(0 16px 18px rgba(20,30,30,0.18))",
  side3d: { dark: ["#8a5a00", "#b87a00"], light: ["#7a2510", "#a33718"] },
  rim3d: { dark: "#fff3cf", light: "#ffe3d8" },
  face3d: { dark: ["#f29a00", "#ffb703", "#ffe08a"], light: ["#c23f1a", "#e4572e", "#ff9272"] },
  textGrad: "linear-gradient(180deg, #ffd45c 0%, #ffb703 55%, #f29a00 100%)",
  chip: "#e4572e", chipInk: "#ffffff",
  bloom: "radial-gradient(ellipse 70% 60% at 50% 50%, rgba(255,248,234,0.9) 0%, rgba(255,240,210,0.5) 50%, rgba(255,240,210,0) 85%)",
  bloomBlend: "normal",
  coverEra: 1, ring: "#1f7a8c", disc: "radial-gradient(circle at 50% 40%, #ffffff 0%, #fff6e2 60%, #f0dcb2 100%)",
  endBg: "radial-gradient(ellipse 80% 60% at 50% 40%, #2c7a90 0%, #1b5466 60%, #123d4b 100%)", endInk: "#fff8ea",
  skin: {
    align: "left", upper: false, track: -0.02, lead: 1.02, max: 1, mark: "strip", enter: "drop", cut: "sheets", card: "sheet", badge: "round",
    surface: cards(
      { bg: "#fffaf0", ink: "#23303a", muted: "#6d6a5c", accent: "#c8431d", alt: "#1f7a8c", line: "rgba(35,48,58,0.16)", border: "none", shadow: "0 7px 0 rgba(10,30,36,0.16), 0 24px 40px rgba(6,24,30,0.34)", radius: 12, red: "#d62839", green: "#2f8f5b" },
      { bg: "#fffdf6", ink: "#23303a", muted: "#6d6a5c", accent: "#d9481f", alt: "#1f7a8c", line: "rgba(35,48,58,0.16)", border: "none", shadow: "0 7px 0 rgba(120,90,40,0.16), 0 24px 40px rgba(90,64,24,0.22)", radius: 12, red: "#d62839", green: "#2f8f5b" },
    ),
    num: () => face("mont"), numWeight: 900,
    caption: { bg: "#fffdf6", ink: "#23303a", hi: "#d9481f", radius: 10 },
  },
};

// ------------------------------------------------------------------ messenger: a chat, dark wallpaper -> pastel wallpaper
const MESSENGER: Look = {
  name: "messenger",
  archive: {
    bg0: "#17212b", bg1: "#0b131b", ink: "#ffffff", muted: "#9fb4c7", faint: "rgba(140,190,230,0.12)", line: "#4d6377",
    accent: "#5eb5f7", alt: "#8be0a4", red: "#ff6b6b", green: "#5fd38d", gold: "#ffcf5c", card: "#182533", glow: "#5eb5f7",
    tissue: "#ff9f8a", tissueDark: "#e5604a", capsule: "#ffb3a0", metal: "#cfd9e3", water: "#5eb5f7", shine: "url(#dfGold)",
  },
  modern: {
    bg0: "#d7e8f7", bg1: "#b9d6ee", ink: "#0f1c2a", muted: "#4c6275", faint: "rgba(20,70,120,0.10)", line: "#8fb1cc",
    accent: "#1f78c1", alt: "#2e9e5b", red: "#d93a3a", green: "#23924f", gold: "#c77f00", card: "#ffffff", glow: "#8cc8ff",
    tissue: "#ff8a6e", tissueDark: "#e5533a", capsule: "#d9452b", metal: "#8fa3b5", water: "#1f8fe0", shine: "url(#dfGoldL)",
  },
  fonts: { get serif() { return face("inter"); }, get head() { return face("inter"); } },
  headFont: () => face("inter"),
  titleFont: () => face("inter"),
  titleWeight: () => 800,
  grad: { dark: ["#2b90e0", "#5eb5f7", "#d3ecff", "#5eb5f7", "#2b90e0"], light: ["#155f9e", "#1f78c1", "#7dbdf0", "#1f78c1", "#155f9e"] },
  glow: () => "drop-shadow(0 6px 12px rgba(10,30,50,0.16))",
  side3d: { dark: ["#12395c", "#1b5283"], light: ["#5c8db5", "#83aed0"] },
  rim3d: { dark: "#d3ecff", light: "#ffffff" },
  face3d: { dark: ["#2b90e0", "#5eb5f7", "#d3ecff"], light: ["#155f9e", "#1f78c1", "#7dbdf0"] },
  textGrad: "linear-gradient(180deg, #a9d8ff 0%, #5eb5f7 60%, #2b90e0 100%)",
  chip: "#1f78c1", chipInk: "#ffffff",
  bloom: "radial-gradient(ellipse 70% 60% at 50% 50%, rgba(255,255,255,0.7) 0%, rgba(200,228,250,0.4) 50%, rgba(200,228,250,0) 85%)",
  bloomBlend: "normal",
  coverEra: 1, ring: "#1f78c1", disc: "radial-gradient(circle at 50% 40%, #ffffff 0%, #f1f8fe 60%, #cfe4f6 100%)",
  endBg: "radial-gradient(ellipse 80% 60% at 50% 40%, #223242 0%, #17212b 60%, #0b131b 100%)", endInk: "#ffffff",
  skin: {
    align: "left", upper: false, track: -0.025, lead: 1.06, max: 0.96, mark: "pill", enter: "pop", cut: "swipe", card: "bubble", badge: "round",
    surface: cards(
      { bg: "#223344", ink: "#ffffff", muted: "#a9bccd", accent: "#6cbcfa", alt: "#ffc46b", line: "rgba(255,255,255,0.12)", border: "none", shadow: "0 3px 8px rgba(0,0,0,0.3)", radius: 38, red: "#ff7d7d", green: "#6fdc9a" },
      { bg: "#ffffff", ink: "#0f1c2a", muted: "#566b7d", accent: "#1f78c1", alt: "#a85400", line: "rgba(15,40,70,0.12)", border: "none", shadow: "0 3px 8px rgba(20,50,80,0.16)", radius: 38, red: "#d93a3a", green: "#23924f" },
    ),
    num: () => face("inter"), numWeight: 900,
    caption: { bg: "#1f78c1", ink: "#ffffff", hi: "#ffe27a", radius: 34 },
  },
};

// ------------------------------------------------------------------ dusk: a whole sky that follows the hour
const DUSK: Look = {
  name: "dusk",
  archive: {
    bg0: "#16235c", bg1: "#060a24", ink: "#ffffff", muted: "#b9c4ea", faint: "rgba(190,205,255,0.13)", line: "#6c7bb5",
    accent: "#ffc56b", alt: "#8fb7ff", red: "#ff8f7d", green: "#8fe6b8", gold: "#ffc56b", card: "#1d2b69", glow: "#ffc56b",
    tissue: "#ff9f8a", tissueDark: "#e0604a", capsule: "#ffb9a6", metal: "#d3daf2", water: "#8fb7ff", shine: "url(#dfGold)",
  },
  modern: {
    bg0: "#5c5fa8", bg1: "#c96a5b", ink: "#ffffff", muted: "#ece0f2", faint: "rgba(255,255,255,0.16)", line: "#c3a9cf",
    accent: "#ffdd94", alt: "#bfd4ff", red: "#ffb0a0", green: "#b6f2cf", gold: "#ffdd94", card: "#6f6bb0", glow: "#ffdd94",
    tissue: "#ffab98", tissueDark: "#e6705a", capsule: "#ffc6b6", metal: "#e6e3f3", water: "#bfd4ff", shine: "url(#dfGoldL)",
  },
  fonts: { get serif() { return face("golos"); }, get head() { return face("golos"); } },
  headFont: () => face("golos"),
  titleFont: () => face("golos"),
  titleWeight: () => 700,
  grad: { dark: ["#f0a640", "#ffc56b", "#fff1d6", "#ffc56b", "#f0a640"], light: ["#ffc870", "#ffdd94", "#fffaf0", "#ffdd94", "#ffc870"] },
  glow: () => "drop-shadow(0 12px 22px rgba(4,6,30,0.30))",
  side3d: { dark: ["#7a4d12", "#a86c1e"], light: ["#a0683a", "#c98d58"] },
  rim3d: { dark: "#fff1d6", light: "#ffffff" },
  face3d: { dark: ["#f0a640", "#ffc56b", "#fff1d6"], light: ["#ffc870", "#ffdd94", "#fffaf0"] },
  textGrad: "linear-gradient(180deg, #fff0cf 0%, #ffc56b 60%, #f7a94a 100%)",
  chip: "linear-gradient(100deg, #ffc56b, #ffdf9f)", chipInk: "#141b45",
  bloom: "radial-gradient(ellipse 70% 60% at 50% 50%, rgba(255,214,160,0.45) 0%, rgba(255,180,120,0.22) 50%, rgba(255,180,120,0) 85%)",
  bloomBlend: "screen",
  coverEra: 0, ring: "#ffc56b", disc: "radial-gradient(circle at 50% 30%, #3b4fa6 0%, #1f2d72 60%, #101a4a 100%)",
  endBg: "linear-gradient(180deg, #0a1035 0%, #1b2761 55%, #44407f 100%)", endInk: "#ffffff",
  skin: {
    align: "center", upper: false, track: -0.01, lead: 1.1, max: 0.96, mark: "warm", enter: "drift", cut: "drift", card: "frost", badge: "soft",
    surface: cards(
      { bg: "rgba(40,56,130,0.72)", ink: "#ffffff", muted: "#c9d2f2", accent: "#ffc56b", alt: "#8fb4ff", line: "rgba(255,255,255,0.18)", border: "1.5px solid rgba(255,255,255,0.2)", shadow: "0 26px 50px rgba(4,6,30,0.3)", radius: 34, red: "#ffa294", green: "#a5efc8" },
      { bg: "rgba(74,66,140,0.7)", ink: "#ffffff", muted: "#eadff2", accent: "#ffdd94", alt: "#a5b8ff", line: "rgba(255,255,255,0.24)", border: "1.5px solid rgba(255,255,255,0.28)", shadow: "0 26px 50px rgba(40,14,50,0.26)", radius: 34, red: "#ffc0b3", green: "#c4f7da" },
    ),
    num: () => face("golos"), numWeight: 700,
    caption: { bg: "rgba(8,12,40,0.7)", ink: "#ffffff", hi: "#ffc56b", radius: 30 },
  },
};

// ------------------------------------------------------------------ hazard: warning signs, near-black -> safety yellow
const HAZARD: Look = {
  name: "hazard",
  archive: {
    bg0: "#232323", bg1: "#0f0f0f", ink: "#ffffff", muted: "#b8b8b0", faint: "rgba(255,210,31,0.12)", line: "#7a7a70",
    accent: "#ffd21f", alt: "#ff8a1f", red: "#ff5a4d", green: "#59d98c", gold: "#ffd21f", card: "#2b2b2a", glow: "#ffd21f",
    tissue: "#ff9f84", tissueDark: "#e0604a", capsule: "#ffb8a3", metal: "#cfcfc8", water: "#5ac8ff", shine: "url(#dfGold)",
  },
  modern: {
    bg0: "#ffd93b", bg1: "#f7c400", ink: "#161616", muted: "#5d4f10", faint: "rgba(0,0,0,0.09)", line: "#a88a10",
    accent: "#161616", alt: "#c62828", red: "#c62828", green: "#1d7a43", gold: "#161616", card: "#fff6cf", glow: "#ffe98a",
    tissue: "#ff8f70", tissueDark: "#d94a30", capsule: "#c23a22", metal: "#6b675a", water: "#0b6fb8", shine: "url(#dfGoldL)",
  },
  fonts: { get serif() { return face("oswald"); }, get head() { return face("oswald"); } },
  headFont: () => face("oswald"),
  titleFont: () => face("oswald"),
  titleWeight: () => 700,
  grad: { dark: ["#e8b400", "#ffd21f", "#fff3b8", "#ffd21f", "#e8b400"], light: ["#161616", "#333333", "#7a7a7a", "#333333", "#161616"] },
  glow: () => "drop-shadow(0 12px 18px rgba(0,0,0,0.22))",
  side3d: { dark: ["#6b5200", "#947200"], light: ["#5f5200", "#857300"] },
  rim3d: { dark: "#fff3b8", light: "#fff8d6" },
  face3d: { dark: ["#e8b400", "#ffd21f", "#ffe98a"], light: ["#161616", "#2c2c2c", "#4a4a4a"] },
  textGrad: "linear-gradient(180deg, #ffe466 0%, #ffd21f 60%, #f0bb00 100%)",
  chip: "#161616", chipInk: "#ffd21f",
  bloom: "radial-gradient(ellipse 70% 60% at 50% 50%, rgba(255,226,90,0.5) 0%, rgba(255,210,31,0.25) 50%, rgba(255,210,31,0) 85%)",
  bloomBlend: "normal",
  coverEra: 1, ring: "#161616", disc: "radial-gradient(circle at 50% 40%, #fffdf2 0%, #fff3bd 60%, #ffe88a 100%)",
  endBg: "radial-gradient(ellipse 80% 60% at 50% 40%, #2c2c2a 0%, #191919 60%, #0f0f0f 100%)", endInk: "#ffffff",
  skin: {
    align: "left", upper: true, track: 0, lead: 1.06, max: 1.12, mark: "tape", enter: "stamp", cut: "stripes", card: "sign", badge: "sign",
    surface: cards(
      { bg: "#2b2b2a", ink: "#ffffff", muted: "#c5c5bc", accent: "#ffd21f", alt: "#ff7a3d", line: "rgba(255,255,255,0.16)", border: "none", shadow: "0 18px 34px rgba(0,0,0,0.4)", radius: 14, red: "#ff6f63", green: "#6be39b" },
      { bg: "#161616", ink: "#ffffff", muted: "#c5c5bc", accent: "#ffd21f", alt: "#ff7a3d", line: "rgba(255,255,255,0.16)", border: "none", shadow: "0 18px 34px rgba(90,70,0,0.34)", radius: 14, red: "#ff6f63", green: "#6be39b" },
    ),
    num: () => face("oswald"), numWeight: 700,
    caption: { bg: "#161616", ink: "#ffffff", hi: "#ffd21f", radius: 8, upper: true },
  },
};

// ------------------------------------------------------------------ arena: two corners, blue against orange
const ARENA: Look = {
  name: "arena",
  archive: {
    bg0: "#2458ea", bg1: "#10309c", ink: "#ffffff", muted: "#cfdcff", faint: "rgba(255,255,255,0.14)", line: "#8fabff",
    accent: "#ffe14d", alt: "#ff9a5c", red: "#ff8b7a", green: "#7df0b0", gold: "#ffe14d", card: "#1b44c4", glow: "#ffe14d",
    tissue: "#ffa18a", tissueDark: "#e3614a", capsule: "#ffbba8", metal: "#dbe3fb", water: "#8fd6ff", shine: "url(#dfGold)",
  },
  modern: {
    bg0: "#ee5f1d", bg1: "#ab3503", ink: "#ffffff", muted: "#ffe0cf", faint: "rgba(255,255,255,0.16)", line: "#ffb894",
    accent: "#ffe14d", alt: "#bcd1ff", red: "#ffd0c4", green: "#c9ffd9", gold: "#ffe14d", card: "#cf4a0d", glow: "#ffe14d",
    tissue: "#ffb29c", tissueDark: "#ffd8cb", capsule: "#ffe3da", metal: "#ffe9de", water: "#d2ecff", shine: "url(#dfGoldL)",
  },
  fonts: { get serif() { return face("exo"); }, get head() { return face("exo"); } },
  headFont: () => face("exo"),
  titleFont: () => face("exo"),
  titleWeight: () => 900,
  grad: { dark: ["#ffc400", "#ffe14d", "#fffbe0", "#ffe14d", "#ffc400"], light: ["#ffc400", "#ffe14d", "#fffbe0", "#ffe14d", "#ffc400"] },
  glow: () => "drop-shadow(0 14px 22px rgba(5,12,50,0.30))",
  side3d: { dark: ["#8a6d00", "#b89300"], light: ["#7a4a00", "#a86a00"] },
  rim3d: { dark: "#fffbe0", light: "#fffbe0" },
  face3d: { dark: ["#ffc400", "#ffe14d", "#fff6bf"], light: ["#ffc400", "#ffe14d", "#fff6bf"] },
  textGrad: "linear-gradient(180deg, #fff3a6 0%, #ffe14d 60%, #ffcb1f 100%)",
  chip: "#ffe14d", chipInk: "#101a3a",
  bloom: "radial-gradient(ellipse 70% 60% at 50% 50%, rgba(255,240,150,0.45) 0%, rgba(255,225,77,0.2) 50%, rgba(255,225,77,0) 85%)",
  bloomBlend: "normal",
  coverEra: 0, ring: "#ffe14d", disc: "radial-gradient(circle at 50% 40%, #ffffff 0%, #eef3ff 60%, #cfdcff 100%)",
  endBg: "linear-gradient(115deg, #2458ea 0%, #1b44c4 49.8%, #d9540f 50.2%, #ee5f1d 100%)", endInk: "#ffffff",
  skin: {
    align: "center", upper: true, track: -0.01, lead: 1.12, max: 1.04, mark: "side", enter: "slide", cut: "halves", card: "skew", badge: "square",
    surface: cards(
      { bg: "#ffffff", ink: "#101a3a", muted: "#56618a", accent: "#1746d1", alt: "#d9480f", line: "rgba(16,26,58,0.14)", border: "none", shadow: "0 22px 40px rgba(5,12,50,0.32)", radius: 16, red: "#cf2f2f", green: "#14854a" },
      { bg: "#ffffff", ink: "#101a3a", muted: "#56618a", accent: "#1746d1", alt: "#d9480f", line: "rgba(16,26,58,0.14)", border: "none", shadow: "0 22px 40px rgba(60,16,0,0.32)", radius: 16, red: "#cf2f2f", green: "#14854a" },
    ),
    num: () => face("exo"), numWeight: 900,
    caption: { bg: "#ffffff", ink: "#101a3a", hi: "#d9480f", radius: 12 },
  },
};

// ------------------------------------------------------------------ confetti: a quiz show, a new vivid colour every scene
/** The solid colours a confetti video walks through, one per scene (backdrops.tsx, cuts.tsx). */
export const CONFETTI_BG = ["#6c3ce9", "#d92d7c", "#1b6fe0", "#00806c", "#d9560f"];
const CONFETTI: Look = {
  name: "confetti",
  archive: {
    bg0: "#6c3ce9", bg1: "#5327c7", ink: "#ffffff", muted: "#e6dcff", faint: "rgba(255,255,255,0.16)", line: "#c3aeff",
    accent: "#ffe14d", alt: "#7ce8ff", red: "#ffb3b8", green: "#b8f7cf", gold: "#ffe14d", card: "#7f53ef", glow: "#ffe14d",
    tissue: "#ffb09c", tissueDark: "#ff7d64", capsule: "#ffd0c4", metal: "#ece6ff", water: "#7ce8ff", shine: "url(#dfGold)",
  },
  modern: {
    bg0: "#d92d7c", bg1: "#b51c62", ink: "#ffffff", muted: "#ffdcec", faint: "rgba(255,255,255,0.17)", line: "#ffb0d2",
    accent: "#ffe14d", alt: "#b9f0ff", red: "#ffd3d6", green: "#d0ffdf", gold: "#ffe14d", card: "#e2508f", glow: "#ffe14d",
    tissue: "#ffc2b2", tissueDark: "#ff9680", capsule: "#ffdcd3", metal: "#ffe9f2", water: "#b9f0ff", shine: "url(#dfGoldL)",
  },
  fonts: { get serif() { return FONT_HEAD; }, get head() { return FONT_HEAD; } },
  headFont: () => FONT_HEAD,
  titleFont: () => FONT_HEAD,
  titleWeight: () => 900,
  grad: { dark: ["#ffc400", "#ffe14d", "#fffbe0", "#ffe14d", "#ffc400"], light: ["#ffc400", "#ffe14d", "#fffbe0", "#ffe14d", "#ffc400"] },
  glow: () => "drop-shadow(0 12px 0 rgba(20,5,50,0.10))",
  side3d: { dark: ["#8a6d00", "#b89300"], light: ["#8a6d00", "#b89300"] },
  rim3d: { dark: "#fffbe0", light: "#fffbe0" },
  face3d: { dark: ["#ffc400", "#ffe14d", "#fff6bf"], light: ["#ffc400", "#ffe14d", "#fff6bf"] },
  textGrad: "linear-gradient(180deg, #fff3a6 0%, #ffe14d 60%, #ffcb1f 100%)",
  chip: "#ffe14d", chipInk: "#23123f",
  bloom: "radial-gradient(ellipse 70% 60% at 50% 50%, rgba(255,255,255,0.4) 0%, rgba(255,255,255,0.16) 50%, rgba(255,255,255,0) 85%)",
  bloomBlend: "normal",
  coverEra: 0, ring: "#ffe14d", disc: "radial-gradient(circle at 50% 40%, #ffffff 0%, #fbf7ff 60%, #e6dcff 100%)",
  endBg: "linear-gradient(180deg, #7443f0 0%, #6c3ce9 55%, #5327c7 100%)", endInk: "#ffffff",
  skin: {
    align: "center", upper: false, track: -0.015, lead: 1.04, max: 1.02, mark: "block", enter: "pop", cut: "blob", card: "pop", badge: "blob",
    surface: cards(
      { bg: "#ffffff", ink: "#23123f", muted: "#6a5d85", accent: "#5b2fd6", alt: "#c41f6a", line: "rgba(35,18,63,0.12)", border: "none", shadow: "0 14px 0 rgba(25,8,60,0.2)", radius: 46, red: "#cf2f3b", green: "#13834c" },
      { bg: "#ffffff", ink: "#23123f", muted: "#6a5d85", accent: "#c41f6a", alt: "#5b2fd6", line: "rgba(35,18,63,0.12)", border: "none", shadow: "0 14px 0 rgba(60,5,30,0.2)", radius: 46, red: "#cf2f3b", green: "#13834c" },
    ),
    num: () => FONT_HEAD, numWeight: 900,
    caption: { bg: "#ffffff", ink: "#23123f", hi: "#c41f6a", radius: 38 },
  },
};

export const LOOKS: Record<DocStyle, Look> = {
  golden: GOLDEN, lumen: LUMEN, notebook: NOTEBOOK, atlas: ATLAS, editorial: EDITORIAL,
  neon: NEON, paper: PAPER, messenger: MESSENGER, dusk: DUSK, hazard: HAZARD, arena: ARENA, confetti: CONFETTI,
};
