import React from "react";
import { AbsoluteFill, Easing, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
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
import { RedPushpin } from "../components/Backdrop";
import { getCardSurface, resolveTheme } from "../themes";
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

  const titleEnter = spring({ frame, fps, config: { damping: theme.springDamping, stiffness: theme.springStiffness } });
  const isEditorialWhite = theme.backdropPattern === "chevron";
  const isBrandWeave = theme.backdropPattern === "weave";
  const isPinboard = theme.backdropPattern === "pinboard";

  if (isPinboard) {
    const rawTitle = String(v.title || scene.narration || "");
    const words = rawTitle.trim().split(/\s+/);
    const splitAt = words.length > 2 ? Math.ceil(words.length / 2) : 1;
    const leadPhrase = v.lead || (words.length > 1 ? words.slice(0, splitAt).join(" ") : "");
    const heroWord = v.hero_word || (words.length > 1 ? words.slice(splitAt).join(" ") : rawTitle);
    const blurSettle = interpolate(titleEnter, [0, 1], [5, 0], {
      extrapolateLeft: "clamp",
      extrapolateRight: "clamp",
    });
    return (
      <AbsoluteFill
        style={{
          display: "flex",
          flexDirection: "column",
          alignItems: "center",
          justifyContent: "center",
          gap: isVertical ? 22 : 24,
          padding: isVertical ? "82px 8%" : "58px 10%",
          textAlign: "center",
        }}
      >
        {v.badge && (
          <div
            style={{
              display: "inline-flex",
              alignItems: "center",
              gap: 8,
              padding: "6px 18px",
              backgroundColor: "#6e7175",
              color: "#ffffff",
              fontSize: isVertical ? 14 : 13,
              fontWeight: 800,
              letterSpacing: "0.1em",
              textTransform: "uppercase",
              boxShadow: "0 10px 22px rgba(17, 17, 19, 0.22)",
              opacity: titleEnter,
            }}
          >
            <span
              style={{
                width: 8,
                height: 8,
                borderRadius: "50%",
                backgroundColor: theme.accentPrimary,
                display: "inline-block",
              }}
            />
            {v.badge}
          </div>
        )}

        <div
          style={{
            display: "flex",
            flexDirection: "column",
            alignItems: "center",
            gap: 2,
            maxWidth: isVertical ? "94%" : 1120,
            opacity: 0.35 + titleEnter * 0.65,
            transform: `translate3d(0, ${(1 - titleEnter) * 16}px, 0)`,
            filter: blurSettle > 0.2 ? `blur(${blurSettle.toFixed(2)}px)` : undefined,
          }}
        >
          {leadPhrase && (
            <div
              style={{
                fontFamily: theme.headingFont,
                fontSize: isVertical ? 40 : 48,
                fontWeight: 500,
                letterSpacing: "-0.04em",
                color: theme.textPrimary,
                lineHeight: 1.05,
              }}
            >
              {leadPhrase}
            </div>
          )}
          <div
            style={{
              fontFamily: theme.headingFont,
              fontSize: isVertical ? 68 : 88,
              fontWeight: 900,
              letterSpacing: "-0.05em",
              color: theme.accentPrimary,
              lineHeight: 0.98,
            }}
          >
            {heroWord}
          </div>
          {v.subtitle && (
            <div
              style={{
                marginTop: 14,
                fontFamily: theme.bodyFont,
                fontSize: isVertical ? 22 : 24,
                fontWeight: 500,
                letterSpacing: "-0.02em",
                color: theme.textMuted,
                lineHeight: 1.35,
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
              gap: isVertical ? 14 : 20,
              marginTop: 12,
            }}
          >
            {metrics.map((m, idx) => {
              const s = spring({
                frame: Math.max(0, frame - 8 - idx * 6),
                fps,
                config: { damping: theme.springDamping, stiffness: theme.springStiffness },
              });
              return (
                <div
                  key={idx}
                  style={{
                    position: "relative",
                    backgroundColor: "#6e7175",
                    borderRadius: 4,
                    padding: isVertical ? "22px 24px 16px" : "24px 30px 18px",
                    minWidth: isVertical ? 145 : 180,
                    textAlign: "center",
                    boxShadow: "0 18px 34px rgba(17, 17, 19, 0.24)",
                    opacity: 0.35 + s * 0.65,
                    transform: `translate3d(0, ${(1 - s) * 14}px, 0) scale(${0.92 + s * 0.08})`,
                  }}
                >
                  <RedPushpin
                    size={26}
                    style={{ position: "absolute", top: -11, left: "50%", transform: "translateX(-50%)" }}
                  />
                  <div
                    style={{
                      fontFamily: theme.headingFont,
                      fontSize: isVertical ? 30 : 34,
                      fontWeight: 900,
                      letterSpacing: "-0.03em",
                      color: "#ffffff",
                    }}
                  >
                    {m.value}
                  </div>
                  <div
                    style={{
                      height: 3,
                      width: "75%",
                      backgroundColor: "#18181b",
                      margin: "6px auto 6px",
                    }}
                  />
                  <div
                    style={{
                      fontFamily: theme.monoFont,
                      fontSize: 11,
                      fontWeight: 800,
                      color: "#f4f4f5",
                      letterSpacing: "0.08em",
                    }}
                  >
                    {m.label}
                  </div>
                </div>
              );
            })}
          </div>
        )}
      </AbsoluteFill>
    );
  }

  if (isBrandWeave) {
    const rawTitle = String(v.title || scene.narration || "");
    const words = rawTitle.trim().split(/\s+/);
    const splitAt = words.length > 2 ? Math.ceil(words.length / 2) : 1;
    const leadPhrase = v.lead || (words.length > 1 ? words.slice(0, splitAt).join(" ") : "");
    const heroWord = v.hero_word || (words.length > 1 ? words.slice(splitAt).join(" ") : rawTitle);
    const hlSlide = interpolate(titleEnter, [0, 1], [18, 0], {
      extrapolateLeft: "clamp",
      extrapolateRight: "clamp",
    });
    return (
      <AbsoluteFill
        style={{
          display: "flex",
          flexDirection: "column",
          alignItems: "center",
          justifyContent: "center",
          gap: isVertical ? 22 : 24,
          padding: isVertical ? "80px 8%" : "60px 10%",
          textAlign: "center",
        }}
      >
        {v.badge && (
          <div
            style={{
              padding: "5px 14px",
              backgroundColor: theme.accentPrimary,
              color: "#ffffff",
              fontSize: isVertical ? 16 : 14,
              fontWeight: 900,
              letterSpacing: "0.08em",
              textTransform: "uppercase",
              opacity: titleEnter,
            }}
          >
            {v.badge}
          </div>
        )}

        <div
          style={{
            display: "flex",
            flexDirection: "column",
            alignItems: "center",
            gap: 10,
            maxWidth: isVertical ? "94%" : 1140,
            opacity: 0.3 + titleEnter * 0.7,
            transform: `translate3d(0, ${hlSlide}px, 0)`,
          }}
        >
          {leadPhrase && (
            <div
              style={{
                fontFamily: theme.headingFont,
                fontSize: isVertical ? 36 : 42,
                fontWeight: 600,
                letterSpacing: "-0.04em",
                color: theme.textPrimary,
                lineHeight: 1.05,
              }}
            >
              {leadPhrase}
            </div>
          )}

          <div
            style={{
              display: "inline-block",
              padding: isVertical ? "8px 20px" : "8px 26px",
              backgroundColor: theme.accentPrimary,
              color: "#ffffff",
              fontFamily: theme.headingFont,
              fontSize: isVertical ? 64 : 84,
              fontWeight: 900,
              letterSpacing: "-0.05em",
              lineHeight: 1.0,
              boxShadow: "0 14px 40px rgba(234, 88, 12, 0.35)",
            }}
          >
            {heroWord}
          </div>

          {v.subtitle && (
            <div
              style={{
                marginTop: 10,
                fontFamily: theme.bodyFont,
                fontSize: isVertical ? 23 : 25,
                fontWeight: 600,
                letterSpacing: "-0.03em",
                color: theme.textMuted,
                lineHeight: 1.28,
                maxWidth: "82%",
              }}
            >
              {v.subtitle}
            </div>
          )}
        </div>

        {metrics.length > 0 && (
          <div style={{ display: "flex", flexWrap: "wrap", justifyContent: "center", gap: 16, marginTop: 12 }}>
            {metrics.map((m, idx) => {
              const s = spring({
                frame: Math.max(0, frame - 6 - idx * 7),
                fps,
                config: { damping: theme.springDamping, stiffness: theme.springStiffness },
              });
              return (
                <div
                  key={idx}
                  style={{
                    ...getCardSurface(theme),
                    padding: "14px 22px",
                    textAlign: "left",
                    opacity: 0.35 + s * 0.65,
                    transform: `translate3d(0, ${(1 - s) * 14}px, 0)`,
                  }}
                >
                  <div
                    style={{
                      fontFamily: theme.headingFont,
                      fontSize: 28,
                      fontWeight: 900,
                      letterSpacing: "-0.04em",
                      color: theme.textPrimary,
                      textShadow: "0 0 24px rgba(255,255,255,0.32)",
                    }}
                  >
                    {m.value}
                  </div>
                  <div style={{ fontFamily: theme.monoFont, fontSize: 11, fontWeight: 700, color: theme.accentPrimary, marginTop: 4, letterSpacing: "0.08em" }}>
                    {m.label}
                  </div>
                </div>
              );
            })}
          </div>
        )}
      </AbsoluteFill>
    );
  }

  if (isEditorialWhite) {
    const rawTitle = String(v.title || scene.narration || "");
    const words = rawTitle.trim().split(/\s+/);
    const splitAt = words.length > 2 ? Math.ceil(words.length / 2) : 1;
    const leadPhrase = v.lead || (words.length > 1 ? words.slice(0, splitAt).join(" ") : "");
    const heroWord = v.hero_word || (words.length > 1 ? words.slice(splitAt).join(" ") : rawTitle);
    const arrowLen = 220;
    const arrowDash = interpolate(Math.min(1, frame / Math.max(1, dur * 0.55)), [0.15, 0.85], [arrowLen, 0], {
      extrapolateLeft: "clamp",
      extrapolateRight: "clamp",
      easing: Easing.inOut(Easing.cubic),
    });
    const blurPx = interpolate(titleEnter, [0, 1], [6, 0], {
      extrapolateLeft: "clamp",
      extrapolateRight: "clamp",
    });

    return (
      <AbsoluteFill
        style={{
          display: "flex",
          flexDirection: "column",
          alignItems: "center",
          justifyContent: "center",
          gap: isVertical ? 20 : 24,
          padding: isVertical ? "70px 8%" : "44px 8%",
          textAlign: "center",
        }}
      >
        {v.badge && (
          <div
            style={{
              padding: "7px 22px",
              borderRadius: 999,
              backgroundColor: theme.badgeBg,
              border: `1px solid ${theme.cardBorder}`,
              boxShadow: "0 10px 26px rgba(0,0,0,0.10)",
              color: theme.textMuted,
              fontSize: isVertical ? 17 : 15,
              fontWeight: 700,
              fontStyle: "italic",
              letterSpacing: "0.12em",
              textTransform: "uppercase",
              opacity: titleEnter,
            }}
          >
            {v.badge}
          </div>
        )}

        <div
          style={{
            display: "flex",
            flexDirection: "column",
            alignItems: "center",
            maxWidth: isVertical ? "94%" : 1140,
            transform: `translate3d(0, ${(1 - titleEnter) * 20}px, 0)`,
            filter: `blur(${blurPx}px)`,
            opacity: 0.25 + titleEnter * 0.75,
          }}
        >
          {leadPhrase && (
            <div
              style={{
                fontFamily: theme.headingFont,
                fontStyle: "italic",
                fontWeight: 500,
                fontSize: isVertical ? 40 : 48,
                color: theme.textPrimary,
                lineHeight: 1.15,
              }}
            >
              {leadPhrase}
            </div>
          )}

          {v.show_arrow !== false && (
            <svg
              width={isVertical ? 96 : 110}
              height={isVertical ? 82 : 92}
              viewBox="0 0 110 92"
              style={{ margin: "6px 0 -4px" }}
            >
              <path
                d="M 52 6 C 72 24, 70 50, 44 48 C 28 46, 32 26, 50 28 C 70 30, 74 60, 46 82 M 38 71 L 45 84 L 60 79"
                fill="none"
                stroke={theme.textPrimary}
                strokeWidth="3.2"
                strokeLinecap="round"
                strokeLinejoin="round"
                strokeDasharray={arrowLen}
                strokeDashoffset={arrowDash}
              />
            </svg>
          )}

          <div
            style={{
              fontFamily: theme.headingFont,
              fontStyle: "italic",
              fontWeight: 900,
              fontSize: isVertical ? 76 : 96,
              color: theme.textMuted,
              lineHeight: 1.02,
              letterSpacing: "-0.03em",
              textShadow: "0 12px 28px rgba(0, 0, 0, 0.10)",
            }}
          >
            {heroWord}
          </div>

          {v.subtitle && (
            <div
              style={{
                marginTop: 16,
                fontFamily: theme.bodyFont,
                fontStyle: "italic",
                fontSize: isVertical ? 26 : 28,
                fontWeight: 500,
                color: theme.textPrimary,
                lineHeight: 1.38,
                maxWidth: "85%",
              }}
            >
              {v.subtitle}
            </div>
          )}
        </div>

        {metrics.length > 0 && (
          <div style={{ display: "flex", flexWrap: "wrap", justifyContent: "center", gap: 18, marginTop: 10 }}>
            {metrics.map((m, idx) => {
              const s = spring({
                frame: Math.max(0, frame - 8 - idx * 8),
                fps,
                config: { damping: theme.springDamping, stiffness: theme.springStiffness },
              });
              return (
                <div
                  key={idx}
                  style={{
                    ...getCardSurface(theme),
                    padding: "16px 28px",
                    textAlign: "center",
                    opacity: 0.35 + s * 0.65,
                    transform: `scale(${0.92 + s * 0.08})`,
                  }}
                >
                  <div style={{ fontFamily: theme.headingFont, fontStyle: "italic", fontSize: 28, fontWeight: 900, color: theme.textPrimary }}>
                    {m.value}
                  </div>
                  <div style={{ fontSize: 13, fontWeight: 700, color: theme.textMuted, marginTop: 3, letterSpacing: "0.08em" }}>
                    {m.label}
                  </div>
                </div>
              );
            })}
          </div>
        )}
      </AbsoluteFill>
    );
  }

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
            backgroundColor: theme.badgeBg,
            border: `3px solid ${theme.accentGold}`,
            display: "flex",
            alignItems: "center",
            justifyContent: "center",
            boxShadow: theme.cardShadow,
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
            fontFamily: theme.headingFont,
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
              config: { damping: theme.springDamping, stiffness: theme.springStiffness },
            });
            return (
              <div
                key={idx}
                style={{
                  ...getCardSurface(theme, idx % 2 === 0 ? theme.accentPrimary : theme.accentGold),
                  padding: "14px 24px",
                  textAlign: "center",
                  opacity: 0.4 + s * 0.6,
                  transform: `scale(${0.92 + s * 0.08})`,
                }}
              >
                <div style={{ fontFamily: theme.monoFont, fontSize: 28, fontWeight: 950, color: theme.textPrimary }}>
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
              config: { damping: theme.springDamping, stiffness: theme.springStiffness },
            });
            const col = [theme.accentPrimary, theme.accentGold, theme.accentSuccess, theme.accentSecondary][idx % 4];
            return (
              <div
                key={idx}
                style={{
                  ...getCardSurface(theme, col),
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
                  style={{ fontFamily: theme.monoFont, fontSize: isVertical ? 36 : 44, fontWeight: 950, color: col }}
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
            ...getCardSurface(theme, theme.accentPrimary),
            width: "100%",
            maxWidth: 1320,
            padding: isVertical ? "22px 24px" : "28px 36px",
          }}
        >
          <AnimatedBarChart
            bars={bars}
            progress={p}
            palette={[theme.accentPrimary, theme.accentGold, theme.accentSuccess, theme.accentSecondary]}
            themeName={themeName}
          />
        </div>
      )}

      {v.insight && (
        <div
          style={{
            ...getCardSurface(theme, theme.accentGold),
            borderRadius: 999,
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
        themeName={themeName}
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
            config: { damping: theme.springDamping, stiffness: theme.springStiffness },
          });
          return (
            <div
              key={idx}
              style={{
                ...getCardSurface(theme, col),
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
              <div style={{ fontFamily: theme.headingFont, fontSize: isVertical ? 24 : 28, fontWeight: 900, color: theme.textPrimary }}>
                {item.title}
              </div>
              <div style={{ fontSize: isVertical ? 15 : 17, color: theme.textMuted, lineHeight: 1.4 }}>
                {item.desc}
              </div>
              {item.metric && (
                <div style={{ fontFamily: theme.monoFont, fontSize: 18, fontWeight: 900, color: col, marginTop: 4 }}>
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
