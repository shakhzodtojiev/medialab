/**
 * The backdrop of each of the 12 styles, for the wide film and for the tall Short. Each crosses from its archive era
 * (m = 0) to its modern era (m = 1), keeps the middle calm (nothing line-like runs through the text) and moves slowly,
 * so no frame is still. Textures and 1 px grids stand still (stable luminance for the flicker QA).
 *   golden     museum black -> ivory, moving gold light, a slowly turning gold rim, gold dust
 *   lumen      graphite -> white, soft light pools (Apple keynote)
 *   notebook   aged paper -> clean page, dot grid at the edges, red margin, binder holes, a moving window light
 *   atlas      deep navy -> pale plate, contour lines like a map, ruler ticks, crop marks
 *   editorial  black -> newsprint, double rules top and bottom, halftone corners
 *   neon       deep indigo -> violet, a calm dot matrix with a light passing over it
 *   paper      layers of cut paper with their shadows, teal -> cream
 *   messenger  chat wallpaper with little doodles, dark -> pastel
 *   dusk       a sky that follows the hour: sunset, stars, the moon's path, dawn; a sleeping town below
 *   hazard     near-black -> safety yellow, warning tape along the edges
 *   arena      a blue and an orange corner, the diagonal moves to whoever is speaking
 *   confetti   a new solid colour every scene with big soft shapes
 */
import { contourLines } from "@remotion/effects/contour-lines";
import { paper } from "@remotion/effects/paper";
import { noise2D } from "@remotion/noise";
import { Bell, Camera, Clock3, Gift, Heart, Image as ImageIcon, Lock, MapPin, MessageCircle, Mic, Music2, Phone, Send, Smile, Star, Video } from "lucide-react";
import React from "react";
import { AbsoluteFill, Solid, interpolateColors, random, useCurrentFrame, useVideoConfig } from "remotion";
import { CONFETTI_BG } from "./looks";
import { useScenery } from "./scenery";
import { look, pal } from "./theme";

/** `bare`: only the page's colours, without the things a style draws on it (moon, town, doodles, sheets of cut paper, rules and
 *  tape along the edges): behind real pictures (owner, 2026-12-27: "what are the coloured lines above and below for"). */
type Era = { m: number; bare?: boolean };
const clamp = (x: number, lo = 0, hi = 1) => Math.max(lo, Math.min(hi, x));

const Base: React.FC<Era & { dark: string; light: string }> = ({ m, dark, light }) => (
  <>
    <AbsoluteFill style={{ background: dark }} />
    {m > 0 ? <AbsoluteFill style={{ opacity: m, background: light }} /> : null}
  </>
);

/** Fixed paper fibre (no per-frame shift). */
const Fibre: React.FC<{ o: number; blend?: React.CSSProperties["mixBlendMode"]; seed?: number; freq?: number }> = ({ o, blend = "multiply", seed = 7, freq = 0.65 }) => (
  <AbsoluteFill style={{ opacity: o, mixBlendMode: blend }}>
    <svg width="100%" height="100%">
      <filter id={`fibre${seed}`}>
        <feTurbulence type="fractalNoise" baseFrequency={freq} numOctaves="3" seed={seed} stitchTiles="stitch" />
        <feColorMatrix type="saturate" values="0" />
      </filter>
      <rect width="100%" height="100%" filter={`url(#fibre${seed})`} />
    </svg>
  </AbsoluteFill>
);

/** Soft light pools drifting with noise. */
const Pools: React.FC<{ lights: { x: number; y: number; r: number; c: string }[]; a: number; speed?: number }> = ({ lights, a, speed = 0.003 }) => {
  const frame = useCurrentFrame();
  const { width, height } = useVideoConfig();
  return (
    <AbsoluteFill>
      {lights.map((l, i) => {
        const x = l.x * width + noise2D(`plx${i}`, frame * speed, 0) * 260;
        const y = l.y * height + noise2D(`ply${i}`, 0, frame * speed) * 180;
        const breathe = 0.8 + 0.2 * Math.sin(frame / (50 + i * 11) + i);
        return (
          <div key={i} style={{ position: "absolute", left: x - l.r, top: y - l.r, width: l.r * 2, height: l.r * 2, borderRadius: "50%",
            background: `radial-gradient(circle, rgba(${l.c},${(a * breathe).toFixed(3)}) 0%, rgba(${l.c},0) 70%)` }} />
        );
      })}
    </AbsoluteFill>
  );
};

const Vignette: React.FC<{ rgb: string; a: number; inner?: number }> = ({ rgb, a, inner = 58 }) => (
  <AbsoluteFill style={{ background: `radial-gradient(ellipse at 50% 50%, rgba(0,0,0,0) ${inner}%, rgba(${rgb},${a.toFixed(3)}) 100%)` }} />
);

/** Faint where the text and the pictures are, full at the edges. */
const EDGES = (from = 70, w = 62, h = 64): React.CSSProperties => {
  const mask = `radial-gradient(ellipse ${w}% ${h}% at 50% 50%, transparent ${from}%, black 100%)`;
  return { WebkitMaskImage: mask, maskImage: mask };
};

// ------------------------------------------------------------------ golden
const GoldenBackdrop: React.FC<Era> = ({ m }) => {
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
      <Pools
        a={0.24 * (1 - m) + 0.36 * m}
        speed={0.004}
        lights={[
          { x: 0.04, y: 0.1, r: 620, c: "255,184,0" },
          { x: 0.96, y: 0.16, r: 560, c: "255,214,107" },
          { x: 0.92, y: 0.94, r: 640, c: "255,157,46" },
          { x: 0.08, y: 0.9, r: 560, c: "255,201,74" },
        ]}
      />
      <GoldRim frame={frame} m={m} />
      <GoldDust frame={frame} m={m} />
      <AbsoluteFill style={{ background: `radial-gradient(ellipse at 50% 50%, rgba(0,0,0,0) 58%, rgba(${m < 0.5 ? "0,0,0" : "120,80,0"},${(0.5 * (1 - m) + 0.12 * m).toFixed(3)}) 100%)` }} />
    </AbsoluteFill>
  );
};

/** A gold gradient rim around the whole frame that slowly turns (conic gradient masked to the edges). */
const GoldRim: React.FC<{ frame: number; m: number }> = ({ frame, m }) => (
  <AbsoluteFill
    style={{
      background: `conic-gradient(from ${frame * 0.5}deg at 50% 50%, rgba(255,201,74,0.0), rgba(255,201,74,0.5), rgba(255,140,30,0.0) 30%, rgba(255,230,150,0.4) 55%, rgba(255,201,74,0.0) 75%, rgba(255,184,0,0.45) 90%, rgba(255,201,74,0.0))`,
      ...EDGES(74, 72, 72),
      opacity: 0.5,
      mixBlendMode: m < 0.5 ? "screen" : "multiply",
    }}
  />
);

/** Gold dust rising slowly at the edges, each grain twinkling. */
const GoldDust: React.FC<{ frame: number; m: number }> = ({ frame, m }) => {
  const { width, height } = useVideoConfig();
  const H2 = height + 120;
  const base = 0.75 * (1 - m) + 0.6 * m;
  return (
    <svg width={width} height={height} style={{ position: "absolute", inset: 0 }}>
      <defs>
        <radialGradient id="dfSpark">
          <stop offset="0%" stopColor="#fff6d6" stopOpacity={1} />
          <stop offset="35%" stopColor="#ffc94a" stopOpacity={0.85} />
          <stop offset="100%" stopColor="#ffb000" stopOpacity={0} />
        </radialGradient>
      </defs>
      {Array.from({ length: 34 }, (_, i) => {
        const x = random(`px${i}`) * width + noise2D(`pn${i}`, frame * 0.006, 0) * 70;
        const y = ((random(`py${i}`) * H2 - frame * (0.3 + random(`pv${i}`) * 0.7)) % H2 + H2) % H2 - 60;
        const r = 2.5 + random(`pr${i}`) * 7;
        const tw = 0.45 + 0.55 * (0.5 + 0.5 * Math.sin(frame / (9 + random(`pt${i}`) * 14) + i * 1.7));
        // the middle stays calm: the dust fades where the text and the pictures are
        const calm = clamp(Math.hypot((x - width / 2) / (width * 0.42), (y - height * 0.5) / (height * 0.42)) - 0.45, 0.08, 1);
        return <circle key={i} cx={x} cy={y} r={r} fill="url(#dfSpark)" opacity={base * tw * calm} />;
      })}
    </svg>
  );
};

// ------------------------------------------------------------------ lumen
const LumenBackdrop: React.FC<Era> = ({ m }) => {
  const L = look();
  return (
    <AbsoluteFill style={{ overflow: "hidden" }}>
      <Base
        m={m}
        dark={`radial-gradient(ellipse 80% 75% at 50% 38%, #3a3a3c 0%, ${L.archive.bg0} 42%, ${L.archive.bg1} 100%)`}
        light={`radial-gradient(ellipse 85% 80% at 50% 36%, #ffffff 0%, ${L.modern.bg0} 46%, ${L.modern.bg1} 100%)`}
      />
      <Pools
        a={0.24 * (1 - m) + 0.17 * m}
        lights={[
          { x: 0.1, y: 0.15, r: 700, c: "41,151,255" },
          { x: 0.92, y: 0.2, r: 640, c: "100,210,255" },
          { x: 0.86, y: 0.95, r: 720, c: "94,92,230" },
          { x: 0.12, y: 0.92, r: 600, c: "48,209,200" },
        ]}
      />
      {/* a soft floor the objects stand on */}
      <AbsoluteFill style={{ background: `linear-gradient(180deg, rgba(0,0,0,0) 70%, rgba(${m < 0.5 ? "255,255,255" : "0,40,120"},0.05) 100%)` }} />
      <Vignette rgb={m < 0.5 ? "0,0,0" : "40,70,120"} a={0.45 * (1 - m) + 0.1 * m} />
    </AbsoluteFill>
  );
};

// ------------------------------------------------------------------ notebook
const NotebookBackdrop: React.FC<Era> = ({ m }) => {
  const frame = useCurrentFrame();
  const { width, height } = useVideoConfig();
  const L = look();
  const ink = m < 0.5 ? "58,42,26" : "31,42,68";
  const lx = width * (0.25 + 0.5 * (0.5 + 0.5 * Math.sin(frame / 420)));
  const holes = height > width ? [0.08, 0.25, 0.42, 0.59, 0.76, 0.93] : [0.16, 0.5, 0.84];
  return (
    <AbsoluteFill style={{ overflow: "hidden" }}>
      <Base
        m={m}
        dark={`radial-gradient(ellipse 85% 80% at 50% 42%, #f7ecd2 0%, ${L.archive.bg0} 45%, ${L.archive.bg1} 100%)`}
        light={`radial-gradient(ellipse 85% 80% at 50% 40%, #ffffff 0%, ${L.modern.bg0} 50%, ${L.modern.bg1} 100%)`}
      />
      <Fibre o={0.16 * (1 - m) + 0.09 * m} />
      {/* dot grid, faded out where the text and the pictures sit */}
      <AbsoluteFill style={{ backgroundImage: `radial-gradient(circle, rgba(${ink},0.24) 0 2.2px, rgba(${ink},0) 2.8px)`, backgroundSize: "40px 40px", ...EDGES(66, 64, 60) }} />
      {/* red margin and binder holes, left edge only */}
      <div style={{ position: "absolute", left: 66, top: 0, bottom: 0, width: 2, background: `rgba(${m < 0.5 ? "180,68,44" : "228,87,46"},0.45)` }} />
      <div style={{ position: "absolute", left: 72, top: 0, bottom: 0, width: 1, background: `rgba(${m < 0.5 ? "180,68,44" : "228,87,46"},0.3)` }} />
      {holes.map((y) => (
        <div key={y} style={{ position: "absolute", left: 22, top: height * y - 15, width: 30, height: 30, borderRadius: "50%",
          background: `rgba(${m < 0.5 ? "120,90,50" : "150,140,120"},0.35)`, boxShadow: "inset 0 3px 5px rgba(0,0,0,0.25)" }} />
      ))}
      {/* coffee ring on the old page */}
      {m < 1 ? (
        <svg width={width} height={height} style={{ position: "absolute", inset: 0, opacity: 0.5 * (1 - m) }}>
          <circle cx={width - 110} cy={height - 90} r={92} fill="none" stroke="rgba(130,80,30,0.22)" strokeWidth={9} strokeDasharray="420 40 60 30" />
          <circle cx={width - 110} cy={height - 90} r={84} fill="none" stroke="rgba(130,80,30,0.08)" strokeWidth={4} />
        </svg>
      ) : null}
      {/* window light sliding slowly across the page */}
      <div style={{ position: "absolute", left: lx - 700, top: -300, width: 1400, height: 1100, borderRadius: "50%",
        background: `radial-gradient(circle, rgba(255,248,225,${(0.35 * (1 - m) + 0.25 * m).toFixed(3)}) 0%, rgba(255,248,225,0) 70%)`, mixBlendMode: "screen" }} />
      <Vignette rgb={m < 0.5 ? "90,60,20" : "120,100,60"} a={0.28 * (1 - m) + 0.12 * m} inner={60} />
    </AbsoluteFill>
  );
};

// ------------------------------------------------------------------ atlas
const AtlasBackdrop: React.FC<Era> = ({ m }) => {
  const frame = useCurrentFrame();
  const { width, height } = useVideoConfig();
  const L = look();
  const c = m < 0.5 ? "90,209,255" : "20,116,212";
  const ticks = Math.floor((height - 80) / 28);
  return (
    <AbsoluteFill style={{ overflow: "hidden" }}>
      <Base
        m={m}
        dark={`radial-gradient(ellipse 80% 75% at 50% 42%, #1b3766 0%, ${L.archive.bg0} 42%, ${L.archive.bg1} 100%)`}
        light={`radial-gradient(ellipse 85% 80% at 50% 40%, #ffffff 0%, ${L.modern.bg0} 46%, ${L.modern.bg1} 100%)`}
      />
      {/* height lines of a map, drifting; faint in the middle */}
      <AbsoluteFill style={{ opacity: 0.34 * (1 - m) + 0.42 * m, ...EDGES(30, 78, 78) }}>
        <Solid
          width={width} height={height}
          effects={[contourLines({ lineColor: m < 0.5 ? "#5ad1ff" : "#1474d4", lineWidth: 1.5, spacing: 44, scale: 420, complexity: 0.45, smoothness: 0.8, seed: 4, offsetX: frame * 0.16, offsetY: frame * 0.06 })]}
        />
      </AbsoluteFill>
      {/* ruler ticks on the side edges, crop marks in the corners */}
      <svg width={width} height={height} style={{ position: "absolute", inset: 0 }}>
        {Array.from({ length: ticks }, (_, i) => {
          const y = 40 + i * 28;
          const len = i % 5 === 0 ? 18 : 9;
          return (
            <g key={i} stroke={`rgba(${c},0.35)`} strokeWidth={1.5}>
              <line x1={24} y1={y} x2={24 + len} y2={y} />
              <line x1={width - 24} y1={y} x2={width - 24 - len} y2={y} />
            </g>
          );
        })}
        {[[60, 40, 1, 1], [width - 60, 40, -1, 1], [60, height - 40, 1, -1], [width - 60, height - 40, -1, -1]].map(([x, y, sx, sy], i) => (
          <path key={i} d={`M ${x} ${y + sy * 36} L ${x} ${y} L ${x + sx * 36} ${y}`} fill="none" stroke={`rgba(${c},0.6)`} strokeWidth={2.5} />
        ))}
      </svg>
      <Vignette rgb={m < 0.5 ? "0,4,16" : "40,80,140"} a={0.5 * (1 - m) + 0.1 * m} />
    </AbsoluteFill>
  );
};

// ------------------------------------------------------------------ editorial
const EditorialBackdrop: React.FC<Era> = ({ m, bare }) => {
  const frame = useCurrentFrame();
  const { width, height } = useVideoConfig();
  const L = look();
  const ink = m < 0.5 ? "244,241,234" : "20,20,20";
  const red = m < 0.5 ? "#ff4d4d" : "#d62828";
  const drift = Math.sin(frame / 300) * 30;
  return (
    <AbsoluteFill style={{ overflow: "hidden" }}>
      <Base
        m={m}
        dark={`radial-gradient(ellipse 85% 80% at 50% 40%, #2a2926 0%, ${L.archive.bg0} 45%, ${L.archive.bg1} 100%)`}
        light={`radial-gradient(ellipse 90% 85% at 50% 40%, #fffdf8 0%, ${L.modern.bg0} 50%, ${L.modern.bg1} 100%)`}
      />
      <Fibre o={0.1 * (1 - m) + 0.12 * m} blend={m < 0.5 ? "screen" : "multiply"} seed={11} freq={0.9} />
      {/* halftone corners */}
      {(bare ? [] : [{ x: width, y: 0 }, { x: 0, y: height }]).map((p, i) => (
        <svg key={i} width={width} height={height} style={{ position: "absolute", inset: 0,
          WebkitMaskImage: `radial-gradient(circle 520px at ${p.x + (i ? drift : -drift)}px ${p.y}px, black 0%, transparent 100%)`,
          maskImage: `radial-gradient(circle 520px at ${p.x + (i ? drift : -drift)}px ${p.y}px, black 0%, transparent 100%)` }}>
          <defs>
            <pattern id={`edHt${i}`} width={18} height={18} patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
              <circle cx={9} cy={9} r={3.6} fill={i ? red : `rgba(${ink},1)`} />
            </pattern>
          </defs>
          <rect width={width} height={height} fill={`url(#edHt${i})`} opacity={i ? 0.22 : 0.14} />
        </svg>
      ))}
      {/* masthead and foot rules */}
      {([["top", 26, 6, 0.85], ["top", 38, 1.5, 0.6], ["bottom", 38, 1.5, 0.6], ["bottom", 26, 6, 0.85]] as const).filter(() => !bare).map(([at, y, h, o], i) => (
        <div key={i} style={{ position: "absolute", left: width > height ? 100 : 60, right: width > height ? 100 : 60, [at]: y, height: h, background: `rgba(${ink},${o})` }} />
      ))}
      <Vignette rgb={m < 0.5 ? "0,0,0" : "90,80,60"} a={0.5 * (1 - m) + 0.1 * m} inner={62} />
    </AbsoluteFill>
  );
};

// ------------------------------------------------------------------ neon
const NeonBackdrop: React.FC<Era> = ({ m }) => {
  const frame = useCurrentFrame();
  const { width, height } = useVideoConfig();
  const L = look();
  const cell = 46;
  const dot = (c: string, r: number) => `radial-gradient(circle, ${c} 0 ${r}px, transparent ${r + 0.8}px)`;
  const x = width * (0.5 + 0.46 * Math.sin(frame / 170));
  const y = height * (0.5 + 0.46 * Math.cos(frame / 230));
  const lit = `radial-gradient(circle ${Math.round(Math.max(width, height) * 0.3)}px at ${x.toFixed(1)}px ${y.toFixed(1)}px, black 0%, transparent 100%)`;
  return (
    <AbsoluteFill style={{ overflow: "hidden" }}>
      <Base
        m={m}
        dark={`radial-gradient(ellipse 95% 85% at 26% 14%, #2b2675 0%, ${L.archive.bg0} 44%, ${L.archive.bg1} 100%)`}
        light={`radial-gradient(ellipse 95% 85% at 74% 14%, #4633b3 0%, ${L.modern.bg0} 44%, ${L.modern.bg1} 100%)`}
      />
      <AbsoluteFill style={{ backgroundImage: dot("rgba(165,170,255,0.2)", 2.2), backgroundSize: `${cell}px ${cell}px`, ...EDGES(36, 74, 72) }} />
      <AbsoluteFill style={{ ...EDGES(36, 74, 72) }}>
        <AbsoluteFill style={{ backgroundImage: dot(m < 0.5 ? "rgba(92,225,255,0.75)" : "rgba(203,178,255,0.8)", 2.8), backgroundSize: `${cell}px ${cell}px`, WebkitMaskImage: lit, maskImage: lit }} />
      </AbsoluteFill>
      <Vignette rgb="4,3,20" a={0.5 * (1 - m) + 0.36 * m} />
    </AbsoluteFill>
  );
};

// ------------------------------------------------------------------ paper
/** A smooth hill line across the frame, closed to one side. Its heights are drawn by lot round `y0`, or given as `ys`. */
const ridge = (seed: string, W: number, H: number, y0: number, amp: number, up: boolean, ys?: number[]) => {
  const n = 5;
  const P = Array.from({ length: n + 1 }, (_, i) => [(-0.08 + (1.16 * i) / n) * W, ys?.[i] ?? y0 + (random(`${seed}${i}`) - 0.5) * 2 * amp]);
  let d = `M ${P[0][0]} ${P[0][1]}`;
  for (let i = 0; i < n; i++) {
    const [x1, y1] = P[i], [x2, y2] = P[i + 1];
    const mx = (x1 + x2) / 2;
    d += ` C ${mx} ${y1} ${mx} ${y2} ${x2} ${y2}`;
  }
  return `${d} L ${1.1 * W} ${up ? -200 : H + 200} L ${-0.1 * W} ${up ? -200 : H + 200} Z`;
};
const PaperBackdrop: React.FC<Era> = ({ m, bare }) => {
  const frame = useCurrentFrame();
  const { width: W, height: H } = useVideoConfig();
  const L = look();
  const v = H > W;
  const era = (a: string, b: string) => interpolateColors(m, [0, 1], [a, b]);
  // a film's chapter label stands on the first sheet and the title right under it: the edge runs between the two (90 and 129 px), never through a word
  const between = v ? undefined : [84, 113, 109, 103, 106, 96].map((y) => (y / 1080) * H);
  const sheets: { d: string; c: string; s: number; dy?: number }[] = [
    { d: ridge("pa", W, H, H * (v ? 0.075 : 0.085), H * 0.03, true, between), c: era("#1b5567", "#f3dfb4"), s: 1, dy: v ? 7 : 4 },
    { d: ridge("pb", W, H, H * (v ? 0.045 : 0.04), H * 0.022, true), c: era("#ffb703", "#1f7a8c"), s: -1.5 },
    { d: ridge("pc", W, H, H * (v ? 0.86 : 0.885), H * 0.03, false), c: era("#1b5567", "#f1d9a6"), s: -1 },
    { d: ridge("pd", W, H, H * (v ? 0.905 : 0.935), H * 0.026, false), c: era("#ff8f6b", "#f0a868"), s: 1.4 },
    { d: ridge("pe", W, H, H * (v ? 0.945 : 0.972), H * 0.02, false), c: era("#0f3440", "#e4572e"), s: -1.8 },
  ];
  return (
    <AbsoluteFill style={{ overflow: "hidden" }}>
      <Base
        m={m}
        dark={`radial-gradient(ellipse 90% 80% at 46% 38%, #2f7f95 0%, ${L.archive.bg0} 48%, #1a5262 100%)`}
        light={`radial-gradient(ellipse 90% 80% at 46% 38%, #fffaf0 0%, ${L.modern.bg0} 50%, #f3dfb6 100%)`}
      />
      <svg width={W} height={H} style={{ position: "absolute", inset: 0 }}>
        {(bare ? [] : sheets).map((s, i) => (
          <g key={i} transform={`translate(${Math.sin(frame / (150 + i * 23) + i) * 16 * s.s} ${Math.cos(frame / (190 + i * 17) + i) * (s.dy ?? 7)})`} style={{ filter: `drop-shadow(0 ${i < 2 ? 9 : -9}px 11px rgba(8,24,30,${(0.34 * (1 - m) + 0.2 * m).toFixed(3)}))` }}>
            <path d={s.d} fill={s.c} />
            <path d={s.d} fill="none" stroke="rgba(255,255,255,0.35)" strokeWidth={2} />
          </g>
        ))}
      </svg>
      <AbsoluteFill style={{ mixBlendMode: "multiply", opacity: 0.4 * (1 - m) + 0.34 * m }}>
        <Solid width={W} height={H} effects={[paper({ amount: 1, colorBack: "#ffffff", colorFront: "#a8a297", contrast: 0.32, roughness: 0.5, fiber: 0.45, fiberSize: 0.22, crumples: 0.12, crumpleSize: 0.5, folds: 0, foldCount: 0, drops: 0, seed: 6 })]} />
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

// ------------------------------------------------------------------ messenger
const DOODLES = [MessageCircle, Heart, Phone, Star, Camera, Music2, Smile, Send, Bell, ImageIcon, Lock, Gift, Mic, MapPin, Clock3, Video];
const MessengerBackdrop: React.FC<Era> = ({ m, bare }) => {
  const frame = useCurrentFrame();
  const { width: W, height: H } = useVideoConfig();
  const step = 168;
  const cols = Math.ceil(W / step) + 1, rows = Math.ceil(H / step) + 2;
  const shift = (frame * 0.35) % step;
  const a = frame / 260;
  return (
    <AbsoluteFill style={{ overflow: "hidden" }}>
      <Base
        m={m}
        dark="linear-gradient(160deg, #1b2a38 0%, #14202b 52%, #0d1620 100%)"
        light={`linear-gradient(${(150 + 14 * Math.sin(a)).toFixed(2)}deg, #cfe5f8 0%, #dcecdc 46%, #f4e9d2 100%)`}
      />
      <Pools
        a={0.16 * (1 - m) + 0.42 * m}
        lights={m < 0.5
          ? [{ x: 0.12, y: 0.16, r: 620, c: "46,120,190" }, { x: 0.9, y: 0.86, r: 640, c: "40,120,110" }]
          : [{ x: 0.1, y: 0.12, r: 640, c: "150,205,245" }, { x: 0.92, y: 0.3, r: 560, c: "190,226,196" }, { x: 0.86, y: 0.95, r: 640, c: "250,214,170" }]}
      />
      {bare ? null : <svg width={W} height={H} style={{ position: "absolute", inset: 0, opacity: 0.1 * (1 - m) + 0.17 * m }}>
        {Array.from({ length: cols * rows }, (_, n) => {
          const c = n % cols, r = Math.floor(n / cols);
          const Icon = DOODLES[Math.floor(random(`dd${c}-${r}`) * DOODLES.length)];
          const x = c * step + (r % 2 ? step / 2 : 0) - 40 + (random(`dx${n}`) - 0.5) * 26;
          const y = (r - 1) * step + (random(`dy${n}`) - 0.5) * 26 + shift;
          return (
            <g key={n} transform={`translate(${x.toFixed(1)} ${y.toFixed(1)}) rotate(${((random(`dr${n}`) - 0.5) * 50).toFixed(1)} 30 30)`}>
              <Icon size={60} strokeWidth={1.6} color={m < 0.5 ? "#8fc4ee" : "#1f5d93"} />
            </g>
          );
        })}
      </svg>}
      <Vignette rgb={m < 0.5 ? "0,0,0" : "50,90,130"} a={0.35 * (1 - m) + 0.08 * m} />
    </AbsoluteFill>
  );
};

// ------------------------------------------------------------------ dusk
const SKY_H = [18, 19.5, 21, 23, 25, 27, 28.5, 29.7, 31, 33];
const SKY = [
  ["#33427f", "#25306f", "#141d52", "#0b1238", "#070c28", "#080e2e", "#121b4e", "#2b3f86", "#355c9f", "#2f6cb0"],
  ["#7d5596", "#4b3f85", "#262e6e", "#151f55", "#0e1740", "#111b49", "#2a3478", "#69609f", "#7180b4", "#5f92c6"],
  ["#d9785c", "#a5628a", "#4d468c", "#2b3478", "#1d2860", "#232f6b", "#5a528f", "#d98a72", "#e6ab80", "#a9c6de"],
];
/** 1 at deep night, 0 in daylight */
const nightness = (h: number) => clamp(Math.min((h - 18.6) / 2.4, (30.2 - h) / 1.8));
const HOUSES = Array.from({ length: 26 }, (_, i) => ({
  x: i / 26 + (random(`hx${i}`) - 0.5) * 0.012, w: 0.03 + random(`hw${i}`) * 0.026, h: 0.35 + random(`hh${i}`) * 0.55,
  roof: random(`hr${i}`), off: 22 + random(`ho${i}`) * 4.2, on: 28.2 + random(`hn${i}`) * 2.4, lit: random(`hl${i}`) < 0.72,
}));
const DuskBackdrop: React.FC<Era> = ({ bare }) => {
  const frame = useCurrentFrame();
  const { width: W, height: H } = useVideoConfig();
  const { hour } = useScenery();
  const v = H > W;
  const h = clamp(hour < 12 ? hour + 24 : hour, 18, 33);
  const [c0, c1, c2] = SKY.map((row) => interpolateColors(h, SKY_H, row));
  const n = nightness(h);
  // the moon rises left, stands high at midnight, sets right: along the top edge, away from the text
  const mk = clamp((h - 19) / 10.6);
  const moon = { x: W * (0.07 + 0.86 * mk), y: H * (v ? 0.074 : 0.066) - Math.sin(mk * Math.PI) * H * (v ? 0.018 : 0.012), r: v ? 46 : 38 };
  const townY = H * (v ? 0.905 : 0.92), town = H * (v ? 0.045 : 0.07);
  const ground = interpolateColors(n, [0, 1], ["#2a2350", "#050920"]);
  return (
    <AbsoluteFill style={{ overflow: "hidden" }}>
      <AbsoluteFill style={{ background: `linear-gradient(180deg, ${c0} 0%, ${c1} 56%, ${c2} 100%)` }} />
      {bare ? null : <svg width={W} height={H} style={{ position: "absolute", inset: 0 }}>
        <defs>
          <radialGradient id="dkMoon"><stop offset="0%" stopColor="#fff6dc" stopOpacity={0.42} /><stop offset="100%" stopColor="#fff6dc" stopOpacity={0} /></radialGradient>
          <radialGradient id="dkSun"><stop offset="0%" stopColor="#ffd9a0" stopOpacity={0.75} /><stop offset="100%" stopColor="#ffb070" stopOpacity={0} /></radialGradient>
        </defs>
        {n > 0.02
          ? Array.from({ length: 110 }, (_, i) => {
              const x = random(`sx${i}`) * W, y = random(`sy${i}`) ** 1.25 * H * 0.82;
              const tw = 0.5 + 0.5 * Math.sin(frame / (14 + random(`st${i}`) * 22) + i);
              const calm = clamp(Math.hypot((x - W / 2) / (W * 0.46), (y - H * 0.44) / (H * 0.42)) - 0.25, 0.16, 1);
              return <circle key={i} cx={x} cy={y} r={1 + random(`sr${i}`) * 2.2} fill="#ffffff" opacity={n * (0.3 + 0.6 * tw) * calm} />;
            })
          : null}
        {/* the low sun: evening at the left, morning at the right */}
        <circle cx={h < 24 ? W * 0.14 : W * 0.86} cy={townY - (h < 24 ? 0 : clamp((h - 29) / 3) * H * 0.1)} r={H * 0.3} fill="url(#dkSun)" opacity={1 - n} />
        <g opacity={clamp(n * 1.6)}>
          <circle cx={moon.x} cy={moon.y} r={moon.r * 3.2} fill="url(#dkMoon)" />
          <circle cx={moon.x} cy={moon.y} r={moon.r} fill="#fdf3d6" />
          <circle cx={moon.x - moon.r * 0.3} cy={moon.y - moon.r * 0.24} r={moon.r * 0.2} fill="#ead9ab" opacity={0.7} />
          <circle cx={moon.x + moon.r * 0.32} cy={moon.y + moon.r * 0.16} r={moon.r * 0.14} fill="#ead9ab" opacity={0.6} />
          <circle cx={moon.x - moon.r * 0.04} cy={moon.y + moon.r * 0.48} r={moon.r * 0.11} fill="#ead9ab" opacity={0.6} />
        </g>
        {/* far hills, then the town whose windows go out one by one and light up before dawn */}
        <path d={ridge("dh", W, H, townY - town * 0.7, town * 0.5, false)} fill={interpolateColors(n, [0, 1], ["#574a86", "#111a45"])} opacity={0.8} />
        {HOUSES.map((q, i) => {
          const x = q.x * W, w = q.w * W * (v ? 1.7 : 1), hh = q.h * town, y = townY - hh;
          const lit = q.lit ? clamp((q.off - h) * 3) + clamp((h - q.on) * 3) : 0;
          const s = Math.min(w * 0.2, hh * 0.24);
          return (
            <g key={i}>
              <rect x={x} y={y} width={w} height={H - y} fill={ground} />
              {q.roof > 0.55 ? <path d={`M ${x - 4} ${y} L ${x + w / 2} ${y - w * 0.3} L ${x + w + 4} ${y} Z`} fill={ground} /> : null}
              {lit > 0 ? <rect x={x + w * 0.3} y={y + hh * 0.26} width={s} height={s * 1.2} rx={2} fill="#ffcf7a" opacity={lit * 0.9} /> : null}
              {lit > 0 && i % 3 ? <rect x={x + w * 0.62} y={y + hh * 0.26} width={s} height={s * 1.2} rx={2} fill="#ffcf7a" opacity={lit * 0.6} /> : null}
            </g>
          );
        })}
        <rect x={0} y={townY} width={W} height={H - townY} fill={ground} />
      </svg>}
      <AbsoluteFill style={{ background: "radial-gradient(ellipse 70% 60% at 50% 46%, rgba(8,10,40,0.22) 0%, rgba(8,10,40,0) 100%)" }} />
    </AbsoluteFill>
  );
};

// ------------------------------------------------------------------ hazard
const Tape: React.FC<{ y: number; h: number; rev?: boolean }> = ({ y, h, rev }) => {
  const frame = useCurrentFrame();
  const p = 96;
  const s = ((frame * 0.5 * (rev ? -1 : 1)) % p) - p;
  return (
    <div style={{ position: "absolute", left: -p, right: -p, top: y, height: h, overflow: "hidden", boxShadow: "0 6px 16px rgba(0,0,0,0.28)", background: "#ffd21f" }}>
      <svg width="110%" height={h} style={{ position: "absolute", left: 0, top: 0 }}>
        <g transform={`translate(${s.toFixed(2)} 0)`}>
          {Array.from({ length: 30 }, (_, i) => <path key={i} d={`M ${i * p} ${h} L ${i * p + h} 0 L ${i * p + h + p / 2} 0 L ${i * p + p / 2} ${h} Z`} fill="#161616" />)}
        </g>
      </svg>
    </div>
  );
};
const HazardBackdrop: React.FC<Era> = ({ m, bare }) => {
  const frame = useCurrentFrame();
  const { width: W, height: H } = useVideoConfig();
  const L = look();
  const v = H > W;
  const c = m < 0.5 ? "255,210,31" : "22,22,22";
  const t = v ? 46 : 30;
  return (
    <AbsoluteFill style={{ overflow: "hidden" }}>
      <Base
        m={m}
        dark={`radial-gradient(ellipse 90% 85% at 50% 40%, #30302e 0%, ${L.archive.bg0} 46%, ${L.archive.bg1} 100%)`}
        light={`radial-gradient(ellipse 90% 85% at 50% 40%, #ffe361 0%, ${L.modern.bg0} 46%, ${L.modern.bg1} 100%)`}
      />
      <Fibre o={0.14 * (1 - m) + 0.1 * m} blend={m < 0.5 ? "screen" : "multiply"} seed={19} freq={0.5} />
      {/* one huge warning triangle at the edge, very faint, breathing */}
      <svg width={W} height={H} style={{ position: "absolute", inset: 0 }}>
        <g transform={`translate(${W * (v ? 0.86 : 0.9)} ${H * (v ? 0.8 : 0.66)}) rotate(${(12 + Math.sin(frame / 190) * 2).toFixed(3)}) scale(${(v ? 1.15 : 1.05) + Math.sin(frame / 120) * 0.015})`} opacity={0.07 * (1 - m) + 0.09 * m}>
          <path d="M 0 -330 L 330 250 L -330 250 Z" fill="none" stroke={`rgb(${c})`} strokeWidth={64} strokeLinejoin="round" />
          <rect x={-30} y={-110} width={60} height={200} rx={28} fill={`rgb(${c})`} />
          <circle cx={0} cy={150} r={36} fill={`rgb(${c})`} />
        </g>
      </svg>
      {bare ? null : <><Tape y={0} h={t} /><Tape y={H - t} h={t} rev /></>}
      <Vignette rgb={m < 0.5 ? "0,0,0" : "150,105,0"} a={0.4 * (1 - m) + 0.18 * m} inner={62} />
    </AbsoluteFill>
  );
};

// ------------------------------------------------------------------ arena
const ArenaBackdrop: React.FC<Era> = () => {
  const frame = useCurrentFrame();
  const { width: W, height: H } = useVideoConfig();
  const { side } = useScenery();
  const v = H > W;
  // the border leans; it stops short of the corners so both colours are always on screen
  const lean = v ? 210 : 190;
  const mid = v ? H * (side < 0.5 ? side * 0.85 : 0.425 + (side - 0.5) * 1.15) : W * side; // a Short's scene stands above the middle
  const A = v ? `M 0 0 L ${W} 0 L ${W} ${mid - lean / 2} L 0 ${mid + lean / 2} Z` : `M 0 0 L ${mid + lean / 2} 0 L ${mid - lean / 2} ${H} L 0 ${H} Z`;
  const bars = (n: number, w: number, dir: number) =>
    Array.from({ length: n }, (_, i) => {
      const span = W + H;
      const x = (((i / n) * span + frame * 0.45 * dir) % span + span) % span - H;
      return <path key={i} d={`M ${x} ${H} L ${x + H * 0.36} 0 L ${x + H * 0.36 + w} 0 L ${x + w} ${H} Z`} fill="#ffffff" opacity={0.045} />;
    });
  return (
    <AbsoluteFill style={{ overflow: "hidden" }}>
      <svg width={W} height={H} style={{ position: "absolute", inset: 0 }}>
        <defs>
          <linearGradient id="arA" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stopColor="#2f66f5" /><stop offset="1" stopColor="#1438b0" /></linearGradient>
          <linearGradient id="arB" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stopColor="#f4702b" /><stop offset="1" stopColor="#c23f05" /></linearGradient>
          <clipPath id="arC"><path d={A} /></clipPath>
        </defs>
        <rect width={W} height={H} fill="url(#arB)" />
        <g>{bars(7, 120, -1)}</g>
        <g clipPath="url(#arC)">
          <rect width={W} height={H} fill="url(#arA)" />
          {bars(7, 120, 1)}
        </g>
        {v
          ? <path d={`M -10 ${mid + lean / 2} L ${W + 10} ${mid - lean / 2}`} stroke="#ffffff" strokeWidth={12} />
          : <path d={`M ${mid + lean / 2} -10 L ${mid - lean / 2} ${H + 10}`} stroke="#ffffff" strokeWidth={12} />}
      </svg>
      <Vignette rgb="5,10,50" a={0.22} inner={64} />
    </AbsoluteFill>
  );
};

// ------------------------------------------------------------------ confetti
export const confettiBg = (i: number) => CONFETTI_BG[((i % CONFETTI_BG.length) + CONFETTI_BG.length) % CONFETTI_BG.length];
/** One scene's solid colour with its big soft shapes at the edges (also inside the growing circle of the cut). */
export const ConfettiPage: React.FC<{ i: number }> = ({ i }) => {
  const frame = useCurrentFrame();
  const { width: W, height: H } = useVideoConfig();
  const u = Math.min(W, H) / 1080;
  const sway = (n: number, a: number) => Math.sin(frame / (70 + n * 13) + n + i) * a;
  const flip = i % 2 ? -1 : 1;
  const X = (x: number) => (flip > 0 ? x : 1 - x) * W;
  return (
    <AbsoluteFill style={{ background: confettiBg(i), overflow: "hidden" }}>
      <svg width={W} height={H} style={{ position: "absolute", inset: 0 }}>
        <circle cx={X(-0.02) + sway(1, 18)} cy={H * 0.02 + sway(2, 14)} r={300 * u} fill="#ffffff" opacity={0.1} />
        <circle cx={X(1.02) + sway(3, 18)} cy={H * 0.98 + sway(4, 14)} r={380 * u} fill="#14052e" opacity={0.13} />
        <g transform={`translate(${W * (W > H ? 0.968 : 0.93)} ${H * (W > H ? (i % 2 ? 0.95 : 0.93) : i % 2 ? 0.075 : 0.05) + sway(5, 16)}) rotate(${sway(6, 12)})`} opacity={0.9}>
          <circle r={58 * u} fill="none" stroke="#ffe14d" strokeWidth={22 * u} />
        </g>
        <g transform={`translate(${X(W > H ? 0.02 : 0.05)} ${H * (W > H ? 0.945 : 0.9) + sway(7, 14)}) rotate(${-24 + sway(8, 8)})`}>
          <rect x={-120 * u} y={-30 * u} width={240 * u} height={60 * u} rx={30 * u} fill="#7ce8ff" opacity={0.85} />
        </g>
        <g transform={`translate(${X(0.012)} ${H * (W > H ? 0.6 : 0.43) + sway(9, 20)}) rotate(${20 + sway(10, 14)})`} opacity={0.85}>
          <path d={`M 0 ${-46 * u} L ${44 * u} ${34 * u} L ${-44 * u} ${34 * u} Z`} fill="#ffffff" opacity={0.55} strokeLinejoin="round" />
        </g>
        {Array.from({ length: 16 }, (_, n) => {
          const side = W > H ? 0.05 : 0.068; // the margins only, never over the words
          const edge = n % 2 ? random(`cx${n}`) * side : 1 - side + random(`cx${n}`) * side;
          const y = ((random(`cy${n}`) * (H + 120) + frame * (0.5 + random(`cv${n}`) * 0.7)) % (H + 120)) - 60;
          const c = ["#ffe14d", "#7ce8ff", "#ffffff", "#ffa9cf"][n % 4];
          return <rect key={n} x={edge * W} y={y} width={13 * u} height={26 * u} rx={5} fill={c} opacity={0.75} transform={`rotate(${(frame * (0.5 + random(`cr${n}`)) + n * 40).toFixed(1)} ${edge * W + 6} ${y + 13})`} />;
        })}
      </svg>
    </AbsoluteFill>
  );
};
const ConfettiBackdrop: React.FC<Era> = () => {
  const { width: W, height: H } = useVideoConfig();
  const { i, prev, into } = useScenery();
  if (into >= 1 || i === prev) return <ConfettiPage i={i} />;
  const r = blobRadius(into, W, H);
  return (
    <AbsoluteFill>
      <ConfettiPage i={prev} />
      <AbsoluteFill style={{ clipPath: `circle(${r.toFixed(1)}px at ${W / 2}px ${H * BLOB_Y}px)` }}>
        <ConfettiPage i={i} />
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
/** The growing circle of the confetti cut: the backdrop and the scenes share it. */
export const BLOB_Y = 0.62;
export const blobRadius = (t: number, W: number, H: number) => {
  const k = clamp(t);
  const e = k < 0.5 ? 4 * k * k * k : 1 - (-2 * k + 2) ** 3 / 2;
  return e * Math.hypot(W / 2, H * BLOB_Y) * 1.04;
};

const BACKDROPS: Record<string, React.FC<Era>> = {
  golden: GoldenBackdrop, lumen: LumenBackdrop, notebook: NotebookBackdrop, atlas: AtlasBackdrop, editorial: EditorialBackdrop,
  neon: NeonBackdrop, paper: PaperBackdrop, messenger: MessengerBackdrop, dusk: DuskBackdrop, hazard: HazardBackdrop,
  arena: ArenaBackdrop, confetti: ConfettiBackdrop,
};

/** The active style's backdrop at era `m`. */
export const EraBackdrop: React.FC<Era> = ({ m, bare }) => {
  const B = BACKDROPS[look().name];
  return <B m={m} bare={bare} />;
};
