import React from "react";
import { interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { Sparkles, TrendingUp } from "lucide-react";
import { SemanticObjectSvg } from "./SemanticObjectSvg";
import { getCardSurface, resolveTheme } from "../themes";
import { TimelineScene } from "../types";

export const VideoOverlayHud: React.FC<{
  scene: TimelineScene;
  themeName?: string;
}> = ({ scene, themeName }) => {
  const frame = useCurrentFrame();
  const { fps, width, height } = useVideoConfig();
  const isVertical = height > width;
  const isTallMobile = height >= width * 1.45; // 9:16 Instagram Reels & YouTube Shorts UI safe zones
  const theme = resolveTheme(themeName);
  const v = scene.visual || {};
  const dur = Math.max(1, scene.durationFrames);

  const enter = spring({
    frame,
    fps,
    config: { damping: theme.springDamping, stiffness: theme.springStiffness },
  });
  const exitOpacity = interpolate(frame, [Math.max(0, dur - 10), dur], [1, 0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  const opacity = Math.min(1, enter) * exitOpacity;

  const badge = v.badge ? String(v.badge) : "";
  const title = String(v.title || v.heading || scene.narration || "");
  const subtitle = v.subtitle ? String(v.subtitle) : "";
  const metric =
    v.metric !== undefined
      ? String(v.metric)
      : Array.isArray(v.metrics) && v.metrics[0]
        ? `${v.metrics[0].prefix || ""}${v.metrics[0].value}${v.metrics[0].suffix || ""}`
        : "";
  const metricLabel =
    Array.isArray(v.metrics) && v.metrics[0]?.label ? String(v.metrics[0].label) : "";
  const bullets: string[] = Array.isArray(v.bullets) ? v.bullets.slice(0, 3).map(String) : [];
  const semanticObject = v.object ? String(v.object) : "";

  const pos = String(v.hudPosition || "bottom");
  const isTop = pos === "top";

  return (
    <div
      style={{
        position: "absolute",
        left: isVertical ? "6%" : "6%",
        right: isTallMobile ? "11%" : isVertical ? "6%" : "6%",
        top: isTop ? (isTallMobile ? 108 : isVertical ? 64 : 44) : undefined,
        bottom: isTop ? undefined : isTallMobile ? 168 : isVertical ? 82 : 54,
        display: "flex",
        justifyContent: isVertical && !semanticObject ? "center" : "space-between",
        alignItems: "flex-end",
        gap: isVertical ? 14 : 20,
        pointerEvents: "none",
        zIndex: 45,
        opacity,
        transform: `translate3d(0, ${(1 - enter) * (isTop ? -18 : 22)}px, 0)`,
      }}
    >
      <div
        style={{
          ...getCardSurface(theme, theme.accentPrimary),
          padding: isVertical ? "18px 22px" : "20px 28px",
          maxWidth: isVertical ? (semanticObject ? "72%" : "100%") : metric || semanticObject ? "66%" : "78%",
          display: "flex",
          flexDirection: "column",
          gap: 8,
        }}
      >
        {badge && (
          <div style={{ display: "inline-flex", alignItems: "center", gap: 8 }}>
            <span
              style={{
                padding: "4px 14px",
                borderRadius: 999,
                backgroundColor: theme.badgeBg,
                border: `1.5px solid ${theme.accentGold}`,
                color: theme.accentGold,
                fontSize: isVertical ? 15 : 13,
                fontWeight: 900,
                letterSpacing: "0.12em",
                textTransform: "uppercase",
              }}
            >
              {badge}
            </span>
          </div>
        )}

        <div
          style={{
            fontFamily: theme.headingFont,
            fontSize: isVertical ? 32 : 34,
            fontWeight: 900,
            color: theme.textPrimary,
            lineHeight: 1.15,
            letterSpacing: "-0.02em",
          }}
        >
          {title}
        </div>

        {subtitle && (
          <div
            style={{
              fontSize: isVertical ? 20 : 19,
              fontWeight: 600,
              color: theme.textMuted,
              lineHeight: 1.35,
            }}
          >
            {subtitle}
          </div>
        )}

        {bullets.length > 0 && (
          <div style={{ display: "flex", flexWrap: "wrap", gap: 8, marginTop: 4 }}>
            {bullets.map((b, idx) => (
              <span
                key={idx}
                style={{
                  padding: "5px 12px",
                  borderRadius: 999,
                  backgroundColor: `${theme.accentPrimary}1e`,
                  border: `1px solid ${theme.accentPrimary}`,
                  color: theme.textPrimary,
                  fontSize: isVertical ? 16 : 15,
                  fontWeight: 700,
                }}
              >
                {b}
              </span>
            ))}
          </div>
        )}
      </div>

      {semanticObject && (
        <div
          style={{
            ...getCardSurface(theme, theme.accentPrimary),
            padding: isVertical ? 10 : 14,
            display: "flex",
            alignItems: "center",
            justifyContent: "center",
            flexShrink: 0,
          }}
        >
          <SemanticObjectSvg
            kind={semanticObject}
            size={isVertical ? 84 : 112}
            themeName={themeName}
            durationFrames={dur}
          />
        </div>
      )}

      {!isVertical && metric && !semanticObject && (
        <div
          style={{
            ...getCardSurface(theme, theme.accentGold),
            padding: "18px 26px",
            display: "flex",
            flexDirection: "column",
            alignItems: "center",
            justifyContent: "center",
            minWidth: 180,
          }}
        >
          <div style={{ display: "flex", alignItems: "center", gap: 8, color: theme.accentGold }}>
            <TrendingUp size={20} />
            {metricLabel && (
              <span style={{ fontSize: 13, fontWeight: 900, letterSpacing: "0.1em" }}>
                {metricLabel}
              </span>
            )}
          </div>
          <div
            style={{
              fontFamily: theme.monoFont,
              fontSize: 44,
              fontWeight: 950,
              color: theme.textPrimary,
              marginTop: 4,
            }}
          >
            {metric}
          </div>
        </div>
      )}
    </div>
  );
};

export const VideoCornerBadge: React.FC<{
  badge: string;
  themeName?: string;
}> = ({ badge, themeName }) => {
  const frame = useCurrentFrame();
  const { fps, width, height } = useVideoConfig();
  const isVertical = height > width;
  const isTallMobile = height >= width * 1.45; // 9:16 Instagram Reels & YouTube Shorts UI safe zones
  const theme = resolveTheme(themeName);
  const enter = spring({
    frame,
    fps,
    config: { damping: theme.springDamping, stiffness: theme.springStiffness },
  });

  if (!badge) return null;
  return (
    <div
      style={{
        position: "absolute",
        top: isVertical ? 54 : 32,
        left: isVertical ? 36 : 44,
        zIndex: 45,
        opacity: enter,
        transform: `translate3d(0, ${(1 - enter) * -10}px, 0)`,
        display: "inline-flex",
        alignItems: "center",
        gap: 8,
        padding: "8px 18px",
        borderRadius: 999,
        backgroundColor: theme.badgeBg,
        border: `1.5px solid ${theme.accentPrimary}`,
        boxShadow: theme.cardShadow,
        color: theme.accentPrimary,
        fontSize: isVertical ? 16 : 14,
        fontWeight: 900,
        letterSpacing: "0.1em",
        textTransform: "uppercase",
      }}
    >
      <Sparkles size={15} />
      {badge}
    </div>
  );
};
