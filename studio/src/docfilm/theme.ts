/**
 * DocFilm looks: one film, two eras, five unique styles (studio/styles.json, templates/youtube/).
 *   era   archive (old methods) and modern (laser era); every colour an object uses comes from `pal(mix)`,
 *         so the "burn" shots can move between them.
 *   style golden (default) · lumen · notebook · atlas · editorial: `"style"` in shots.json. A style swaps only
 *         the palettes, fonts, glow, backdrop, headline, chapter pill, numerals and cover; every catalogue object
 *         is shared. One film renders in one style: the root composition calls `setDocStyle` before its children
 *         render, and `pal`, `headFont`, `F` and `look()` read it.
 */
import { loadFont as loadPTSerif } from "@remotion/google-fonts/PTSerif";
import { loadFont as loadPTMono } from "@remotion/google-fonts/PTMono";
import { loadFont as loadInter } from "@remotion/google-fonts/Inter";
import { loadFont as loadCaveat } from "@remotion/google-fonts/Caveat";
import { loadFont as loadManrope } from "@remotion/google-fonts/Manrope";
import { loadFont as loadMerriweather } from "@remotion/google-fonts/Merriweather";
import { FONT_BODY, FONT_HEAD, mix } from "../medkit/theme";

// Uzbek Cyrillic needs ў қ ғ ҳ -> cyrillic-ext subset.
const SUB = ["cyrillic", "cyrillic-ext", "latin", "latin-ext"] as const;
const serif = loadPTSerif("normal", { weights: ["400", "700"], subsets: ["cyrillic", "cyrillic-ext", "latin"] });
const mono = loadPTMono("normal", { weights: ["400"], subsets: ["cyrillic", "cyrillic-ext", "latin"] });
const inter = loadInter("normal", { weights: ["500", "600", "700", "800", "900"], subsets: [...SUB] });
const caveat = loadCaveat("normal", { weights: ["500", "600", "700"], subsets: [...SUB] });
const manrope = loadManrope("normal", { weights: ["500", "600", "700", "800"], subsets: [...SUB] });
const merri = loadMerriweather("normal", { weights: ["400", "700", "900"], subsets: [...SUB] });

export type Pal = {
  bg0: string; bg1: string; ink: string; muted: string; faint: string; line: string;
  accent: string; red: string; green: string; gold: string; card: string; glow: string;
  tissue: string; tissueDark: string; capsule: string; metal: string; water: string;
  /** Polished gold with a moving highlight (SVG paint server, see GoldDefs in kit.tsx). SVG fill/stroke only. */
  shine: string;
};

export type DocStyle = "golden" | "lumen" | "notebook" | "atlas" | "editorial";
export const DOC_STYLES: DocStyle[] = ["golden", "lumen", "notebook", "atlas", "editorial"];

export type Look = {
  name: DocStyle;
  archive: Pal;
  modern: Pal;
  /** fonts: `serif` = the archive-era / title face, `head` = labels and the modern era */
  fonts: { serif: string; head: string };
  /** label face per era (objects) and the headline face per era */
  headFont: (m: number) => string;
  titleFont: (m: number) => string;
  titleWeight: (m: number) => number;
  /** the headline treatment */
  headline: "sweep" | "clean" | "marker" | "plate" | "press";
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
};

// ------------------------------------------------------------------ golden (the original DocFilm look)
/** Old methods: warm premium black, white type, bright polished gold; vivid object colours. */
export const ARCHIVE: Pal = {
  bg0: "#1d150a", bg1: "#060403", ink: "#ffffff", muted: "#bdb4a3", faint: "rgba(255,226,170,0.14)", line: "#968a72",
  accent: "#ffc94a", red: "#ff4d5e", green: "#2ef29a", gold: "#ffc94a", card: "#17120b", glow: "#ffd56b",
  tissue: "#ff9a7b", tissueDark: "#e2603f", capsule: "#ffb89e", metal: "#e2ddd3", water: "#3fd0ff",
  shine: "url(#dfGold)",
};

/** Laser era: warm ivory/champagne light, near-black type, rich gold; vivid object colours. */
export const MODERN: Pal = {
  bg0: "#fffaf0", bg1: "#f3e1b6", ink: "#15110a", muted: "#7c715d", faint: "rgba(90,60,10,0.11)", line: "#bba67a",
  accent: "#c98a00", red: "#ff2e4a", green: "#00c26e", gold: "#c98a00", card: "#ffffff", glow: "#ffc23d",
  tissue: "#ff8a66", tissueDark: "#e5533a", capsule: "#d9452b", metal: "#aaa59c", water: "#12b2ff",
  shine: "url(#dfGoldL)",
};

const GOLDEN: Look = {
  name: "golden", archive: ARCHIVE, modern: MODERN,
  fonts: { serif: serif.fontFamily, head: FONT_HEAD },
  headFont: (m) => (m < 0.5 ? serif.fontFamily : FONT_HEAD),
  titleFont: (m) => (m < 0.5 ? serif.fontFamily : FONT_HEAD),
  titleWeight: (m) => (m < 0.5 ? 700 : 900),
  headline: "sweep",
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
};

// ------------------------------------------------------------------ lumen: clean Apple keynote, graphite -> white, blue
const LUMEN: Look = {
  name: "lumen",
  archive: {
    bg0: "#2c2c2e", bg1: "#0b0b0c", ink: "#f5f5f7", muted: "#a1a1a6", faint: "rgba(255,255,255,0.10)", line: "#6e6e73",
    accent: "#2997ff", red: "#ff453a", green: "#30d158", gold: "#64d2ff", card: "#1c1c1e", glow: "#2997ff",
    tissue: "#ff9f8a", tissueDark: "#e5604a", capsule: "#ffb3a0", metal: "#d1d1d6", water: "#64d2ff", shine: "url(#dfGold)",
  },
  modern: {
    bg0: "#ffffff", bg1: "#e6ebf2", ink: "#1d1d1f", muted: "#6e6e73", faint: "rgba(0,40,120,0.08)", line: "#c7c7cc",
    accent: "#0071e3", red: "#ff3b30", green: "#1fb860", gold: "#0071e3", card: "#ffffff", glow: "#7ab8ff",
    tissue: "#ff8a6e", tissueDark: "#e5533a", capsule: "#d9452b", metal: "#aeaeb2", water: "#0a84ff", shine: "url(#dfGoldL)",
  },
  fonts: { serif: inter.fontFamily, head: inter.fontFamily },
  headFont: () => inter.fontFamily,
  titleFont: () => inter.fontFamily,
  titleWeight: () => 800,
  headline: "clean",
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
};

// ------------------------------------------------------------------ notebook: a doctor's notebook, aged paper -> clean page
const NOTEBOOK: Look = {
  name: "notebook",
  archive: {
    bg0: "#f1e4c6", bg1: "#d8c196", ink: "#3a2a1a", muted: "#7a6448", faint: "rgba(90,60,20,0.12)", line: "#a88b62",
    accent: "#b4442c", red: "#c0392b", green: "#2e8b57", gold: "#b86e0a", card: "#fbf4e2", glow: "#e8c27a",
    tissue: "#e8907a", tissueDark: "#c4583f", capsule: "#e9a58f", metal: "#9c9488", water: "#3a7bd5", shine: "url(#dfGold)",
  },
  modern: {
    bg0: "#fffdf7", bg1: "#f2e9d4", ink: "#1f2a44", muted: "#5f6b80", faint: "rgba(31,42,68,0.08)", line: "#b9c2d3",
    accent: "#0f8b8d", red: "#e4572e", green: "#2fa84f", gold: "#d17f00", card: "#ffffff", glow: "#ffe066",
    tissue: "#ff8f73", tissueDark: "#e0583d", capsule: "#d9452b", metal: "#a3a8b3", water: "#2b7de9", shine: "url(#dfGoldL)",
  },
  fonts: { serif: FONT_HEAD, head: FONT_HEAD }, // Caveat only for titles: handwritten digits read badly
  headFont: () => FONT_HEAD,
  titleFont: () => caveat.fontFamily,
  titleWeight: () => 700,
  headline: "marker",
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
};

// ------------------------------------------------------------------ atlas: medical atlas plate, deep navy -> pale plate, cyan
const ATLAS: Look = {
  name: "atlas",
  archive: {
    bg0: "#12264a", bg1: "#040a18", ink: "#eef5ff", muted: "#9fb3cf", faint: "rgba(120,190,255,0.12)", line: "#5b7aa6",
    accent: "#5ad1ff", red: "#ff5d73", green: "#3ee6a8", gold: "#5ad1ff", card: "#0c1a33", glow: "#5ad1ff",
    tissue: "#ff9a8b", tissueDark: "#e2604f", capsule: "#ffb4a5", metal: "#c9d6e8", water: "#5ad1ff", shine: "url(#dfGold)",
  },
  modern: {
    bg0: "#f7fbff", bg1: "#d6e4f3", ink: "#0c1a33", muted: "#56708f", faint: "rgba(20,80,160,0.09)", line: "#a9bdd6",
    accent: "#1474d4", red: "#e5384f", green: "#0fa678", gold: "#1474d4", card: "#ffffff", glow: "#8cc8ff",
    tissue: "#ff8a74", tissueDark: "#d94f38", capsule: "#d9452b", metal: "#9fb0c4", water: "#1a9cf0", shine: "url(#dfGoldL)",
  },
  fonts: { serif: manrope.fontFamily, head: manrope.fontFamily },
  headFont: () => manrope.fontFamily,
  titleFont: () => manrope.fontFamily,
  titleWeight: () => 800,
  headline: "plate",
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
};

// ------------------------------------------------------------------ editorial: magazine print, black -> newsprint, red
const EDITORIAL: Look = {
  name: "editorial",
  archive: {
    bg0: "#1c1b19", bg1: "#060606", ink: "#f4f1ea", muted: "#a8a39a", faint: "rgba(255,255,255,0.09)", line: "#77726a",
    accent: "#ff4d4d", red: "#ff4d4d", green: "#3ddc84", gold: "#f2c14e", card: "#151514", glow: "#ff8a7a",
    tissue: "#ff9a84", tissueDark: "#e2604a", capsule: "#ffb4a2", metal: "#d6d2ca", water: "#4cc3ff", shine: "url(#dfGold)",
  },
  modern: {
    bg0: "#f8f5ee", bg1: "#e7e0d0", ink: "#141414", muted: "#6b665d", faint: "rgba(0,0,0,0.07)", line: "#b5ae9f",
    accent: "#d62828", red: "#d62828", green: "#22914a", gold: "#b07d0a", card: "#ffffff", glow: "#f2c94c",
    tissue: "#ff8a6e", tissueDark: "#e0533a", capsule: "#d9452b", metal: "#a7a196", water: "#1c8fdc", shine: "url(#dfGoldL)",
  },
  fonts: { serif: merri.fontFamily, head: inter.fontFamily },
  headFont: (m) => (m < 0.5 ? merri.fontFamily : inter.fontFamily),
  titleFont: () => merri.fontFamily,
  titleWeight: () => 900,
  headline: "press",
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
};

export const LOOKS: Record<DocStyle, Look> = { golden: GOLDEN, lumen: LUMEN, notebook: NOTEBOOK, atlas: ATLAS, editorial: EDITORIAL };

let ACTIVE: Look = GOLDEN;

/** Called by the root compositions (DocFilm, DocReel, DocCover) with props.style; unknown names stop the render. */
export function setDocStyle(name?: string | null): Look {
  const key = (name || "golden") as DocStyle;
  const l = LOOKS[key];
  if (!l) throw new Error(`DocFilm: unknown style '${name}'. Styles: ${DOC_STYLES.join(", ")}`);
  ACTIVE = l;
  return l;
}

/** The active style. */
export const look = (): Look => ACTIVE;

export const F = {
  /** archive-era / title face of the active style (PT Serif in golden) */
  get serif() {
    return ACTIVE.fonts.serif;
  },
  mono: mono.fontFamily,
  /** label face of the active style (Nunito in golden) */
  get head() {
    return ACTIVE.fonts.head;
  },
  body: FONT_BODY,
};

const parseRgba = (c: string) => {
  const m = c.match(/rgba\(([^)]+)\)/);
  return m ? m[1].split(",").map(Number) : null;
};

/** Palette between archive (0) and modern (1) of the active style. */
export function pal(m: number): Pal {
  const k = Math.max(0, Math.min(1, m));
  const A = ACTIVE.archive;
  const B = ACTIVE.modern;
  if (k <= 0) return A;
  if (k >= 1) return B;
  const out = {} as Pal;
  for (const key of Object.keys(A) as (keyof Pal)[]) {
    const a = A[key];
    const b = B[key];
    if (a.startsWith("url(")) {
      out[key] = k < 0.5 ? a : b;
      continue;
    }
    const ra = parseRgba(a);
    const rb = parseRgba(b);
    if (ra && rb) {
      const v = ra.map((x, i) => x + (rb[i] - x) * k);
      out[key] = `rgba(${Math.round(v[0])},${Math.round(v[1])},${Math.round(v[2])},${v[3].toFixed(3)})`;
    } else {
      out[key] = mix(a, b, k);
    }
  }
  return out;
}

/** Label face per era of the active style (golden: serif for the archive, the brand sans for the laser era). */
export const headFont = (m: number) => ACTIVE.headFont(m);
