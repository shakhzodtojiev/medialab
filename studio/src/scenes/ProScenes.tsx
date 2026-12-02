import React from "react";
import { AbsoluteFill, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { Cpu, Layers, Sparkles, TrendingUp } from "lucide-react";
import {
  AnimatedBarChart,
  AnimatedCounter,
  BarDatum,
  CardSurface,
  CodeLineDatum,
  CodeTerminalCard,
  OrbitalEmblem,
  SceneHeader,
  smoothRamp,
} from "../components/MotionPrimitives";
import { resolveTheme } from "../themes";
import { TimelineScene } from "../types";

export interface ProSceneProps {
  scene: TimelineScene;
  themeName?: string;
}

/* -------------------------------------------------------------------------- */
/* TITLE ORBITAL: Clean Data-Driven Centered Hero Title + Metrics             */
/* -------------------------------------------------------------------------- */
export const TitleOrbitalScene: React.FC<ProSceneProps> = ({ scene, themeName }) => {
  const rawFrame = useCurrentFrame();
  const { fps, width, height } = useVideoConfig();
  const isVertical = height > width;
  const theme = resolveTheme(themeName);
  const v = scene.visual || {};
  const dur = Math.max(1, scene.durationFrames);
  const frame = Math.min(rawFrame, dur);
  const metrics: Array<{ label: string; value: string }> = v.metrics || [];

  const titleEnter = spring({ frame, fps, config: { damping: 20, stiffness: 110 } });

  return (
    <AbsoluteFill
      style={{
        display: "flex",
        flexDirection: "column",
        alignItems: "center",
        justifyContent: "center",
        gap: isVertical ? 28 : 34,
        padding: isVertical ? "60px 6%" : "40px 6%",
      }}
    >
      <OrbitalEmblem
        size={isVertical ? 240 : 280}
        primaryColor={theme.accentPrimary}
        secondaryColor={theme.accentSecondary}
      >
        <div
          style={{
            width: isVertical ? 118 : 132,
            height: isVertical ? 118 : 132,
            borderRadius: "50%",
            backgroundColor: theme.cardBg,
            border: `3px solid ${theme.accentGold}`,
            display: "flex",
            alignItems: "center",
            justifyContent: "center",
            boxShadow: `0 0 40px ${theme.accentPrimary}44`,
          }}
        >
          <Sparkles size={isVertical ? 54 : 62} color={theme.accentGold} />
        </div>
      </OrbitalEmblem>

      <div
        style={{
          display: "flex",
          flexDirection: "column",
          alignItems: "center",
          textAlign: "center",
          maxWidth: isVertical ? "94%" : 1120,
          opacity: 0.45 + titleEnter * 0.55,
          transform: `translate3d(0, ${(1 - titleEnter) * 16}px, 0)`,
        }}
      >
        {v.badge && (
          <div
            style={{
              padding: "8px 26px",
              borderRadius: 999,
              border: `2px solid ${theme.accentGold}`,
              backgroundColor: `${theme.accentGold}1a`,
              color: theme.accentGold,
              fontSize: isVertical ? 20 : 18,
              fontWeight: 900,
              letterSpacing: "0.14em",
              textTransform: "uppercase",
              marginBottom: 16,
            }}
          >
            {v.badge}
          </div>
        )}
        <div
          style={{
            fontSize: isVertical ? 54 : 68,
            fontWeight: 950,
            color: theme.textPrimary,
            lineHeight: 1.08,
            letterSpacing: "-0.025em",
          }}
        >
          {v.title || scene.narration}
        </div>
        {v.subtitle && (
          <div
            style={{
              marginTop: 18,
              fontSize: isVertical ? 26 : 28,
              fontWeight: 600,
              color: theme.textMuted,
              lineHeight: 1.38,
              maxWidth: "85%",
            }}
          >
            {v.subtitle}
          </div>
        )}
      </div>

      {metrics.length > 0 && (
        <div
          style={{
            display: "flex",
            flexWrap: "wrap",
            justifyContent: "center",
            gap: 16,
            marginTop: 4,
          }}
        >
          {metrics.map((m, idx) => {
            const s = spring({
              frame: Math.max(0, frame - 8 - idx * 8),
              fps,
              config: { damping: 20, stiffness: 115 },
            });
            return (
              <div
                key={idx}
                style={{
                  ...CardSurface,
                  borderRadius: 18,
                  border: `2px solid ${idx % 2 === 0 ? theme.accentPrimary : theme.accentGold}`,
                  padding: "14px 24px",
                  textAlign: "center",
                  opacity: 0.4 + s * 0.6,
                  transform: `scale(${0.92 + s * 0.08})`,
                }}
              >
                <div style={{ fontFamily: "monospace", fontSize: 28, fontWeight: 950, color: "#ffffff" }}>
                  {m.value}
                </div>
                <div style={{ fontSize: 13, fontWeight: 800, color: theme.accentPrimary, marginTop: 2 }}>
                  {m.label}
                </div>
              </div>
            );
          })}
        </div>
      )}
    </AbsoluteFill>
  );
};

/* -------------------------------------------------------------------------- */
/* STAT CHART: KPI Counter Cards + Animated Vector Bar Comparison             */
/* -------------------------------------------------------------------------- */
export const StatChartScene: React.FC<ProSceneProps> = ({ scene, themeName }) => {
  const rawFrame = useCurrentFrame();
  const { fps, width, height } = useVideoConfig();
  const isVertical = height > width;
  const theme = resolveTheme(themeName);
  const v = scene.visual || {};
  const dur = Math.max(1, scene.durationFrames);
  const frame = Math.min(rawFrame, dur);
  const p = Math.min(1, frame / dur);

  const metrics: Array<{ label: string; value: number; prefix?: string; suffix?: string; decimals?: number }> =
    v.metrics || [];
  const bars: BarDatum[] = v.bars || [];

  return (
    <AbsoluteFill
      style={{
        display: "flex",
        flexDirection: "column",
        alignItems: "center",
        justifyContent: "center",
        gap: isVertical ? 22 : 28,
        padding: isVertical ? "60px 5%" : "40px 5%",
      }}
    >
      <SceneHeader
        badge={v.badge || "TAHLIL VA KO'RSATKICHLAR"}
        heading={v.heading || "Asosiy statistik ko'rsatkichlar"}
        accent={theme.accentSuccess}
        themeName={themeName}
      />

      {metrics.length > 0 && (
        <div
          style={{
            display: "grid",
            gridTemplateColumns: isVertical ? "1fr 1fr" : `repeat(${Math.min(4, metrics.length)}, 1fr)`,
            gap: 18,
            width: "100%",
            maxWidth: 1320,
          }}
        >
          {metrics.map((m, idx) => {
            const s = spring({
              frame: Math.max(0, frame - idx * 8),
              fps,
              config: { damping: 20, stiffness: 115 },
            });
            const col = [theme.accentPrimary, theme.accentGold, theme.accentSuccess, theme.accentSecondary][idx % 4];
            return (
              <div
                key={idx}
                style={{
                  ...CardSurface,
                  borderRadius: 22,
                  border: `2.5px solid ${col}`,
                  padding: "20px 22px",
                  textAlign: "center",
                  opacity: 0.4 + s * 0.6,
                  transform: `scale(${0.93 + s * 0.07})`,
                }}
              >
                <AnimatedCounter
                  from={0}
                  to={Number(m.value)}
                  progress={p}
                  decimals={m.decimals ?? (Number.isInteger(m.value) ? 0 : 1)}
                  prefix={m.prefix || ""}
                  suffix={m.suffix || ""}
                  style={{ fontFamily: "monospace", fontSize: isVertical ? 36 : 44, fontWeight: 950, color: col }}
                />
                <div style={{ fontSize: 15, fontWeight: 750, color: theme.textMuted, marginTop: 6 }}>
                  {m.label}
                </div>
              </div>
            );
          })}
        </div>
      )}

      {bars.length > 0 && (
        <div
          style={{
            ...CardSurface,
            width: "100%",
            maxWidth: 1320,
            borderRadius: 26,
            border: `2.5px solid ${theme.accentPrimary}`,
            padding: isVertical ? "22px 24px" : "28px 36px",
          }}
        >
          <AnimatedBarChart
            bars={bars}
            progress={p}
            palette={[theme.accentPrimary, theme.accentGold, theme.accentSuccess, theme.accentSecondary]}
          />
        </div>
      )}

      {v.insight && (
        <div
          style={{
            ...CardSurface,
            borderRadius: 999,
            border: `2px solid ${theme.accentGold}`,
            padding: "12px 28px",
            display: "inline-flex",
            alignItems: "center",
            gap: 10,
            color: theme.accentGold,
            fontSize: 17,
            fontWeight: 800,
            opacity: smoothRamp(p, 0.5, 0.72, 0.4, 1),
          }}
        >
          <TrendingUp size={20} />
          <span>{v.insight}</span>
        </div>
      )}
    </AbsoluteFill>
  );
};

/* -------------------------------------------------------------------------- */
/* CODE DEMO: Claude-Code Aesthetic Interactive Terminal & Execution Card     */
/* -------------------------------------------------------------------------- */
export const CodeDemoScene: React.FC<ProSceneProps> = ({ scene, themeName }) => {
  const rawFrame = useCurrentFrame();
  const { height, width } = useVideoConfig();
  const isVertical = height > width;
  const theme = resolveTheme(themeName);
  const v = scene.visual || {};
  const dur = Math.max(1, scene.durationFrames);
  const frame = Math.min(rawFrame, dur);
  const p = Math.min(1, frame / dur);

  const lines: Array<CodeLineDatum | string> = v.lines || [];
  const takeaways: string[] = v.takeaways || [];

  return (
    <AbsoluteFill
      style={{
        display: "flex",
        flexDirection: "column",
        alignItems: "center",
        justifyContent: "center",
        gap: isVertical ? 22 : 28,
        padding: isVertical ? "60px 5%" : "40px 5%",
      }}
    >
      <SceneHeader
        badge={v.badge || "ALGORITM VA KOD"}
        heading={v.heading || "Mantiqiy qadamlar ijrosi"}
        accent={theme.accentPrimary}
        themeName={themeName}
      />

      <CodeTerminalCard
        filename={v.filename || "algorithm.py"}
        lines={lines}
        output={v.output}
        progress={p}
        accent={theme.accentPrimary}
      />

      {takeaways.length > 0 && (
        <div style={{ display: "flex", flexWrap: "wrap", justifyContent: "center", gap: 12 }}>
          {takeaways.map((tk, i) => (
            <span
              key={i}
              style={{
                padding: "9px 20px",
                borderRadius: 999,
                border: `2px solid ${theme.accentSecondary}`,
                backgroundColor: `${theme.accentSecondary}1a`,
                color: theme.textPrimary,
                fontSize: 16,
                fontWeight: 800,
              }}
            >
              {tk}
            </span>
          ))}
        </div>
      )}
    </AbsoluteFill>
  );
};

/* -------------------------------------------------------------------------- */
/* GENERIC GRID: Adaptive 2..4 Card Showcase Grid                             */
/* -------------------------------------------------------------------------- */
export const GenericGridScene: React.FC<ProSceneProps> = ({ scene, themeName }) => {
  const rawFrame = useCurrentFrame();
  const { fps, width, height } = useVideoConfig();
  const isVertical = height > width;
  const theme = resolveTheme(themeName);
  const v = scene.visual || {};
  const items: Array<{ tag?: string; title: string; desc: string; metric?: string }> = v.items || [];
  const dur = Math.max(1, scene.durationFrames);
  const frame = Math.min(rawFrame, dur);

  const palette = [theme.accentPrimary, theme.accentGold, theme.accentSuccess, theme.accentSecondary];
  const cols = isVertical ? 1 : items.length === 3 ? 3 : 2;

  return (
    <AbsoluteFill
      style={{
        display: "flex",
        flexDirection: "column",
        alignItems: "center",
        justifyContent: "center",
        gap: isVertical ? 22 : 32,
        padding: isVertical ? "60px 5%" : "40px 5%",
      }}
    >
      <SceneHeader
        badge={v.badge || "ASOSIY YO'NALISHLAR"}
        heading={v.heading || "Amaliy qo'llanilishi"}
        accent={theme.accentPrimary}
        themeName={themeName}
      />

      <div
        style={{
          display: "grid",
          gridTemplateColumns: isVertical ? "1fr" : `repeat(${cols}, 1fr)`,
          gap: isVertical ? 16 : 24,
          width: "100%",
          maxWidth: 1380,
        }}
      >
        {items.map((item, idx) => {
          const col = palette[idx % palette.length];
          const s = spring({
            frame: Math.max(0, frame - idx * 8),
            fps,
            config: { damping: 20, stiffness: 115 },
          });
          return (
            <div
              key={idx}
              style={{
                ...CardSurface,
                borderRadius: 24,
                border: `2.5px solid ${col}`,
                padding: isVertical ? "18px 22px" : "24px 28px",
                opacity: 0.4 + s * 0.6,
                transform: `scale(${0.93 + s * 0.07})`,
                display: "flex",
                flexDirection: "column",
                justifyContent: "space-between",
                gap: 10,
              }}
            >
              <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
                <span style={{ color: col, fontSize: 13, fontWeight: 900, letterSpacing: "0.1em" }}>
                  {(item.tag || `0${idx + 1}`).toUpperCase()}
                </span>
                {idx % 2 === 0 ? <Layers size={18} color={col} /> : <Cpu size={18} color={col} />}
              </div>
              <div style={{ fontSize: isVertical ? 24 : 28, fontWeight: 900, color: "#ffffff" }}>
                {item.title}
              </div>
              <div style={{ fontSize: isVertical ? 15 : 17, color: theme.textMuted, lineHeight: 1.4 }}>
                {item.desc}
              </div>
              {item.metric && (
                <div style={{ fontFamily: "monospace", fontSize: 18, fontWeight: 900, color: col, marginTop: 4 }}>
                  {item.metric}
                </div>
              )}
            </div>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};
