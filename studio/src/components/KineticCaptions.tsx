import React from "react";
import { useCurrentFrame, useVideoConfig } from "remotion";
import { WordTiming } from "../types";

interface KineticCaptionsProps {
  words: WordTiming[];
  chunkSize?: number;
}

export const KineticCaptions: React.FC<KineticCaptionsProps> = ({ words, chunkSize = 3 }) => {
  const frame = useCurrentFrame();
  const { fps, width, height } = useVideoConfig();
  const t = frame / fps;
  const isVertical = height > width;

  if (!words || words.length === 0) return null;

  // Continuous word index with zero inter-word drop frames
  let activeIdx = -1;
  for (let i = 0; i < words.length; i++) {
    if (t >= words[i].start - 0.03) {
      activeIdx = i;
    } else {
      break;
    }
  }
  if (activeIdx < 0) return null;
  if (t > words[words.length - 1].end + 0.45) return null;

  const chunkIdx = Math.floor(activeIdx / chunkSize);
  const start = chunkIdx * chunkSize;
  const chunk = words.slice(start, start + chunkSize);

  return (
    <div
      style={{
        position: "absolute",
        left: "5%",
        right: "5%",
        bottom: isVertical ? "12%" : 26,
        display: "flex",
        justifyContent: "center",
        alignItems: "center",
        pointerEvents: "none",
        zIndex: 55,
      }}
    >
      <div
        style={{
          display: "inline-flex",
          flexWrap: "wrap",
          justifyContent: "center",
          alignItems: "center",
          gap: isVertical ? 10 : 8,
          padding: isVertical ? "14px 26px" : "10px 24px",
          borderRadius: 18,
          backgroundColor: "rgba(8, 13, 28, 0.94)",
          border: "2px solid rgba(56, 189, 248, 0.42)",
          boxShadow: "0 14px 36px rgba(0, 0, 0, 0.55)",
        }}
      >
        {chunk.map((w, idx) => {
          const globalIdx = start + idx;
          const isActive = globalIdx === activeIdx;
          const isPast = globalIdx < activeIdx;
          return (
            <span
              key={`${globalIdx}-${w.word}`}
              style={{
                fontSize: isVertical ? 44 : 29,
                fontWeight: 800,
                letterSpacing: "-0.015em",
                padding: isVertical ? "4px 12px" : "3px 10px",
                borderRadius: 10,
                color: isActive ? "#081022" : isPast ? "#f1f5f9" : "#94a3b8",
                backgroundColor: isActive ? "#fbbf24" : "transparent",
              }}
            >
              {w.word}
            </span>
          );
        })}
      </div>
    </div>
  );
};
