/**
 * DocFilm look: two eras of one documentary.
 *   archive  warm premium black, white type, polished gold   (open surgery, TUR)
 *   modern   warm ivory/champagne, black type, rich gold     (HoLEP, MiLEP)
 * Every colour an object uses comes from `pal(mix)`, so the "burn" shots can move between them.
 */
import { loadFont as loadPTSerif } from "@remotion/google-fonts/PTSerif";
import { loadFont as loadPTMono } from "@remotion/google-fonts/PTMono";
import { FONT_BODY, FONT_HEAD, mix } from "../medkit/theme";

// Uzbek Cyrillic needs ў қ ғ ҳ -> cyrillic-ext subset (Rule 14.4).
const serif = loadPTSerif("normal", { weights: ["400", "700"], subsets: ["cyrillic", "cyrillic-ext", "latin"] });
const mono = loadPTMono("normal", { weights: ["400"], subsets: ["cyrillic", "cyrillic-ext", "latin"] });

export const F = {
  serif: serif.fontFamily,
  mono: mono.fontFamily,
  head: FONT_HEAD,
  body: FONT_BODY,
};

export type Pal = {
  bg0: string; bg1: string; ink: string; muted: string; faint: string; line: string;
  accent: string; red: string; green: string; gold: string; card: string; glow: string;
  tissue: string; tissueDark: string; capsule: string; metal: string; water: string;
  /** Polished gold with a moving highlight (SVG paint server, see GoldDefs in kit.tsx). SVG fill/stroke only. */
  shine: string;
};

/** Old methods: warm premium black, white type, bright polished gold; vivid object colours.
 *  (owner 2026-12-09: premium, gold, bright and glowing, viral-video look). */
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

const keys = Object.keys(ARCHIVE) as (keyof Pal)[];
const parseRgba = (c: string) => {
  const m = c.match(/rgba\(([^)]+)\)/);
  return m ? m[1].split(",").map(Number) : null;
};

/** Palette between archive (0) and modern (1). */
export function pal(m: number): Pal {
  const k = Math.max(0, Math.min(1, m));
  if (k <= 0) return ARCHIVE;
  if (k >= 1) return MODERN;
  const out = {} as Pal;
  for (const key of keys) {
    const a = ARCHIVE[key];
    const b = MODERN[key];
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

/** Headline face per era: serif for the archive, the brand sans for the laser era. */
export const headFont = (m: number) => (m < 0.5 ? F.serif : F.head);
