/**
 * DocFilm shared frame: shot clock, era backdrop (warm black / warm ivory, both with moving gold light),
 * gold paint servers, glow, shining headline and chapter pill. No subtitles. All motion is frame-driven (useCurrentFrame/interpolate/spring).
 */
import type { Script } from "./script";
import { noise2D } from "@remotion/noise";
import React, { createContext, useContext } from "react";
import { AbsoluteFill, Easing, random, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { F, Pal, headFont, look, pal } from "./theme";
import { STYLE_BACKDROPS } from "./backdrops";

export const EASE = Easing.bezier(0.2, 0, 0, 1);
export const clamp = (x: number, lo = 0, hi = 1) => Math.max(lo, Math.min(hi, x));

export type Shot = {
  id: number | string; chapter: string; lottie?: string; lottiePos?: "left" | "right"; era: "archive" | "modern" | "burn"; kind: string; p?: Record<string, any>;
  title?: string; src?: string; check?: boolean; start: number; end: number; speech: [number, number];
};
export type DocProps = {
  propsFile?: string; name?: string; fps?: number; width?: number; height?: number; durationSec?: number;
  chapters?: { id: string; label: string }[]; timeline?: { year: string; label: string }[];
  audio?: string | null; estimated?: boolean; shots?: Shot[]; clinic?: boolean;
  /** clinic logo file in studio/public (3D coin, top right); null = none */
  logo?: string | null;
  /** on-screen script: "cyrillic" (Prostatanoma channel, default) or "latin" (Yangi Zamon channel); see script.ts */
  script?: Script;
  /** look: golden (default) | lumen | notebook | atlas | editorial (theme.ts, studio/styles.json) */
  style?: string;
};

type Clock = { durFrames: number; from: number; eraAt: (globalFrame: number) => number; timeline: { year: string; label: string }[] };
export const ShotClock = createContext<Clock>({ durFrames: 1, from: 0, eraAt: () => 0, timeline: [] });

/** Shot progress k (0..1), seconds, and the palette at this frame. */
export function useShot() {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const c = useContext(ShotClock);
  const m = c.eraAt(c.from + frame);
  return { frame, fps, k: clamp(frame / c.durFrames), ts: frame / fps, dur: c.durFrames, m, P: pal(m), timeline: c.timeline };
}

/** Eased 0..1 between shot progress a and b. */
export function useSpan() {
  const { k } = useShot();
  return (a: number, b: number, ease = EASE) => (b <= a ? (k >= b ? 1 : 0) : ease(clamp((k - a) / (b - a))));
}

/** Spring 0..1 (overshoots) starting at shot progress `at`. */
export function usePopAt(at: number, damping = 13) {
  const { frame, fps, dur } = useShot();
  return spring({ frame: frame - Math.round(at * dur), fps, config: { damping, stiffness: 150, mass: 0.7 } });
}

/** Gold paint servers shared by every object SVG (url(#dfGold) on black, url(#dfGoldL) on ivory):
 *  polished gold with a bright highlight that sweeps across the stage every ~3.6 s. */
export const GoldDefs: React.FC = () => {
  const frame = useCurrentFrame();
  const shift = ((frame % 90) / 90) * 3200 - 1100;
  const { dark: d, light: l } = look().grad;
  return (
    <svg width={0} height={0} style={{ position: "absolute" }}>
      <defs>
        <linearGradient id="dfGold" gradientUnits="userSpaceOnUse" x1={-700} y1={-200} x2={700} y2={200} gradientTransform={`translate(${shift} 0)`}>
          {[0, 0.4, 0.5, 0.6, 1].map((o, i) => <stop key={i} offset={o} stopColor={d[i]} />)}
        </linearGradient>
        <linearGradient id="dfGoldL" gradientUnits="userSpaceOnUse" x1={-700} y1={-200} x2={700} y2={200} gradientTransform={`translate(${shift} 0)`}>
          {[0, 0.4, 0.5, 0.6, 1].map((o, i) => <stop key={i} offset={o} stopColor={l[i]} />)}
        </linearGradient>
      </defs>
    </svg>
  );
};

/** Glow for everything on the stage: warm gold bloom on black, soft gold lift on ivory. */
export const glowFilter = (m: number) => look().glow(m);

/** Big headline above the object: words rise one after another, a gold highlight sweeps across them,
 *  and a short polished-gold rule draws itself underneath. */
const SweepHeadline: React.FC<{ text: string }> = ({ text }) => {
  const { frame, fps, m, P } = useShot();
  const words = text.split(" ");
  const sweep = ((frame - 14) / (1.6 * fps)) % 2.2; // one pass every ~3.5 s
  const rule = spring({ frame: frame - 10, fps, config: { damping: 20, stiffness: 90 } });
  const hi = m < 0.5 ? "#fff3c4" : "#d99a00";
  const gold = m < 0.5 ? "#ffc94a" : "#b97c00";
  // one line always: the size comes down for long titles (title-safe width 1536 px)
  const size = Math.min(62, Math.floor(1500 / (text.length * 0.7)));
  return (
    <div style={{ position: "absolute", top: 112, left: 192, right: 192, textAlign: "center", filter: glowFilter(m) }}>
      <div style={{ fontFamily: headFont(m), fontWeight: m < 0.5 ? 700 : 900, fontSize: size, lineHeight: 1.12, letterSpacing: m < 0.5 ? 1 : 0.5, whiteSpace: "nowrap", height: 70, display: "flex", alignItems: "center", justifyContent: "center" }}>
        {words.map((w, i) => {
          const s = spring({ frame: frame - 4 - i * 2, fps, config: { damping: 16, stiffness: 160 } });
          const pos = (sweep - i * 0.12) * 100; // the highlight crosses word i a little after word i-1
          return (
            <span
              key={i}
              style={{
                display: "inline-block",
                marginRight: 18,
                opacity: clamp(s),
                translate: `0 ${(1 - clamp(s)) * 26}px`,
                color: "transparent",
                backgroundImage: `linear-gradient(105deg, ${P.ink} 0%, ${P.ink} 38%, ${gold} 45%, ${hi} 50%, ${gold} 55%, ${P.ink} 62%, ${P.ink} 100%)`,
                backgroundSize: "300% 100%",
                backgroundPosition: `${100 - clamp(pos / 100) * 100}% 0`,
                WebkitBackgroundClip: "text",
                backgroundClip: "text",
              }}
            >
              {w}
            </span>
          );
        })}
      </div>
      <div style={{ margin: "14px auto 0", width: 160 * clamp(rule), height: 5, borderRadius: 3, background: `linear-gradient(90deg, rgba(0,0,0,0), ${gold} 20%, ${hi} 50%, ${gold} 80%, rgba(0,0,0,0))` }} />
    </div>
  );
};

/** Headline in the active style: golden sweeps a gold highlight; the other styles have their own treatment. */
export const Headline: React.FC<{ text: string }> = ({ text }) => {
  const h = look().headline;
  return h === "sweep" ? <SweepHeadline text={text} /> : <StyleHeadline text={text} />;
};

/** lumen (clean), notebook (marker), atlas (plate), editorial (press): words rise one after another in the
 *  style's title face; then the style's mark: an accent bar, a highlighter swipe, a plate rule, a red press bar. */
const StyleHeadline: React.FC<{ text: string }> = ({ text }) => {
  const { frame, fps, m, P } = useShot();
  const L = look();
  const h = L.headline;
  const words = (h === "plate" ? text.toUpperCase() : text).split(" ");
  const scale = h === "marker" ? 1.3 : h === "plate" ? 0.86 : h === "press" ? 0.9 : 1;
  const base = Math.min(62, Math.floor(1500 / (text.length * 0.7)));
  const size = Math.min(h === "marker" ? 84 : 64, Math.floor(base * scale));
  const rule = spring({ frame: frame - 10, fps, config: { damping: 20, stiffness: 90 } });
  const swipe = clamp((frame - 8) / (0.6 * fps));
  return (
    <div style={{ position: "absolute", top: h === "marker" ? 100 : 112, left: 192, right: 192, textAlign: "center", filter: glowFilter(m) }}>
      <div style={{ height: h === "marker" ? 86 : 70, display: "flex", alignItems: "center", justifyContent: "center" }}>
        <div style={{ position: "relative", display: "inline-block", whiteSpace: "nowrap" }}>
          {h === "marker" ? (
            <div style={{ position: "absolute", left: -18, top: "52%", height: "46%", width: `calc(${swipe * 100}% + 36px)`, borderRadius: "6px 14px 8px 18px",
              background: m < 0.5 ? "rgba(232,150,60,0.34)" : "rgba(255,214,0,0.45)", transform: "skewX(-8deg) rotate(-0.8deg)" }} />
          ) : null}
          <div style={{ position: "relative", fontFamily: L.titleFont(m), fontWeight: L.titleWeight(m), fontSize: size, lineHeight: 1.12,
            letterSpacing: h === "plate" ? 3 : h === "press" ? 0 : 0.3, color: P.ink }}>
            {words.map((w, i) => {
              const s = spring({ frame: frame - 4 - i * 2, fps, config: { damping: 16, stiffness: 160 } });
              const last = i === words.length - 1 && h === "clean";
              return (
                <span key={i} style={{ display: "inline-block", marginRight: i === words.length - 1 ? 0 : h === "marker" ? 14 : 18, opacity: clamp(s), translate: `0 ${(1 - clamp(s)) * 26}px`, color: last ? P.accent : undefined }}>
                  {w}
                </span>
              );
            })}
          </div>
        </div>
      </div>
      {h === "clean" ? <div style={{ margin: "16px auto 0", width: 64 * clamp(rule), height: 6, borderRadius: 3, background: P.accent }} /> : null}
      {h === "plate" ? (
        <div style={{ margin: "14px auto 0", display: "flex", alignItems: "center", justifyContent: "center", gap: 12, opacity: clamp(rule) }}>
          <div style={{ width: 120 * clamp(rule), height: 1.5, background: P.accent }} />
          <div style={{ width: 10, height: 10, rotate: "45deg", border: `2px solid ${P.accent}` }} />
          <div style={{ width: 120 * clamp(rule), height: 1.5, background: P.accent }} />
        </div>
      ) : null}
      {h === "press" ? <div style={{ margin: "14px auto 0", width: 150 * clamp(rule), height: 8, background: P.red }} /> : null}
    </div>
  );
};

/** Chapter label of the non-golden styles: frosted pill (lumen), yellow tape (notebook), bracket (atlas), red tag (editorial). */
const StylePill: React.FC<{ label: string }> = ({ label }) => {
  const { P, m } = useShot();
  const h = look().headline;
  const base: React.CSSProperties = { position: "absolute", top: 60, left: 100, fontFamily: F.head, whiteSpace: "nowrap" };
  if (h === "marker")
    return (
      <div style={{ ...base, top: 54, padding: "6px 22px 4px", background: m < 0.5 ? "rgba(255,214,120,0.75)" : "rgba(255,224,102,0.85)", rotate: "-2deg",
        boxShadow: "0 2px 4px rgba(0,0,0,0.12)", fontFamily: look().titleFont(m), fontWeight: 700, fontSize: 32, color: P.ink }}>
        {label}
      </div>
    );
  if (h === "plate")
    return (
      <div style={{ ...base, padding: "6px 18px", borderLeft: `4px solid ${P.accent}`, background: P.faint, fontWeight: 800, fontSize: 20, letterSpacing: 3, color: P.accent }}>
        {label.toUpperCase()}
      </div>
    );
  if (h === "press")
    return (
      <div style={{ ...base, padding: "8px 18px", background: P.red, fontWeight: 800, fontSize: 20, letterSpacing: 3, color: "#ffffff" }}>
        {label.toUpperCase()}
      </div>
    );
  return (
    <div style={{ ...base, padding: "9px 22px", borderRadius: 999, border: `1.5px solid ${P.line}`, background: m < 0.5 ? "rgba(255,255,255,0.08)" : "rgba(255,255,255,0.7)",
      boxShadow: m < 0.5 ? "none" : "0 6px 18px rgba(0,40,120,0.08)", fontWeight: 700, fontSize: 22, letterSpacing: 1.5, color: P.accent }}>
      {label}
    </div>
  );
};

/** Chapter pill (top left, inside title-safe): glass pill with a gold rim. */
export const ChapterPill: React.FC<{ label: string }> = ({ label }) => {
  const { P, m } = useShot();
  if (!label) return null;
  if (look().name !== "golden") return <StylePill label={label} />;
  return (
    <div
      style={{
        position: "absolute", top: 60, left: 100, padding: "9px 22px", borderRadius: 999,
        border: `2px solid ${P.accent}`, background: m < 0.5 ? "rgba(255,201,74,0.08)" : "rgba(255,255,255,0.6)",
        boxShadow: `0 0 18px rgba(255,190,60,${m < 0.5 ? 0.35 : 0.25})`,
        fontFamily: F.head, fontWeight: 800, fontSize: 22, color: P.accent, letterSpacing: 2,
      }}
    >
      {label}
    </div>
  );
};

/** Era backdrop: warm premium black (old methods) cross-fading into warm ivory (laser era) by `m`.
 *  Both carry the same moving gold: drifting amber light at the edges, a slowly turning gold rim,
 *  twinkling gold particles and thin gold rings behind the stage (nothing line-like crosses the stage). */
export const EraBackdrop: React.FC<{ m: number }> = ({ m }) => {
  const Other = STYLE_BACKDROPS[look().name];
  return Other ? <Other m={m} /> : <GoldenBackdrop m={m} />;
};

const GoldenBackdrop: React.FC<{ m: number }> = ({ m }) => {
  const frame = useCurrentFrame();
  const A = pal(0);
  const M = pal(1);
  return (
    <AbsoluteFill style={{ overflow: "hidden" }}>
      <AbsoluteFill style={{ background: `radial-gradient(ellipse 75% 70% at 50% 42%, #2a1e0c 0%, ${A.bg0} 40%, ${A.bg1} 100%)` }} />
      {m > 0 ? <AbsoluteFill style={{ opacity: m, background: `radial-gradient(ellipse 80% 75% at 50% 40%, #ffffff 0%, ${M.bg0} 38%, ${M.bg1} 100%)` }} /> : null}
      {m > 0 && m < 1 ? (
        // mid-way between black and ivory the mix would read grey: warm it into champagne gold
        <AbsoluteFill style={{ opacity: Math.sin(Math.PI * m) * 0.7, background: "radial-gradient(ellipse 85% 80% at 50% 42%, rgba(255,226,160,0.95) 0%, rgba(232,170,60,0.85) 55%, rgba(150,95,20,0.9) 100%)", mixBlendMode: "soft-light" }} />
      ) : null}
      {m > 0 && m < 1 ? <AbsoluteFill style={{ opacity: Math.sin(Math.PI * m) * 0.35, background: "radial-gradient(ellipse 85% 80% at 50% 42%, rgba(255,214,120,0.8) 0%, rgba(214,150,40,0.6) 100%)" }} /> : null}
      <EdgeLight frame={frame} m={m} />
      <GoldRim frame={frame} m={m} />
      <Rings frame={frame} m={m} />
      <Particles frame={frame} m={m} />
      <Grain frame={frame} o={0.06 * (1 - m) + 0.03 * m} />
      <AbsoluteFill style={{ background: `radial-gradient(ellipse at 50% 50%, rgba(0,0,0,0) 58%, rgba(${m < 0.5 ? "0,0,0" : "120,80,0"},${(0.5 * (1 - m) + 0.12 * m).toFixed(3)}) 100%)` }} />
    </AbsoluteFill>
  );
};

/** Four big amber lights drifting slowly around the frame edges (noise-driven, never still). */
const EdgeLight: React.FC<{ frame: number; m: number }> = ({ frame, m }) => {
  const { width, height } = useVideoConfig();
  const lights = [
    { x: 0.04, y: 0.1, r: 620, c: "255,184,0" },
    { x: 0.96, y: 0.16, r: 560, c: "255,214,107" },
    { x: 0.92, y: 0.94, r: 640, c: "255,157,46" },
    { x: 0.08, y: 0.9, r: 560, c: "255,201,74" },
  ];
  const a = 0.3 * (1 - m) + 0.42 * m;
  return (
    <AbsoluteFill>
      {lights.map((l, i) => {
        const x = l.x * width + noise2D(`elx${i}`, frame * 0.004, 0) * 220;
        const y = l.y * height + noise2D(`ely${i}`, 0, frame * 0.004) * 160;
        const breathe = 0.75 + 0.25 * Math.sin(frame / (40 + i * 9) + i);
        return (
          <div
            key={i}
            style={{
              position: "absolute", left: x - l.r, top: y - l.r, width: l.r * 2, height: l.r * 2, borderRadius: "50%",
              background: `radial-gradient(circle, rgba(${l.c},${(a * breathe).toFixed(3)}) 0%, rgba(${l.c},0) 68%)`,
            }}
          />
        );
      })}
    </AbsoluteFill>
  );
};

/** A gold gradient rim around the whole frame that slowly turns (conic gradient masked to the edges). */
const GoldRim: React.FC<{ frame: number; m: number }> = ({ frame, m }) => (
  <AbsoluteFill
    style={{
      background: `conic-gradient(from ${frame * 0.6}deg at 50% 50%, rgba(255,201,74,0.0), rgba(255,201,74,0.55), rgba(255,140,30,0.0) 30%, rgba(255,230,150,0.45) 55%, rgba(255,201,74,0.0) 75%, rgba(255,184,0,0.5) 90%, rgba(255,201,74,0.0))`,
      WebkitMaskImage: "radial-gradient(ellipse 72% 72% at 50% 50%, transparent 72%, black 100%)",
      maskImage: "radial-gradient(ellipse 72% 72% at 50% 50%, transparent 72%, black 100%)",
      opacity: 0.55 * (1 - m) + 0.5 * m,
      mixBlendMode: m < 0.5 ? "screen" : "multiply",
    }}
  />
);

/** Thin gold rings turning slowly behind the stage (premium ornament, very faint). */
const Rings: React.FC<{ frame: number; m: number }> = ({ frame, m }) => {
  const { width, height } = useVideoConfig();
  const cx = width / 2;
  const cy = height * 0.56;
  return (
    <svg width={width} height={height} style={{ position: "absolute", inset: 0, opacity: 0.16 * (1 - m) + 0.2 * m }}>
      <g transform={`rotate(${frame * 0.08} ${cx} ${cy})`}>
        <circle cx={cx} cy={cy} r={520} fill="none" stroke="#ffc94a" strokeWidth={1.5} strokeDasharray="2 14" />
      </g>
      <g transform={`rotate(${-frame * 0.05} ${cx} ${cy})`}>
        <circle cx={cx} cy={cy} r={610} fill="none" stroke="#ffc94a" strokeWidth={1.2} strokeDasharray="160 40 6 40" />
      </g>
    </svg>
  );
};

/** Gold particles rising slowly, each twinkling; a few flare as four-point glints. */
const Particles: React.FC<{ frame: number; m: number }> = ({ frame, m }) => {
  const { width, height } = useVideoConfig();
  const H2 = height + 120;
  const base = 0.85 * (1 - m) + 0.75 * m;
  return (
    <svg width={width} height={height} style={{ position: "absolute", inset: 0 }}>
      <defs>
        <radialGradient id="dfSpark">
          <stop offset="0%" stopColor="#fff6d6" stopOpacity={1} />
          <stop offset="35%" stopColor="#ffc94a" stopOpacity={0.85} />
          <stop offset="100%" stopColor="#ffb000" stopOpacity={0} />
        </radialGradient>
      </defs>
      {Array.from({ length: 46 }, (_, i) => {
        const x = random(`px${i}`) * width + noise2D(`pn${i}`, frame * 0.006, 0) * 70;
        const y = ((random(`py${i}`) * H2 - frame * (0.35 + random(`pv${i}`) * 0.9)) % H2 + H2) % H2 - 60;
        const r = 3 + random(`pr${i}`) * 9;
        const tw = 0.45 + 0.55 * (0.5 + 0.5 * Math.sin(frame / (9 + random(`pt${i}`) * 14) + i * 1.7));
        // keep the centre calm: particles fade where the object sits
        const dx = (x - width / 2) / (width * 0.42);
        const dy = (y - height * 0.56) / (height * 0.4);
        const calm = clamp(Math.hypot(dx, dy) - 0.35, 0.25, 1);
        return <circle key={i} cx={x} cy={y} r={r} fill="url(#dfSpark)" opacity={base * tw * calm} />;
      })}
      {Array.from({ length: 5 }, (_, i) => {
        const cyc = 110 + i * 23;
        const n = Math.floor((frame + i * 41) / cyc);
        const ph = ((frame + i * 41) % cyc) / cyc;
        const side = random(`gs${i}${n}`) < 0.5;
        const x = side ? width * (0.04 + 0.16 * random(`gx${i}${n}`)) : width * (0.8 + 0.16 * random(`gx${i}${n}`));
        const y = height * (0.1 + 0.8 * random(`gy${i}${n}`));
        const s = Math.sin(ph * Math.PI);
        const L = 26 * s;
        return (
          <g key={`g${i}`} opacity={s * base} transform={`rotate(${ph * 40} ${x} ${y})`}>
            <path d={`M ${x - L} ${y} Q ${x} ${y} ${x} ${y - L} Q ${x} ${y} ${x + L} ${y} Q ${x} ${y} ${x} ${y + L} Q ${x} ${y} ${x - L} ${y} Z`} fill="#fff4d0" />
            <circle cx={x} cy={y} r={10 * s} fill="url(#dfSpark)" />
          </g>
        );
      })}
    </svg>
  );
};

/** Film grain: a fixed turbulence texture shifted every 2 frames (stable mean luminance for the flicker QA). */
const Grain: React.FC<{ frame: number; o: number }> = ({ frame, o }) => {
  const step = Math.floor(frame / 2);
  const dx = Math.round(random(`gx${step}`) * 200);
  const dy = Math.round(random(`gy${step}`) * 200);
  return (
    <AbsoluteFill style={{ opacity: o, mixBlendMode: "overlay", overflow: "hidden" }}>
      <svg width={2400} height={1500} style={{ position: "absolute", left: -dx, top: -dy }}>
        <filter id="grain">
          <feTurbulence type="fractalNoise" baseFrequency="0.85" numOctaves="2" seed={3} stitchTiles="stitch" />
          <feColorMatrix type="saturate" values="0" />
        </filter>
        <rect width="100%" height="100%" filter="url(#grain)" />
      </svg>
    </AbsoluteFill>
  );
};

/** Stage the object sits in (1600 x 700 design units, centred under the headline); everything on it glows. */
export const Stage: React.FC<{ children: React.ReactNode; top?: number }> = ({ children, top = 270 }) => {
  const { m } = useShot();
  return <div style={{ position: "absolute", left: 160, top, width: 1600, height: 700, filter: glowFilter(m) }}>{children}</div>;
};

export type { Pal };
