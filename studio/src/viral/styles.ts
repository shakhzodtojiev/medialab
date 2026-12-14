/**
 * Ten viral template looks. Each one has its own font, palette, backdrop, word animation, highlight and cut,
 * so no two templates look alike. All fonts carry the cyrillic-ext subset (Uzbek ў қ ғ ҳ).
 */
import { loadFont as montserrat } from "@remotion/google-fonts/Montserrat";
import { loadFont as tektur } from "@remotion/google-fonts/Tektur";
import { loadFont as onest } from "@remotion/google-fonts/Onest";
import { loadFont as robotoCondensed } from "@remotion/google-fonts/RobotoCondensed";
import { loadFont as montAlt } from "@remotion/google-fonts/MontserratAlternates";
import { loadFont as inter } from "@remotion/google-fonts/Inter";
import { loadFont as golos } from "@remotion/google-fonts/GolosText";
import { loadFont as oswald } from "@remotion/google-fonts/Oswald";
import { loadFont as exo2 } from "@remotion/google-fonts/Exo2";
import { loadFont as nunito } from "@remotion/google-fonts/Nunito";

const SUB = ["cyrillic", "cyrillic-ext", "latin"] as const;
type Loader = () => { fontFamily: string };

/** Every font here was checked for Қ Ғ Ҳ Ў glyphs (Unbounded, Rubik, Manrope, Jura, Comfortaa lack some).
 *  Fonts load on first use only, so a template does not wait for the other nine fonts. */
const FONTS: Record<string, Loader> = {
  sunburst: () => montserrat("normal", { weights: ["700", "900"], subsets: [...SUB] }),
  neon: () => tektur("normal", { weights: ["500", "800"], subsets: [...SUB] }),
  paper: () => onest("normal", { weights: ["500", "800"], subsets: [...SUB] }),
  glitch: () => robotoCondensed("normal", { weights: ["500", "900"], subsets: [...SUB] }),
  bokeh: () => montAlt("normal", { weights: ["500", "800"], subsets: [...SUB] }),
  messenger: () => inter("normal", { weights: ["500", "700", "800"], subsets: [...SUB] }),
  dusk: () => golos("normal", { weights: ["500", "800"], subsets: [...SUB] }),
  hazard: () => oswald("normal", { weights: ["500", "700"], subsets: [...SUB] }),
  arena: () => exo2("italic", { weights: ["600", "900"], subsets: [...SUB] }),
  confetti: () => nunito("normal", { weights: ["700", "900"], subsets: [...SUB] }),
};
const loaded: Record<string, string> = {};
export const fontOf = (id: string): string => (loaded[id] ??= (FONTS[id] ?? FONTS.sunburst)().fontFamily);

export type Backdrop = "rays" | "synth" | "paper" | "scan" | "split" | "chat" | "sky" | "hazard" | "versus" | "pop";
export type TextAnim = "pop" | "slide" | "stamp" | "glitch" | "rise" | "type" | "wave" | "slam" | "whip";
export type Highlight = "box" | "gradient" | "marker" | "color" | "glow" | "bubble" | "underline" | "tape" | "outline";
export type Cut = "punch" | "whip" | "fade" | "glitch" | "wipe" | "slideUp" | "dissolve" | "slam" | "flash" | "bounce";

export type Style = {
  /** the style's unique name: a spec picks its look with `style: "<id>"`, Studio ids are `<id>-reel` …;
   *  also the sound folder (public/sfx/viral/<id>) and the key of per-style switches */
  id: string;
  /** the id used before 2026-12-13 (savol, top3 …): still accepted so older specs keep rendering */
  legacyId?: string;
  /** Cyrillic name shown in the Studio list and the catalogue. */
  name: string;
  weight: number;
  /** average glyph width in em at this weight and case (for fitting text) */
  cw: number;
  italic?: boolean;
  upper: boolean;
  bg: string; bg2: string; ink: string; muted: string;
  accent: string; accent2: string; accentInk: string;
  good: string; bad: string;
  panel: string; panelInk: string;
  /** side colour of the extruded 3D type (DocFilm's Text3D look in the template's own palette) */
  edge: string;
  /** DocFilm objects draw on a dark (archive) or light (modern) palette. */
  dark: boolean;
  backdrop: Backdrop; anim: TextAnim; hi: Highlight; cut: Cut;
};

const S = (s: Omit<Style, "muted" | "good" | "bad"> & Partial<Pick<Style, "muted" | "good" | "bad">>): Style => ({
  muted: "rgba(255,255,255,0.7)", good: "#22d36b", bad: "#ff3b4a", ...s,
});

export const STYLES: Record<string, Style> = {
  sunburst: S({ id: "sunburst", legacyId: "savol", edge: "#b8860b", name: "Катта савол", weight: 900, cw: 0.8, upper: true, bg: "#0b0b0d", bg2: "#1c1a10", ink: "#ffffff",
    accent: "#ffe600", accent2: "#ffb800", accentInk: "#0b0b0d", panel: "#17161a", panelInk: "#ffffff", dark: true,
    backdrop: "rays", anim: "pop", hi: "box", cut: "punch" }),
  neon: S({ id: "neon", legacyId: "top3", edge: "#5b1a8f", name: "Топ-3", weight: 800, cw: 0.78, upper: true, bg: "#070b2e", bg2: "#2a0b52", ink: "#ffffff",
    accent: "#00e5ff", accent2: "#ff2bd6", accentInk: "#070b2e", panel: "rgba(10,16,60,0.85)", panelInk: "#ffffff", dark: true,
    backdrop: "synth", anim: "slide", hi: "gradient", cut: "whip" }),
  paper: S({ id: "paper", legacyId: "afsona", edge: "#c8a56a", name: "Афсона ва ҳақиқат", weight: 800, cw: 0.6, upper: false, bg: "#f4efe4", bg2: "#e8dfcc", ink: "#161616",
    muted: "rgba(22,22,22,0.62)", accent: "#ff3b30", accent2: "#12b76a", accentInk: "#ffffff", good: "#12b76a", bad: "#ff3b30",
    panel: "#ffffff", panelInk: "#161616", dark: false, backdrop: "paper", anim: "stamp", hi: "marker", cut: "slam" }),
  glitch: S({ id: "glitch", legacyId: "raqam", edge: "#5a0000", name: "Рақам-шок", weight: 900, cw: 0.6, upper: true, bg: "#000000", bg2: "#1a0000", ink: "#ffffff",
    accent: "#ff2d2d", accent2: "#ffffff", accentInk: "#000000", panel: "#0d0d0d", panelInk: "#ffffff", dark: true,
    backdrop: "scan", anim: "glitch", hi: "color", cut: "glitch" }),
  bokeh: S({ id: "bokeh", legacyId: "oldinKeyin", edge: "#8a5a00", name: "Олдин / кейин", weight: 800, cw: 0.68, upper: false, bg: "#26303b", bg2: "#ffb703", ink: "#ffffff",
    accent: "#ffb703", accent2: "#8ecae6", accentInk: "#1d1d1d", panel: "rgba(255,255,255,0.12)", panelInk: "#ffffff", dark: true,
    backdrop: "split", anim: "rise", hi: "glow", cut: "wipe" }),
  messenger: S({ id: "messenger", legacyId: "chat", edge: "#a3b6c8", name: "Бемор сўрайди", weight: 700, cw: 0.6, upper: false, bg: "#dfe7ee", bg2: "#c9d7e3", ink: "#14212b",
    muted: "rgba(20,33,43,0.6)", accent: "#2f80ed", accent2: "#27ae60", accentInk: "#ffffff", good: "#27ae60", bad: "#eb5757",
    panel: "#ffffff", panelInk: "#14212b", dark: false, backdrop: "chat", anim: "type", hi: "bubble", cut: "slideUp" }),
  dusk: S({ id: "dusk", legacyId: "kun", edge: "#c97b45", name: "Бир кун", weight: 800, cw: 0.62, upper: false, bg: "#ffd59e", bg2: "#ff8a5b", ink: "#1b1530",
    muted: "rgba(27,21,48,0.6)", accent: "#ff6a00", accent2: "#9db4ff", accentInk: "#ffffff", panel: "rgba(255,255,255,0.85)",
    panelInk: "#1b1530", dark: false, backdrop: "sky", anim: "wave", hi: "underline", cut: "dissolve" }),
  hazard: S({ id: "hazard", legacyId: "xato", edge: "#8a6d00", name: "3 хато", weight: 700, cw: 0.52, upper: true, bg: "#111111", bg2: "#1e1a00", ink: "#ffffff",
    accent: "#ffcc00", accent2: "#ff1f1f", accentInk: "#111111", panel: "#1b1b1b", panelInk: "#ffffff", dark: true,
    backdrop: "hazard", anim: "slam", hi: "tape", cut: "flash" }),
  arena: S({ id: "arena", legacyId: "versus", edge: "#6b0f14", name: "А ёки Б", weight: 900, cw: 0.72, italic: true, upper: true, bg: "#e5383b", bg2: "#1e88e5", ink: "#ffffff",
    accent: "#ffd60a", accent2: "#ffffff", accentInk: "#101010", panel: "rgba(0,0,0,0.38)", panelInk: "#ffffff", dark: true,
    backdrop: "versus", anim: "whip", hi: "outline", cut: "flash" }),
  confetti: S({ id: "confetti", legacyId: "test", edge: "#3b0764", name: "Ўзингизни текширинг", weight: 900, cw: 0.62, upper: false, bg: "#6d28d9", bg2: "#db2777", ink: "#ffffff",
    accent: "#fde047", accent2: "#22d3ee", accentInk: "#3b0764", good: "#22c55e", bad: "#f43f5e", panel: "#ffffff", panelInk: "#2e1065",
    dark: false, backdrop: "pop", anim: "pop", hi: "box", cut: "bounce" }),
};

export const TEMPLATE_IDS = Object.keys(STYLES);

/** Unique style names in catalogue order (studio/styles.json lists them with DocFilm's "golden"). */
export const STYLE_KEYS = TEMPLATE_IDS;

const BY_NAME: Record<string, Style> = Object.fromEntries(
  Object.values(STYLES).flatMap((st) => [[st.id, st], ...(st.legacyId ? [[st.legacyId.toLowerCase(), st]] : [])] as [string, Style][]),
);

/** The look for a style name (any letter case). Old ids (savol, top3 …) still work so older specs keep rendering;
 *  an unknown name stops the render with the list of names instead of quietly using another look. */
export function styleOf(name?: string): Style {
  const st = BY_NAME[(name ?? "").trim().toLowerCase()];
  if (!st) {
    const docfilm = (name ?? "").trim().toLowerCase() === "golden" ? ' "golden" is the DocFilm style: render it with DocFilm, DocReel, DocCover.' : "";
    throw new Error(`Unknown viral style "${name ?? ""}".${docfilm} Use one of: ${STYLE_KEYS.join(", ")}`);
  }
  return st;
}
