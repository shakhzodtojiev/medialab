/**
 * Clinic logo in the top-right corner (owner rule 2026-12-10): a 3D coin that sits still, floats a little and every
 * `everySec` seconds spins once around its vertical axis with a light glint, never covering the picture.
 * Hidden (faded) only where a big logo is already on screen: clinic* shots and the clinic end card. File: studio/public/brand/<file>.
 */
import React from "react";
import { Easing, Img, interpolate, staticFile, useCurrentFrame, useVideoConfig } from "remotion";

const clamp = (v: number) => Math.max(0, Math.min(1, v));

export type BrandLogoProps = {
  file: string;
  /** seconds ranges where the logo is hidden ([start, end]) */
  hide?: [number, number][];
  size?: number;
  top?: number;
  right?: number;
  everySec?: number;
  spinSec?: number;
  firstSpinSec?: number;
};

const EDGE_LAYERS = 9;
const DEPTH = 0.075; // coin thickness as a share of its size

export const BrandLogo: React.FC<BrandLogoProps> = ({ file, hide = [], size = 116, top = 34, right = 40, everySec = 24, spinSec = 1.8, firstSpinSec = 3 }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / fps;

  // visibility: fade in at the start, out/in around hidden ranges
  const fade = 0.45;
  let vis = clamp((t - 0.6) / fade);
  for (const [a, b] of hide) vis = Math.min(vis, clamp(Math.max((a - t) / fade, (t - b) / fade)));
  if (vis <= 0.001) return null;

  // spin: one turn per period, eased in and out; fades with the glint
  const since = t - firstSpinSec;
  const phase = since < 0 ? -1 : since % everySec;
  const p = phase >= 0 && phase < spinSec ? phase / spinSec : 0;
  const turn = Easing.inOut(Easing.cubic)(p);
  const angle = turn * 360;
  const tilt = Math.sin(p * Math.PI) * 10; // leans back a little while it turns
  const lift = Math.sin(p * Math.PI) * 6;
  const float = Math.sin(t * 1.1) * 2.2;
  const glint = p > 0 ? interpolate(p, [0.25, 0.95], [-1.2, 1.2], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }) : -2;
  const idleGlint = interpolate(((t + 7) % 11) / 11, [0, 0.12], [-1.2, 1.2], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const g = p > 0 ? glint : idleGlint;
  const depth = size * DEPTH;

  const face = (back: boolean): React.CSSProperties => ({
    position: "absolute", inset: 0, borderRadius: "50%", overflow: "hidden", backfaceVisibility: "hidden",
    transform: back ? `rotateY(180deg) translateZ(${depth / 2}px)` : `translateZ(${depth / 2}px)`,
  });
  const shine = (
    <div style={{
      position: "absolute", inset: 0, borderRadius: "50%", mixBlendMode: "screen",
      background: `linear-gradient(115deg, transparent ${42 + g * 50}%, rgba(255,255,255,0.85) ${50 + g * 50}%, transparent ${58 + g * 50}%)`,
    }} />
  );

  return (
    <div style={{ position: "absolute", top: top - lift + float, right, width: size, height: size, opacity: vis, perspective: size * 6, zIndex: 50 }}>
      {/* soft shadow + gold halo, never a hard box */}
      <div style={{ position: "absolute", left: "8%", right: "8%", bottom: -size * 0.12, height: size * 0.14, borderRadius: "50%",
        background: "radial-gradient(closest-side, rgba(0,0,0,0.45), transparent)", transform: `scaleX(${1 - 0.35 * Math.abs(Math.sin(angle * Math.PI / 180))})` }} />
      <div style={{ position: "absolute", inset: 0, transformStyle: "preserve-3d", transform: `rotateX(${tilt}deg) rotateY(${angle}deg)` }}>
        {/* coin edge: stacked rims between the two faces */}
        {Array.from({ length: EDGE_LAYERS }, (_, i) => {
          const z = -depth / 2 + (depth * i) / (EDGE_LAYERS - 1);
          return <div key={i} style={{ position: "absolute", inset: 0, borderRadius: "50%", transform: `translateZ(${z}px)`,
            background: i % 2 ? "#0a1f9e" : "#d9b25a", boxShadow: "inset 0 0 0 2px rgba(0,0,0,0.25)" }} />;
        })}
        <div style={face(false)}>
          <Img src={staticFile(file)} style={{ width: "100%", height: "100%" }} />
          {shine}
        </div>
        <div style={face(true)}>
          <Img src={staticFile(file)} style={{ width: "100%", height: "100%" }} />
          {shine}
        </div>
      </div>
      {/* thin gold ring so it belongs to the black/gold film */}
      <div style={{ position: "absolute", inset: -3, borderRadius: "50%", boxShadow: `0 0 0 2px rgba(255,201,74,${0.55 * (1 - Math.sin(p * Math.PI))}), 0 0 18px rgba(255,190,60,${0.25 + 0.35 * Math.sin(p * Math.PI)})`, pointerEvents: "none" }} />
    </div>
  );
};
