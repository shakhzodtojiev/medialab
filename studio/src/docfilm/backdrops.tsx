/**
 * Backdrops of the DocFilm styles other than golden (golden's EraBackdrop lives in kit.tsx). Each crosses from its
 * archive era (m = 0) to its modern era (m = 1), keeps the centre calm (nothing line-like crosses the stage or the
 * headline) and moves slowly so no frame is still. Textures are fixed (stable luminance for the flicker QA).
 *   lumen      graphite -> white, soft blue/teal/violet light pools (Apple keynote)
 *   notebook   aged paper -> clean page, dot grid at the edges, red margin, binder holes, a moving window light
 *   atlas      deep navy -> pale plate, corner grid, ruler ticks, crop marks, a turning reticle, cyan motes
 *   editorial  black -> newsprint, double rules top and bottom, halftone corners
 */
import { noise2D } from "@remotion/noise";
import React from "react";
import { AbsoluteFill, random, useCurrentFrame, useVideoConfig } from "remotion";
import { look } from "./theme";

const Base: React.FC<{ m: number; dark: string; light: string }> = ({ m, dark, light }) => (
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

// ------------------------------------------------------------------ lumen
export const LumenBackdrop: React.FC<{ m: number }> = ({ m }) => {
  const L = look();
  return (
    <AbsoluteFill style={{ overflow: "hidden" }}>
      <Base
        m={m}
        dark={`radial-gradient(ellipse 80% 75% at 50% 38%, #3a3a3c 0%, ${L.archive.bg0} 42%, ${L.archive.bg1} 100%)`}
        light={`radial-gradient(ellipse 85% 80% at 50% 36%, #ffffff 0%, ${L.modern.bg0} 46%, ${L.modern.bg1} 100%)`}
      />
      <Pools
        a={0.26 * (1 - m) + 0.16 * m}
        lights={[
          { x: 0.1, y: 0.15, r: 700, c: "41,151,255" },
          { x: 0.92, y: 0.2, r: 640, c: "100,210,255" },
          { x: 0.86, y: 0.95, r: 720, c: "94,92,230" },
          { x: 0.12, y: 0.92, r: 600, c: "48,209,200" },
        ]}
      />
      {/* a soft floor the objects stand on */}
      <AbsoluteFill style={{ background: `linear-gradient(180deg, rgba(0,0,0,0) 70%, rgba(${m < 0.5 ? "255,255,255" : "0,40,120"},${(0.05 * (1 - m) + 0.05 * m).toFixed(3)}) 100%)` }} />
      <Vignette rgb={m < 0.5 ? "0,0,0" : "40,70,120"} a={0.45 * (1 - m) + 0.1 * m} />
    </AbsoluteFill>
  );
};

// ------------------------------------------------------------------ notebook
export const NotebookBackdrop: React.FC<{ m: number }> = ({ m }) => {
  const frame = useCurrentFrame();
  const { width, height } = useVideoConfig();
  const L = look();
  const ink = m < 0.5 ? "58,42,26" : "31,42,68";
  const lx = width * (0.25 + 0.5 * (0.5 + 0.5 * Math.sin(frame / 420)));
  return (
    <AbsoluteFill style={{ overflow: "hidden" }}>
      <Base
        m={m}
        dark={`radial-gradient(ellipse 85% 80% at 50% 42%, #f7ecd2 0%, ${L.archive.bg0} 45%, ${L.archive.bg1} 100%)`}
        light={`radial-gradient(ellipse 85% 80% at 50% 40%, #ffffff 0%, ${L.modern.bg0} 50%, ${L.modern.bg1} 100%)`}
      />
      <Fibre o={0.16 * (1 - m) + 0.09 * m} />
      {/* dot grid, faded out where the headline and the object sit */}
      <svg width={width} height={height} style={{ position: "absolute", inset: 0,
        WebkitMaskImage: "radial-gradient(ellipse 62% 64% at 50% 52%, transparent 70%, black 100%)",
        maskImage: "radial-gradient(ellipse 62% 64% at 50% 52%, transparent 70%, black 100%)" }}>
        <defs>
          <pattern id="nbDots" width={40} height={40} patternUnits="userSpaceOnUse">
            <circle cx={20} cy={20} r={2.2} fill={`rgba(${ink},0.22)`} />
          </pattern>
        </defs>
        <rect width={width} height={height} fill="url(#nbDots)" />
      </svg>
      {/* red margin and binder holes, left edge only */}
      <div style={{ position: "absolute", left: 66, top: 0, bottom: 0, width: 2, background: `rgba(${m < 0.5 ? "180,68,44" : "228,87,46"},0.45)` }} />
      <div style={{ position: "absolute", left: 72, top: 0, bottom: 0, width: 1, background: `rgba(${m < 0.5 ? "180,68,44" : "228,87,46"},0.3)` }} />
      {[0.16, 0.5, 0.84].map((y) => (
        <div key={y} style={{ position: "absolute", left: 22, top: height * y - 15, width: 30, height: 30, borderRadius: "50%",
          background: `rgba(${m < 0.5 ? "120,90,50" : "150,140,120"},0.35)`, boxShadow: "inset 0 3px 5px rgba(0,0,0,0.25)" }} />
      ))}
      {/* coffee ring on the old page */}
      {m < 1 ? (
        <svg width={width} height={height} style={{ position: "absolute", inset: 0, opacity: 0.5 * (1 - m) }}>
          <circle cx={width - 150} cy={height - 120} r={92} fill="none" stroke="rgba(130,80,30,0.22)" strokeWidth={9} strokeDasharray="420 40 60 30" />
          <circle cx={width - 150} cy={height - 120} r={84} fill="none" stroke="rgba(130,80,30,0.08)" strokeWidth={4} />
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
export const AtlasBackdrop: React.FC<{ m: number }> = ({ m }) => {
  const frame = useCurrentFrame();
  const { width, height } = useVideoConfig();
  const L = look();
  const c = m < 0.5 ? "90,209,255" : "20,116,212";
  const cx = width / 2;
  const cy = height * 0.56;
  return (
    <AbsoluteFill style={{ overflow: "hidden" }}>
      <Base
        m={m}
        dark={`radial-gradient(ellipse 80% 75% at 50% 42%, #1b3766 0%, ${L.archive.bg0} 42%, ${L.archive.bg1} 100%)`}
        light={`radial-gradient(ellipse 85% 80% at 50% 40%, #ffffff 0%, ${L.modern.bg0} 46%, ${L.modern.bg1} 100%)`}
      />
      {/* plate grid, corners only */}
      <svg width={width} height={height} style={{ position: "absolute", inset: 0,
        WebkitMaskImage: "radial-gradient(ellipse 66% 70% at 50% 52%, transparent 72%, black 100%)",
        maskImage: "radial-gradient(ellipse 66% 70% at 50% 52%, transparent 72%, black 100%)" }}>
        <defs>
          <pattern id="atGrid" width={60} height={60} patternUnits="userSpaceOnUse">
            <path d="M 60 0 L 0 0 0 60" fill="none" stroke={`rgba(${c},0.16)`} strokeWidth={1} />
          </pattern>
        </defs>
        <rect width={width} height={height} fill="url(#atGrid)" />
      </svg>
      {/* ruler ticks on the side edges, crop marks in the corners */}
      <svg width={width} height={height} style={{ position: "absolute", inset: 0 }}>
        {Array.from({ length: 36 }, (_, i) => {
          const y = 40 + i * 28.6;
          const L2 = i % 5 === 0 ? 18 : 9;
          return (
            <g key={i} stroke={`rgba(${c},0.35)`} strokeWidth={1.5}>
              <line x1={24} y1={y} x2={24 + L2} y2={y} />
              <line x1={width - 24} y1={y} x2={width - 24 - L2} y2={y} />
            </g>
          );
        })}
        {[[60, 40, 1, 1], [width - 60, 40, -1, 1], [60, height - 40, 1, -1], [width - 60, height - 40, -1, -1]].map(([x, y, sx, sy], i) => (
          <path key={i} d={`M ${x} ${y + sy * 36} L ${x} ${y} L ${x + sx * 36} ${y}`} fill="none" stroke={`rgba(${c},0.6)`} strokeWidth={2.5} />
        ))}
      </svg>
      {/* a turning reticle behind the stage, very faint */}
      <svg width={width} height={height} style={{ position: "absolute", inset: 0, opacity: 0.14 * (1 - m) + 0.16 * m }}>
        <g transform={`rotate(${frame * 0.06} ${cx} ${cy})`}>
          <circle cx={cx} cy={cy} r={560} fill="none" stroke={`rgb(${c})`} strokeWidth={1.4} strokeDasharray="1 11" />
          {Array.from({ length: 24 }, (_, i) => {
            const a = (i / 24) * Math.PI * 2;
            return <line key={i} x1={cx + Math.cos(a) * 545} y1={cy + Math.sin(a) * 545} x2={cx + Math.cos(a) * (i % 6 === 0 ? 520 : 535)} y2={cy + Math.sin(a) * (i % 6 === 0 ? 520 : 535)} stroke={`rgb(${c})`} strokeWidth={2} />;
          })}
        </g>
      </svg>
      {/* cyan motes */}
      <svg width={width} height={height} style={{ position: "absolute", inset: 0 }}>
        {Array.from({ length: 30 }, (_, i) => {
          const H2 = height + 80;
          const x = random(`am${i}`) * width + noise2D(`amn${i}`, frame * 0.005, 0) * 60;
          const y = ((random(`amy${i}`) * H2 - frame * (0.25 + random(`amv${i}`) * 0.5)) % H2 + H2) % H2 - 40;
          const dx = (x - width / 2) / (width * 0.42);
          const dy = (y - cy) / (height * 0.42);
          const calm = Math.max(0.15, Math.min(1, Math.hypot(dx, dy) - 0.3));
          const tw = 0.5 + 0.5 * Math.sin(frame / (12 + random(`amt${i}`) * 14) + i);
          return <circle key={i} cx={x} cy={y} r={1.5 + random(`amr${i}`) * 3} fill={`rgb(${c})`} opacity={(0.55 * (1 - m) + 0.35 * m) * tw * calm} />;
        })}
      </svg>
      <Vignette rgb={m < 0.5 ? "0,4,16" : "40,80,140"} a={0.55 * (1 - m) + 0.12 * m} />
    </AbsoluteFill>
  );
};

// ------------------------------------------------------------------ editorial
export const EditorialBackdrop: React.FC<{ m: number }> = ({ m }) => {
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
      {[{ x: width, y: 0 }, { x: 0, y: height }].map((p, i) => (
        <svg key={i} width={width} height={height} style={{ position: "absolute", inset: 0,
          WebkitMaskImage: `radial-gradient(circle 560px at ${p.x + (i ? drift : -drift)}px ${p.y}px, black 0%, transparent 100%)`,
          maskImage: `radial-gradient(circle 560px at ${p.x + (i ? drift : -drift)}px ${p.y}px, black 0%, transparent 100%)` }}>
          <defs>
            <pattern id={`edHt${i}`} width={18} height={18} patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
              <circle cx={9} cy={9} r={3.6} fill={i ? red : `rgba(${ink},1)`} />
            </pattern>
          </defs>
          <rect width={width} height={height} fill={`url(#edHt${i})`} opacity={i ? 0.22 : 0.14} />
        </svg>
      ))}
      {/* masthead and foot rules (above the chapter tag, below the stage) */}
      <div style={{ position: "absolute", left: 100, right: 100, top: 26, height: 6, background: `rgba(${ink},0.85)` }} />
      <div style={{ position: "absolute", left: 100, right: 100, top: 38, height: 1.5, background: `rgba(${ink},0.6)` }} />
      <div style={{ position: "absolute", left: 100, right: 100, bottom: 38, height: 1.5, background: `rgba(${ink},0.6)` }} />
      <div style={{ position: "absolute", left: 100, right: 100, bottom: 26, height: 6, background: `rgba(${ink},0.85)` }} />
      <Vignette rgb={m < 0.5 ? "0,0,0" : "90,80,60"} a={0.5 * (1 - m) + 0.1 * m} inner={62} />
    </AbsoluteFill>
  );
};

export const STYLE_BACKDROPS: Record<string, React.FC<{ m: number }>> = {
  lumen: LumenBackdrop,
  notebook: NotebookBackdrop,
  atlas: AtlasBackdrop,
  editorial: EditorialBackdrop,
};
