import { loadFont as loadNunito } from "@remotion/google-fonts/Nunito";
import { loadFont as loadInter } from "@remotion/google-fonts/Inter";

// Uzbek Cyrillic needs ў қ ғ ҳ -> cyrillic-ext subset.
const nunito = loadNunito("normal", { weights: ["600", "700", "800", "900"], subsets: ["cyrillic", "cyrillic-ext", "latin"] });
const inter = loadInter("normal", { weights: ["400", "500", "600"], subsets: ["cyrillic", "cyrillic-ext", "latin"] });

export const FONT_HEAD = nunito.fontFamily;
export const FONT_BODY = inter.fontFamily;

/** corporate_clean palette; src/films/remotion_medkit.ACCENTS mirrors these accents (tests check it). */
export const T = {
  bgTop: "#f8fafc",
  bgBottom: "#e2e8f0",
  grid: "rgba(100,116,139,0.11)",
  card: "rgba(255,255,255,0.97)",
  cardBorder: "rgba(148,163,184,0.55)",
  ink: "#0f172a",
  muted: "#475569",
  primary: "#2563eb",
  secondary: "#0284c7",
  gold: "#d97706",
  success: "#059669",
  danger: "#dc2626",
  shadow: "0 18px 40px -18px rgba(15,23,42,0.28), 0 2px 6px rgba(15,23,42,0.06)",
};

/** Art palette (medical illustrations and pictograms). */
export const ART = {
  wall: "#eea698",
  wallDark: "#c45c56",
  urine: "#fad65c",
  urineDark: "#e2b028",
  prostate: "#e68468",
  prostateBig: "#d66650",
  prostateLine: "#a04038",
  capsule: "#96423c",
  metal: "#94a3b8",
  metalDark: "#475569",
  laser: "#22c55e",
  white: "#ffffff",
  ink: "#1e293b",
  green: "#16a34a",
  red: "#dc2626",
};

export const tint = (hex: string, k: number): string => mix(hex, "#ffffff", k);

export function mix(a: string, b: string, t: number): string {
  const pa = parse(a);
  const pb = parse(b);
  const c = pa.map((v, i) => Math.round(v + (pb[i] - v) * t));
  return `rgb(${c[0]},${c[1]},${c[2]})`;
}

function parse(hex: string): number[] {
  if (hex.startsWith("rgb")) return hex.replace(/[^\d,]/g, "").split(",").map(Number).slice(0, 3);
  const h = hex.replace("#", "");
  return [0, 2, 4].map((i) => parseInt(h.slice(i, i + 2), 16));
}
