/**
 * Building blocks of the full-frame scenes. One scene draws itself for the wide film (1920 x 1080) and for the tall
 * Short (1080 x 1920): `useBox` gives the space it may use, `Title` fits the text into it, and the style's `skin`
 * (looks.ts) decides how titles, key words, cards, badges and entrances look. Times inside a scene are shares of the
 * scene (0..1), so everything follows the voice when the narration is recorded.
 */
import { measureText } from "@remotion/layout-utils";
import React, { useContext, useMemo } from "react";
import { Easing, random, spring, useVideoConfig } from "remotion";
import { IdleCtx, LeaveCtx, StandCtx, clamp, useShot } from "../kit";
import { useTx } from "../script";
import { Pal, Skin, Surface, look } from "../theme";
import { Icon } from "./icons";

export const OUT = Easing.bezier(0.16, 1, 0.3, 1);
export const INOUT = Easing.bezier(0.45, 0, 0.2, 1);
export { clamp };

// ------------------------------------------------------------------ space and time
export type Box = { v: boolean; W: number; H: number; x: number; y: number; w: number; h: number };
/** The space a scene may use: inside the title-safe area; a Short leaves room for the app's buttons and the captions.
 *  `foot`: how far down a drawing may reach. */
export function useBox(): Box & { foot: number } {
  const { width: W, height: H } = useVideoConfig();
  return H > W ? { v: true, W, H, x: 90, y: 236, w: 900, h: 1060, foot: 1296 } : { v: false, W, H, x: 120, y: 118, w: 1680, h: 836, foot: 1010 };
}

/** When block `i` of `n` appears, as a share of the scene: spread over the time the voice needs to name them. */
export const itemAt = (i: number, n: number, at?: number[]): number => at?.[i] ?? 0.12 + (n <= 1 ? 0 : (0.56 * i) / n);

export type Beat = {
  /** goes on over a cut in a drawing that stands (`keep`): for what sways and flows, never for when something comes */
  frame: number; fps: number; sec: number; k: number; dur: number; m: number; P: Pal; S: Surface; skin: Skin;
  /** 0..1 easing out, from share `at` of the scene over `s` seconds */
  go: (at: number, s?: number, ease?: (x: number) => number) => number;
  /** 0..1 spring from share `at` (overshoots a little) */
  pop: (at: number, damping?: number, stiffness?: number) => number;
};
export function useBeat(): Beat {
  const { frame, fps, k, dur, m, P } = useShot();
  const skin = look().skin, idle = useContext(IdleCtx);
  return {
    frame: frame + idle, fps, sec: frame / fps, k, dur, m, P, S: skin.surface(m), skin,
    go: (at, s = 0.6, ease = OUT) => ease(clamp((frame - at * dur) / (s * fps))),
    pop: (at, damping = 14, stiffness = 150) => spring({ frame: frame - Math.round(at * dur), fps, config: { damping, stiffness, mass: 0.7 } }),
  };
}

// ------------------------------------------------------------------ a drawing that stands across a cut (`keep`)
/** Everything of such a scene but its drawing: when the next shot goes on with the drawing, the words leave alone. */
export const Words: React.FC<{ children: React.ReactNode }> = ({ children }) => <div style={{ position: "absolute", inset: 0, ...useContext(LeaveCtx) }}>{children}</div>;
/** 1, and in the last frames 0 for what leaves with the words though the drawing stands on. */
export const useLeave = () => { const { after } = useContext(StandCtx), out = useContext(LeaveCtx); return after ? Number(out?.opacity ?? 1) : 1; };
/** every text in a drawing's `p`; one written in several lines also as a whole */
const said = (v: unknown): string[] => (typeof v === "string" ? [v] : Array.isArray(v) && v.every((q) => typeof q === "string") ? [...v, v.join(" ")] : v && typeof v === "object" ? Object.values(v).flatMap(said) : []);
/** How strongly a name stands in a drawing, `o` by itself: there at once when the shot before named it too, and gone with the
 *  words when the next one does not. */
export function useNamed() {
  const { before, after } = useContext(StandCtx), leave = useLeave();
  const had = useMemo(() => new Set(said(before?.p?.art)), [before]), next = useMemo(() => new Set(said(after?.p?.art)), [after]);
  return (t: string, o: number) => (had.has(t) ? 1 : o) * (next.has(t) ? 1 : leave);
}

// ------------------------------------------------------------------ text
/** `glue`: never on a new line (a unit after its number); `thin`: also a narrow space before it (5 000 000) */
type Word = { t: string; tail: string; k: boolean; glue?: boolean; thin?: boolean };
const UNIT = /^(%|‰|mg|g|kg|ml|l|litr|mm|sm|m|km|daq|ta|mln|mlrd|trln|мг|г|кг|мл|л|литр|мм|см|м|км|дақ|та|млн|млрд|трлн)$/;
/** "Kuniga *8 stakan* suv" -> words; the ones between * are the key words. Punctuation after a key word is not marked. */
export function words(text: string): Word[] {
  let on = false;
  const out = text.trim().split(/[ \t\n]+/).map((raw): Word => {
    const starts = raw.startsWith("*") || /^[«“(]\*/.test(raw);
    if (starts) on = true;
    const k = on;
    const n = (raw.match(/\*/g) ?? []).length;
    if (n === 2 || (n === 1 && !starts)) on = false;
    const bare = raw.replace(/\*/g, "");
    const cut = k && !on ? bare.match(/^(.*?)([,.:;!?…]*)$/) : null;
    return cut && cut[1] ? { t: cut[1], tail: cut[2], k } : { t: bare, tail: "", k };
  });
  for (let i = 1; i < out.length; i++) {
    if (!/\d$/.test(out[i - 1].t) || out[i - 1].tail) continue;
    if (/^\d{3}(?!\d)/.test(out[i].t)) out[i].glue = out[i].thin = true;
    else if (UNIT.test(out[i].t)) out[i].glue = true;
  }
  return out;
}
export const plain = (text: string) => text.replace(/\*/g, "");

export type Type = { font: string; weight: number; track: number; lead: number; upper: boolean };
export const titleType = (m: number): Type => {
  const L = look();
  return { font: L.titleFont(m), weight: L.titleWeight(m), track: L.skin.track, lead: L.skin.lead, upper: L.skin.upper };
};
export const bodyType = (weight = 700): Type => ({ font: look().fonts.head, weight, track: 0, lead: 1.26, upper: false });
export const numType = (): Type => ({ font: look().skin.num(), weight: look().skin.numWeight, track: -0.02, lead: 1, upper: false });

const cache = new Map<string, number>();
/** Width of `text` at 100 px. */
function w100(text: string, t: Type): number {
  const s = t.upper ? text.toUpperCase() : text;
  const key = `${t.font}|${t.weight}|${s}`;
  let w = cache.get(key);
  if (w == null) {
    w = measureText({ text: s, fontFamily: t.font, fontWeight: t.weight, fontSize: 100 }).width;
    cache.set(key, w);
  }
  return w + s.length * t.track * 100;
}
export const textW = (text: string, size: number, t: Type) => (w100(text, t) * size) / 100;

/** Marks that put a shape behind the key words need air around them (share of the font size). */
const PAD: Partial<Record<Skin["mark"], number>> = { strip: 0.17, pill: 0.24, tape: 0.17, side: 0.2, block: 0.2, bracket: 0.14, marker: 0.06 };

const SHAPES = new Set<Skin["mark"]>(["strip", "pill", "tape", "side", "block", "bracket"]);
/** capitals whose mark stands above the letters: a shape around them is taller, and the lines stand further apart */
const TALL = /[ЎЙЁ]/;
/** air between a shape and the comma or question mark after it (share of the font size) */
const AIR = 0.05;

const inks = new Map<string, { a: number; d: number; low: number }>();
/** How far the letters of `text` hang below the line, against a line box of `lead` (share of the font size, 0 = inside). */
function hang(text: string, t: Type, lead: number): number {
  const s = t.upper ? text.toUpperCase() : text;
  const key = `${t.font}|${t.weight}|${s}`;
  let k = inks.get(key);
  if (!k) {
    const c = document.createElement("canvas").getContext("2d")!;
    c.font = `${t.weight} 100px ${t.font}`;
    const q = c.measureText(s);
    k = { a: q.fontBoundingBoxAscent / 100, d: q.fontBoundingBoxDescent / 100, low: q.actualBoundingBoxDescent / 100 };
    inks.set(key, k);
  }
  return Math.max(0, (lead - k.a - k.d) / 2 + k.a + k.low + 0.05 - lead);
}

type Placed = Word & { x: number; w: number; i: number; /** where the punctuation after a shape stands, from the word's end */ off: number };
type Run = { x: number; w: number; from: number; tall: boolean; /** the shape reaches this much lower, for a letter that hangs below the line */ low: number };
export type Fit = { size: number; lead: number; h: number; w: number; type: Type; lines: { words: Placed[]; w: number; runs: Run[] }[] };

/** The largest size at which `text` fits `w` x `h` in at most `lines` lines, broken into lines of about equal length. A key phrase stays on one line when that costs little size. */
export function fitText(text: string, o: { w: number; h?: number; lines?: number; max: number; min?: number; type: Type; mark?: boolean }): Fit {
  const tall = SHAPES.has(look().skin.mark) && TALL.test(o.type.upper ? text.toUpperCase() : text);
  const ws = words(text);
  const pad = o.mark === false ? 0 : (PAD[look().skin.mark] ?? 0) * 100;
  const shaped = pad > 0 && SHAPES.has(look().skin.mark);
  const under = shaped ? Math.max(0, ...ws.filter((x) => x.k).map((x) => hang(x.t, o.type, o.type.lead + (tall ? 0.1 : 0)))) : 0;
  const type = tall || under ? { ...o.type, lead: o.type.lead + (tall ? 0.1 : 0) + under } : o.type;
  const space = (w100("a a", type) - w100("aa", type)) * (/mono/i.test(type.font) ? 0.6 : 1); // a full cell is too wide between words
  const gap = (i: number) => space * (ws[i].thin ? 0.55 : 1);
  const off = pad ? pad + AIR * 100 : 0;
  const W = ws.map((x) => w100(x.t, type) + (x.tail ? w100(x.tail, type) + (x.k ? off : 0) : 0));
  /** the key phrase in a line of the words a..b starts, or ends, with this word (its comma ends it too) */
  const opens = (i: number, a: number) => ws[i].k && (i === a || !ws[i - 1].k || !!ws[i - 1].tail);
  const closes = (i: number, b: number) => ws[i].k && (i === b - 1 || !ws[i + 1].k || !!ws[i].tail);
  const wide = (a: number, b: number) => {
    let s = 0;
    for (let i = a; i < b; i++) {
      s += W[i] + (i > a ? gap(i) : 0);
      if (opens(i, a)) s += pad;
      if (closes(i, b) && !ws[i].tail) s += pad;
    }
    return s;
  };
  const maxLines = o.lines ?? 3;
  /** `starts`: the words a line may begin with */
  const wrap = (starts: number[], max: number) => {
    const out: [number, number][] = [];
    let a = 0;
    for (let j = 1; j <= starts.length; j++) if (j === starts.length || wide(a, starts[j + 1] ?? ws.length) > max) { out.push([a, starts[j] ?? ws.length]); a = starts[j]; }
    return out;
  };
  /** better not on a new line: inside a key phrase, or a word whose number stands before it */
  const kept = (i: number) => (ws[i].k && ws[i - 1].k) || (/\d$/.test(ws[i - 1].t) && !ws[i - 1].tail && /^\p{L}/u.test(ws[i].t));
  const attempt = (whole: boolean) => {
    const starts = ws.map((_, i) => i).filter((i) => !i || !(ws[i].glue || (whole && kept(i))));
    const longest = Math.max(...starts.map((a, j) => wide(a, starts[j + 1] ?? ws.length)));
    let size = Math.min(o.max, (o.w / longest) * 100);
    let L = wrap(starts, (o.w / size) * 100);
    while (size > (o.min ?? 24) && (L.length > maxLines || L.length * size * type.lead > (o.h ?? 1e9))) {
      size -= 2;
      L = wrap(starts, (o.w / size) * 100);
    }
    return { starts, size, L };
  };
  let best = attempt(false);
  if (ws.some((_, i) => i && !ws[i].glue && kept(i))) { const whole = attempt(true); if (whole.size >= best.size * 0.8) best = whole; }
  const { starts, size } = best;
  // even lines: of all the ways to break into this many lines, the one with the least uneven widths (no lone last word)
  const cap = (o.w / size) * 100 + 0.01, M = starts.length, N = best.L.length;
  const cost = (a: number, z: number) => {
    const from = starts[a], w = wide(from, starts[z] ?? ws.length);
    return w > cap ? Infinity : (w / cap) ** 2 + (from && kept(from) ? 0.35 : 0);
  };
  let row: { c: number; cut: number[] }[] = Array.from({ length: M + 1 }, (_, z) => ({ c: z ? cost(0, z) : Infinity, cut: [0] }));
  for (let n = 1; n < N; n++) {
    row = row.map((_, z) => {
      let least = { c: Infinity, cut: [0] };
      for (let a = n; a < z; a++) { const c = row[a].c + cost(a, z); if (c < least.c) least = { c, cut: [...row[a].cut, a] }; }
      return least;
    });
  }
  const cut = row[M].cut;
  const L: [number, number][] = Number.isFinite(row[M].c) ? cut.map((a, i) => [starts[a], starts[cut[i + 1] ?? M] ?? ws.length]) : best.L;
  const lines = L.map(([a, b]) => {
    let x = 0;
    const placed: Placed[] = [];
    const runs: Run[] = [];
    for (let i = a; i < b; i++) {
      if (i > a) x += gap(i);
      if (opens(i, a)) { runs.push({ x, w: 0, from: i, tall: false, low: 0 }); x += pad; }
      placed.push({ ...ws[i], x: (x * size) / 100, w: (W[i] * size) / 100, i, off: ws[i].k && ws[i].tail ? (off * size) / 100 : 0 });
      x += W[i];
      if (ws[i].k && TALL.test(type.upper ? ws[i].t.toUpperCase() : ws[i].t)) runs[runs.length - 1].tall = true;
      if (ws[i].k && shaped) runs[runs.length - 1].low = Math.max(runs[runs.length - 1].low, hang(ws[i].t, type, type.lead));
      if (closes(i, b)) {
        const r = runs[runs.length - 1], tail = ws[i].tail;
        r.w = x - (tail ? w100(tail, type) + off : 0) + pad - r.x;
        if (!tail) x += pad;
      }
    }
    return { words: placed, w: (x * size) / 100, runs: runs.map((r) => ({ x: (r.x * size) / 100, w: (r.w * size) / 100, from: r.from, tall: r.tall, low: r.low * size })) };
  });
  return { size, lead: type.lead, type, lines, w: Math.max(...lines.map((l) => l.w)), h: lines.length * size * type.lead };
}

/** The scene's title, fitted: use its `h` to place what comes below it. */
type TitleRoom = { w: number; h?: number; lines?: number; max?: number; min?: number };
/** Several titles fitted into the same space. */
function useTitles(list: (string | undefined)[], o: TitleRoom): (Fit | null)[] {
  const { m } = useBeat();
  const tx = useTx();
  const dark = m < 0.5;
  const all = list.map((t) => (t ? tx(t) : "")).join("\n");
  return useMemo(() => {
    const sk = look().skin;
    return all.split("\n").map((s) => (s ? fitText(s, { ...o, max: (o.max ?? 116) * sk.max, type: titleType(dark ? 0 : 1) }) : null));
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [all, dark, o.w, o.h, o.lines, o.max, o.min]);
}
export const useTitle = (text: string | undefined, o: TitleRoom): Fit | null => useTitles([text], o)[0];
/** The room the title takes above a drawing: that of the highest one among the shots in which the drawing stands (`keep`), so it
 *  stays where it is when they change. `note`: one of them has a note under it. */
export function useStandingRoom(o: TitleRoom): { title: number; note: boolean } {
  const { run } = useContext(StandCtx);
  const fits = useTitles(run.map((s) => s.title), o);
  return { title: Math.max(0, ...fits.map((q) => q?.h ?? 0)), note: run.some((s) => !!s.p?.note) };
}

const sheen = (frame: number, a: string, b: string) => `linear-gradient(105deg, ${a} 0%, ${a} ${38 + ((frame * 0.9) % 130) - 40}%, ${b} ${50 + ((frame * 0.9) % 130) - 40}%, ${a} ${62 + ((frame * 0.9) % 130) - 40}%, ${a} 100%)`;
const clip = (bg: string): React.CSSProperties => ({ color: "transparent", backgroundImage: bg, WebkitBackgroundClip: "text", backgroundClip: "text" });

/** Colour of a key word, on the page (`page`) or on a card. */
function keyInk(b: Beat, page: boolean): React.CSSProperties {
  const { m, P, S, skin, frame } = b;
  const dark = m < 0.5;
  if (!page) return { color: S.accent };
  switch (skin.mark) {
    case "gold": return clip(sheen(frame, dark ? "#ffc94a" : "#a86f00", dark ? "#fff6d8" : "#e0a52a"));
    case "gradient": return clip(`linear-gradient(100deg, ${P.accent} 0%, ${P.alt} 100%)`);
    case "warm": return clip(look().textGrad);
    case "strip": return { color: dark ? "#1d2a33" : "#ffffff" };
    case "pill": return { color: "#ffffff" };
    case "tape": return { color: dark ? "#161616" : "#ffd21f" };
    case "side": return { color: "#101a3a" };
    case "block": return { color: "#23123f" };
    case "marker": return { color: P.ink };
    default: return { color: P.accent };
  }
}

/** The shape a style puts behind, under or around its key words; `g` 0..1 draws it. */
const Mark: React.FC<{ x: number; w: number; size: number; lead: number; g: number; b: Beat; i: number; tall?: boolean; low?: number }> = ({ x, w, size, lead, g, b, i, tall, low = 0 }) => {
  const { m, P, skin } = b;
  const dark = m < 0.5;
  const up = tall && SHAPES.has(skin.mark) ? size * 0.09 : 0;
  const H = size * lead + up + low;
  const base: React.CSSProperties = { position: "absolute", left: x, width: w, top: -up, height: H };
  const grow = { clipPath: `inset(-20% ${((1 - g) * 104).toFixed(2)}% -20% -4%)` };
  if (g <= 0) return null;
  switch (skin.mark) {
    case "marker":
      return (
        <svg style={{ ...base, ...grow, overflow: "visible" }} viewBox={`0 0 ${w} ${H}`}>
          <path d={`M ${-size * 0.02} ${H * 0.62} C ${w * 0.3} ${H * 0.55} ${w * 0.7} ${H * 0.6} ${w + size * 0.05} ${H * 0.53} L ${w + size * 0.02} ${H * 0.9} C ${w * 0.66} ${H * 0.95} ${w * 0.3} ${H * 0.9} ${-size * 0.05} ${H * 0.96} Z`} fill={dark ? "rgba(236,150,52,0.42)" : "rgba(255,214,0,0.62)"} />
        </svg>
      );
    case "rule":
      return <div style={{ ...base, top: H * 0.92, height: Math.max(6, size * 0.085), background: P.red, transformOrigin: "0 50%", scale: `${g} 1` }} />;
    case "bracket": {
      const a = size * 0.24 * g, o = 5;
      const c = (sx: number, sy: number) => `M ${sx < 0 ? w - o : o} ${sy < 0 ? H - o - a : o + a} L ${sx < 0 ? w - o : o} ${sy < 0 ? H - o : o} L ${sx < 0 ? w - o - a : o + a} ${sy < 0 ? H - o : o}`;
      return (
        <svg style={{ ...base, overflow: "visible" }} viewBox={`0 0 ${w} ${H}`}>
          {[[1, 1], [-1, 1], [1, -1], [-1, -1]].map(([sx, sy], n) => <path key={n} d={c(sx, sy)} fill="none" stroke={P.accent} strokeWidth={Math.max(4, size * 0.05)} opacity={clamp(g * 3)} />)}
        </svg>
      );
    }
    case "strip":
      return (
        <svg style={{ ...base, ...grow, overflow: "visible", rotate: `${i % 2 ? 0.8 : -1}deg` }} viewBox={`0 0 ${w} ${H}`}>
          <path d={`M 0 ${H * 0.05} L ${w * 0.5} ${H * 0.02} L ${w} ${H * 0.07} L ${w - 3} ${H * 0.97} L ${w * 0.45} ${H} L 4 ${H * 0.95} Z`} fill={dark ? "#ffb703" : "#d9481f"} style={{ filter: "drop-shadow(0 7px 7px rgba(10,24,30,0.28))" }} />
        </svg>
      );
    case "pill":
      return <div style={{ ...base, top: H * 0.03 - up, height: H * 0.98, borderRadius: size * 0.36, background: dark ? "#2b84c6" : "#1f78c1", scale: String(0.7 + 0.3 * g), opacity: clamp(g * 2) }} />;
    case "tape":
      return (
        <svg style={{ ...base, ...grow, overflow: "visible" }} viewBox={`0 0 ${w} ${H}`}>
          <path d={`M ${size * 0.05} ${H * 0.04} L ${w} ${H * 0.04} L ${w - size * 0.05} ${H * 0.98} L 0 ${H * 0.98} Z`} fill={dark ? "#ffd21f" : "#161616"} />
        </svg>
      );
    case "side":
      return (
        <svg style={{ ...base, ...grow, overflow: "visible" }} viewBox={`0 0 ${w} ${H}`}>
          <path d={`M ${size * 0.13} ${H * 0.03} L ${w} ${H * 0.03} L ${w - size * 0.13} ${H * 0.98} L 0 ${H * 0.98} Z`} fill="#ffe14d" />
        </svg>
      );
    case "block":
      return <div style={{ ...base, top: H * 0.02 - up, height: H * 0.98, borderRadius: size * 0.2, background: "#ffe14d", rotate: `${i % 2 ? 1.2 : -1.6}deg`, scale: String(0.6 + 0.4 * g), opacity: clamp(g * 2) }} />;
    default:
      return null;
  }
};

/** The words of a fitted text; they arrive the way the style lets them arrive. `at` < 0 = there from the first frame. */
export const Text: React.FC<{
  fit: Fit; x: number; y: number; w: number; at?: number; align?: "left" | "center" | "right"; color?: string;
  /** on a card: key words take the card's accent, no shapes behind them */
  card?: boolean; quiet?: boolean;
}> = ({ fit, x, y, w, at = 0, align, color, card, quiet }) => {
  const b = useBeat();
  const { frame, fps, dur, P, S, skin } = b;
  const { size, type, lines } = fit;
  const how = at < 0 ? "none" : quiet ? "drift" : skin.enter;
  const t0 = Math.max(0, at) * dur;
  const total = lines.reduce((n, l) => n + l.words.length, 0);
  const chars = lines.reduce((n, l) => n + l.words.reduce((s, q) => s + q.t.length + q.tail.length + 1, 0), 0);
  const typed = how === "type" ? ((frame - t0) / fps) * Math.max(34, chars / 0.95) : 1e9;
  let seen = 0;
  const al = align ?? skin.align;
  const LH = size * type.lead;
  const ink = keyInk(b, !card);
  const drawn = 0.34 + 0.05 * total; // seconds until the words are in: then the marks draw
  return (
    <div style={{ position: "absolute", left: x, top: y, width: w, height: fit.h, fontFamily: type.font, fontWeight: type.weight, fontSize: size, lineHeight: `${LH}px`, letterSpacing: `${type.track}em`, textTransform: type.upper ? "uppercase" : undefined, color: color ?? (card ? S.ink : P.ink), whiteSpace: "pre" }}>
      {lines.map((l, li) => {
        const lx = al === "center" ? (w - l.w) / 2 : al === "right" ? w - l.w : 0;
        const lineT = (frame - t0) / fps - li * 0.09;
        const inner = l.words.map((q) => {
          const n = q.i;
          const t = frame - t0 - n * (how === "drift" ? 2.4 : 1.8);
          let s: React.CSSProperties = {};
          if (how === "rise") {
            const e = spring({ frame: t, fps, config: { damping: 17, stiffness: 150, mass: 0.7 } });
            s = { opacity: clamp(e * 1.4), translate: `0 ${((1 - e) * 0.42 * size).toFixed(2)}px` };
          } else if (how === "drift") {
            const e = OUT(clamp(t / (0.9 * fps)));
            s = { opacity: e, translate: `0 ${((1 - e) * 0.3 * size).toFixed(2)}px` };
          } else if (how === "drop") {
            const e = spring({ frame: t, fps, config: { damping: 11, stiffness: 170, mass: 0.6 } });
            s = { opacity: clamp(t / 3), translate: `0 ${((e - 1) * 0.7 * size).toFixed(2)}px`, rotate: `${((1 - e) * (n % 2 ? 9 : -9)).toFixed(2)}deg` };
          } else if (how === "pop") {
            // the size settles almost without overshoot (a wide word would touch its neighbour), the bounce is in the height
            const e = spring({ frame: t, fps, config: { damping: 16, stiffness: 190, mass: 0.6 } }), hop = spring({ frame: t, fps, config: { damping: 10, stiffness: 190, mass: 0.6 } });
            s = { opacity: clamp(t / 3), scale: String(Math.max(0.01, 0.45 + 0.55 * e)), translate: `0 ${((1 - hop) * 0.22 * size).toFixed(2)}px` };
          } else if (how === "stamp") {
            const e = OUT(clamp(lineT / 0.26));
            s = { opacity: clamp(lineT / 0.1), scale: String(1 + 0.3 * (1 - e)) };
          } else if (how === "slide") {
            const e = OUT(clamp(lineT / 0.5));
            s = { opacity: clamp(lineT / 0.16), translate: `${((li % 2 ? 1 : -1) * (1 - e) * 2.2 * size).toFixed(1)}px 0` };
          }
          let txt: React.ReactNode = q.t;
          let tail: string = q.tail;
          if (how === "type") {
            const show = Math.floor(typed) - seen;
            seen += q.t.length + q.tail.length + 1;
            if (show <= 0) return null;
            txt = q.t.slice(0, show);
            tail = q.tail.slice(0, Math.max(0, show - q.t.length));
          }
          return (
            <span key={n} style={{ position: "absolute", left: q.x, top: 0, transformOrigin: "50% 60%", ...s }}>
              <span style={q.k ? { ...ink, display: "inline-block" } : undefined}>{txt}</span>
              {q.off && tail ? <span style={{ marginLeft: q.off }}>{tail}</span> : tail}
            </span>
          );
        });
        const marks = card || quiet && skin.mark !== "rule" ? null : l.runs.map((r, ri) => {
          const from = at < 0 ? 5 + ri * 6 : t0 + drawn * fps * (how === "type" ? 1.5 : 1) - 4 + ri * 6;
          const g = OUT(clamp((frame - from) / (0.45 * fps)));
          // a shape that carries the word's colour must be there with the word
          const early = ["strip", "pill", "tape", "side", "block"].includes(skin.mark);
          const g2 = early ? (at < 0 ? 1 : OUT(clamp((frame - t0 - r.from * 1.8 + (how === "type" ? 0 : 1)) / (0.34 * fps)))) : g;
          return <Mark key={ri} x={r.x} w={r.w} size={size} lead={type.lead} g={early ? g2 : g} b={b} i={ri + li} tall={r.tall} low={r.low} />;
        });
        const box: React.CSSProperties = { position: "absolute", left: lx, top: li * LH, width: l.w, height: LH };
        if (how === "mask") {
          const e = OUT(clamp(lineT / 0.62));
          return (
            <div key={li} style={box}>
              {marks}
              <div style={{ position: "absolute", left: -20, right: -20, top: -LH * 0.08, height: LH * 1.2, overflow: "hidden" }}>
                <div style={{ position: "absolute", left: 20, top: LH * 0.08, width: l.w, height: LH, translate: `0 ${((1 - e) * 1.2 * LH).toFixed(1)}px` }}>{inner}</div>
              </div>
            </div>
          );
        }
        if (how === "draw") {
          // a hand writes line after line
          const before = lines.slice(0, li).reduce((n, q) => n + q.w, 0), all = lines.reduce((n, q) => n + q.w, 0);
          const T = Math.min(1.1, 0.35 + all / 2600);
          const e = clamp(((frame - t0) / fps / T) * all / l.w - before / l.w);
          return (
            <div key={li} style={box}>
              {marks}
              <div style={{ position: "absolute", inset: 0, clipPath: `inset(-25% ${((1 - e) * 106 - 5).toFixed(2)}% -25% -5%)` }}>{inner}</div>
            </div>
          );
        }
        return (
          <div key={li} style={box}>
            {marks}
            {inner}
          </div>
        );
      })}
      {how === "type" && typed < chars + 26 && typed > 0 ? <Cursor fit={fit} n={Math.floor(typed)} al={al} w={w} color={P.accent} /> : null}
    </div>
  );
};

const Cursor: React.FC<{ fit: Fit; n: number; al: string; w: number; color: string }> = ({ fit, n, al, w, color }) => {
  const LH = fit.size * fit.lead;
  let left = n, pos = { x: 0, y: 0 };
  outer: for (let li = 0; li < fit.lines.length; li++) {
    const l = fit.lines[li];
    const lx = al === "center" ? (w - l.w) / 2 : al === "right" ? w - l.w : 0;
    for (const q of l.words) {
      const len = q.t.length + q.tail.length;
      pos = { x: lx + q.x + q.w * clamp(left / len), y: li * LH };
      left -= len + 1;
      if (left < 0) break outer;
    }
  }
  return <div style={{ position: "absolute", left: pos.x + fit.size * 0.08, top: pos.y + LH * 0.14, width: fit.size * 0.09, height: LH * 0.74, background: color, borderRadius: 3 }} />;
};

/** The scene's title in its place. */
export const Title: React.FC<{ fit: Fit | null; box: { x: number; y: number; w: number }; at?: number; align?: "left" | "center" }> = ({ fit, box, at, align }) =>
  fit ? <Text fit={fit} x={box.x} y={box.y} w={box.w} at={at} align={align} /> : null;

/** A sentence or a label, fitted into its space in the label face of the style. */
export const Label: React.FC<{
  text: string; x: number; y: number; w: number; h?: number; size: number; min?: number; lines?: number; weight?: number; at?: number;
  align?: "left" | "center" | "right"; color?: string; card?: boolean; valign?: "top" | "middle" | "bottom"; type?: Type; lead?: number;
}> = ({ text, x, y, w, h, size, min = 26, lines = 2, weight = 700, at = 0, align = "left", color, card, valign = "top", type, lead }) => {
  const tx = useTx();
  const s = tx(text);
  const ty = type ?? bodyType(weight);
  const fit = useMemo(
    () => fitText(s, { w, h, lines, max: size, min, type: lead ? { ...ty, lead } : ty, mark: false }),
    // eslint-disable-next-line react-hooks/exhaustive-deps
    [s, w, h, lines, size, min, ty.font, ty.weight, lead],
  );
  const dy = h == null || valign === "top" ? 0 : valign === "middle" ? (h - fit.h) / 2 : h - fit.h;
  return <Text fit={fit} x={x} y={y + dy} w={w} at={at} align={align} color={color} card={card} quiet />;
};

/** How high a label will stand in width `w`: for what is placed under it. */
export const labelH = (text: string, o: { w: number; size: number; lines?: number; weight?: number }) => fitText(text, { w: o.w, lines: o.lines ?? 2, max: o.size, min: 26, type: bodyType(o.weight ?? 700), mark: false }).h;

/** The small line above a title: a date, a place, the chapter. */
export const Kicker: React.FC<{ text?: string; x: number; y: number; w: number; at?: number; align?: "left" | "center" }> = ({ text, x, y, w, at = 0, align }) => {
  const b = useBeat();
  const tx = useTx();
  if (!text) return null;
  const { P, S, m, skin } = b;
  const e = at < 0 ? 1 : b.go(at, 0.5);
  const al = align ?? skin.align;
  const dark = m < 0.5;
  const base: React.CSSProperties = { fontFamily: look().fonts.head, fontWeight: 800, fontSize: 38, lineHeight: "46px", whiteSpace: "nowrap", color: P.muted };
  const styles: Partial<Record<Skin["mark"], React.CSSProperties>> = {
    gold: { color: P.accent, letterSpacing: "0.04em" },
    accent: { color: P.muted, fontWeight: 700 },
    marker: { fontFamily: look().titleFont(1), fontWeight: 700, fontSize: 52, color: P.accent, rotate: "-1.5deg" },
    bracket: { color: P.accent, letterSpacing: "0.1em", textTransform: "uppercase", fontSize: 32, borderLeft: `5px solid ${P.accent}`, paddingLeft: 20 },
    rule: { color: "#ffffff", background: P.red, padding: "4px 18px", fontSize: 32, letterSpacing: "0.02em" },
    gradient: { fontFamily: look().skin.num(), fontWeight: 700, fontSize: 34, color: P.accent },
    strip: { color: S.ink, background: S.bg, padding: "6px 20px", fontSize: 34, boxShadow: "0 7px 12px rgba(10,24,30,0.22)", rotate: "-1.4deg" },
    pill: { color: S.muted, background: S.bg, padding: "8px 24px", borderRadius: 999, fontSize: 32, fontWeight: 700 },
    warm: { color: P.accent, fontWeight: 600 },
    tape: { color: dark ? "#161616" : "#ffd21f", background: dark ? "#ffd21f" : "#161616", padding: "4px 18px", textTransform: "uppercase", letterSpacing: "0.03em", fontSize: 36, fontWeight: 600 },
    side: { color: "#101a3a", background: "#ffffff", padding: "4px 22px", fontSize: 34, transform: "skewX(-8deg)" },
    block: { color: "#23123f", background: "#ffffff", padding: "6px 26px", borderRadius: 999, fontSize: 34 },
  };
  return (
    <div style={{ position: "absolute", left: x, top: y, width: w, display: "flex", justifyContent: al === "center" ? "center" : "flex-start", opacity: clamp(e * 1.6), translate: `${al === "center" ? 0 : (1 - e) * -40}px ${al === "center" ? (1 - e) * 20 : 0}px` }}>
      <div style={{ ...base, ...styles[skin.mark] }}>{tx(text)}</div>
    </div>
  );
};
export const KICKER_H = 78;

// ------------------------------------------------------------------ blocks
/** How a block (card, picture, row) arrives in this style, from share `at` of the scene. */
export function useEnter() {
  const b = useBeat();
  const { frame, fps, dur, skin } = b;
  return (at: number, i = 0): React.CSSProperties => {
    if (at < 0) return {};
    const f = frame - at * dur;
    const t = f / fps;
    const sp = (damping: number, stiffness: number) => spring({ frame: f, fps, config: { damping, stiffness, mass: 0.75 } });
    const side = i % 2 ? 1 : -1;
    switch (skin.enter) {
      case "mask": { const e = OUT(clamp(t / 0.7)); return { opacity: clamp(t / 0.22), translate: `0 ${((1 - e) * 90).toFixed(1)}px` }; }
      case "draw": { const e = sp(15, 130); return { opacity: clamp(t / 0.14), translate: `0 ${((1 - e) * -46).toFixed(1)}px`, rotate: `${((1 - e) * side * 3).toFixed(2)}deg` }; }
      case "type": { const e = OUT(clamp(t / 0.42)); return { opacity: clamp(t / 0.1), clipPath: `inset(-6% ${((1 - e) * 106 - 6).toFixed(1)}% -12% -6%)` }; }
      case "drop": { const e = sp(12, 140); return { opacity: clamp(t / 0.1), translate: `0 ${((e - 1) * 130).toFixed(1)}px`, rotate: `${((1 - e) * side * 8).toFixed(2)}deg` }; }
      case "pop": { const e = sp(12, 180); return { opacity: clamp(t / 0.1), scale: String(Math.max(0.01, 0.6 + 0.4 * e)) }; }
      case "slide": { const e = OUT(clamp(t / 0.5)); return { opacity: clamp(t / 0.14), translate: `${(side * (1 - e) * 260).toFixed(1)}px 0` }; }
      case "stamp": { const e = OUT(clamp(t / 0.28)); return { opacity: clamp(t / 0.09), scale: String(1 + 0.16 * (1 - e)) }; }
      case "drift": { const e = OUT(clamp(t / 1)); return { opacity: clamp(t / 0.6), translate: `0 ${((1 - e) * 54).toFixed(1)}px` }; }
      default: { const e = sp(17, 130); return { opacity: clamp(e * 1.5), translate: `0 ${((1 - e) * 60).toFixed(1)}px` }; }
    }
  };
}

/** The surface things are written on, with the ornament of the style. Children are placed inside it from its corner. */
export const Card: React.FC<{
  x: number; y: number; w: number; h: number; at?: number; i?: number; tone?: "plain" | "good" | "bad" | "accent" | "alt"; dim?: number; children?: React.ReactNode; style?: React.CSSProperties;
}> = ({ x, y, w, h, at = 0, i = 0, tone = "plain", dim = 0, children, style }) => {
  const b = useBeat();
  const enter = useEnter();
  const { S, P, m, skin, frame } = b;
  const dark = m < 0.5;
  const edge = tone === "good" ? S.green : tone === "bad" ? S.red : tone === "alt" ? S.alt : S.accent;
  const toned = tone !== "plain";
  const tilt = skin.card === "tape" || skin.card === "sheet" ? (random(`tilt${i}`) - 0.5) * (skin.card === "sheet" ? 1.6 : 1.3) : 0;
  const base: React.CSSProperties = { position: "absolute", inset: 0, background: S.bg, border: S.border, borderRadius: S.radius, boxShadow: S.shadow };
  const deco: Record<Skin["card"], React.ReactNode> = {
    gold: (
      <>
        <div style={{ ...base, border: toned ? `2.5px solid ${edge}` : S.border }} />
        <div style={{ position: "absolute", left: "12%", right: "12%", top: -1, height: 3, background: `linear-gradient(90deg, transparent, ${toned ? edge : P.accent}, transparent)` }} />
      </>
    ),
    plain: <div style={{ ...base, border: toned ? `4px solid ${edge}` : S.border }} />,
    tape: (
      <>
        <div style={{ ...base, borderTop: toned ? `12px solid ${edge}` : undefined }} />
        <div style={{ position: "absolute", left: w / 2 - 66, top: -20, width: 132, height: 38, background: dark ? "rgba(226,176,90,0.62)" : "rgba(255,224,102,0.78)", rotate: `${i % 2 ? 2.5 : -3}deg`, boxShadow: "0 2px 3px rgba(0,0,0,0.12)" }} />
      </>
    ),
    crop: (
      <>
        <div style={{ ...base, border: toned ? `2.5px solid ${edge}` : S.border }} />
        <svg width={w} height={h} style={{ position: "absolute", inset: 0, overflow: "visible" }}>
          {[[0, 0, 1, 1], [w, 0, -1, 1], [0, h, 1, -1], [w, h, -1, -1]].map(([px, py, sx, sy], n) => <path key={n} d={`M ${px - sx * 9} ${py + sy * 24} L ${px - sx * 9} ${py - sy * 9} L ${px + sx * 24} ${py - sy * 9}`} fill="none" stroke={toned ? edge : P.accent} strokeWidth={4} />)}
        </svg>
      </>
    ),
    press: <div style={{ position: "absolute", left: 0, right: 0, top: 0, height: 10, background: toned ? edge : S.ink }} />,
    ticks: (
      <>
        <div style={{ ...base, border: toned ? `2.5px solid ${edge}` : S.border }} />
        <div style={{ position: "absolute", left: 24, top: -2, width: 74, height: 5, borderRadius: 3, background: toned ? edge : `linear-gradient(90deg, ${S.accent}, ${S.alt})` }} />
        <div style={{ position: "absolute", right: 24, bottom: -2, width: 38, height: 5, borderRadius: 3, background: toned ? edge : S.alt }} />
      </>
    ),
    sheet: (
      <>
        <div style={{ position: "absolute", inset: 0, translate: "10px 12px", rotate: `${i % 2 ? -1.3 : 1.4}deg`, background: toned ? edge : [dark ? "#ffb703" : "#1f7a8c", dark ? "#ff8f6b" : "#e9a23b", dark ? "#8bd3ff" : "#d9481f"][i % 3], borderRadius: S.radius, boxShadow: "0 14px 24px rgba(10,24,30,0.2)" }} />
        <div style={{ ...base }} />
      </>
    ),
    bubble: (
      <>
        <svg width={64} height={50} style={{ position: "absolute", left: -20, bottom: -1 }}><path d="M 44 0 C 44 30 26 44 2 49 C 30 53 54 46 62 26 Z" fill={S.bg} /></svg>
        <div style={{ ...base, border: toned ? `5px solid ${edge}` : S.border }} />
      </>
    ),
    frost: (
      <>
        <div style={{ ...base, border: toned ? `2.5px solid ${edge}` : S.border }} />
        <div style={{ position: "absolute", inset: 0, borderRadius: S.radius, background: "linear-gradient(180deg, rgba(255,255,255,0.14) 0%, rgba(255,255,255,0) 40%)" }} />
      </>
    ),
    sign: (
      <>
        <div style={{ ...base, overflow: "hidden" }}>
          <svg width={w} height={16} style={{ position: "absolute", left: 0, top: 0 }}>
            <rect width={w} height={16} fill={toned ? edge : "#ffd21f"} />
            {Array.from({ length: Math.ceil(w / 44) + 1 }, (_, n) => <path key={n} d={`M ${n * 44 - 10} 16 L ${n * 44 + 6} 0 L ${n * 44 + 28} 0 L ${n * 44 + 12} 16 Z`} fill="#161616" opacity={toned ? 0 : 1} />)}
          </svg>
        </div>
      </>
    ),
    skew: (
      <>
        <div style={{ ...base, transform: "skewX(-4deg)" }} />
        <div style={{ position: "absolute", left: 0, top: 0, bottom: 0, width: 16, transform: "skewX(-4deg)", borderRadius: "14px 0 0 14px", background: toned ? edge : i % 2 ? S.alt : S.accent }} />
      </>
    ),
    pop: <div style={{ ...base, border: toned ? `8px solid ${edge}` : S.border }} />,
  };
  const float = Math.sin(frame / 46 + i * 1.7) * 2.2; // ambient: never quite still
  return (
    <div style={{ position: "absolute", left: x, top: y, width: w, height: h, ...enter(at, i) }}>
      <div style={{ position: "absolute", inset: 0, rotate: `${tilt.toFixed(2)}deg`, translate: `0 ${float.toFixed(2)}px`, opacity: 1 - 0.62 * dim, ...style }}>
        {deco[skin.card]}
        {children}
      </div>
    </div>
  );
};

const luma = (c: string) => { const q = c.startsWith("#") ? [1, 3, 5].map((i) => parseInt(c.slice(i, i + 2), 16)) : (c.match(/[\d.]+/g) ?? ["0", "0", "0"]).map(Number); return q[0] * 0.3 + q[1] * 0.59 + q[2] * 0.11; };
/** Dark or white, whichever reads on `bg`. */
export const inkOn = (bg: string) => (luma(bg) > 150 ? "#14161c" : "#ffffff");
/** An icon in the style's holder. */
export const Badge: React.FC<{ icon: string; x: number; y: number; size: number; at?: number; tone?: "accent" | "alt" | "good" | "bad"; card?: boolean; i?: number }> = ({ icon, x, y, size, at = 0, tone = "accent", card, i = 0 }) => {
  const b = useBeat();
  const { S, P, m, skin } = b;
  const dark = m < 0.5;
  const c = tone === "good" ? (card ? S.green : P.green) : tone === "bad" ? (card ? S.red : P.red) : tone === "alt" ? (card ? S.alt : P.alt) : card ? S.accent : P.accent;
  const e = at < 0 ? 1 : b.pop(at, 12, 170);
  const R = size / 2;
  const on = inkOn;
  const holder: Record<Skin["badge"], [React.ReactNode, string]> = {
    ring: [<circle key="a" cx={R} cy={R} r={R - 4} fill={dark ? "rgba(255,201,74,0.1)" : "rgba(201,138,0,0.1)"} stroke={c} strokeWidth={4} />, c],
    soft: [<circle key="a" cx={R} cy={R} r={R} fill={c} opacity={0.17} />, c],
    ink: [<g key="a" fill="none" stroke={c} strokeWidth={size * 0.036} strokeLinecap="round"><path d={`M ${R * 0.5} ${R * 0.25} C ${R * 1.4} ${-R * 0.1} ${R * 2.05} ${R * 0.5} ${R * 1.92} ${R * 1.15} C ${R * 1.76} ${R * 1.96} ${R * 0.75} ${R * 2.06} ${R * 0.26} ${R * 1.55} C ${-R * 0.14} ${R * 1.05} ${R * 0.05} ${R * 0.4} ${R * 0.76} ${R * 0.14}`} /></g>, c],
    square: [skinSquare(size, c, dark), look().name === "atlas" ? c : on(c)],
    round: [<circle key="a" cx={R} cy={R} r={R} fill={c} />, on(c)],
    sign: [<rect key="a" x={R * 0.32} y={R * 0.32} width={R * 1.36} height={R * 1.36} rx={R * 0.18} fill={tone === "accent" ? "#ffd21f" : c} stroke="#161616" strokeWidth={size * 0.035} transform={`rotate(45 ${R} ${R})`} />, tone === "accent" ? "#161616" : on(c)],
    blob: [<path key="a" d={`M ${R} 0 C ${R * 1.7} ${-R * 0.06} ${R * 2.08} ${R * 0.6} ${R * 1.96} ${R * 1.18} C ${R * 1.82} ${R * 1.86} ${R * 1.2} ${R * 2.06} ${R * 0.74} ${R * 1.95} C ${R * 0.14} ${R * 1.8} ${-R * 0.08} ${R * 1.2} ${R * 0.06} ${R * 0.72} C ${R * 0.2} ${R * 0.22} ${R * 0.56} ${R * 0.03} ${R} 0 Z`} fill={tone === "accent" ? (card ? "#ffe14d" : "#ffffff") : c} />, tone === "accent" ? "#23123f" : on(c)],
  };
  const [bg, ink] = holder[skin.badge];
  const s = size * (skin.badge === "sign" ? 0.44 : 0.54);
  return (
    <div style={{ position: "absolute", left: x, top: y, width: size, height: size, opacity: clamp(e * 2), scale: String(Math.max(0.01, 0.5 + 0.5 * e)) }}>
      <svg width={size} height={size} style={{ position: "absolute", inset: 0, overflow: "visible" }}>{bg}</svg>
      <div style={{ position: "absolute", left: (size - s) / 2, top: (size - s) / 2 }}><Icon name={icon} size={s} color={ink} /></div>
    </div>
  );
};
const skinSquare = (size: number, c: string, dark: boolean) =>
  look().name === "atlas" ? <rect key="a" x={2} y={2} width={size - 4} height={size - 4} fill={dark ? "rgba(90,209,255,0.1)" : "rgba(20,116,212,0.09)"} stroke={c} strokeWidth={3.5} /> : <rect key="a" width={size} height={size} rx={look().name === "editorial" ? 0 : size * 0.24} fill={c} />;

// ------------------------------------------------------------------ numbers
/** Uzbek number format: 67 500 · 0,05 */
export const fmt = (v: number, d = 0): string => {
  const [a, b] = Math.abs(v).toFixed(d).split(".");
  const s = a.length > 4 || Number(a) >= 1000 ? a.replace(/\B(?=(\d{3})+(?!\d))/g, "\u202f") : a;
  return (v < 0 ? "−" : "") + s + (b ? `,${b}` : "");
};
/** Digits after the decimal point that a value needs. */
export const decimals = (v: number): number => { const s = String(v); const i = s.indexOf("."); return i < 0 ? 0 : s.length - i - 1; };

/** Digits are set in equal widths (tabular), so a number is measured with its digits as zeros. */
export const numW = (s: string) => s.replace(/\d/g, "0");
/** A value that counts up to where it stops; the space is that of the final number, so nothing jumps. */
export const Count: React.FC<{
  to: number; from?: number; d?: number; pre?: string; unit?: string; x: number; y: number; w: number; size: number; at?: number; sec?: number;
  color?: string; align?: "left" | "center" | "right"; key2?: boolean; card?: boolean; unitSize?: number; still?: boolean;
}> = ({ to, from = 0, d, pre = "", unit = "", x, y, w, size, at = 0.08, sec = 1.1, color, align = "left", card, unitSize = 0.46, still }) => {
  const b = useBeat();
  const tx = useTx();
  const ty = numType();
  const dd = d ?? decimals(to);
  const e = still ? 1 : Easing.out(Easing.cubic)(clamp((b.frame - at * b.dur) / (sec * b.fps)));
  const v = from + (to - from) * e;
  const sign = unit === "+" || unit === "%"; // these belong to the number itself
  const u = unit ? tx(unit) : "", us = sign ? Math.max(unitSize, 0.72) : unitSize, ug = sign ? 0.03 : 0.14;
  const full = textW(numW(pre + fmt(to, dd)), size, ty) + (u ? textW(u, size * us, ty) + size * ug : 0);
  const s = size * Math.min(1, w / full);
  const show = still || at < 0 ? 1 : clamp((b.frame - at * b.dur) / (0.16 * b.fps));
  const ink = keyInk(b, !card);
  const solid = ["strip", "pill", "tape", "side", "block", "marker"].includes(b.skin.mark) && !card ? { color: b.P.accent } : ink;
  return (
    <div style={{ position: "absolute", left: x, top: y, width: w, height: size, display: "flex", justifyContent: align === "center" ? "center" : align === "right" ? "flex-end" : "flex-start", alignItems: "baseline", fontFamily: ty.font, fontWeight: ty.weight, fontSize: s, lineHeight: `${size}px`, letterSpacing: `${ty.track}em`, whiteSpace: "pre", opacity: show, fontVariantNumeric: "tabular-nums" }}>
      <span style={color ? { color } : { ...solid, display: "inline-block" }}>{pre + fmt(v, dd)}</span>
      {u ? <span style={{ fontSize: s * us, marginLeft: s * ug, ...(sign && !color ? { ...solid, display: "inline-block" } : { color: color ?? (card ? b.S.ink : b.P.ink) }) }}>{u}</span> : null}
    </div>
  );
};

/** A soft arrival of a whole picture or drawing: 0..1 with a little rise. */
export const useRise = () => { const b = useBeat(); return (at: number, s = 0.7, dy = 40): React.CSSProperties => { const e = at < 0 ? 1 : b.go(at, s); return { opacity: clamp(e * 1.5), translate: `0 ${((1 - e) * dy).toFixed(1)}px` }; }; };
