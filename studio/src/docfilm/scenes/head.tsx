/** Title block shared by the scenes, the scene registry types and small layout helpers. */
import React from "react";
import { look } from "../theme";
import { Box, Fit, Kicker, KICKER_H, Title, useBeat, useBox, useTitle } from "./ui";
import type { Sound } from "../sound";

/** A sound of a scene: at share `at` of the scene, `after` seconds later. */
export type Cue = { at: number; after?: number; s: Sound; v?: number };
export type SceneProps = { p: Record<string, any>; title?: string };
export type SceneDef = { C: React.FC<SceneProps>; cues?: (p: Record<string, any>) => Cue[] };

export type HeadOpts = { x?: number; y?: number; w?: number; h?: number; lines?: number; max?: number; at?: number; align?: "left" | "center"; plate?: boolean; gap?: number;
  /** stand in the middle of the height together with `mid` px of content below the title */
  mid?: number };
/** Kicker + title at the top of the scene; `y` = where the content below may start. */
export function useHead(title?: string, kicker?: string, o: HeadOpts = {}): { el: React.ReactNode; y: number; fit: Fit | null; box: Box } {
  const box = useBox();
  const { skin, go } = useBeat();
  const align = o.align ?? skin.align;
  const w = o.w ?? (box.v ? box.w : align === "center" ? 1440 : 1480);
  const x = o.x ?? (align === "center" ? box.x + (box.w - w) / 2 : box.x);
  const fit = useTitle(title, { w: o.plate && skin.mark === "side" ? w - 90 : w, h: o.h, lines: o.lines ?? (box.v ? 3 : 2), max: o.max ?? (box.v ? 104 : 100) });
  const k = kicker ? KICKER_H : 0;
  const at = o.at ?? 0;
  const plate = o.plate && skin.mark === "side" && fit;
  const py = plate ? 22 : 0;
  const y = o.mid != null ? box.y + (box.h - k - (fit?.h ?? 0) - py * 2 - o.mid) / 2 : o.y ?? box.y;
  const el = (
    <>
      <Kicker text={kicker} x={x} y={y} w={w} at={at < 0 ? -1 : at + 0.02} align={align} />
      {plate && fit ? (
        <svg width={fit.w + 130} height={fit.h + py * 2} style={{ position: "absolute", left: x + (w - fit.w - 130) / 2, top: y + k, opacity: at < 0 ? 1 : go(at, 0.3), overflow: "visible" }}>
          <path d={`M 26 0 L ${fit.w + 130} 0 L ${fit.w + 104} ${fit.h + py * 2} L 0 ${fit.h + py * 2} Z`} fill="#0b1238" opacity={0.94} />
        </svg>
      ) : null}
      <Title fit={fit} box={{ x, y: y + k + py, w }} at={at < 0 ? -1 : at + (kicker ? 0.02 : 0)} align={align} />
    </>
  );
  return { el, y: y + k + (fit ? fit.h + py * 2 : 0) + (o.gap ?? (box.v ? 54 : 46)), fit, box };
}

/** `n` equal cells of width `w` with `gap` between them. */
export const cells = (x: number, w: number, n: number, gap: number) => {
  const c = (w - gap * (n - 1)) / n;
  return Array.from({ length: n }, (_, i) => ({ x: x + i * (c + gap), w: c }));
};
export const isCentered = () => look().skin.align === "center";
