import React from "react";
import { AbsoluteFill } from "remotion";
import { BrainCircuit, Compass, Search, Sparkles } from "lucide-react";
import { resolveTheme } from "../themes";
import { TimelineData } from "../types";

export const ViralThumbnail: React.FC<{ timeline?: TimelineData }> = ({ timeline }) => {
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
    firstVis.emblemTitle || (isAlgorithmCover ? "AL-XORAZMIY" : (timeline?.title || headlineTop).toUpperCase().slice(0, 18))
  );
  const emblemMeta = String(
    firstVis.emblemMeta || (isAlgorithmCover ? "780 — BUGUN" : badgeText)
  );

  return (
    <AbsoluteFill
      style={{
        background: theme.bgGradient,
        fontFamily:
          '-apple-system, BlinkMacSystemFont, "SF Pro Display", "Segoe UI", Roboto, Helvetica, Arial, sans-serif',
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
          opacity: 0.14,
          backgroundImage:
            "linear-gradient(to right, rgba(56,189,248,0.28) 2px, transparent 2px), linear-gradient(to bottom, rgba(56,189,248,0.28) 2px, transparent 2px)",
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
            background: "rgba(251, 191, 36, 0.2)",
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
            fontSize: 210,
            fontWeight: 950,
            lineHeight: 0.96,
            letterSpacing: "-0.03em",
            color: "#ffffff",
            textShadow: "0 20px 60px rgba(0,0,0,0.65)",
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
            color: "#e2e8f0",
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
            borderRadius: 120,
            background: "rgba(15, 23, 42, 0.94)",
            border: "8px solid #fbbf24",
            boxShadow: "0 0 120px rgba(251, 191, 36, 0.35)",
            display: "flex",
            flexDirection: "column",
            alignItems: "center",
            justifyContent: "center",
            gap: 24,
            textAlign: "center",
          }}
        >
          <div style={{ fontFamily: "monospace", fontSize: 108, fontWeight: 900, color: "#38bdf8", letterSpacing: "0.08em" }}>
            {emblemTop}
          </div>
          <div style={{ fontSize: 82, fontWeight: 900, color: "#ffffff" }}>{emblemTitle}</div>
          <div style={{ fontSize: 52, fontWeight: 700, color: "#fbbf24" }}>{emblemMeta}</div>
        </div>

        {/* 4 Corner App Nodes */}
        {[
          { Icon: Search, color: "#38bdf8", top: 70, left: 100 },
          { Icon: Compass, color: "#fbbf24", top: 70, right: 100 },
          { Icon: Sparkles, color: "#34d399", bottom: 70, left: 100 },
          { Icon: BrainCircuit, color: "#a78bfa", bottom: 70, right: 100 },
        ].map(({ Icon, color, ...pos }, idx) => (
          <div
            key={idx}
            style={{
              position: "absolute",
              ...pos,
              width: 220,
              height: 220,
              borderRadius: 56,
              background: "rgba(15, 23, 42, 0.96)",
              border: `6px solid ${color}`,
              boxShadow: `0 0 60px ${color}55`,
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
