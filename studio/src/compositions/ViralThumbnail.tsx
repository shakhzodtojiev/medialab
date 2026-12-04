import React from "react";
import { AbsoluteFill, useVideoConfig } from "remotion";
import { BrainCircuit, Compass, Search, Sparkles } from "lucide-react";
import { resolveTheme } from "../themes";
import { TimelineData } from "../types";

export const ViralThumbnail: React.FC<{ timeline?: TimelineData }> = ({ timeline }) => {
  const { width, height } = useVideoConfig();
  const isStacked = height >= width * 0.92; // Vertical 9:16, 4:5 Feed, and 1:1 Square covers
  const isCompact = isStacked && height < 1500;
  const k = isStacked ? Math.min(width / 1080, height / (isCompact ? 1350 : 1920)) : Math.min(width / 3840, height / 2160);
  const theme = resolveTheme(timeline?.theme);
  const firstVis = timeline?.scenes?.[0]?.visual || {};
  const isAlgorithmCover = !timeline || timeline.name.includes("algoritm");
  const badgeText = String(
    firstVis.badge || (isAlgorithmCover ? "1200 YILLIK SIR" : (timeline?.theme || "MEDIALAB").toUpperCase())
  );
  const rawTitle = String(
    firstVis.title || firstVis.heading || (isAlgorithmCover ? "ALGORITM SIRI!" : timeline?.title || "MEDIALAB")
  );
  const titleWords = rawTitle.trim().split(/\s+/);
  const titleTop = titleWords.length > 1 ? titleWords.slice(0, -1).join(" ") : rawTitle;
  const titleHighlight = titleWords.length > 1 ? titleWords[titleWords.length - 1] : "";
  const headlineTop = isAlgorithmCover && !firstVis.title ? "ALGORITM" : titleTop.toUpperCase();
  const headlineAccent = isAlgorithmCover && !firstVis.title ? "SIRI!" : titleHighlight.toUpperCase();
  const subText =
    isAlgorithmCover && !firstVis.subtitle
      ? "Xorazmdan Sun'iy Intellektgacha"
      : firstVis.subtitle || timeline?.title || "";
  const emblemTop = String(
    firstVis.emblemTop || (isAlgorithmCover ? "010110" : `${timeline?.scenes?.length || 1} SAHNA`)
  );
  const emblemTitle = String(
    firstVis.emblemTitle || (isAlgorithmCover ? "AL-XORAZMIY" : (timeline?.title || headlineTop).toUpperCase().slice(0, 30))
  );
  const emblemMeta = String(
    firstVis.emblemMeta || (isAlgorithmCover ? "780 — BUGUN" : badgeText)
  );

  if (isStacked) {
    const emblemBox = Math.round((isCompact ? 420 : 620) * Math.max(0.76, k));
    const cardBox = Math.round((isCompact ? 260 : 370) * Math.max(0.76, k));
    const nodeBox = Math.round((isCompact ? 82 : 114) * Math.max(0.76, k));
    return (
      <AbsoluteFill
        style={{
          background: theme.bgGradient,
          fontFamily: theme.bodyFont,
          overflow: "hidden",
          padding: `${Math.round(height * 0.075)}px ${Math.round(width * 0.08)}px`,
          display: "flex",
          flexDirection: "column",
          alignItems: "center",
          justifyContent: "center",
          gap: isCompact ? 34 : 74,
          textAlign: "center",
        }}
      >
        <div
          style={{
            position: "absolute",
            inset: 0,
            opacity: theme.isLight ? 0.32 : 0.14,
            backgroundImage: `linear-gradient(to right, ${theme.gridColor} 1.5px, transparent 1.5px), linear-gradient(to bottom, ${theme.gridColor} 1.5px, transparent 1.5px)`,
            backgroundSize: "72px 72px",
          }}
        />
        <div
          style={{
            position: "absolute",
            left: -120,
            top: -120,
            width: 680,
            height: 680,
            borderRadius: "50%",
            background: `radial-gradient(circle, ${theme.orbSecondary} 0%, transparent 70%)`,
          }}
        />
        <div
          style={{
            position: "absolute",
            right: -120,
            bottom: -140,
            width: 720,
            height: 720,
            borderRadius: "50%",
            background: `radial-gradient(circle, ${theme.orbPrimary} 0%, transparent 70%)`,
          }}
        />

        <div style={{ zIndex: 10, display: "flex", flexDirection: "column", alignItems: "center", gap: isCompact ? 16 : 24 }}>
          <div
            style={{
              padding: "10px 26px",
              borderRadius: 999,
              background: theme.badgeBg,
              border: `3px solid ${theme.accentGold}`,
              color: theme.accentGold,
              fontSize: isCompact ? 24 : 28,
              fontWeight: 900,
              letterSpacing: "0.12em",
            }}
          >
            {badgeText}
          </div>
          <div
            style={{
              fontFamily: theme.headingFont,
              fontSize: isCompact ? 78 : 98,
              fontWeight: 950,
              lineHeight: 0.96,
              letterSpacing: "-0.03em",
              color: theme.textPrimary,
              textShadow: theme.isLight ? "none" : "0 12px 36px rgba(0,0,0,0.65)",
            }}
          >
            {headlineTop}
            {headlineAccent && (
              <>
                <br />
                <span style={{ color: theme.accentPrimary }}>{headlineAccent}</span>
              </>
            )}
          </div>
          <div
            style={{
              fontSize: isCompact ? 28 : 34,
              fontWeight: 700,
              color: theme.textMuted,
              lineHeight: 1.25,
              maxWidth: "90%",
            }}
          >
            {subText}
          </div>
        </div>

        <div
          style={{
            zIndex: 10,
            position: "relative",
            width: emblemBox,
            height: emblemBox,
            display: "flex",
            alignItems: "center",
            justifyContent: "center",
          }}
        >
          {[emblemBox * 0.96, emblemBox * 0.74, emblemBox * 0.52].map((size, i) => (
            <div
              key={size}
              style={{
                position: "absolute",
                width: size,
                height: size,
                borderRadius: "50%",
                border: `3px solid ${i === 1 ? "#fbbf24" : "#38bdf8"}`,
                opacity: 0.45 - i * 0.08,
              }}
            />
          ))}
          <div
            style={{
              width: cardBox,
              height: cardBox,
              borderRadius: Math.max(36, theme.cardRadius * 2),
              background: theme.cardBg,
              border: `4px solid ${theme.accentGold}`,
              boxShadow: theme.cardShadow,
              display: "flex",
              flexDirection: "column",
              alignItems: "center",
              justifyContent: "center",
              gap: 10,
              textAlign: "center",
            }}
          >
            <div style={{ fontFamily: theme.monoFont, fontSize: isCompact ? 40 : 48, fontWeight: 900, color: theme.accentPrimary, letterSpacing: "0.08em" }}>
              {emblemTop}
            </div>
            <div style={{ fontSize: emblemTitle.length > 20 ? 22 : 28, fontWeight: 900, color: theme.textPrimary, padding: "0 14px", lineHeight: 1.1 }}>
              {emblemTitle}
            </div>
            <div style={{ fontSize: 20, fontWeight: 700, color: theme.accentGold }}>{emblemMeta}</div>
          </div>

          {[
            { Icon: Search, color: theme.accentPrimary, top: 18, left: 26 },
            { Icon: Compass, color: theme.accentGold, top: 18, right: 26 },
            { Icon: Sparkles, color: theme.accentSuccess, bottom: 18, left: 26 },
            { Icon: BrainCircuit, color: theme.accentSecondary, bottom: 18, right: 26 },
          ].map(({ Icon, color, ...pos }, idx) => (
            <div
              key={idx}
              style={{
                position: "absolute",
                ...pos,
                width: nodeBox,
                height: nodeBox,
                borderRadius: 24,
                background: theme.cardBg,
                border: `3px solid ${color}`,
                boxShadow: theme.isLight ? theme.cardShadow : `0 0 28px ${color}55`,
                display: "flex",
                alignItems: "center",
                justifyContent: "center",
              }}
            >
              <Icon size={Math.round(nodeBox * 0.48)} color={color} />
            </div>
          ))}
        </div>
      </AbsoluteFill>
    );
  }

  return (
    <AbsoluteFill
      style={{
        background: theme.bgGradient,
        fontFamily: theme.bodyFont,
        overflow: "hidden",
        padding: "160px 180px",
        display: "flex",
        flexDirection: "row",
        alignItems: "center",
        justifyContent: "space-between",
      }}
    >
      {/* Subtle Binary & Grid Overlay */}
      <div
        style={{
          position: "absolute",
          inset: 0,
          opacity: theme.isLight ? 0.32 : 0.14,
          backgroundImage: `linear-gradient(to right, ${theme.gridColor} 2px, transparent 2px), linear-gradient(to bottom, ${theme.gridColor} 2px, transparent 2px)`,
          backgroundSize: "140px 140px",
        }}
      />

      {/* Glowing Corner Accents */}
      <div
        style={{
          position: "absolute",
          left: -180,
          top: -180,
          width: 1100,
          height: 1100,
          borderRadius: "50%",
          background: `radial-gradient(circle, ${theme.orbSecondary} 0%, transparent 70%)`,
        }}
      />
      <div
        style={{
          position: "absolute",
          right: -120,
          bottom: -160,
          width: 1300,
          height: 1300,
          borderRadius: "50%",
          background: `radial-gradient(circle, ${theme.orbPrimary} 0%, transparent 70%)`,
        }}
      />

      {/* Left Hook Headline Stack */}
      <div style={{ zIndex: 10, maxWidth: "56%", display: "flex", flexDirection: "column", gap: 46 }}>
        <div
          style={{
            alignSelf: "flex-start",
            padding: "22px 54px",
            borderRadius: 999,
            background: theme.badgeBg,
            border: `5px solid ${theme.accentGold}`,
            color: theme.accentGold,
            fontSize: 56,
            fontWeight: 900,
            letterSpacing: "0.12em",
          }}
        >
          {badgeText}
        </div>

        <div
          style={{
            fontFamily: theme.headingFont,
            fontSize: 210,
            fontWeight: 950,
            lineHeight: 0.96,
            letterSpacing: "-0.03em",
            color: theme.textPrimary,
            textShadow: theme.isLight ? "none" : "0 20px 60px rgba(0,0,0,0.65)",
          }}
        >
          {headlineTop}
          {headlineAccent && (
            <>
              <br />
              <span style={{ color: theme.accentPrimary }}>{headlineAccent}</span>
            </>
          )}
        </div>

        <div
          style={{
            fontSize: 74,
            fontWeight: 700,
            color: theme.textMuted,
            lineHeight: 1.25,
          }}
        >
          {subText}
        </div>
      </div>

      {/* Right Visual Emblem: Pure 2D Vector Astrolabe Rings + Modern AI Nodes */}
      <div
        style={{
          zIndex: 10,
          position: "relative",
          width: 1350,
          height: 1350,
          display: "flex",
          alignItems: "center",
          justifyContent: "center",
        }}
      >
        {[1280, 980, 680].map((size, i) => (
          <div
            key={size}
            style={{
              position: "absolute",
              width: size,
              height: size,
              borderRadius: "50%",
              border: `6px solid ${i === 1 ? "#fbbf24" : "#38bdf8"}`,
              opacity: 0.45 - i * 0.08,
            }}
          />
        ))}

        {/* Center Glowing Card */}
        <div
          style={{
            width: 720,
            height: 720,
            borderRadius: Math.max(80, theme.cardRadius * 4),
            background: theme.cardBg,
            border: `8px solid ${theme.accentGold}`,
            boxShadow: theme.cardShadow,
            display: "flex",
            flexDirection: "column",
            alignItems: "center",
            justifyContent: "center",
            gap: 24,
            textAlign: "center",
          }}
        >
          <div style={{ fontFamily: theme.monoFont, fontSize: 108, fontWeight: 900, color: theme.accentPrimary, letterSpacing: "0.08em" }}>
            {emblemTop}
          </div>
          <div style={{ fontSize: emblemTitle.length > 20 ? 52 : emblemTitle.length > 13 ? 60 : 82, fontWeight: 900, color: theme.textPrimary, padding: "0 28px", lineHeight: 1.1 }}>{emblemTitle}</div>
          <div style={{ fontSize: 52, fontWeight: 700, color: theme.accentGold }}>{emblemMeta}</div>
        </div>

        {/* 4 Corner App Nodes */}
        {[
          { Icon: Search, color: theme.accentPrimary, top: 70, left: 100 },
          { Icon: Compass, color: theme.accentGold, top: 70, right: 100 },
          { Icon: Sparkles, color: theme.accentSuccess, bottom: 70, left: 100 },
          { Icon: BrainCircuit, color: theme.accentSecondary, bottom: 70, right: 100 },
        ].map(({ Icon, color, ...pos }, idx) => (
          <div
            key={idx}
            style={{
              position: "absolute",
              ...pos,
              width: 220,
              height: 220,
              borderRadius: 56,
              background: theme.cardBg,
              border: `6px solid ${color}`,
              boxShadow: theme.isLight ? theme.cardShadow : `0 0 60px ${color}55`,
              display: "flex",
              alignItems: "center",
              justifyContent: "center",
            }}
          >
            <Icon size={108} color={color} />
          </div>
        ))}
      </div>
    </AbsoluteFill>
  );
};
