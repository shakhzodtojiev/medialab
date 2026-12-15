/**
 * Modern viral motion for the keynote look (spec `vfx`, owner 2026-12-15: "if it is pleasant and modern"):
 *  - words     blur-rise word-by-word reveal, the key word pops
 *  - marker    hand-drawn brush underline under key words, a hand-drawn ring around big numbers
 *  - paper     torn-paper sweep on some cuts (colour paper with grain and a white torn fringe)
 *  - moves     cuts rotate zoom-through, whip, circle mask (besides paper)
 *  - parallax  2.5D object cards: slow tilt, push-in, a light that moves against the tilt
 *  - light     a light leak in the key colour over the clinic call (not over the opening: the owner disliked it)
 *  - punch     soft accents on events: zoom pulse, light bloom, a small nudge
 *  - stickers  a die-cut emoji sticker per beat (`sticker` on the beat)
 * Every motion is frame-driven; it runs by default over the keynote look; `vfx: false` or `look: "classic"` turns it off.
 */
import { lightLeak } from "@remotion/effects/light-leak";
import React from "react";
import { AbsoluteFill, Easing, interpolate, random, Solid, spring, useCurrentFrame, useVideoConfig } from "remotion";

export type VfxName = "words" | "marker" | "paper" | "moves" | "parallax" | "light" | "punch" | "stickers";
export const VFX_NAMES: VfxName[] = ["words", "marker", "paper", "moves", "parallax", "light", "punch", "stickers"];
export type Vx = Record<VfxName, boolean>;
export const VX_NONE: Vx = { words: false, marker: false, paper: false, moves: false, parallax: false, light: false, punch: false, stickers: false };

/** `vfx: "all"` or `{ name: true, … }`; only with the keynote look */
export const vxOf = (spec: { look?: string; vfx?: false | "all" | Partial<Record<VfxName, boolean>> }): Vx => {
  if (spec.look === "classic" || spec.vfx === false) return VX_NONE;
  if (spec.vfx === undefined || spec.vfx === "all") return Object.fromEntries(VFX_NAMES.map((n) => [n, true])) as Vx;
  return { ...VX_NONE, ...spec.vfx };
};

const E = Easing.bezier(0.2, 0, 0, 1);
const INOUT = Easing.bezier(0.65, 0, 0.35, 1);
const cl = (x: number) => Math.max(0, Math.min(1, x));

/* ------------------------------------------------------------------ cuts */

export type CutKind = "fade" | "paper" | "zoom" | "push" | "mask";
/** the cut into beat i: the hook fades in; later cuts take turns (paper every other cut when on) */
export const cutOf = (i: number, vx: Vx): CutKind => {
  if (i === 0 || (!vx.moves && !vx.paper)) return "fade";
  if (vx.paper && !vx.moves) return i % 2 ? "paper" : "fade";
  if (!vx.paper) return (["zoom", "push", "mask"] as const)[(i - 1) % 3];
  return (["paper", "zoom", "paper", "push", "paper", "mask"] as const)[(i - 1) % 6];
};

/** frames the paper sheet runs before and after its cut */
export const PAPER_HALF = 9;

/** enter style of a beat for its cut kind, t = frames since the cut */
export const enterStyle = (kind: CutKind, t: number, width: number): React.CSSProperties => {
  switch (kind) {
    case "zoom": {
      const e = E(cl(t / 12));
      return { transform: `scale(${1.16 - 0.16 * e})`, filter: e < 1 ? `blur(${(1 - e) * 10}px)` : undefined, opacity: 0.45 + 0.55 * cl(t / 4) };
    }
    case "push": {
      // a calm Keynote push (the whip pan read as cheap, research 2026-12-15): a short slide, a touch of blur
      const e = E(cl(t / 12));
      return { transform: `translateX(${(1 - e) * width * 0.2}px)`, filter: e < 1 ? `blur(${(1 - e) * 6}px)` : undefined, opacity: 0.55 + 0.45 * cl(t / 5) };
    }
    case "mask": {
      const e = E(cl(t / 14));
      return { clipPath: e < 1 ? `circle(${18 + e * 70}% at 50% 40%)` : undefined, transform: `scale(${1.04 - 0.04 * e})` };
    }
    case "paper": {
      const e = E(cl(t / 14));
      return { transform: `scale(${1.06 - 0.06 * e})` };
    }
    default:
      return { opacity: E(cl(t / 10)) };
  }
};

/** a torn edge along x: points (x, depth 0..1) */
const tornEdge = (seed: string, width: number, step = 22) =>
  Array.from({ length: Math.ceil(width / step) + 2 }, (_, i) => [i * step - step / 2 + (random(`${seed}x${i}`) - 0.5) * step * 0.6, random(`${seed}y${i}`)] as const);

/** sheet outline: torn top at y=0 and torn bottom at y=h, `edge` px deep */
const sheetPath = (seed: string, width: number, h: number, edge: number, grow = 0) => {
  const top = tornEdge(`${seed}t`, width).map(([x, d]) => `${x.toFixed(1)} ${(edge * (0.15 + 0.85 * d) - grow).toFixed(1)}`);
  const bot = tornEdge(`${seed}b`, width).reverse().map(([x, d]) => `${x.toFixed(1)} ${(h - edge * (0.15 + 0.85 * d) + grow).toFixed(1)}`);
  return `M ${top.join(" L ")} L ${bot.join(" L ")} Z`;
};

const GRAIN = "data:image/svg+xml;utf8," + encodeURIComponent(
  '<svg xmlns="http://www.w3.org/2000/svg" width="220" height="220"><filter id="n"><feTurbulence type="fractalNoise" baseFrequency="0.75" numOctaves="3" stitchTiles="stitch"/><feColorMatrix type="saturate" values="0"/></filter><rect width="220" height="220" filter="url(#n)"/></svg>');

/** a sheet of colour paper with torn edges sweeps up across the screen; it covers it fully at its middle frame.
 *  Pure SVG (no CSS clip-path / filter layers): those left a stale copy of the sheet in some render tabs. */
export const PaperSweep: React.FC<{ seed: string; c1: string; c2: string }> = ({ seed, c1, c2 }) => {
  const f = useCurrentFrame();
  const { width, height } = useVideoConfig();
  const ids = `pp${React.useId().replace(/:/g, "")}`;
  const edge = 90;
  const W = width + 80, H = height + edge * 2;
  const p = INOUT(cl(f / (PAPER_HALF * 2)));
  if (p <= 0 || p >= 1) return null;
  const y = Math.round(interpolate(p, [0, 1], [height + 40, -H - 40]));
  const tilt = interpolate(p, [0, 1], [3, -3]);
  const sheet = sheetPath(seed, W, H, edge);
  return (
    <svg width={width} height={height} viewBox={`0 0 ${width} ${height}`} style={{ position: "absolute", inset: 0, pointerEvents: "none" }}>
      <defs>
        <linearGradient id={`${ids}g`} x1="0" y1="0" x2="0.4" y2="1"><stop offset="0" stopColor={c2} /><stop offset="1" stopColor={c1} /></linearGradient>
        <pattern id={`${ids}n`} width="220" height="220" patternUnits="userSpaceOnUse"><image href={GRAIN} width="220" height="220" /></pattern>
      </defs>
      <g transform={`translate(-40 ${y}) rotate(${tilt.toFixed(2)} ${W / 2} ${H / 2})`}>
        <path d={sheet} transform="translate(0 22)" fill="#000000" opacity={0.35} />
        <path d={sheetPath(`${seed}w`, W, H, edge, 10)} fill="#f7f4ee" />
        <path d={sheet} fill={`url(#${ids}g)`} />
        <path d={sheet} fill={`url(#${ids}n)`} opacity={0.18} />
      </g>
    </svg>
  );
};

/* ------------------------------------------------------------------ light leak */

const hueOf = (hex: string) => {
  const m = hex.replace("#", "");
  const [r, g, b] = [0, 2, 4].map((i) => parseInt(m.slice(i, i + 2), 16) / 255);
  const mx = Math.max(r, g, b), mn = Math.min(r, g, b), d = mx - mn;
  if (!d) return 0;
  const h = mx === r ? ((g - b) / d) % 6 : mx === g ? (b - r) / d + 2 : (r - g) / d + 4;
  return (h * 60 + 360) % 360;
};

/** a light leak tinted to the key colour (the leak itself is orange, about 35°; the effect turns hue the other way), `dur` frames long */
export const Leak: React.FC<{ dur: number; seed: number; accent: string; o?: number }> = ({ dur, seed, accent, o = 0.6 }) => {
  const f = useCurrentFrame();
  const { width, height } = useVideoConfig();
  return (
    <AbsoluteFill style={{ mixBlendMode: "screen", opacity: o, pointerEvents: "none" }}>
      <Solid width={width} height={height} color="#000000"
        effects={[lightLeak({ seed, hueShift: (395 - hueOf(accent)) % 360, progress: interpolate(f, [0, dur - 1], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }) })]} />
    </AbsoluteFill>
  );
};

/* ------------------------------------------------------------------ hand-drawn marker */

/** a marker bar under a key word, drawn left to right as k goes 0..1; `join` reaches over the gap to the next key
 *  word so a run of key words reads as one stroke (no dashes, no seams) */
export const BrushUnderline: React.FC<{ k: number; c1: string; c2: string; size: number; first: boolean; join: number }> = ({ k, c1, c2, size, first, join }) => {
  const h = Math.max(4, Math.round(size * 0.075));
  return (
    <span style={{ position: "absolute", left: first ? -size * 0.02 : 0, right: -join, bottom: -size * 0.08, height: h, pointerEvents: "none",
      borderRadius: `${first ? h : 0}px ${join ? 0 : h}px ${join ? 0 : h}px ${first ? h : 0}px`,
      background: `linear-gradient(90deg, ${c1}, ${c2})`, boxShadow: `0 0 ${Math.round(size * 0.12)}px ${c1}88`,
      transform: `scaleX(${k.toFixed(3)})`, transformOrigin: "0 50%" }} />
  );
};

/** a loose hand-drawn ring around a block (a big number), drawn as k goes 0..1 */
export const HandRing: React.FC<{ k: number; color: string; w?: number }> = ({ k, color, w = 9 }) => (
  <svg viewBox="0 0 200 100" preserveAspectRatio="none" style={{ position: "absolute", left: "-14%", top: "-18%", width: "128%", height: "136%", overflow: "visible", pointerEvents: "none" }}>
    <path d="M 36 16 C 88 0, 178 6, 192 44 C 204 84, 124 99, 72 93 C 18 87, 2 60, 12 38 C 20 20, 52 10, 96 8" fill="none" stroke={color} strokeWidth={w * 0.32} strokeLinecap="round"
      pathLength={100} strokeDasharray="100 100" strokeDashoffset={100 * (1 - k)} opacity={k > 0 ? 1 : 0} />
  </svg>
);

/* ------------------------------------------------------------------ sticker */

/** a die-cut emoji sticker that pops in, tilted, with a slow wiggle */
export const Sticker: React.FC<{ s: string; V: boolean; at?: number }> = ({ s, V, at = 10 }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const p = spring({ frame: f - at, fps, config: { damping: 9, stiffness: 160, mass: 0.7 } });
  const size = V ? 120 : 110;
  const o = 5;
  const outline = [[o, 0], [-o, 0], [0, o], [0, -o], [o * 0.7, o * 0.7], [-o * 0.7, o * 0.7], [o * 0.7, -o * 0.7], [-o * 0.7, -o * 0.7]].map(([x, y]) => `drop-shadow(${x}px ${y}px 0 #ffffff)`).join(" ");
  return (
    <div style={{ position: "absolute", right: V ? 80 : 130, top: V ? 330 : 120, zIndex: 6, fontSize: size, lineHeight: 1, fontFamily: "'Apple Color Emoji', 'Noto Color Emoji', sans-serif",
      transform: `rotate(${-10 + 4 * Math.sin(f / 18)}deg) scale(${p})`, opacity: cl((f - at) / 3), filter: `${outline} drop-shadow(0 14px 18px rgba(0,0,0,0.55))` }}>
      {s}
    </div>
  );
};

/* ------------------------------------------------------------------ punch */

/** soft light bloom from the centre, tinted */
export const Bloom: React.FC<{ d: number; color: string }> = ({ d, color }) => {
  const a = Math.max(0, 1 - d / 14);
  return <AbsoluteFill style={{ background: `radial-gradient(circle at 50% 45%, ${color}55 0%, rgba(255,255,255,0.10) 30%, transparent 65%)`, opacity: a * a, mixBlendMode: "screen", pointerEvents: "none" }} />;
};
