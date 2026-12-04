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

const FacetedStarBurst: React.FC<{
  size: number;
  rotationDeg: number;
  style?: React.CSSProperties;
}> = ({ size, rotationDeg, style }) => {
  const spikes = 7;
  const outerR = 100;
  const innerR = 32;
  const facets: Array<{ pts: string; fill: string }> = [];
  for (let i = 0; i < spikes; i++) {
    const a0 = (i / spikes) * Math.PI * 2 - Math.PI / 2;
    const aMid = ((i + 0.5) / spikes) * Math.PI * 2 - Math.PI / 2;
    const aPrev = ((i - 0.5) / spikes) * Math.PI * 2 - Math.PI / 2;
    const tipX = 110 + outerR * Math.cos(a0);
    const tipY = 110 + outerR * Math.sin(a0);
    const rX = 110 + innerR * Math.cos(aMid);
    const rY = 110 + innerR * Math.sin(aMid);
    const lX = 110 + innerR * Math.cos(aPrev);
    const lY = 110 + innerR * Math.sin(aPrev);
    facets.push({ pts: `110,110 ${lX},${lY} ${tipX},${tipY}`, fill: i % 2 === 0 ? "#3f3f46" : "#52525b" });
    facets.push({ pts: `110,110 ${tipX},${tipY} ${rX},${rY}`, fill: i % 2 === 0 ? "#18181b" : "#27272a" });
  }
  return (
    <svg
      width={size}
      height={size}
      viewBox="0 0 220 220"
      style={{
        transform: `rotate(${rotationDeg}deg)`,
        filter: "drop-shadow(0 18px 28px rgba(0, 0, 0, 0.32))",
        pointerEvents: "none",
        ...style,
      }}
    >
      {facets.map((f, idx) => (
        <polygon key={idx} points={f.pts} fill={f.fill} />
      ))}
    </svg>
  );
};

export const BrandEditorialFrame: React.FC<{
  brandLeft?: string;
  brandRight?: string;
  footerCenter?: string;
  color?: string;
}> = ({
  brandLeft = "MEDIALAB\nSTUDIO",
  brandRight = "STRATEGY-FIRST\nMOTION SYSTEM",
  footerCenter = "MEDIALAB.STUDIO",
  color = "rgba(250, 250, 250, 0.78)",
}) => {
  const { width, height } = useVideoConfig();
  const isVertical = height > width;
  const padX = isVertical ? 32 : 46;
  const padY = isVertical ? 40 : 28;
  const fontSize = isVertical ? 12 : 12;

  return (
    <AbsoluteFill style={{ pointerEvents: "none", zIndex: 50 }}>
      <div
        style={{
          position: "absolute",
          top: padY,
          left: padX,
          fontFamily: "monospace",
          fontSize,
          fontWeight: 600,
          letterSpacing: "0.08em",
          lineHeight: 1.25,
          color,
          whiteSpace: "pre-line",
        }}
      >
        {brandLeft}
      </div>
      <div
        style={{
          position: "absolute",
          top: padY,
          right: padX,
          fontFamily: "monospace",
          fontSize,
          fontWeight: 600,
          letterSpacing: "0.08em",
          lineHeight: 1.25,
          color,
          textAlign: "right",
          whiteSpace: "pre-line",
        }}
      >
        {brandRight}
      </div>
      {/* Bottom-left 4-point sparkle crosshair */}
      <svg
        width="26"
        height="26"
        viewBox="0 0 28 28"
        style={{ position: "absolute", bottom: padY, left: padX }}
      >
        <path
          d="M 14 2 L 15.8 12.2 L 26 14 L 15.8 15.8 L 14 26 L 12.2 15.8 L 2 14 L 12.2 12.2 Z"
          fill={color}
        />
      </svg>
      <div
        style={{
          position: "absolute",
          bottom: padY + 4,
          left: "50%",
          transform: "translateX(-50%)",
          fontFamily: "monospace",
          fontSize: 11,
          fontWeight: 600,
          letterSpacing: "0.14em",
          color,
        }}
      >
        {footerCenter}
      </div>
      {/* Bottom-right 3-cell stamp box */}
      <div
        style={{
          position: "absolute",
          bottom: padY,
          right: padX,
          display: "inline-flex",
          border: `1.5px solid ${color}`,
          fontFamily: "monospace",
          fontSize: 12,
          fontWeight: 800,
          color,
        }}
      >
        <span style={{ padding: "2px 6px", borderRight: `1px solid ${color}` }}>M</span>
        <span style={{ padding: "2px 6px", borderRight: `1px solid ${color}` }}>*</span>
        <span style={{ padding: "2px 6px" }}>L</span>
      </div>
    </AbsoluteFill>
  );
};

export const RedPushpin: React.FC<{ size?: number; style?: React.CSSProperties }> = ({
  size = 34,
  style,
}) => (
  <svg
    width={size}
    height={size}
    viewBox="0 0 40 40"
    style={{
      filter: "drop-shadow(-3px 6px 5px rgba(0, 0, 0, 0.42))",
      pointerEvents: "none",
      ...style,
    }}
  >
    <line x1="20" y1="22" x2="14" y2="37" stroke="#27272a" strokeWidth="2.4" strokeLinecap="round" />
    <ellipse cx="22" cy="18" rx="10" ry="7.5" fill="#991b1b" />
    <circle cx="22" cy="14" r="9.5" fill="#dc2626" />
    <ellipse cx="19" cy="11" rx="3.8" ry="2.2" fill="#f87171" opacity="0.65" />
    <circle cx="23.5" cy="9" r="6" fill="#b91c1c" opacity="0.55" />
  </svg>
);

export const CollagePinboardFrame: React.FC<{
  inkColor?: string;
  barColor?: string;
  label?: string;
}> = ({
  inkColor = "rgba(17, 17, 19, 0.72)",
  barColor = "rgba(17, 17, 19, 0.84)",
  label = "MEDIALAB EDITORIAL MOTION SYSTEM",
}) => {
  const { width, height } = useVideoConfig();
  const isVertical = height > width;
  const padX = isVertical ? 32 : 48;
  const padY = isVertical ? 36 : 26;
  const barWidths = [4, 2, 1, 4, 2, 3, 1, 2, 5, 1, 3, 2, 4, 1, 3, 2, 1, 4];

  return (
    <AbsoluteFill style={{ pointerEvents: "none", zIndex: 50 }}>
      {/* Top-right vector studio barcode matching reference */}
      <div
        style={{
          position: "absolute",
          top: padY,
          right: padX,
          display: "flex",
          alignItems: "stretch",
          gap: 2.2,
          height: isVertical ? 30 : 28,
          opacity: 0.85,
        }}
      >
        {barWidths.map((w, i) => (
          <div key={i} style={{ width: w, backgroundColor: barColor }} />
        ))}
      </div>

      {/* Bottom studio HD / 4K metadata strip */}
      <div
        style={{
          position: "absolute",
          bottom: padY,
          left: "50%",
          transform: "translateX(-50%)",
          display: "inline-flex",
          alignItems: "center",
          gap: 8,
          fontFamily: "monospace",
          fontSize: 10,
          fontWeight: 700,
          letterSpacing: "0.08em",
          color: inkColor,
        }}
      >
        <svg width="15" height="15" viewBox="0 0 16 16">
          <circle cx="8" cy="8" r="6.5" fill="none" stroke={inkColor} strokeWidth="1.4" />
          <path d="M 8 1.5 A 6.5 6.5 0 0 1 14.5 8 L 8 8 Z" fill={inkColor} />
          <path d="M 8 14.5 A 6.5 6.5 0 0 1 1.5 8 L 8 8 Z" fill={inkColor} />
        </svg>
        <span
          style={{
            padding: "1px 5px",
            backgroundColor: barColor,
            color: "#f5f1e6",
            fontWeight: 900,
            borderRadius: 2,
          }}
        >
          HD
        </span>
        <span style={{ borderTop: `1px solid ${inkColor}`, borderBottom: `1px solid ${inkColor}`, padding: "1px 6px" }}>
          {label}
        </span>
        <span
          style={{
            padding: "1px 5px",
            border: `1.3px solid ${inkColor}`,
            borderRadius: 999,
            fontWeight: 900,
          }}
        >
          4K
        </span>
      </div>
    </AbsoluteFill>
  );
};

export const Backdrop: React.FC<{ totalFrames: number; themeName?: string }> = ({
  totalFrames,
  themeName,
}) => {
  const frame = useCurrentFrame();
  const { width, height } = useVideoConfig();
  const isVertical = height > width;
  const progress = Math.min(1, frame / Math.max(1, totalFrames));
  const theme = resolveTheme(themeName);

  const starColor = (tier: number) =>
    tier === 0 ? theme.accentGold : tier === 1 ? theme.accentPrimary : theme.accentSecondary;

  const patternId = `backdrop-pat-${theme.name}-${theme.backdropPattern}`;
  const isChevron = theme.backdropPattern === "chevron";
  const isWeave = theme.backdropPattern === "weave";
  const isPinboard = theme.backdropPattern === "pinboard";

  return (
    <AbsoluteFill
      style={{
        background: theme.bgGradient,
        overflow: "hidden",
        fontFamily: theme.bodyFont,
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

      {isChevron ? (
        <>
          {/* Large subtle diagonal angular ribbon watermark matching editorial studio reference */}
          <svg
            width={width}
            height={height}
            viewBox={`0 0 ${width} ${height}`}
            style={{ position: "absolute", inset: 0, pointerEvents: "none" }}
          >
            <path
              d={`M ${-width * 0.08} ${height * 0.96} L ${width * 0.28} ${height * 0.44} L ${width * 0.56} ${height * 0.68} L ${width * 0.88} ${height * 0.10} L ${width * 1.12} ${height * 0.56}`}
              fill="none"
              stroke={theme.gridColor}
              strokeWidth={isVertical ? 88 : 110}
              strokeLinejoin="miter"
              strokeLinecap="square"
            />
          </svg>
          <FacetedStarBurst
            size={isVertical ? 340 : 380}
            rotationDeg={-12 + frame * 0.18}
            style={{
              position: "absolute",
              top: isVertical ? -110 : -140,
              right: isVertical ? -100 : -110,
              opacity: 0.92,
            }}
          />
          <FacetedStarBurst
            size={isVertical ? 360 : 400}
            rotationDeg={16 - frame * 0.15}
            style={{
              position: "absolute",
              bottom: isVertical ? -115 : -145,
              left: isVertical ? -105 : -115,
              opacity: 0.92,
            }}
          />
        </>
      ) : isWeave ? (
        <>
          <svg
            width={width}
            height={height}
            style={{ position: "absolute", inset: 0, opacity: 0.72, pointerEvents: "none" }}
          >
            <defs>
              <pattern id={patternId} width="12" height="12" patternUnits="userSpaceOnUse">
                <path d="M 0 6 L 6 0 L 12 6 L 6 12 Z" fill="none" stroke={theme.gridColor} strokeWidth="0.9" />
                <circle cx="6" cy="6" r="0.8" fill={theme.gridColor} />
              </pattern>
            </defs>
            <rect width="100%" height="100%" fill={`url(#${patternId})`} />
          </svg>
          <BrandEditorialFrame />
        </>
      ) : isPinboard ? (
        <>
          {/* Sweeping diagonal S-curve ribbon arc matching motion collage reference */}
          <svg
            width={width}
            height={height}
            viewBox={`0 0 ${width} ${height}`}
            style={{ position: "absolute", inset: 0, pointerEvents: "none" }}
          >
            <path
              d={
                isVertical
                  ? `M ${width * 0.20} ${-height * 0.04} C ${width * 0.42} ${height * 0.34}, ${width * 0.56} ${height * 0.68}, ${width * 0.96} ${height * 0.96}`
                  : `M ${width * 0.24} ${-height * 0.08} C ${width * 0.45} ${height * 0.35}, ${width * 0.60} ${height * 0.68}, ${width * 0.92} ${height * 1.06}`
              }
              fill="none"
              stroke="rgba(17, 17, 19, 0.13)"
              strokeWidth={isVertical ? 84 : 112}
              strokeLinecap="round"
            />
          </svg>
          {/* Localized center dotted crosshair grid patch */}
          <svg
            width={isVertical ? 420 : 540}
            height={isVertical ? 360 : 400}
            viewBox="0 0 360 300"
            style={{
              position: "absolute",
              left: "50%",
              top: "49%",
              transform: "translate(-50%, -50%)",
              opacity: 0.6,
              pointerEvents: "none",
              maskImage: "radial-gradient(ellipse at center, black 45%, transparent 82%)",
              WebkitMaskImage: "radial-gradient(ellipse at center, black 45%, transparent 82%)",
            }}
          >
            <defs>
              <pattern id={`${patternId}-patch`} width="45" height="45" patternUnits="userSpaceOnUse">
                <path d="M 45 0 L 0 0 0 45" fill="none" stroke="rgba(17,17,19,0.16)" strokeWidth="1" />
                <circle cx="0" cy="0" r="2.2" fill="rgba(17,17,19,0.28)" />
              </pattern>
            </defs>
            <rect width="100%" height="100%" fill={`url(#${patternId}-patch)`} />
          </svg>
          <CollagePinboardFrame />
        </>
      ) : (
        theme.backdropPattern !== "clean" && (
          <svg
            width={width}
            height={height}
            style={{ position: "absolute", inset: 0, opacity: theme.isLight ? 0.45 : 0.2 }}
          >
            <defs>
              {theme.backdropPattern === "grid" && (
                <pattern id={patternId} width="80" height="80" patternUnits="userSpaceOnUse">
                  <path d="M 80 0 L 0 0 0 80" fill="none" stroke={theme.gridColor} strokeWidth="1" />
                </pattern>
              )}
              {theme.backdropPattern === "dots" && (
                <pattern id={patternId} width="32" height="32" patternUnits="userSpaceOnUse">
                  <circle cx="16" cy="16" r="1.7" fill={theme.gridColor} />
                </pattern>
              )}
              {theme.backdropPattern === "diagonal" && (
                <pattern id={patternId} width="44" height="44" patternUnits="userSpaceOnUse">
                  <path d="M 0 44 L 44 0" fill="none" stroke={theme.gridColor} strokeWidth="1.5" />
                </pattern>
              )}
              {theme.backdropPattern === "diamond" && (
                <pattern id={patternId} width="64" height="64" patternUnits="userSpaceOnUse">
                  <path
                    d="M 32 0 L 64 32 L 32 64 L 0 32 Z"
                    fill="none"
                    stroke={theme.gridColor}
                    strokeWidth="1.1"
                  />
                </pattern>
              )}
            </defs>
            <rect width="100%" height="100%" fill={`url(#${patternId})`} />
          </svg>
        )
      )}

      {!theme.isLight &&
        theme.backdropPattern !== "clean" &&
        !isWeave &&
        !isPinboard &&
        STARS.map((s, idx) => (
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
          height: isChevron || isPinboard ? 3 : 5,
          width: `${progress * 100}%`,
          background: isPinboard
            ? `linear-gradient(90deg, ${theme.textPrimary}, ${theme.accentPrimary})`
            : isChevron
              ? `linear-gradient(90deg, ${theme.textPrimary}, ${theme.accentPrimary})`
              : `linear-gradient(90deg, ${theme.accentPrimary}, ${theme.accentSecondary}, ${theme.accentGold})`,
          zIndex: 60,
        }}
      />
    </AbsoluteFill>
  );
};
