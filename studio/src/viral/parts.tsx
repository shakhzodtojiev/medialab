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

export const EASE = Easing.bezier(0.2, 0, 0, 1);
export const clamp = (x: number, lo = 0, hi = 1) => Math.max(lo, Math.min(hi, x));

type Ctx = { st: Style; font: string; V: boolean; dur: number; still: boolean; night: number };
export const VCtx = createContext<Ctx>(null as any);
export const useV = () => {
  const c = useContext(VCtx);
  const frame = useCurrentFrame();
  const { fps, width, height } = useVideoConfig();
  const k = clamp(frame / Math.max(1, c.dur));
  /** night-aware ink for the "dusk" sky template */
  const ink = c.st.id === "dusk" && c.night > 0.5 ? "#ffffff" : c.st.ink;
  return { ...c, frame, fps, width, height, k, ink };
};

/** eased 0..1 between beat progress a and b */
export const span = (k: number, a: number, b: number, ease = EASE) => ease(clamp((k - a) / Math.max(1e-6, b - a)));
export const pop = (frame: number, at: number, fps: number, damping = 12) =>
  spring({ frame: frame - at, fps, config: { damping, stiffness: 170, mass: 0.7 } });

/* ------------------------------------------------------------------ backdrops */

export const Backdrop: React.FC<{ st: Style; night?: number }> = ({ st, night = 0 }) => {
  const f = useCurrentFrame();
  const { width, height } = useVideoConfig();
  const D = Math.hypot(width, height);
  const base: React.CSSProperties = { position: "absolute", inset: 0 };
  switch (st.backdrop) {
    case "rays":
      return (
        <AbsoluteFill style={{ background: `radial-gradient(circle at 50% 42%, ${st.bg2}, ${st.bg} 70%)` }}>
          <div style={{ position: "absolute", left: width / 2 - D, top: height * 0.42 - D, width: D * 2, height: D * 2, transform: `rotate(${f * 0.25}deg)`,
            background: `repeating-conic-gradient(from 0deg, rgba(255,230,0,0.075) 0deg 7deg, transparent 7deg 20deg)` }} />
          <div style={{ ...base, background: "radial-gradient(circle at 50% 45%, transparent 35%, rgba(0,0,0,0.75) 100%)" }} />
        </AbsoluteFill>
      );
    case "synth": {
      const sun = Math.min(width, height) * 0.55;
      return (
        <AbsoluteFill style={{ background: `linear-gradient(180deg, ${st.bg} 0%, ${st.bg2} 58%, #12051f 58%, #05010d 100%)` }}>
          <div style={{ position: "absolute", left: width / 2 - sun / 2, top: height * 0.58 - sun * 0.62, width: sun, height: sun, borderRadius: "50%", opacity: 0.55,
            background: `linear-gradient(180deg, ${st.accent2}, #ff7a00 70%)`,
            WebkitMaskImage: "repeating-linear-gradient(180deg, #000 0 26px, transparent 26px 34px)", maskImage: "repeating-linear-gradient(180deg, #000 0 26px, transparent 26px 34px)",
            filter: `drop-shadow(0 0 60px ${st.accent2})` }} />
          <div style={{ position: "absolute", left: -width, right: -width, top: height * 0.58, height: height * 0.9, transformOrigin: "50% 0", transform: "perspective(500px) rotateX(62deg)",
            backgroundImage: `linear-gradient(${st.accent} 3px, transparent 3px), linear-gradient(90deg, ${st.accent} 3px, transparent 3px)`,
            backgroundSize: "90px 90px", backgroundPosition: `0 ${(f * 3) % 90}px`, opacity: 0.5 }} />
          <div style={{ ...base, background: "radial-gradient(circle at 50% 50%, transparent 40%, rgba(0,0,0,0.55) 100%)" }} />
        </AbsoluteFill>
      );
    }
    case "paper":
      return (
        <AbsoluteFill style={{ background: `radial-gradient(circle at 30% 20%, ${st.bg}, ${st.bg2})` }}>
          <div style={{ ...base, backgroundImage: "radial-gradient(rgba(0,0,0,0.09) 2px, transparent 2.6px)", backgroundSize: "22px 22px", backgroundPosition: `${f * 0.3}px ${f * 0.2}px` }} />
          <div style={{ position: "absolute", left: -80, top: height * 0.12, width: width * 0.35, height: 26, background: st.bad, opacity: 0.12, transform: "rotate(-8deg)" }} />
          <div style={{ position: "absolute", right: -60, bottom: height * 0.14, width: width * 0.4, height: 26, background: st.good, opacity: 0.12, transform: "rotate(-8deg)" }} />
        </AbsoluteFill>
      );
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
      return (
        <AbsoluteFill style={{ background: `linear-gradient(180deg, ${st.bg}, ${st.bg2})` }}>
          <div style={{ ...base, opacity: 0.5, backgroundImage: "radial-gradient(circle at 20px 20px, rgba(47,128,237,0.10) 9px, transparent 10px), radial-gradient(circle at 70px 60px, rgba(39,174,96,0.10) 6px, transparent 7px)", backgroundSize: "96px 96px", backgroundPosition: `0 ${-f * 0.4}px` }} />
        </AbsoluteFill>
      );
    case "sky": {
      const day = `linear-gradient(180deg, #8fd3ff 0%, ${st.bg} 60%, ${st.bg2} 100%)`;
      const sunY = interpolate(night, [0, 1], [height * 0.18, height * 0.7]);
      const moonY = interpolate(night, [0, 1], [height * 0.75, height * 0.16]);
      return (
        <AbsoluteFill style={{ background: day }}>
          <AbsoluteFill style={{ background: "linear-gradient(180deg, #050826 0%, #1b1550 65%, #3a2470 100%)", opacity: night }} />
          {Array.from({ length: 40 }, (_, i) => (
            <div key={i} style={{ position: "absolute", left: random(`sx${i}`) * width, top: random(`sy${i}`) * height * 0.7, width: 4, height: 4, borderRadius: 2, background: "#fff",
              opacity: night * (0.4 + 0.6 * Math.abs(Math.sin(f / 14 + i))) }} />
          ))}
          <div style={{ position: "absolute", right: width * 0.1, top: sunY, width: 150, height: 150, borderRadius: "50%", background: "radial-gradient(circle, #fff6c2, #ffb000)", boxShadow: "0 0 90px #ffb000", opacity: 1 - night }} />
          <div style={{ position: "absolute", right: width * 0.12, top: moonY, width: 120, height: 120, borderRadius: "50%", background: "#e9eeff", boxShadow: "inset -26px -8px 0 0 #c7d2ff, 0 0 70px rgba(157,180,255,0.7)", opacity: night }} />
          {[0, 1, 2].map((i) => (
            <div key={i} style={{ position: "absolute", top: height * (0.08 + i * 0.1), left: ((f * (0.6 + i * 0.3) + i * 500) % (width + 600)) - 300, width: 260, height: 70, borderRadius: 40, background: "#ffffff", opacity: 0.55 * (1 - night), filter: "blur(4px)" }} />
          ))}
        </AbsoluteFill>
      );
    }
    case "hazard": {
      const tape = (top: number, rot: number, dir: number): React.ReactNode => (
        <div style={{ position: "absolute", left: -200, right: -200, top, height: 64, transform: `rotate(${rot}deg)`, boxShadow: "0 10px 30px rgba(0,0,0,0.6)",
          backgroundImage: `repeating-linear-gradient(45deg, ${st.accent} 0 40px, #111 40px 80px)`, backgroundPosition: `${dir * f * 3}px 0`, opacity: 0.9 }} />
      );
      return (
        <AbsoluteFill style={{ background: `radial-gradient(circle at 50% 40%, ${st.bg2}, ${st.bg} 75%)` }}>
          <div style={{ ...base, backgroundImage: "linear-gradient(rgba(255,255,255,0.035) 2px, transparent 2px), linear-gradient(90deg, rgba(255,255,255,0.035) 2px, transparent 2px)", backgroundSize: "60px 60px" }} />
          {tape(height > width ? 120 : 6, -3, 1)}
          {tape(height - (height > width ? 330 : 72), 3, -1)}
        </AbsoluteFill>
      );
    }
    case "versus": {
      const sway = Math.sin(f / 30) * 2;
      return (
        <AbsoluteFill style={{ background: st.bg2 }}>
          <div style={{ ...base, background: `linear-gradient(${height > width ? 168 : 105 + sway}deg, ${st.bg} 49.6%, #ffffff 49.6%, #ffffff 50.4%, ${st.bg2} 50.4%)` }} />
          <div style={{ ...base, backgroundImage: "repeating-linear-gradient(115deg, rgba(255,255,255,0.06) 0 14px, transparent 14px 44px)", backgroundPosition: `${f * 2}px 0` }} />
          <div style={{ ...base, background: "radial-gradient(circle at 50% 50%, transparent 30%, rgba(0,0,0,0.45) 100%)" }} />
        </AbsoluteFill>
      );
    }
    case "pop":
    default:
      return (
        <AbsoluteFill style={{ background: `linear-gradient(150deg, ${st.bg} 0%, ${st.bg2} 100%)` }}>
          {Array.from({ length: 6 }, (_, i) => {
            const r = Math.min(width, height) * (0.25 + random(`pr${i}`) * 0.25);
            const x = random(`px${i}`) * width + noise2D(`nx${i}`, f / 160, 0) * 120, y = random(`py${i}`) * height + noise2D(`ny${i}`, 0, f / 160) * 120;
            return <div key={i} style={{ position: "absolute", left: x - r, top: y - r, width: r * 2, height: r * 2, borderRadius: "50%", background: i % 2 ? st.accent2 : st.accent, opacity: 0.18, filter: "blur(60px)" }} />;
          })}
          {Array.from({ length: 26 }, (_, i) => {
            const x = random(`cx${i}`) * width, y = ((random(`cy${i}`) * height + f * (1 + random(`cs${i}`) * 2)) % (height + 40)) - 20;
            return <div key={`c${i}`} style={{ position: "absolute", left: x, top: y, width: 14, height: 6, borderRadius: 3, background: ["#fde047", "#22d3ee", "#ffffff", "#f472b6"][i % 4], transform: `rotate(${f * 4 + i * 40}deg)`, opacity: 0.6 }} />;
          })}
        </AbsoluteFill>
      );
  }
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
  const { st, frame, fps, still, ink } = useV();
  const words = parseWords(text);
  const up = upper ?? st.upper;
  return (
    <div style={{ display: "flex", flexWrap: "wrap", justifyContent: align === "center" ? "center" : "flex-start", columnGap: size * 0.26, rowGap: size * 0.08, maxWidth,
      fontWeight: st.weight, fontStyle: st.italic ? "italic" : undefined, fontSize: size, lineHeight, color: color ?? ink, textTransform: up ? "uppercase" : undefined, textAlign: align,
      textShadow: st.dark && !color ? "0 6px 26px rgba(0,0,0,0.5)" : undefined }}>
      {words.map((wd, i) => {
        const t = still ? 999 : frame - at - i * per;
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
        const hk = still ? 1 : EASE(clamp((t - 4) / 8));
        return (
          <span key={i} style={{ display: "inline-block", position: "relative", transform: tr, opacity: op, textShadow: shadow, whiteSpace: "nowrap" }}>
            {wd.hi ? <Hi k={hk} size={size}>{wd.w}</Hi> : wd.w}
          </span>
        );
      })}
    </div>
  );
};

/** the template's highlight for one word, k = reveal 0..1 */
export const Hi: React.FC<{ k: number; size: number; children: React.ReactNode }> = ({ k, size, children }) => {
  const { st } = useV();
  const pad = "0 0.08em";
  switch (st.hi) {
    case "box":
      return (
        <span style={{ position: "relative", zIndex: 0, isolation: "isolate", display: "inline-block", padding: `0 ${size * 0.12}px`, color: k > 0.4 ? st.accentInk : undefined }}>
          <span style={{ position: "absolute", inset: `${size * 0.02}px 0`, background: st.accent, borderRadius: size * 0.1, transform: `scaleX(${k})`, transformOrigin: "0 50%", zIndex: -1 }} />
          {children}
        </span>
      );
    case "gradient":
      return <span style={{ backgroundImage: `linear-gradient(90deg, ${st.accent}, ${st.accent2})`, WebkitBackgroundClip: "text", backgroundClip: "text", color: "transparent", filter: `drop-shadow(0 0 ${size * 0.06}px rgba(4,6,24,0.95)) drop-shadow(0 ${size * 0.04}px 0 rgba(0,0,0,0.85)) drop-shadow(0 0 ${18 * k}px ${st.accent})` }}>{children}</span>;
    case "marker":
      return <span style={{ backgroundImage: `linear-gradient(transparent 55%, ${st.accent}66 55%, ${st.accent}66 92%, transparent 92%)`, backgroundRepeat: "no-repeat", backgroundSize: `${k * 100}% 100%`, padding: pad }}>{children}</span>;
    case "color":
      return <span style={{ color: st.accent, textShadow: `0 0 ${30 * k}px ${st.accent}` }}>{children}</span>;
    case "glow":
      return <span style={{ color: st.accent, textShadow: `0 0 ${10 + 30 * k}px ${st.accent}aa` }}>{children}</span>;
    case "bubble":
      return <span style={{ color: st.accent }}>{children}</span>;
    case "underline":
      return (
        <span style={{ position: "relative", color: st.accent }}>
          {children}
          <span style={{ position: "absolute", left: 0, right: 0, bottom: -size * 0.06, height: size * 0.09, borderRadius: size * 0.05, background: st.accent, transform: `scaleX(${k})`, transformOrigin: "0 50%" }} />
        </span>
      );
    case "tape":
      return <span style={{ display: "inline-block", background: st.accent, color: st.accentInk, padding: `0 ${size * 0.14}px`, transform: `rotate(-2deg) scale(${0.9 + 0.1 * k})`, boxShadow: "0 8px 0 rgba(0,0,0,0.35)" }}>{children}</span>;
    case "outline":
      return <span style={{ color: st.accent, WebkitTextStroke: `${Math.max(3, size * 0.04)}px #101010`, paintOrder: "stroke fill", textShadow: `0 ${size * 0.06}px 0 #101010` } as React.CSSProperties}>{children}</span>;
  }
};

/* ------------------------------------------------------------------ DocFilm object in a panel */

export const ArtPanel: React.FC<{ art: Art; w: number; h: number; radius?: number; dark?: boolean; frame?: boolean; gray?: number }> = ({ art, w, h, radius = 36, dark, frame = true, gray = 0 }) => {
  const { st, dur, still } = useV();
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
  return (
    <div style={{ position: "relative", width: w, height: h, borderRadius: radius, overflow: "hidden", flex: "none", filter: gray ? `grayscale(${gray})` : undefined,
      background: frame ? (isDark ? "radial-gradient(circle at 50% 40%, #2a2014, #0a0705 80%)" : "radial-gradient(circle at 50% 40%, #ffffff, #fbf3df 70%, #f0dfb6)") : undefined,
      border: frame ? `6px solid ${st.accent}` : undefined, boxShadow: frame ? `0 24px 60px -18px rgba(0,0,0,0.55), 0 0 40px ${st.accent}33` : undefined }}>
      {still ? <Sequence from={cur - 90} layout="none">{inner}</Sequence> : inner}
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
      <div style={{ padding: "10px 26px", borderRadius: 999, background: "rgba(0,0,0,0.45)", border: `3px solid ${st.accent}`, color: "#ffffff", fontFamily: font, fontWeight: 800, fontSize: V ? 30 : 26, letterSpacing: 2, backdropFilter: "blur(6px)" }}>
        {text}
      </div>
    </div>
  );
};
