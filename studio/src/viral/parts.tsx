/**
 * Shared viral parts: layout context, ten backdrops, kinetic words with highlights, DocFilm object panel,
 * icons, person grid, brand pill. Every motion is frame-driven.
 */
import { noise2D } from "@remotion/noise";
import React, { createContext, useContext } from "react";
import { AbsoluteFill, Easing, interpolate, random, Sequence, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { ICON } from "../docfilm/care";
import { OBJECTS } from "../docfilm/DocFilm";
import { ShotClock } from "../docfilm/kit";
import type { Art } from "./types";
import type { Style } from "./styles";
import { BrushUnderline, VX_NONE, type Vx } from "./vfx";

export const EASE = Easing.bezier(0.2, 0, 0, 1);
export const clamp = (x: number, lo = 0, hi = 1) => Math.max(lo, Math.min(hi, x));

type Ctx = { st: Style; font: string; V: boolean; dur: number; still: boolean; night: number; vx?: Vx };
export const VCtx = createContext<Ctx>(null as any);
export const useV = () => {
  const c = useContext(VCtx);
  const frame = useCurrentFrame();
  const { fps, width, height } = useVideoConfig();
  const k = clamp(frame / Math.max(1, c.dur));
  /** night-aware ink for the "dusk" sky template */
  const ink = c.st.id === "dusk" && c.night > 0.5 ? "#ffffff" : c.st.ink;
  return { ...c, frame, fps, width, height, k, ink, vx: c.vx ?? VX_NONE };
};

/** eased 0..1 between beat progress a and b */
export const span = (k: number, a: number, b: number, ease = EASE) => ease(clamp((k - a) / Math.max(1e-6, b - a)));
export const pop = (frame: number, at: number, fps: number, damping = 12) =>
  spring({ frame: frame - at, fps, config: { damping, stiffness: 170, mass: 0.7 } });

/* ------------------------------------------------------------------ backdrops */

/** fine monochrome noise tile (SVG turbulence) for a still film grain */
const GRAIN = "data:image/svg+xml;utf8," + encodeURIComponent(
  '<svg xmlns="http://www.w3.org/2000/svg" width="256" height="256"><filter id="n"><feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="2" stitchTiles="stitch"/><feColorMatrix type="saturate" values="0"/></filter><rect width="256" height="256" filter="url(#n)"/></svg>');

/** soft neon light pools that drift slowly (the dark-neon base of every template) */
const Aurora: React.FC<{ colors: string[]; o?: number }> = ({ colors, o = 0.3 }) => {
  const f = useCurrentFrame();
  const { width, height } = useVideoConfig();
  return (
    <>
      {colors.map((c, i) => {
        const r = Math.max(width, height) * (0.32 + 0.08 * (i % 2));
        const x = width * [0.15, 0.85, 0.5][i % 3] + noise2D(`ax${i}`, f / 260, 0) * width * 0.18;
        const y = height * [0.22, 0.72, 0.45][i % 3] + noise2D(`ay${i}`, 0, f / 260) * height * 0.12;
        return <div key={i} style={{ position: "absolute", left: x - r, top: y - r, width: r * 2, height: r * 2, borderRadius: "50%", background: `radial-gradient(circle, ${c} 0%, transparent 68%)`, opacity: o }} />;
      })}
    </>
  );
};

const Vignette: React.FC = () => <AbsoluteFill style={{ background: "radial-gradient(circle at 50% 45%, transparent 42%, rgba(0,0,0,0.62) 100%)" }} />;

/** a thin glowing light line */
const NeonLine: React.FC<{ x1: number; y1: number; x2: number; y2: number; c: string; w?: number; o?: number }> = ({ x1, y1, x2, y2, c, w = 4, o = 1 }) => {
  const len = Math.hypot(x2 - x1, y2 - y1), ang = (Math.atan2(y2 - y1, x2 - x1) * 180) / Math.PI;
  return <div style={{ position: "absolute", left: x1, top: y1 - w / 2, width: len, height: w, borderRadius: w, background: c, opacity: o, transformOrigin: "0 50%", transform: `rotate(${ang}deg)`, boxShadow: `0 0 ${w * 4}px ${c}, 0 0 ${w * 10}px ${c}88` }} />;
};

export const Backdrop: React.FC<{ st: Style; night?: number }> = ({ st, night = 0 }) => {
  const f = useCurrentFrame();
  const { width, height } = useVideoConfig();
  const D = Math.hypot(width, height);
  const base: React.CSSProperties = { position: "absolute", inset: 0 };
  const dark = (c1: string, c2: string) => `radial-gradient(circle at 50% 38%, ${c2} 0%, ${c1} 72%)`;
  switch (st.backdrop) {
    case "keynote": {
      // a Keynote stage that shimmers: three soft pools of the key colours drift and fade in and out (an Apple
      // wallpaper mesh), and a faint wide sheen of light crosses now and then
      const M = Math.max(width, height);
      const wave = (p: number, ph: number) => 0.5 + 0.5 * Math.sin(f / p + ph);
      const pools = [
        { c: st.accent, x: 0.5 + 0.16 * Math.sin(f / 150), y: 0.2 + 0.06 * Math.cos(f / 170), r: 0.62, o: 0.13 + 0.09 * wave(95, 0) },
        { c: st.accent2, x: 0.2 + 0.14 * Math.cos(f / 165), y: 0.74 + 0.07 * Math.sin(f / 135), r: 0.5, o: 0.06 + 0.08 * wave(115, 2) },
        { c: st.accent, x: 0.86 + 0.08 * Math.sin(f / 155 + 1), y: 0.52 + 0.1 * Math.cos(f / 125), r: 0.42, o: 0.04 + 0.07 * wave(105, 4) },
      ];
      const sweep = (f % 300) / 300;
      return (
        <AbsoluteFill style={{ background: "#000000", overflow: "hidden" }}>
          {pools.map((p, i) => (
            <div key={i} style={{ position: "absolute", left: width * p.x - M * p.r, top: height * p.y - M * p.r, width: M * p.r * 2, height: M * p.r * 2, borderRadius: "50%",
              background: `radial-gradient(circle, ${p.c} 0%, transparent 64%)`, opacity: p.o }} />
          ))}
          <div style={{ position: "absolute", left: interpolate(sweep, [0, 1], [-width * 1.2, width * 1.2]), top: -height * 0.2, width: width * 0.9, height: height * 1.4, transform: "rotate(18deg)",
            background: "linear-gradient(90deg, transparent, rgba(255,255,255,0.045), transparent)", opacity: interpolate(sweep, [0, 0.15, 0.85, 1], [0, 1, 1, 0]) }} />
          {/* a fine still grid that fades out towards the edges (a moving 1 px grid shimmers) */}
          <div style={{ ...base, backgroundImage: "linear-gradient(rgba(255,255,255,0.095) 1px, transparent 1px), linear-gradient(90deg, rgba(255,255,255,0.095) 1px, transparent 1px)",
            backgroundSize: "90px 90px", backgroundPosition: `${Math.round(width / 2)}px 0px`,
            WebkitMaskImage: "radial-gradient(ellipse 90% 75% at 50% 42%, #000 20%, transparent 100%)", maskImage: "radial-gradient(ellipse 90% 75% at 50% 42%, #000 20%, transparent 100%)" }} />
          {/* still film grain: texture on the black */}
          <div style={{ ...base, backgroundImage: `url("${GRAIN}")`, backgroundSize: "256px 256px", opacity: 0.07, mixBlendMode: "screen" }} />
        </AbsoluteFill>
      );
    }
    case "rays":
      return (
        <AbsoluteFill style={{ background: dark(st.bg, st.bg2) }}>
          <Aurora colors={[st.accent, st.accent2]} o={0.18} />
          <div style={{ position: "absolute", left: width / 2 - D, top: height * 0.42 - D, width: D * 2, height: D * 2, transform: `rotate(${f * 0.2}deg)`,
            background: `repeating-conic-gradient(from 0deg, ${st.accent}12 0deg 5deg, transparent 5deg 20deg)` }} />
          <Vignette />
        </AbsoluteFill>
      );
    case "synth": {
      const sun = Math.min(width, height) * 0.55;
      return (
        <AbsoluteFill style={{ background: `linear-gradient(180deg, ${st.bg} 0%, ${st.bg2} 58%, #0b0318 58%, #030108 100%)` }}>
          <Aurora colors={[st.accent2, st.accent]} o={0.16} />
          <div style={{ position: "absolute", left: width / 2 - sun / 2, top: height * 0.58 - sun * 0.62, width: sun, height: sun, borderRadius: "50%", opacity: 0.5,
            background: `linear-gradient(180deg, ${st.accent2}, #ff7a00 70%)`,
            WebkitMaskImage: "repeating-linear-gradient(180deg, #000 0 26px, transparent 26px 34px)", maskImage: "repeating-linear-gradient(180deg, #000 0 26px, transparent 26px 34px)",
            filter: `drop-shadow(0 0 60px ${st.accent2})` }} />
          <div style={{ position: "absolute", left: -width, right: -width, top: height * 0.58, height: height * 0.9, transformOrigin: "50% 0", transform: "perspective(500px) rotateX(62deg)",
            backgroundImage: `linear-gradient(${st.accent} 3px, transparent 3px), linear-gradient(90deg, ${st.accent} 3px, transparent 3px)`,
            backgroundSize: "90px 90px", backgroundPosition: `0 ${(f * 3) % 90}px`, opacity: 0.45, filter: `drop-shadow(0 0 6px ${st.accent})` }} />
          <Vignette />
        </AbsoluteFill>
      );
    }
    case "paper": {
      // myth / fact: near-black with a red and a green neon light streak and a fine dot matrix
      const s = (f * 1.2) % (width * 0.6);
      return (
        <AbsoluteFill style={{ background: dark(st.bg, st.bg2) }}>
          <Aurora colors={[st.bad, st.good]} o={0.16} />
          <div style={{ ...base, backgroundImage: "radial-gradient(rgba(255,255,255,0.07) 1.6px, transparent 2.2px)", backgroundSize: "26px 26px", backgroundPosition: `${f * 0.3}px ${f * 0.2}px` }} />
          <NeonLine x1={-200 + s} y1={height * 0.16} x2={width * 0.55 + s} y2={height * 0.1} c={st.bad} w={5} o={0.75} />
          <NeonLine x1={width * 0.45 - s} y1={height * 0.9} x2={width + 200 - s} y2={height * 0.84} c={st.good} w={5} o={0.75} />
          <Vignette />
        </AbsoluteFill>
      );
    }
    case "scan": {
      const flick = 0.85 + 0.15 * random(`fl${Math.floor(f / 2)}`);
      return (
        <AbsoluteFill style={{ background: `radial-gradient(circle at 50% 45%, ${st.bg2} 0%, ${st.bg} 65%)` }}>
          <div style={{ ...base, background: `radial-gradient(circle at 50% 45%, rgba(255,45,45,${0.18 + 0.08 * Math.sin(f / 9)}) 0%, transparent 55%)` }} />
          <div style={{ ...base, opacity: flick, backgroundImage: "repeating-linear-gradient(0deg, rgba(255,255,255,0.045) 0 2px, transparent 2px 6px)", backgroundPosition: `0 ${f % 6}px` }} />
          <div style={{ position: "absolute", left: 0, right: 0, height: 140, top: ((f * 9) % (height + 300)) - 150, background: "linear-gradient(180deg, transparent, rgba(255,60,60,0.09), transparent)" }} />
        </AbsoluteFill>
      );
    }
    case "split":
      return (
        <AbsoluteFill style={{ background: `linear-gradient(120deg, ${st.bg} 0%, #3b4654 48%, #a66a00 100%)` }}>
          {Array.from({ length: 14 }, (_, i) => {
            const x = random(`bx${i}`) * width, y0 = random(`by${i}`) * height, r = 30 + random(`br${i}`) * 110;
            const y = (y0 - f * (0.4 + random(`bs${i}`) * 0.8)) % (height + 300);
            return <div key={i} style={{ position: "absolute", left: x - r, top: (y < -200 ? y + height + 300 : y) - r, width: r * 2, height: r * 2, borderRadius: "50%",
              background: i % 2 ? "rgba(255,183,3,0.22)" : "rgba(142,202,230,0.16)", filter: "blur(18px)" }} />;
          })}
        </AbsoluteFill>
      );
    case "chat":
      // dark-mode messenger: deep navy, faint glowing dot pattern, blue and green light pools
      return (
        <AbsoluteFill style={{ background: `linear-gradient(180deg, ${st.bg}, ${st.bg2})` }}>
          <Aurora colors={[st.accent, st.accent2]} o={0.2} />
          <div style={{ ...base, opacity: 0.6, backgroundImage: `radial-gradient(circle at 20px 20px, ${st.accent}22 7px, transparent 8px), radial-gradient(circle at 70px 60px, ${st.accent2}1c 5px, transparent 6px)`, backgroundSize: "96px 96px", backgroundPosition: `0 ${-f * 0.4}px` }} />
          <Vignette />
        </AbsoluteFill>
      );
    case "sky": {
      // neon dusk: a dark sky, a glowing ringed sun sinking behind a neon horizon, stars and moon at night
      const sunY = interpolate(night, [0, 1], [height * 0.6, height * 0.86]);
      const R = Math.min(width, height) * 0.36;
      return (
        <AbsoluteFill style={{ background: `linear-gradient(180deg, ${st.bg} 0%, ${st.bg2} 62%, #4a1236 100%)` }}>
          <Aurora colors={[st.accent2, st.accent]} o={0.18} />
          {Array.from({ length: 60 }, (_, i) => (
            <div key={i} style={{ position: "absolute", left: random(`sx${i}`) * width, top: random(`sy${i}`) * height * 0.75, width: 3, height: 3, borderRadius: 2, background: "#fff",
              opacity: (0.25 + 0.6 * night) * (0.4 + 0.6 * Math.abs(Math.sin(f / 14 + i))) }} />
          ))}
          <div style={{ position: "absolute", left: width / 2 - R, top: sunY - R, width: R * 2, height: R * 2, borderRadius: "50%", opacity: 0.5 - 0.25 * night,
            background: `linear-gradient(180deg, ${st.accent}, #ff2bd6)`, boxShadow: `0 0 120px ${st.accent}` }} />
          <div style={{ position: "absolute", left: width / 2 - R * 1.25, top: sunY - R * 1.25, width: R * 2.5, height: R * 2.5, borderRadius: "50%", border: `3px solid ${st.accent}`, opacity: 0.35, boxShadow: `0 0 30px ${st.accent}` }} />
          <div style={{ position: "absolute", left: 0, right: 0, top: height * 0.8, bottom: 0, background: `linear-gradient(180deg, #12061f, #05020b)` }} />
          <NeonLine x1={0} y1={height * 0.8} x2={width} y2={height * 0.8} c={st.accent} w={4} o={0.9} />
          <div style={{ position: "absolute", right: width * 0.12, top: height * 0.1, width: 110, height: 110, borderRadius: "50%", background: "#e9eeff", boxShadow: "inset -24px -8px 0 0 #b9c4ff, 0 0 70px rgba(157,180,255,0.8)", opacity: night }} />
          <Vignette />
        </AbsoluteFill>
      );
    }
    case "hazard": {
      const tape = (top: number, rot: number, dir: number): React.ReactNode => (
        <div style={{ position: "absolute", left: -200, right: -200, top, height: 56, transform: `rotate(${rot}deg)`, boxShadow: `0 0 34px ${st.accent}88, 0 10px 30px rgba(0,0,0,0.6)`,
          backgroundImage: `repeating-linear-gradient(45deg, ${st.accent} 0 40px, #0a0a0a 40px 80px)`, backgroundPosition: `${dir * f * 3}px 0`, opacity: 0.85 }} />
      );
      return (
        <AbsoluteFill style={{ background: dark(st.bg, st.bg2) }}>
          <Aurora colors={[st.accent, st.accent2]} o={0.12} />
          <div style={{ ...base, backgroundImage: `linear-gradient(${st.accent}0d 2px, transparent 2px), linear-gradient(90deg, ${st.accent}0d 2px, transparent 2px)`, backgroundSize: "60px 60px" }} />
          {tape(height > width ? 120 : 6, -3, 1)}
          {tape(height - (height > width ? 330 : 72), 3, -1)}
          <Vignette />
        </AbsoluteFill>
      );
    }
    case "versus": {
      // dark arena: a red neon side and a blue neon side split by a glowing diagonal
      const V = height > width;
      const y1 = V ? height * 0.44 : height, y2 = V ? height * 0.56 : 0;
      return (
        <AbsoluteFill style={{ background: "#05060c" }}>
          <div style={{ ...base, background: `radial-gradient(circle at 12% 18%, ${st.bg}88 0%, transparent 55%)` }} />
          <div style={{ ...base, background: `radial-gradient(circle at 88% 82%, ${st.bg2}88 0%, transparent 55%)` }} />
          <div style={{ ...base, backgroundImage: "repeating-linear-gradient(115deg, rgba(255,255,255,0.035) 0 14px, transparent 14px 44px)", backgroundPosition: `${f * 2}px 0` }} />
          {V ? <NeonLine x1={-40} y1={y1} x2={width + 40} y2={y2} c="#ffffff" w={4} o={0.85} /> : <NeonLine x1={width * 0.45} y1={y1} x2={width * 0.55} y2={y2} c="#ffffff" w={4} o={0.85} />}
          <Vignette />
        </AbsoluteFill>
      );
    }
    case "pop":
    default:
      return (
        <AbsoluteFill style={{ background: dark(st.bg, "#1a0b3a") }}>
          <Aurora colors={[st.bg2, st.accent2, "#8b5cf6"]} o={0.22} />
          {Array.from({ length: 26 }, (_, i) => {
            const c = ["#fde047", "#22d3ee", "#ff3fd8", "#a78bfa"][i % 4];
            const x = random(`cx${i}`) * width, y = ((random(`cy${i}`) * height + f * (1 + random(`cs${i}`) * 2)) % (height + 40)) - 20;
            return <div key={`c${i}`} style={{ position: "absolute", left: x, top: y, width: 14, height: 6, borderRadius: 3, background: c, transform: `rotate(${f * 4 + i * 40}deg)`, opacity: 0.75, boxShadow: `0 0 12px ${c}` }} />;
          })}
          <Vignette />
        </AbsoluteFill>
      );
  }
};

/* ------------------------------------------------------------------ 3D look (after DocFilm's golden style) */

/** Extruded 3D type in CSS: stepped layers in the style's edge colour, then a soft contact shadow. */
export const extrude = (edge: string, size: number, layers = 7) => {
  const step = Math.max(1, size * 0.011);
  const l = Array.from({ length: layers }, (_, i) => `${((i + 1) * step * 0.5).toFixed(1)}px ${((i + 1) * step).toFixed(1)}px 0 ${edge}`);
  return [...l, `0 ${(layers * step + size * 0.06).toFixed(1)}px ${(size * 0.22).toFixed(1)}px rgba(0,0,0,0.32)`].join(", ");
};

/** a light glint that sweeps across a surface every `period` frames (gold-shine of the DocFilm kit) */
export const shineBg = (frame: number, period = 84, a = 0.55) => {
  const t = (frame % period) / period;
  return {
    backgroundImage: `linear-gradient(105deg, transparent 38%, rgba(255,255,255,${a}) 50%, transparent 62%)`,
    backgroundSize: "260% 100%", backgroundRepeat: "no-repeat", backgroundPosition: `${interpolate(t, [0, 0.45, 1], [160, -60, -60])}% 0`,
  } as React.CSSProperties;
};

/** slow glowing particles over the backdrop, in the style's accent (the golden dust of DocFilm) */
export const Sparkles: React.FC<{ st: Style; n?: number }> = ({ st, n = 34 }) => {
  const f = useCurrentFrame();
  const { width, height } = useVideoConfig();
  if (st.clean) return null;
  const col = st.id === "messenger" || st.id === "dusk" ? "#ffffff" : st.accent;
  return (
    <AbsoluteFill style={{ pointerEvents: "none" }}>
      {Array.from({ length: n }, (_, i) => {
        const r = 2 + random(`spr${i}`) * 5;
        const x = random(`spx${i}`) * width + noise2D(`spn${i}`, f / 220, 0) * 60;
        const y = (((random(`spy${i}`) * (height + 200) - f * (0.25 + random(`sps${i}`) * 0.6)) % (height + 200)) + height + 200) % (height + 200) - 100;
        const tw = 0.25 + 0.75 * Math.abs(Math.sin(f / (18 + random(`spt${i}`) * 26) + i));
        return <div key={i} style={{ position: "absolute", left: x, top: y, width: r * 2, height: r * 2, borderRadius: "50%", background: col, opacity: 0.55 * tw, boxShadow: `0 0 ${r * 4}px ${col}` }} />;
      })}
    </AbsoluteFill>
  );
};

/* ------------------------------------------------------------------ kinetic words */

type Word = { w: string; hi: boolean };
export const parseWords = (text: string): Word[] => {
  const out: Word[] = [];
  let inHi = false;
  for (const raw of text.split(/\s+/).filter(Boolean)) {
    const starts = raw.startsWith("*"), ends = raw.endsWith("*") && raw.length > 1;
    if (starts) inHi = true;
    out.push({ w: raw.replace(/\*/g, ""), hi: inHi });
    if (ends) inHi = false;
  }
  return out;
};
export const plain = (text: string) => text.replace(/\*/g, "");

/** font size so the text fits about `lines` lines of `width` px */
export const fit = (text: string, width: number, max: number, lines: number, st: Style, upper = st.upper) => {
  const t = plain(text);
  const cw = st.cw * (upper && !st.upper ? 1.15 : 1);
  const perLine = Math.max(6, t.length / lines);
  const longest = Math.max(...t.split(/\s+/).map((w) => w.length));
  return Math.round(Math.min(max, width / (perLine * cw), (width * 0.96) / (longest * cw)));
};

export const Kinetic: React.FC<{ text: string; size: number; at?: number; per?: number; align?: "center" | "left"; color?: string; maxWidth?: number; upper?: boolean; lineHeight?: number }> = ({
  text, size, at = 0, per = 3, align = "center", color, maxWidth, upper, lineHeight = 1.08,
}) => {
  const { st, frame, fps, still, ink, vx } = useV();
  const words = parseWords(text);
  const modern = st.clean && vx.words;
  const up = upper ?? st.upper;
  return (
    <div style={{ display: "flex", flexWrap: "wrap", justifyContent: align === "center" ? "center" : "flex-start", columnGap: size * 0.26, rowGap: size * 0.08, maxWidth,
      fontWeight: st.weight, fontStyle: st.italic ? "italic" : undefined, fontSize: size, lineHeight, color: color ?? ink, textTransform: up ? "uppercase" : undefined, textAlign: align,
      letterSpacing: st.clean ? "-0.025em" : undefined,
      textShadow: st.clean ? `0 0 ${Math.round(size * 0.28)}px rgba(255,255,255,0.14)` : color ? extrude("rgba(0,0,0,0.13)", size, 4) : extrude(st.edge, size) }}>
      {words.map((wd, i) => {
        // modern: words start right after the cut and come a little quicker, so a new beat is never empty
        const t = still ? 999 : modern && at <= 10 ? frame - 1 - i * Math.min(per, 2) : frame - at - i * per;
        const s = clamp(spring({ frame: t, fps, config: { damping: 11, stiffness: 180, mass: 0.6 } }), 0, 1.25);
        const lin = clamp(t / 6);
        let tr = "", op = clamp(t / 3), shadow: string | undefined;
        switch (st.anim) {
          case "pop": tr = `translateY(${(1 - s) * size * 0.5}px) scale(${0.35 + 0.65 * s})`; break;
          case "slide": tr = `translateY(${(1 - EASE(lin)) * size * 0.8}px)`; op = EASE(lin); break;
          case "stamp": tr = `scale(${interpolate(lin, [0, 1], [1.8, 1])}) rotate(${interpolate(lin, [0, 1], [-8, 0])}deg)`; op = lin; break;
          case "glitch": {
            const g = t < 10 ? (random(`g${i}${Math.floor(t / 2)}`) - 0.5) * size * 0.25 : 0;
            tr = `translateX(${g}px)`; op = t > 0 ? 1 : 0;
            shadow = t < 12 && t > 0 ? `${size * 0.06}px 0 #ff004c, ${-size * 0.06}px 0 #00f0ff` : undefined; break;
          }
          case "rise": tr = `translateY(${(1 - EASE(lin)) * size * 0.45}px)`; op = EASE(lin); break;
          case "type": op = t > 0 ? 1 : 0; tr = `translateY(${t > 0 && t < 3 ? 4 : 0}px)`; break;
          case "wave": tr = `translateY(${(1 - EASE(lin)) * size * 0.6 + Math.sin(frame / 10 + i * 0.7) * size * 0.03}px)`; op = EASE(lin); break;
          case "slam": tr = `scale(${interpolate(clamp(t / 5), [0, 1], [2.4, 1])})`; op = clamp(t / 2); break;
          case "whip": tr = `translateX(${(1 - EASE(clamp(t / 7))) * size * 3}px) skewX(${(1 - clamp(t / 7)) * -18}deg)`; op = clamp(t / 4); break;
        }
        let blur = 0;
        if (modern) {
          // blur-rise: each word sharpens as it rises; the key word lands with a small pop
          const e = EASE(lin);
          const hs = wd.hi ? clamp(spring({ frame: t - 2, fps, config: { damping: 8, stiffness: 200, mass: 0.6 } }), 0, 1.3) : 1;
          tr = `translateY(${(1 - e) * size * 0.35}px) scale(${(0.92 + 0.08 * e) * (wd.hi ? 0.82 + 0.18 * hs : 1)})`;
          op = clamp(t / 5);
          blur = (1 - e) * size * 0.07;
        }
        const hk = still ? 1 : EASE(clamp((t - 4) / 8));
        const mk = still ? 1 : EASE(clamp((t - 9) / 12));
        return (
          <span key={i} style={{ display: "inline-block", position: "relative", transform: tr, opacity: op, textShadow: shadow ? `${shadow}, ${extrude(st.edge, size)}` : undefined, whiteSpace: "nowrap",
            filter: blur > 0.3 ? `blur(${blur.toFixed(1)}px)` : undefined }}>
            {wd.hi ? <Hi k={hk} m={mk} size={size} first={!words[i - 1]?.hi} join={words[i + 1]?.hi ? size * 0.26 : 0}>{wd.w}</Hi> : wd.w}
          </span>
        );
      })}
    </div>
  );
};

/** the template's highlight for one word, k = reveal 0..1 */
export const Hi: React.FC<{ k: number; m?: number; size: number; first?: boolean; join?: number; children: React.ReactNode }> = ({ k, m, size, first = true, join = 0, children }) => {
  const { st, frame, vx } = useV();
  const pad = "0 0.08em";
  const breathe = 0.8 + 0.2 * Math.sin(frame / 24);
  const slab = `0 ${(size * 0.07).toFixed(1)}px 0 ${st.edge}, 0 ${(size * 0.16).toFixed(1)}px ${(size * 0.2).toFixed(1)}px rgba(0,0,0,0.35)`;
  switch (st.hi) {
    case "keynote": {
      const word = <span style={{ backgroundImage: `linear-gradient(90deg, ${st.accent}, ${st.accent2})`, WebkitBackgroundClip: "text", backgroundClip: "text", color: "transparent", textShadow: "none",
        filter: `drop-shadow(0 0 ${(size * 0.16 * k * breathe).toFixed(1)}px ${st.accent}aa)` }}>{children}</span>;
      if (!vx.marker) return word;
      return <span style={{ position: "relative", display: "inline-block" }}>{word}<BrushUnderline k={m ?? k} c1={st.accent} c2={st.accent2} size={size} first={first} join={join} /></span>;
    }
    case "box":
      return (
        <span style={{ position: "relative", zIndex: 0, isolation: "isolate", display: "inline-block", padding: `0 ${size * 0.12}px`, color: k > 0.4 ? st.accentInk : undefined, textShadow: k > 0.4 ? "none" : undefined }}>
          <span style={{ position: "absolute", inset: `${size * 0.02}px 0`, backgroundColor: st.accent, ...shineBg(frame), borderRadius: size * 0.1, transform: `scaleX(${k})`, transformOrigin: "0 50%", zIndex: -1, boxShadow: slab }} />
          {children}
        </span>
      );
    case "gradient":
      return <span style={{ textShadow: "none", backgroundImage: `linear-gradient(90deg, ${st.accent}, ${st.accent2})`, WebkitBackgroundClip: "text", backgroundClip: "text", color: "transparent", filter: `drop-shadow(0 0 ${size * 0.06}px rgba(4,6,24,0.95)) drop-shadow(0 ${size * 0.04}px 0 rgba(0,0,0,0.85)) drop-shadow(0 0 ${18 * k}px ${st.accent})` }}>{children}</span>;
    case "marker":
      return <span style={{ backgroundImage: `linear-gradient(transparent 55%, ${st.accent}66 55%, ${st.accent}66 92%, transparent 92%)`, backgroundRepeat: "no-repeat", backgroundSize: `${k * 100}% 100%`, padding: pad }}>{children}</span>;
    case "color":
      return <span style={{ color: st.accent, textShadow: `${extrude(st.edge, size)}, 0 0 ${30 * k}px ${st.accent}` }}>{children}</span>;
    case "glow":
      return <span style={{ color: st.accent, textShadow: `${extrude(st.edge, size)}, 0 0 ${10 + 30 * k}px ${st.accent}aa` }}>{children}</span>;
    case "bubble":
      return <span style={{ color: st.accent, textShadow: `${extrude(st.edge, size)}, 0 0 ${24 * k}px ${st.accent}` }}>{children}</span>;
    case "underline":
      return (
        <span style={{ position: "relative", color: st.accent, textShadow: `${extrude(st.edge, size)}, 0 0 ${24 * k}px ${st.accent}` }}>
          {children}
          <span style={{ position: "absolute", left: 0, right: 0, bottom: -size * 0.06, height: size * 0.09, borderRadius: size * 0.05, background: st.accent, boxShadow: `0 0 18px ${st.accent}`, transform: `scaleX(${k})`, transformOrigin: "0 50%" }} />
        </span>
      );
    case "tape":
      return <span style={{ display: "inline-block", backgroundColor: st.accent, ...shineBg(frame), color: st.accentInk, textShadow: "none", padding: `0 ${size * 0.14}px`, transform: `rotate(-2deg) scale(${0.9 + 0.1 * k})`, boxShadow: slab }}>{children}</span>;
    case "outline":
      return <span style={{ color: st.accent, WebkitTextStroke: `${Math.max(3, size * 0.04)}px #101010`, paintOrder: "stroke fill", textShadow: `0 ${size * 0.06}px 0 #101010` } as React.CSSProperties}>{children}</span>;
  }
};

/* ------------------------------------------------------------------ DocFilm object in a panel */

const GLOSS = "linear-gradient(180deg, rgba(255,255,255,0.18) 0%, transparent 32%)";

export const ArtPanel: React.FC<{ art: Art; w: number; h: number; radius?: number; dark?: boolean; frame?: boolean; gray?: number }> = ({ art, w, h, radius = 36, dark, frame = true, gray = 0 }) => {
  const { st, dur, still, vx } = useV();
  const cur = useCurrentFrame();
  const Obj = (OBJECTS as Record<string, React.FC<{ p: Record<string, any> }>>)[art.kind];
  if (!Obj) return null;
  const isDark = dark ?? st.dark;
  const sc = Math.min(w / 1600, h / 700) * (art.zoom ?? 1);
  const durFrames = still ? 100 : Math.max(30, dur);
  const inner = (
    <div style={{ position: "absolute", left: w / 2 - 800 * sc + (art.x ?? 0) * sc, top: h / 2 - 350 * sc + (art.y ?? 0) * sc, width: 1600, height: 700, transform: `scale(${sc})`, transformOrigin: "0 0" }}>
      <ShotClock.Provider value={{ durFrames, from: 0, eraAt: () => (isDark ? 0 : 1), timeline: [] }}>
        <Obj p={art.p ?? {}} />
      </ShotClock.Provider>
    </div>
  );
  if (st.clean && vx.parallax && !still) {
    // 2.5D: the card tilts slowly in depth, the object pushes in and drifts, a soft light moves against the tilt
    const kk = clamp(cur / Math.max(1, dur));
    // no 3D tilt: rotating a card re-samples its fine lines every frame and they shimmer
    const rx = 3.5 * Math.sin(cur / 55), ry = -5 * Math.sin(cur / 70 + 1);
    const push = 1 + 0.06 * EASE(kk), dx = 0, dy = 0;
    return (
      <div style={{ position: "relative", width: w, height: h, flex: "none", perspective: 1400 }}>
        <div style={{ position: "absolute", inset: 0, borderRadius: Math.max(radius, 44), overflow: "hidden", filter: gray ? `grayscale(${gray})` : undefined,
          background: isDark ? "linear-gradient(180deg, #232326 0%, #161618 100%)" : "linear-gradient(180deg, #ffffff, #f2f2f7)",
          boxShadow: `inset 0 1px 0 rgba(255,255,255,0.1), 0 0 0 1px rgba(255,255,255,0.07), ${(-ry * 3).toFixed(1)}px ${(30 + rx * 3).toFixed(1)}px 60px -24px rgba(0,0,0,0.9), 0 0 80px -20px ${st.accent}40` }}>
          <div style={{ position: "absolute", inset: 0, transform: `translate(${dx}px, ${dy}px) scale(${push})`, transformOrigin: "50% 50%" }}>{inner}</div>
          <div style={{ position: "absolute", inset: 0, pointerEvents: "none", background: `radial-gradient(circle at ${50 - ry * 7}% ${30 + rx * 7}%, rgba(255,255,255,0.09) 0%, transparent 55%)` }} />
        </div>
      </div>
    );
  }
  if (st.clean)  // an Apple widget: a still, rounded, softly lit card
    return (
      <div style={{ position: "relative", width: w, height: h, flex: "none", borderRadius: Math.max(radius, 44), overflow: "hidden", filter: gray ? `grayscale(${gray})` : undefined,
        background: isDark ? "linear-gradient(180deg, #232326 0%, #161618 100%)" : "linear-gradient(180deg, #ffffff, #f2f2f7)",
        boxShadow: `inset 0 1px 0 rgba(255,255,255,0.1), 0 0 0 1px rgba(255,255,255,0.07), 0 30px 60px -24px rgba(0,0,0,0.9), 0 0 80px -20px ${st.accent}40` }}>
        {still ? <Sequence from={cur - 90} layout="none">{inner}</Sequence> : inner}
      </div>
    );
  // a floating 3D card: slow tilt and bob (none on covers), lit metal rim, gloss, a glint now and then
  const ft = still ? 0 : cur;
  const rx = 3 * Math.sin(ft / 47), ry = 5 * Math.sin(ft / 61), ty = 9 * Math.sin(ft / 37);
  const rim = 7;
  const glint: React.CSSProperties = still ? {} : shineBg(ft, 120, isDark ? 0.16 : 0.32);
  return (
    <div style={{ position: "relative", width: w, height: h, flex: "none", perspective: 1600 }}>
      {frame ? <div style={{ position: "absolute", left: "8%", right: "8%", bottom: -34, height: 46, borderRadius: "50%", background: "rgba(0,0,0,0.45)", filter: "blur(18px)", opacity: 0.8 - ty / 40 }} /> : null}
      <div style={{ position: "absolute", inset: 0, transform: `translateY(${ty}px) rotateX(${rx}deg) rotateY(${ry}deg)`, transformStyle: "preserve-3d", borderRadius: radius,
        padding: frame ? rim : 0, background: frame ? `linear-gradient(135deg, ${st.accent} 0%, ${st.accent2} 100%)` : undefined,
        boxShadow: frame ? `0 ${h * 0.04}px 0 ${st.edge}, 0 40px 80px -24px rgba(0,0,0,0.7), 0 0 50px ${st.accent}66, 0 0 120px ${st.accent2}33` : undefined }}>
        <div style={{ position: "relative", width: "100%", height: "100%", borderRadius: radius - (frame ? rim : 0), overflow: "hidden", filter: gray ? `grayscale(${gray})` : undefined,
          background: frame ? (isDark ? "radial-gradient(circle at 50% 35%, #171b30, #06070d 80%)" : "radial-gradient(circle at 50% 40%, #ffffff, #fbf3df 70%, #f0dfb6)") : undefined }}>
          <div style={{ position: "absolute", left: -rim, top: -rim, width: w, height: h }}>
            {still ? <Sequence from={cur - 90} layout="none">{inner}</Sequence> : inner}
          </div>
          {frame ? <div style={{ position: "absolute", inset: 0, pointerEvents: "none", backgroundRepeat: "no-repeat",
            backgroundImage: [glint.backgroundImage, GLOSS].filter(Boolean).join(", "),
            backgroundSize: glint.backgroundImage ? "260% 100%, 100% 100%" : "100% 100%",
            backgroundPosition: glint.backgroundImage ? `${glint.backgroundPosition}, 0 0` : "0 0" }} /> : null}
        </div>
      </div>
    </div>
  );
};

/* ------------------------------------------------------------------ small parts */

export const Icon: React.FC<{ name: string; size: number; color: string }> = ({ name, size, color }) => (
  <svg width={size} height={size} viewBox="-50 -50 100 100" style={{ overflow: "visible", flex: "none" }}>
    {(ICON[name] ?? ICON.ok)(color)}
  </svg>
);

export const PeopleGrid: React.FC<{ total: number; mark: number; k: number; size: number; color: string; off: string }> = ({ total, mark, k, size, color, off }) => {
  const cols = 10, rows = Math.ceil(total / cols), cell = size / cols;
  return (
    <svg width={size} height={rows * cell * 1.15} viewBox={`0 0 ${cols * 100} ${rows * 115}`}>
      {Array.from({ length: total }, (_, i) => {
        const on = i < mark && k > (i / Math.max(1, mark)) * 0.9;
        const x = (i % cols) * 100 + 50, y = Math.floor(i / cols) * 115 + 20;
        return (
          <g key={i} fill={on ? color : off} transform={on ? `translate(${x} ${y}) scale(1.08) translate(${-x} ${-y})` : undefined}>
            <circle cx={x} cy={y + 12} r={17} />
            <path d={`M ${x - 28} ${y + 88} q 0 -52 28 -52 q 28 0 28 52 Z`} />
          </g>
        );
      })}
    </svg>
  );
};

export const BrandPill: React.FC<{ text: string }> = ({ text }) => {
  const { st, V, font } = useV();
  return (
    <div style={{ position: "absolute", left: 0, right: 0, top: V ? 218 : 44, display: "flex", justifyContent: "center", zIndex: 5 }}>
      <div style={st.clean ? { padding: "10px 26px", borderRadius: 999, background: "rgba(255,255,255,0.08)", color: "rgba(235,235,245,0.78)", fontFamily: font, fontWeight: 600, fontSize: V ? 28 : 24, letterSpacing: 1.5 }
        : { padding: "10px 26px", borderRadius: 999, background: "rgba(0,0,0,0.45)", border: `3px solid ${st.accent}`, color: "#ffffff", fontFamily: font, fontWeight: 800, fontSize: V ? 30 : 26, letterSpacing: 2, backdropFilter: "blur(6px)" }}>
        {text}
      </div>
    </div>
  );
};
