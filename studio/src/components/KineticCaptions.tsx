import React from "react";
import { useCurrentFrame, useVideoConfig } from "remotion";
import { resolveTheme } from "../themes";
import { WordTiming } from "../types";

interface KineticCaptionsProps {
  words: WordTiming[];
  chunkSize?: number;
  themeName?: string;
}

const DARK_TEXT_ON_ACCENT = new Set(["#22d3ee", "#38bdf8", "#34d399", "#fbbf24", "#f59e0b", "#60a5fa"]);

export const KineticCaptions: React.FC<KineticCaptionsProps> = ({
  words,
  chunkSize = 3,
  themeName,
}) => {
  const frame = useCurrentFrame();
  const { fps, width, height } = useVideoConfig();
  const t = frame / fps;
  const isVertical = height > width;
  const isTallMobile = height >= width * 1.45;
  const theme = resolveTheme(themeName);
  const activeBg = theme.accentPrimary;
  const activeColor = DARK_TEXT_ON_ACCENT.has(activeBg.toLowerCase()) ? "#09090b" : "#ffffff";
  const boxBg = theme.isLight ? "rgba(255, 255, 255, 0.95)" : "rgba(8, 13, 28, 0.94)";
  const pastColor = theme.isLight ? theme.textPrimary : "#f1f5f9";
  const futureColor = theme.isLight ? theme.textMuted : "#94a3b8";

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
        bottom: isTallMobile ? "16%" : isVertical ? "10%" : 26,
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
          borderRadius: Math.min(20, theme.cardRadius),
          backgroundColor: boxBg,
          border: `2px solid ${theme.cardBorder}`,
          boxShadow: theme.cardShadow,
          fontFamily: theme.headingFont,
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
                color: isActive ? activeColor : isPast ? pastColor : futureColor,
                backgroundColor: isActive ? activeBg : "transparent",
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
