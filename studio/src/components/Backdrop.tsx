import React from "react";
import { AbsoluteFill, useCurrentFrame, useVideoConfig } from "remotion";
import { resolveTheme } from "../themes";

const STARS = Array.from({ length: 18 }, (_, i) => ({
  x: ((i * 397 + 73) % 920) / 10 + 4,
  y: ((i * 613 + 191) % 860) / 10 + 6,
  size: 2.5 + (i % 3) * 1.2,
  tier: i % 3,
  alpha: 0.24 + (i % 4) * 0.06,
}));

export const Backdrop: React.FC<{ totalFrames: number; themeName?: string }> = ({
  totalFrames,
  themeName,
}) => {
  const frame = useCurrentFrame();
  const { width, height } = useVideoConfig();
  const progress = Math.min(1, frame / Math.max(1, totalFrames));
  const theme = resolveTheme(themeName);

  const starColor = (tier: number) =>
    tier === 0 ? theme.accentGold : tier === 1 ? theme.accentPrimary : theme.accentSecondary;

  return (
    <AbsoluteFill
      style={{
        background: theme.bgGradient,
        overflow: "hidden",
        fontFamily:
          'system-ui, -apple-system, BlinkMacSystemFont, "Helvetica Neue", Arial, sans-serif',
      }}
    >
      {/* Rock-solid static ambient orbs (zero H.264 dark-gradient shimmer) */}
      <div
        style={{
          position: "absolute",
          left: width * 0.1,
          top: height * 0.06,
          width: width * 0.48,
          height: width * 0.48,
          borderRadius: "50%",
          background: `radial-gradient(circle, ${theme.orbPrimary} 0%, transparent 72%)`,
        }}
      />
      <div
        style={{
          position: "absolute",
          right: width * 0.06,
          bottom: height * 0.04,
          width: width * 0.46,
          height: width * 0.46,
          borderRadius: "50%",
          background: `radial-gradient(circle, ${theme.orbSecondary} 0%, transparent 72%)`,
        }}
      />

      {/* Crisp static blueprint grid */}
      <svg width={width} height={height} style={{ position: "absolute", inset: 0, opacity: 0.16 }}>
        <defs>
          <pattern id="static-grid" width="80" height="80" patternUnits="userSpaceOnUse">
            <path d="M 80 0 L 0 0 0 80" fill="none" stroke={theme.gridColor} strokeWidth="1" />
          </pattern>
        </defs>
        <rect width="100%" height="100%" fill="url(#static-grid)" />
      </svg>

      {STARS.map((s, idx) => (
        <div
          key={idx}
          style={{
            position: "absolute",
            left: `${s.x}%`,
            top: `${s.y}%`,
            width: s.size,
            height: s.size,
            borderRadius: "50%",
            backgroundColor: starColor(s.tier),
            opacity: s.alpha,
          }}
        />
      ))}

      {/* Smooth top timeline progress bar */}
      <div
        style={{
          position: "absolute",
          top: 0,
          left: 0,
          height: 5,
          width: `${progress * 100}%`,
          background: `linear-gradient(90deg, ${theme.accentPrimary}, ${theme.accentSecondary}, ${theme.accentGold})`,
          zIndex: 60,
        }}
      />
    </AbsoluteFill>
  );
};
