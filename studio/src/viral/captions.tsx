/**
 * Captions that follow the voice word by word (spec `captions`, written by `python -m src.films.viral_voice mix`
 * from the recorded takes: every word's own start time, found by forced alignment of the known text).
 * Keynote style: 2-3 words (the project's script) on a soft dark pill, white, the word being said in the video's key colour.
 * Reel: a band at y 1335-1435, x 120-960 (clear of the apps' buttons on the right and their caption at the bottom);
 * the beats are scaled to 0.9 from the top so they end above it (CAPTION_FIT).
 */
import React from "react";
import { AbsoluteFill, useCurrentFrame, useVideoConfig } from "remotion";
import type { Style } from "./styles";
import type { CaptionChunk } from "./types";

/** with captions, the beats are scaled from the top centre so the content box (reel y 340-1440) ends by y 1330 */
export const CAPTION_FIT = { scale: 0.9, originY: { V: 300, H: 120 } };

/** a chunk stays up until the next one starts, but not longer than this after its last word (s) */
const HOLD = 0.45;

export const Captions: React.FC<{ chunks: CaptionChunk[]; st: Style; font: string }> = ({ chunks, st, font }) => {
  const frame = useCurrentFrame();
  const { fps, width, height } = useVideoConfig();
  const V = height > width;
  const t = frame / fps;
  const i = chunks.findIndex((c, j) => t >= c.start && t < Math.min(chunks[j + 1]?.start ?? Infinity, c.end + HOLD));
  if (i < 0) return null;
  const c = chunks[i];
  // a soft rise over 4 frames when a chunk follows a pause; back-to-back chunks just swap (no blink)
  const fresh = i === 0 || chunks[i - 1].end + HOLD <= c.start;
  const k = fresh ? Math.min(1, (t - c.start) * fps / 4) : 1;
  const size = V ? 58 : 50;
  return (
    <AbsoluteFill style={{ pointerEvents: "none" }}>
      <div style={{ position: "absolute", left: V ? 120 : 360, right: V ? 120 : 360, top: V ? 1335 : 948, height: V ? 100 : 90, display: "flex", alignItems: "center", justifyContent: "center" }}>
        <div style={{ padding: `${size * 0.16}px ${size * 0.42}px`, borderRadius: size * 0.42, background: "rgba(0,0,0,0.5)", opacity: k, transform: `translateY(${(1 - k) * 10}px)`,
          display: "flex", gap: size * 0.28, alignItems: "baseline",
          fontFamily: font, fontWeight: 800, fontSize: size, lineHeight: 1.15, color: "#ffffff", whiteSpace: "nowrap", letterSpacing: -0.5,
          textShadow: "0 2px 10px rgba(0,0,0,0.45)" }}>
          {c.words.map((w, n) => {
            const on = t >= w.s && t < (c.words[n + 1]?.s ?? c.end + HOLD);
            return (
              <span key={n} style={{ display: "inline-block", color: on ? st.accent : undefined, transform: on ? "scale(1.06)" : undefined }}>
                {w.w}
              </span>
            );
          })}
        </div>
      </div>
    </AbsoluteFill>
  );
};
