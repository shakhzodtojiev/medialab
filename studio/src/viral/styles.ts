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
  keynote: () => inter("normal", { weights: ["500", "600", "700", "800"], subsets: [...SUB] }),
};
const loaded: Record<string, string> = {};
export const fontOf = (id: string): string => (loaded[id] ??= (FONTS[id] ?? FONTS.sunburst)().fontFamily);

export type Backdrop = "rays" | "synth" | "paper" | "scan" | "split" | "chat" | "sky" | "hazard" | "versus" | "pop" | "keynote";
export type TextAnim = "pop" | "slide" | "stamp" | "glitch" | "rise" | "type" | "wave" | "slam" | "whip";
export type Highlight = "box" | "gradient" | "marker" | "color" | "glow" | "bubble" | "underline" | "tape" | "outline" | "keynote";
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
  /** the clean Apple look (keynoteOf): flat type, frosted cards, no glow, glint, particles or 3D extrusion */
  clean?: boolean;
};

const S = (s: Omit<Style, "muted" | "good" | "bad"> & Partial<Pick<Style, "muted" | "good" | "bad">>): Style => ({
  muted: "rgba(255,255,255,0.7)", good: "#22d36b", bad: "#ff3b4a", ...s,
});

export const STYLES: Record<string, Style> = {
  sunburst: S({ id: "sunburst", legacyId: "savol", edge: "#6b5600", name: "Катта савол", weight: 900, cw: 0.8, upper: true, bg: "#05050a", bg2: "#1c1606", ink: "#ffffff",
    accent: "#ffe600", accent2: "#ff9f1c", accentInk: "#0b0b0d", panel: "rgba(20,18,30,0.82)", panelInk: "#ffffff", dark: true,
    backdrop: "rays", anim: "pop", hi: "box", cut: "punch" }),
  neon: S({ id: "neon", legacyId: "top3", edge: "#5b1a8f", name: "Топ-3", weight: 800, cw: 0.78, upper: true, bg: "#03021a", bg2: "#1d0640", ink: "#ffffff",
    accent: "#00e5ff", accent2: "#ff2bd6", accentInk: "#070b2e", panel: "rgba(10,14,48,0.82)", panelInk: "#ffffff", dark: true,
    backdrop: "synth", anim: "slide", hi: "gradient", cut: "whip" }),
  paper: S({ id: "paper", legacyId: "afsona", edge: "#5a1020", name: "Афсона ва ҳақиқат", weight: 800, cw: 0.6, upper: false, bg: "#05050a", bg2: "#16101c", ink: "#ffffff",
    muted: "rgba(255,255,255,0.66)", accent: "#ff3b5c", accent2: "#19f59b", accentInk: "#ffffff", good: "#19f59b", bad: "#ff3b5c",
    panel: "rgba(18,16,30,0.85)", panelInk: "#ffffff", dark: true, backdrop: "paper", anim: "stamp", hi: "marker", cut: "slam" }),
  glitch: S({ id: "glitch", legacyId: "raqam", edge: "#5a0000", name: "Рақам-шок", weight: 900, cw: 0.6, upper: true, bg: "#000000", bg2: "#1a0000", ink: "#ffffff",
    accent: "#ff2d2d", accent2: "#ffffff", accentInk: "#000000", panel: "#0d0d0d", panelInk: "#ffffff", dark: true,
    backdrop: "scan", anim: "glitch", hi: "color", cut: "glitch" }),
  bokeh: S({ id: "bokeh", legacyId: "oldinKeyin", edge: "#8a5a00", name: "Олдин / кейин", weight: 800, cw: 0.68, upper: false, bg: "#26303b", bg2: "#ffb703", ink: "#ffffff",
    accent: "#ffb703", accent2: "#8ecae6", accentInk: "#1d1d1d", panel: "rgba(255,255,255,0.12)", panelInk: "#ffffff", dark: true,
    backdrop: "split", anim: "rise", hi: "glow", cut: "wipe" }),
  messenger: S({ id: "messenger", legacyId: "chat", edge: "#0b3a73", name: "Бемор сўрайди", weight: 700, cw: 0.6, upper: false, bg: "#050912", bg2: "#0c1628", ink: "#eaf2ff",
    muted: "rgba(234,242,255,0.62)", accent: "#2f9bff", accent2: "#2ee6a6", accentInk: "#ffffff", good: "#2ee6a6", bad: "#ff4d6d",
    panel: "rgba(14,22,40,0.85)", panelInk: "#eaf2ff", dark: true, backdrop: "chat", anim: "type", hi: "bubble", cut: "slideUp" }),
  dusk: S({ id: "dusk", legacyId: "kun", edge: "#6a2410", name: "Бир кун", weight: 800, cw: 0.62, upper: false, bg: "#05051a", bg2: "#250c3d", ink: "#ffffff",
    muted: "rgba(255,255,255,0.66)", accent: "#ff8a3d", accent2: "#8f7bff", accentInk: "#160a1f", panel: "rgba(20,12,40,0.82)",
    panelInk: "#ffffff", dark: true, backdrop: "sky", anim: "wave", hi: "underline", cut: "dissolve" }),
  hazard: S({ id: "hazard", legacyId: "xato", edge: "#6b5500", name: "3 хато", weight: 700, cw: 0.52, upper: true, bg: "#05050a", bg2: "#181404", ink: "#ffffff",
    accent: "#ffcc00", accent2: "#ff2d3d", accentInk: "#111111", panel: "rgba(20,18,12,0.85)", panelInk: "#ffffff", dark: true,
    backdrop: "hazard", anim: "slam", hi: "tape", cut: "flash" }),
  arena: S({ id: "arena", legacyId: "versus", edge: "#3a0a12", name: "А ёки Б", weight: 900, cw: 0.72, italic: true, upper: true, bg: "#ff2d55", bg2: "#2d7bff", ink: "#ffffff",
    accent: "#ffd60a", accent2: "#ff2d55", accentInk: "#101010", panel: "rgba(10,10,22,0.7)", panelInk: "#ffffff", dark: true,
    backdrop: "versus", anim: "whip", hi: "outline", cut: "flash" }),
  confetti: S({ id: "confetti", legacyId: "test", edge: "#4c1d95", name: "Ўзингизни текширинг", weight: 900, cw: 0.62, upper: false, bg: "#07041a", bg2: "#ff3fd8", ink: "#ffffff",
    accent: "#fde047", accent2: "#22d3ee", accentInk: "#2e1065", good: "#22c55e", bad: "#f43f5e", panel: "rgba(22,14,48,0.86)", panelInk: "#ffffff",
    dark: true, backdrop: "pop", anim: "pop", hi: "box", cut: "bounce" }),
};

export const TEMPLATE_IDS = Object.keys(STYLES);

/** average glyph width of Inter 700 (the keynote look's font), in em */
const INTER_BOLD_CW = 0.58;

/** Apple Keynote / widget look laid over a template (spec `look: "keynote"`): a black stage with one soft glow of the
 *  key colour, Inter with tight tracking, flat bold type with a gradient key word, frosted rounded widget cards,
 *  fades only. Only the look changes: the template's beats (myth/fact, VS, chat, quiz …) stay. */
export function keynoteOf(st: Style, accent = "#0a84ff", accent2 = "#64d2ff"): Style {
  return { ...st, id: "keynote", legacyId: undefined, name: "Keynote", clean: true, weight: 700, cw: INTER_BOLD_CW, italic: false, upper: false,
    bg: "#000000", bg2: "#0c0c0f", ink: "#f5f5f7", muted: "rgba(235,235,245,0.6)", accent, accent2, accentInk: "#ffffff",
    good: "#30d158", bad: "#ff453a", panel: "#1c1c1e", panelInk: "#f5f5f7", edge: "transparent", dark: true,
    backdrop: "keynote", anim: "rise", hi: "keynote", cut: "fade" };
}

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
