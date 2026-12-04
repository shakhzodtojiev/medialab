import React from "react";
import { AbsoluteFill, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { RedPushpin } from "../components/Backdrop";
import { SemanticObjectSvg } from "../components/SemanticObjectSvg";
import { getCardSurface, resolveTheme } from "../themes";
import { TimelineScene } from "../types";

export const ConceptScene: React.FC<{
  scene: TimelineScene;
  themeName?: string;
}> = ({ scene, themeName }) => {
  const rawFrame = useCurrentFrame();
  const { fps, width, height } = useVideoConfig();
  const isVertical = height > width;
  const theme = resolveTheme(themeName);
  const v = scene.visual || {};
  const dur = Math.max(1, scene.durationFrames);
  const frame = Math.min(rawFrame, dur);

  const objectKind = String(v.object || "mind");
  const title = String(v.title || v.heading || scene.narration || "");
  const subtitle = v.subtitle ? String(v.subtitle) : "";
  const badge = String(v.badge || objectKind.toUpperCase());
  const bullets: string[] = Array.isArray(v.bullets) ? v.bullets.slice(0, 3).map(String) : [];

  const isPinboard = theme.backdropPattern === "pinboard";
  const isBrandWeave = theme.backdropPattern === "weave";
  const isEditorialWhite = theme.backdropPattern === "chevron";

  const enter = spring({
    frame,
    fps,
    config: { damping: theme.springDamping, stiffness: theme.springStiffness },
  });

  const objSize = isVertical ? 230 : 280;

  return (
    <AbsoluteFill
      style={{
        display: "flex",
        flexDirection: isVertical ? "column" : "row",
        alignItems: "center",
        justifyContent: "center",
        gap: isVertical ? 28 : 56,
        padding: isVertical ? "72px 7%" : "50px 8%",
      }}
    >
      {/* Left/Top Animated Bespoke 2D Semantic Object Card */}
      <div
        style={{
          ...(isPinboard
            ? {
                position: "relative",
                backgroundColor: "#ffffff",
                border: "1.5px solid rgba(17, 17, 19, 0.14)",
                borderRadius: 6,
                padding: isVertical ? "28px 34px 20px" : "34px 40px 26px",
                boxShadow: "0 24px 52px rgba(17, 17, 19, 0.20)",
              }
            : {
                ...getCardSurface(theme, theme.accentPrimary),
                padding: isVertical ? "22px 28px" : "28px 34px",
              }),
          display: "flex",
          flexDirection: "column",
          alignItems: "center",
          justifyContent: "center",
          flexShrink: 0,
          opacity: 0.35 + enter * 0.65,
          transform: `translate3d(0, ${(1 - enter) * 16}px, 0)`,
        }}
      >
        {isPinboard && (
          <RedPushpin
            size={36}
            style={{ position: "absolute", top: -15, left: "50%", transform: "translateX(-50%)" }}
          />
        )}
        <SemanticObjectSvg
          kind={objectKind}
          size={objSize}
          themeName={themeName}
          durationFrames={dur}
        />
      </div>

      {/* Right/Bottom Typography & Semantic Chips */}
      <div
        style={{
          display: "flex",
          flexDirection: "column",
          alignItems: isVertical ? "center" : "flex-start",
          textAlign: isVertical ? "center" : "left",
          maxWidth: isVertical ? "94%" : 720,
          gap: 14,
          opacity: 0.35 + enter * 0.65,
          transform: `translate3d(${isVertical ? 0 : (1 - enter) * 20}px, ${isVertical ? (1 - enter) * 14 : 0}px, 0)`,
        }}
      >
        <div
          style={{
            padding: "6px 18px",
            borderRadius: isBrandWeave || isPinboard ? 3 : 999,
            backgroundColor: isBrandWeave ? theme.accentPrimary : theme.badgeBg,
            border: `2px solid ${theme.accentPrimary}`,
            color: isBrandWeave ? "#ffffff" : theme.accentPrimary,
            fontFamily: theme.monoFont,
            fontSize: isVertical ? 14 : 13,
            fontWeight: 900,
            letterSpacing: "0.12em",
            textTransform: "uppercase",
          }}
        >
          {badge}
        </div>

        <div
          style={{
            fontFamily: theme.headingFont,
            fontStyle: isEditorialWhite ? "italic" : "normal",
            fontSize: isVertical ? 44 : 58,
            fontWeight: 900,
            color: theme.textPrimary,
            lineHeight: 1.06,
            letterSpacing: "-0.03em",
          }}
        >
          {title}
        </div>

        {subtitle && (
          <div
            style={{
              fontFamily: theme.bodyFont,
              fontSize: isVertical ? 22 : 24,
              fontWeight: 500,
              color: theme.textMuted,
              lineHeight: 1.38,
            }}
          >
            {subtitle}
          </div>
        )}

        {bullets.length > 0 && (
          <div
            style={{
              display: "flex",
              flexWrap: "wrap",
              justifyContent: isVertical ? "center" : "flex-start",
              gap: 10,
              marginTop: 6,
            }}
          >
            {bullets.map((b, idx) => {
              const s = spring({
                frame: Math.max(0, frame - 8 - idx * 6),
                fps,
                config: { damping: theme.springDamping, stiffness: theme.springStiffness },
              });
              return (
                <span
                  key={idx}
                  style={{
                    ...getCardSurface(theme, theme.accentPrimary),
                    padding: "8px 16px",
                    fontSize: isVertical ? 16 : 15,
                    fontWeight: 700,
                    color: theme.textPrimary,
                    opacity: 0.35 + s * 0.65,
                    transform: `scale(${0.92 + s * 0.08})`,
                  }}
                >
                  {b}
                </span>
              );
            })}
          </div>
        )}
      </div>
    </AbsoluteFill>
  );
};
