/**
 * Modern viral motion for the keynote look (spec `vfx`, owner 2026-12-15: "if it is pleasant and modern"):
 *  - words     blur-rise word-by-word reveal, the key word pops
 *  - marker    hand-drawn brush underline under key words, a hand-drawn ring around big numbers
 *  - paper     torn-paper sweep on some cuts (colour paper with grain and a white torn fringe)
 *  - moves     cuts rotate zoom-through, whip, circle mask (besides paper)
 *  - parallax  2.5D object cards: slow tilt, push-in, a light that moves against the tilt
 *  - light     a light leak in the key colour over the hook and the clinic call
 *  - punch     soft accents on events: zoom pulse, light bloom, a short chromatic split, a small nudge
 *  - stickers  a die-cut emoji sticker per beat (`sticker` on the beat)
 * Every motion is frame-driven; nothing here runs unless the spec has `look: "keynote"` and `vfx`.
 */
import { lightLeak } from "@remotion/effects/light-leak";
import React from "react";
import { AbsoluteFill, Easing, interpolate, random, Solid, spring, useCurrentFrame, useVideoConfig } from "remotion";

export type VfxName = "words" | "marker" | "paper" | "moves" | "parallax" | "light" | "punch" | "stickers";
export const VFX_NAMES: VfxName[] = ["words", "marker", "paper", "moves", "parallax", "light", "punch", "stickers"];
export type Vx = Record<VfxName, boolean>;
export const VX_NONE: Vx = { words: false, marker: false, paper: false, moves: false, parallax: false, light: false, punch: false, stickers: false };

/** `vfx: "all"` or `{ name: true, … }`; only with the keynote look */
export const vxOf = (spec: { look?: string; vfx?: "all" | Partial<Record<VfxName, boolean>> }): Vx => {
  if (spec.look !== "keynote" || !spec.vfx) return VX_NONE;
  if (spec.vfx === "all") return Object.fromEntries(VFX_NAMES.map((n) => [n, true])) as Vx;
  return { ...VX_NONE, ...spec.vfx };
};

const E = Easing.bezier(0.2, 0, 0, 1);
const INOUT = Easing.bezier(0.65, 0, 0.35, 1);
const cl = (x: number) => Math.max(0, Math.min(1, x));

/* ------------------------------------------------------------------ cuts */

export type CutKind = "fade" | "paper" | "zoom" | "whip" | "mask";
/** the cut into beat i: the hook fades in; later cuts take turns (paper every other cut when on) */
export const cutOf = (i: number, vx: Vx): CutKind => {
  if (i === 0 || (!vx.moves && !vx.paper)) return "fade";
  if (vx.paper && !vx.moves) return i % 2 ? "paper" : "fade";
  if (!vx.paper) return (["zoom", "whip", "mask"] as const)[(i - 1) % 3];
  return (["paper", "zoom", "paper", "whip", "paper", "mask"] as const)[(i - 1) % 6];
};

/** frames the paper sheet runs before and after its cut */
export const PAPER_HALF = 9;

/** enter style of a beat for its cut kind, t = frames since the cut */
export const enterStyle = (kind: CutKind, t: number, width: number): React.CSSProperties => {
  switch (kind) {
    case "zoom": {
      const e = E(cl(t / 13));
      return { transform: `scale(${1.22 - 0.22 * e})`, filter: e < 1 ? `blur(${(1 - e) * 16}px)` : undefined, opacity: cl(t / 5) };
    }
    case "whip": {
      const e = E(cl(t / 11));
      return { transform: `translateX(${(1 - e) * width * 0.5}px) skewX(${(1 - e) * -6}deg)`, filter: e < 1 ? `blur(${(1 - e) * 22}px)` : undefined, opacity: cl(t / 4) };
    }
    case "mask": {
      const e = E(cl(t / 15));
      return { clipPath: e < 1 ? `circle(${e * 80}% at 50% 46%)` : undefined, transform: `scale(${1.05 - 0.05 * e})` };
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

/** a sheet of colour paper with torn edges sweeps up across the screen; it covers it fully at its middle frame */
export const PaperSweep: React.FC<{ seed: string; c1: string; c2: string }> = ({ seed, c1, c2 }) => {
  const f = useCurrentFrame();
  const { width, height } = useVideoConfig();
  const edge = 90;
  const H = height + edge * 2;
  const p = INOUT(cl(f / (PAPER_HALF * 2)));
  const y = interpolate(p, [0, 1], [height + 40, -H - 40]);
  const tilt = interpolate(p, [0, 1], [3, -3]);
  return (
    <AbsoluteFill style={{ pointerEvents: "none" }}>
      <div style={{ position: "absolute", left: -40, top: y, width: width + 80, height: H, transform: `rotate(${tilt}deg)`, filter: "drop-shadow(0 18px 30px rgba(0,0,0,0.55))" }}>
        {/* white torn fringe, a little bigger than the sheet */}
        <div style={{ position: "absolute", inset: 0, background: "#f7f4ee", clipPath: `path("${sheetPath(`${seed}w`, width + 80, H, edge, 10)}")` }} />
        <div style={{ position: "absolute", inset: 0, clipPath: `path("${sheetPath(seed, width + 80, H, edge)}")`,
          background: `linear-gradient(160deg, ${c2} 0%, ${c1} 100%)` }}>
          <div style={{ position: "absolute", inset: 0, backgroundImage: `url("${GRAIN}")`, backgroundSize: "220px 220px", opacity: 0.35, mixBlendMode: "multiply" }} />
          <div style={{ position: "absolute", inset: 0, background: "linear-gradient(90deg, rgba(255,255,255,0.12), transparent 40%, rgba(0,0,0,0.12))" }} />
        </div>
      </div>
    </AbsoluteFill>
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

/** a brush stroke under a word, drawn left to right as k goes 0..1 */
export const BrushUnderline: React.FC<{ k: number; c1: string; c2: string; size: number; seed: string }> = ({ k, c1, c2, size, seed }) => {
  const id = `vbr${React.useId().replace(/:/g, "")}`;
  const wob = (random(seed) - 0.5) * 3;
  return (
    <svg viewBox="0 0 100 20" preserveAspectRatio="none" style={{ position: "absolute", left: "-3%", width: "106%", bottom: -size * 0.2, height: size * 0.32, overflow: "visible", pointerEvents: "none" }}>
      <defs><linearGradient id={id} x1="0" x2="1"><stop offset="0" stopColor={c1} /><stop offset="1" stopColor={c2} /></linearGradient></defs>
      <path d={`M 1 ${12 + wob} C 22 ${7 - wob}, 60 ${5 + wob}, 99 ${9 - wob}`} fill="none" stroke={`url(#${id})`} strokeWidth={size * 0.085} strokeLinecap="round"
        vectorEffect="non-scaling-stroke" pathLength={1} strokeDasharray="1 1" strokeDashoffset={1 - k} style={{ filter: `drop-shadow(0 0 ${size * 0.12}px ${c1}99)` }} />
    </svg>
  );
};

/** a loose hand-drawn ring around a block (a big number), drawn as k goes 0..1 */
export const HandRing: React.FC<{ k: number; color: string; w?: number }> = ({ k, color, w = 9 }) => (
  <svg viewBox="0 0 200 100" preserveAspectRatio="none" style={{ position: "absolute", left: "-14%", top: "-18%", width: "128%", height: "136%", overflow: "visible", pointerEvents: "none" }}>
    <path d="M 36 16 C 88 0, 178 6, 192 44 C 204 84, 124 99, 72 93 C 18 87, 2 60, 12 38 C 20 20, 52 10, 96 8" fill="none" stroke={color} strokeWidth={w} strokeLinecap="round"
      vectorEffect="non-scaling-stroke" pathLength={1} strokeDasharray="1 1" strokeDashoffset={1 - k} style={{ filter: `drop-shadow(0 0 14px ${color}aa)` }} />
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

/** CSS filter for a short chromatic split, d frames after the event */
export const chroma = (d: number) => {
  if (d < 0 || d > 8) return undefined;
  const a = 9 * Math.exp(-d / 2.5);
  return `drop-shadow(${a.toFixed(1)}px 0 0 rgba(255,40,90,0.55)) drop-shadow(${(-a).toFixed(1)}px 0 0 rgba(40,220,255,0.55))`;
};
