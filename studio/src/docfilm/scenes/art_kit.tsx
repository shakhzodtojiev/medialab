/** Pieces the illustrations of scenes/art.tsx and scenes/art_more.tsx share. */
import { getLength, getPointAtLength } from "@remotion/paths";
import React from "react";
import { useBeat } from "./ui";

/** The point `at` px along a path (never past its ends). */
export const pointAt = (d: string, at: number, len = getLength(d)) => getPointAtLength(d, Math.max(0.01, Math.min(len - 0.01, at)))!;

export type ArtProps = { p: Record<string, any>; tx: (s: string) => string };

/** A long bone from (0,0) up to (0,-len), `w` wide in the shaft, with rounded ends. */
export const bonePath = (len: number, w: number, end = 1) => {
  const e = Math.min(len * 0.3, w * 0.9) * end, a = w * 0.5, b = w * 0.78;
  return `M ${-b} ${-e * 0.1} C ${-b * 1.05} ${-e * 0.9} ${-a} ${-e * 1.1} ${-a * 0.86} ${-e * 1.7} L ${-a * 0.8} ${-(len - e * 1.6)} C ${-a * 0.92} ${-(len - e)} ${-b} ${-(len - e * 0.8)} ${-b * 0.94} ${-(len - e * 0.1)} C ${-b * 0.6} ${-(len + e * 0.22)} ${b * 0.6} ${-(len + e * 0.22)} ${b * 0.94} ${-(len - e * 0.1)} C ${b} ${-(len - e * 0.8)} ${a * 0.92} ${-(len - e)} ${a * 0.8} ${-(len - e * 1.6)} L ${a * 0.86} ${-e * 1.7} C ${a} ${-e * 1.1} ${b * 1.05} ${-e * 0.9} ${b} ${-e * 0.1} C ${b * 0.6} ${e * 0.3} ${-b * 0.6} ${e * 0.3} ${-b} ${-e * 0.1} Z`;
};
/** Dots running along a path: blood, urine, water. */
export const Flow: React.FC<{ d: string; n: number; r: number; c: string; speed: number; o?: number }> = ({ d, n, r, c, speed, o = 1 }) => {
  const { frame } = useBeat();
  const len = getLength(d);
  return (
    <g fill={c} opacity={o}>
      {Array.from({ length: n }, (_, i) => {
        const at = ((i / n) * len + frame * speed) % len;
        const q = pointAt(d, at, len);
        const e = Math.min(1, at / 40, (len - at) / 40);
        return <circle key={i} cx={q.x} cy={q.y} r={r * e} />;
      })}
    </g>
  );
};

