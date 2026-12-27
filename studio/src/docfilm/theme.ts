/**
 * DocFilm theme: one video, two eras, one of the 12 styles (looks.ts, studio/styles.json, templates/).
 *   era   archive (the past, the problem) and modern (the present, the answer); every colour an object uses comes from
 *         `pal(mix)`, so the "burn" shots can move between them.
 *   style `"style"` in shots.json. The root composition calls `setDocStyle` before its children render; `pal`,
 *         `headFont`, `F` and `look()` read the active look. A long film and a Short use the same 12 looks.
 */
import { FONT_BODY, mix } from "../medkit/theme";
import { DOC_STYLES, DocStyle, LOOKS, Look, Pal, face } from "./looks";

export { DOC_STYLES, LOOKS, face };
export type { DocStyle, Look, Pal, Skin, Surface } from "./looks";

let ACTIVE: Look = LOOKS.golden;

const named = (name?: string | null): Look => {
  const l = LOOKS[(name || "golden") as DocStyle];
  if (!l) throw new Error(`DocFilm: unknown style '${name}'. Styles: ${DOC_STYLES.join(", ")}`);
  return l;
};
const shorts = new Map<string, Look>();
/**
 * A Short's look (owner, 2026-12-25): its titles stand centred at the top, set in the title face of the style `letters`
 * (the film it was cut from), so that the Shorts of one film read alike. The captions and labels, the page, the colours,
 * the marks and the motion stay its own.
 */
function shortLook(l: Look, letters?: string | null): Look {
  const key = `${l.name} ${letters ?? ""}`;
  if (!shorts.has(key)) {
    const T = named(letters || l.name), { upper, track, lead, max } = T.skin;
    shorts.set(key, { ...l, titleFont: T.titleFont, titleWeight: T.titleWeight, skin: { ...l.skin, align: "center", upper, track, lead, max } });
  }
  return shorts.get(key)!;
}

/** Called by the root compositions (DocFilm, DocShort, DocCover) with props.style; unknown names stop the render. */
export function setDocStyle(name?: string | null, short?: { letters?: string | null }): Look {
  ACTIVE = short ? shortLook(named(name), short.letters) : named(name);
  return ACTIVE;
}

/** The active style. */
export const look = (): Look => ACTIVE;

export const F = {
  /** years, hours and other small figures of the objects */
  get mono() {
    return face("mono");
  },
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

/** Label face per era of the active style. */
export const headFont = (m: number) => ACTIVE.headFont(m);

export const DARK_INK = "#141821";
/** The colour of words on a filled shape: white, or dark when the style's red, green or gold is a light tint. */
export const onInk = (fill: string) => {
  const h = /^#[0-9a-f]{3}$/i.test(fill) ? fill.replace(/[0-9a-f]/gi, "$&$&") : fill;
  const c = /^#[0-9a-f]{6}$/i.test(h) ? [1, 3, 5].map((i) => parseInt(h.slice(i, i + 2), 16)) : parseRgba(h);
  if (!c) return "#ffffff";
  const [r, g, b] = c.map((q) => { const v = q / 255; return v <= 0.04 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4; });
  return 0.2126 * r + 0.7152 * g + 0.0722 * b > 0.4 ? DARK_INK : "#ffffff";
};
