/**
 * Clinic logo in the top-right corner: it stands perfectly still and every `everySec` seconds turns once around its
 * vertical axis, a coin with a plain edge. No shadow, halo, ring or shine (owner, 2026-12-24).
 * The turn is drawn flat, the face squeezed to |cos| and the edge as one solid shape behind it: a CSS 3D coin of stacked
 * discs lost its face for a frame at half a turn (an empty gold disc) and showed stripes on its edge.
 * Hidden (faded) only where a big logo is already on screen: clinic* shots and the clinic end card. File: studio/public/brand/<file>.
 */
import React from "react";
import { Easing, Img, staticFile, useCurrentFrame, useVideoConfig } from "remotion";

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

const DEPTH = 0.034; // coin thickness as a share of its size: thin, or the edge reads as a shadow
const EDGE = "#0000b0"; // the blue of the logo's own rim

export const BrandLogo: React.FC<BrandLogoProps> = ({ file, hide = [], size = 116, top = 34, right = 40, everySec = 24, spinSec = 2.4, firstSpinSec = 3 }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / fps;

  // visibility: fade in at the start, out/in around hidden ranges
  const fade = 0.45;
  let vis = clamp((t - 0.6) / fade);
  for (const [a, b] of hide) vis = Math.min(vis, clamp(Math.max((a - t) / fade, (t - b) / fade)));
  if (vis <= 0.001) return null;

  // one turn per period, eased in and out; none that the logo's own fade would cut short
  const phase = t < firstSpinSec ? -1 : (t - firstSpinSec) % everySec;
  const from = t - phase;
  const turning = phase > 0 && phase < spinSec && !hide.some(([a, b]) => from < b + fade && from + spinSec > a - fade);
  const angle = turning ? Easing.inOut(Easing.sin)(phase / spinSec) * 2 * Math.PI : 0;
  const cos = Math.cos(angle), wide = Math.abs(cos), r = size / 2;
  // the side turned to the viewer is always the logo, never its mirror; the edge shows on the other side of it
  const shift = ((size * DEPTH) / 2) * Math.sin(angle) * (cos < 0 ? -1 : 1);

  return (
    <div style={{ position: "absolute", top, right, width: size, height: size, opacity: vis, zIndex: 50 }}>
      {turning ? (
        <svg width={size} height={size} style={{ position: "absolute", inset: 0, overflow: "visible" }} fill={EDGE}>
          <ellipse cx={r - shift} cy={r} rx={r * wide} ry={r} />
          <rect x={r - Math.abs(shift)} y={0} width={2 * Math.abs(shift)} height={size} />
          <ellipse cx={r + shift} cy={r} rx={r * wide} ry={r} />
        </svg>
      ) : null}
      <div style={{ position: "absolute", inset: 0, borderRadius: "50%", overflow: "hidden", transform: turning ? `translateX(${shift}px) scaleX(${wide})` : undefined }}>
        <Img src={staticFile(file)} style={{ width: "100%", height: "100%" }} />
      </div>
    </div>
  );
};
