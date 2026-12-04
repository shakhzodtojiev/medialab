import React from "react";
import { Easing, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { ArrowDown, ArrowRight, MapPin, Terminal } from "lucide-react";
import { getCardSurface, resolveTheme } from "../themes";

export const CardSurface: React.CSSProperties = {
  backgroundColor: "rgba(11, 18, 38, 0.94)",
  boxShadow: "0 20px 50px rgba(0, 0, 0, 0.5)",
  boxSizing: "border-box",
};

export const smoothRamp = (p: number, start: number, end: number, from: number, to: number): number =>
  interpolate(p, [start, end], [from, to], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: Easing.inOut(Easing.cubic),
  });

export const SceneHeader: React.FC<{
  badge?: string;
  heading?: string;
  accent?: string;
  themeName?: string;
}> = ({ badge, heading, accent, themeName }) => {
  const frame = useCurrentFrame();
  const { fps, width, height } = useVideoConfig();
  const isVertical = height > width;
  const theme = resolveTheme(themeName);
  const col = accent || theme.accentPrimary;

  const enter = spring({
    frame,
    fps,
    config: { damping: theme.springDamping, stiffness: theme.springStiffness },
  });
  const lineW = interpolate(enter, [0, 1], [60, isVertical ? 140 : 210]);

  return (
    <div
      style={{
        display: "flex",
        flexDirection: "column",
        alignItems: "center",
        textAlign: "center",
        padding: "0 6%",
        opacity: 0.4 + enter * 0.6,
        transform: `translate3d(0, ${(1 - enter) * 10}px, 0)`,
        flexShrink: 0,
      }}
    >
      {badge && (
        <div
          style={{
            padding: "7px 24px",
            borderRadius: 999,
            border: `2px solid ${col}`,
            backgroundColor: theme.badgeBg,
            color: col,
            fontSize: isVertical ? 20 : 17,
            fontWeight: 850,
            letterSpacing: "0.14em",
            textTransform: "uppercase",
            marginBottom: 10,
          }}
        >
          {badge}
        </div>
      )}
      {heading && (
        <div
          style={{
            fontFamily: theme.headingFont,
            fontSize: isVertical ? 40 : 48,
            fontWeight: 850,
            color: theme.textPrimary,
            lineHeight: 1.12,
            letterSpacing: "-0.02em",
            maxWidth: isVertical ? "94%" : "86%",
          }}
        >
          {heading}
        </div>
      )}
      <div
        style={{
          marginTop: 10,
          height: 4,
          width: lineW,
          borderRadius: 99,
          background: `linear-gradient(90deg, ${col}, ${theme.accentSecondary})`,
        }}
      />
    </div>
  );
};

export const AnimatedCounter: React.FC<{
  from: number;
  to: number;
  progress: number;
  startP?: number;
  endP?: number;
  decimals?: number;
  prefix?: string;
  suffix?: string;
  style?: React.CSSProperties;
}> = ({
  from,
  to,
  progress,
  startP = 0.08,
  endP = 0.72,
  decimals = 0,
  prefix = "",
  suffix = "",
  style,
}) => {
  const safeFrom = Number.isFinite(from) ? from : 0;
  if (!Number.isFinite(to)) {
    return (
      <span style={style}>
        {prefix}
        {String(to)}
        {suffix}
      </span>
    );
  }
  const val = interpolate(progress, [startP, endP], [safeFrom, to], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: Easing.out(Easing.cubic),
  });
  const formatted = decimals > 0 ? val.toFixed(decimals) : Math.round(val).toString();
  return (
    <span style={style}>
      {prefix}
      {formatted}
      {suffix}
    </span>
  );
};

export const AnimatedStrokePath: React.FC<{
  d: string;
  length: number;
  progress: number;
  startP?: number;
  endP?: number;
  stroke?: string;
  guideStroke?: string;
  strokeWidth?: number;
  startNode?: { x: number; y: number; color: string };
  endNode?: { x: number; y: number; color: string };
}> = ({
  d,
  length,
  progress,
  startP = 0.08,
  endP = 0.78,
  stroke = "#fbbf24",
  guideStroke = "rgba(148,163,184,0.22)",
  strokeWidth = 5,
  startNode,
  endNode,
}) => {
  const dashOffset = interpolate(progress, [startP, endP], [length, 0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: Easing.inOut(Easing.cubic),
  });
  return (
    <g>
      <path d={d} fill="none" stroke={guideStroke} strokeWidth={strokeWidth} strokeDasharray="8 8" />
      <path
        d={d}
        fill="none"
        stroke={stroke}
        strokeWidth={strokeWidth}
        strokeDasharray={length}
        strokeDashoffset={dashOffset}
        strokeLinecap="round"
      />
      {startNode && <circle cx={startNode.x} cy={startNode.y} r="7" fill={startNode.color} />}
      {endNode && <circle cx={endNode.x} cy={endNode.y} r="7" fill={endNode.color} />}
    </g>
  );
};

export const OrbitalEmblem: React.FC<{
  size?: number;
  primaryColor?: string;
  secondaryColor?: string;
  children?: React.ReactNode;
}> = ({ size = 340, primaryColor = "#38bdf8", secondaryColor = "#a78bfa", children }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const enter = spring({ frame, fps, config: { damping: 20, stiffness: 110 } });

  return (
    <div
      style={{
        position: "relative",
        width: size,
        height: size,
        display: "flex",
        alignItems: "center",
        justifyContent: "center",
        transform: `scale(${0.88 + enter * 0.12})`,
        flexShrink: 0,
      }}
    >
      <svg
        width={size}
        height={size}
        viewBox="0 0 320 320"
        style={{ position: "absolute", inset: 0 }}
      >
        {[
          { r: 144, col: primaryColor, speed: 0.025, dash: "12 8", op: 0.48 },
          { r: 112, col: secondaryColor, speed: -0.032, dash: "8 6", op: 0.62 },
          { r: 80, col: "#fbbf24", speed: 0.04, dash: "5 5", op: 0.72 },
        ].map((ring, idx) => {
          const angle = frame * ring.speed + idx * 2.1;
          const ox = 160 + ring.r * Math.cos(angle);
          const oy = 160 + ring.r * Math.sin(angle);
          return (
            <g key={ring.r}>
              <circle
                cx="160"
                cy="160"
                r={ring.r}
                fill="none"
                stroke={ring.col}
                strokeWidth="2.2"
                strokeDasharray={ring.dash}
                opacity={ring.op * enter}
              />
              <circle cx={ox} cy={oy} r="6.5" fill={ring.col} opacity={enter} />
            </g>
          );
        })}
      </svg>
      <div style={{ position: "relative", zIndex: 2 }}>{children}</div>
    </div>
  );
};

export interface BarDatum {
  label: string;
  value: number;
  max?: number;
  suffix?: string;
  color?: string;
  note?: string;
}

export const AnimatedBarChart: React.FC<{
  bars: BarDatum[];
  progress: number;
  palette?: string[];
  themeName?: string;
}> = ({ bars, progress, palette = ["#38bdf8", "#fbbf24", "#34d399", "#a78bfa"], themeName }) => {
  const theme = resolveTheme(themeName);
  const maxVal = Math.max(1, ...bars.map((b) => b.max ?? b.value));
  return (
    <div style={{ display: "flex", flexDirection: "column", gap: 18, width: "100%" }}>
      {bars.map((bar, idx) => {
        const col = bar.color || palette[idx % palette.length];
        const ratio = Math.min(1, Math.max(0.05, bar.value / maxVal));
        const fillPct = smoothRamp(progress, 0.1 + idx * 0.08, 0.52 + idx * 0.08, 4, ratio * 100);
        const fade = smoothRamp(progress, 0.06 + idx * 0.07, 0.24 + idx * 0.07, 0.35, 1);

        return (
          <div key={`${bar.label}-${idx}`} style={{ opacity: fade }}>
            <div style={{ display: "flex", justifyContent: "space-between", alignItems: "baseline", marginBottom: 6 }}>
              <div>
                <span style={{ fontSize: 19, fontWeight: 850, color: theme.textPrimary }}>{bar.label}</span>
                {bar.note && (
                  <span style={{ fontSize: 14, color: theme.textMuted, marginLeft: 10 }}>{bar.note}</span>
                )}
              </div>
              <AnimatedCounter
                from={0}
                to={bar.value}
                progress={progress}
                startP={0.1 + idx * 0.08}
                endP={0.55 + idx * 0.08}
                decimals={Number.isInteger(bar.value) ? 0 : 1}
                suffix={bar.suffix || ""}
                style={{ fontFamily: theme.monoFont, fontSize: 22, fontWeight: 950, color: col }}
              />
            </div>
            <div
              style={{
                width: "100%",
                height: 22,
                borderRadius: 999,
                backgroundColor: theme.isLight ? "rgba(226, 232, 240, 0.9)" : "rgba(15, 23, 42, 0.9)",
                border: `1.5px solid ${theme.cardBorder}`,
                overflow: "hidden",
                padding: 3,
                boxSizing: "border-box",
              }}
            >
              <div
                style={{
                  width: `${fillPct}%`,
                  height: "100%",
                  borderRadius: 999,
                  background: `linear-gradient(90deg, ${col}, ${col}cc)`,
                }}
              />
            </div>
          </div>
        );
      })}
    </div>
  );
};

export interface FlowNodeDatum {
  title: string;
  desc: string;
  tag?: string;
}

export const FlowPipelineDiagram: React.FC<{
  nodes: FlowNodeDatum[];
  isVertical: boolean;
  palette?: string[];
  themeName?: string;
}> = ({ nodes, isVertical, palette = ["#a78bfa", "#38bdf8", "#fbbf24", "#34d399"], themeName }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const theme = resolveTheme(themeName);

  return (
    <div
      style={{
        display: "flex",
        flexDirection: isVertical ? "column" : "row",
        alignItems: "center",
        justifyContent: "center",
        gap: isVertical ? 14 : 18,
        width: "100%",
        maxWidth: 1380,
      }}
    >
      {nodes.map((nd, idx) => {
        const col = palette[idx % palette.length];
        const enter = spring({
          frame: Math.max(0, frame - idx * 10),
          fps,
          config: { damping: 20, stiffness: 115 },
        });
        const arrowProg = spring({
          frame: Math.max(0, frame - idx * 10 - 5),
          fps,
          config: { damping: 22, stiffness: 120 },
        });

        return (
          <React.Fragment key={`${nd.title}-${idx}`}>
            <div
              style={{
                ...getCardSurface(theme, col),
                flex: isVertical ? undefined : 1,
                width: isVertical ? "92%" : undefined,
                minWidth: 0,
                padding: isVertical ? "20px 24px" : "26px 24px",
                textAlign: "center",
                opacity: 0.35 + enter * 0.65,
                transform: `scale(${0.92 + enter * 0.08})`,
              }}
            >
              <div
                style={{
                  display: "inline-flex",
                  alignItems: "center",
                  gap: 6,
                  padding: "4px 12px",
                  borderRadius: 999,
                  backgroundColor: `${col}20`,
                  border: `1.5px solid ${col}`,
                  color: col,
                  fontSize: 13,
                  fontWeight: 900,
                  letterSpacing: "0.08em",
                }}
              >
                0{idx + 1} · {(nd.tag || "BOSQICH").toUpperCase()}
              </div>
              <div style={{ fontFamily: theme.headingFont, fontSize: isVertical ? 24 : 26, fontWeight: 900, color: theme.textPrimary, marginTop: 12 }}>
                {nd.title}
              </div>
              <div style={{ fontSize: 16, color: theme.textMuted, marginTop: 8, lineHeight: 1.4 }}>
                {nd.desc}
              </div>
            </div>

            {idx < nodes.length - 1 && (
              <div
                style={{
                  flexShrink: 0,
                  opacity: 0.25 + arrowProg * 0.75,
                  transform: `scale(${0.8 + arrowProg * 0.2})`,
                }}
              >
                {isVertical ? (
                  <ArrowDown size={28} color="#fbbf24" />
                ) : (
                  <ArrowRight size={28} color="#fbbf24" />
                )}
              </div>
            )}
          </React.Fragment>
        );
      })}
    </div>
  );
};

export interface CodeLineDatum {
  code: string;
  highlight?: boolean;
  comment?: string;
}

export const CodeTerminalCard: React.FC<{
  filename?: string;
  lines: Array<CodeLineDatum | string>;
  output?: string;
  progress: number;
  accent?: string;
  themeName?: string;
}> = ({ filename = "algorithm.py", lines, output, progress, accent = "#38bdf8", themeName }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const theme = resolveTheme(themeName);
  const cardEnter = spring({ frame, fps, config: { damping: theme.springDamping, stiffness: theme.springStiffness } });

  return (
    <div
      style={{
        ...getCardSurface(theme, accent),
        backgroundColor: theme.codeBg,
        width: "100%",
        maxWidth: 1120,
        overflow: "hidden",
        opacity: 0.45 + cardEnter * 0.55,
        transform: `scale(${0.95 + cardEnter * 0.05})`,
      }}
    >
      <div
        style={{
          display: "flex",
          alignItems: "center",
          justifyContent: "space-between",
          padding: "14px 22px",
          backgroundColor: "rgba(15, 23, 42, 0.96)",
          borderBottom: "1px solid rgba(148, 163, 184, 0.22)",
        }}
      >
        <div style={{ display: "flex", alignItems: "center", gap: 8 }}>
          <span style={{ width: 12, height: 12, borderRadius: "50%", backgroundColor: "#f87171" }} />
          <span style={{ width: 12, height: 12, borderRadius: "50%", backgroundColor: "#fbbf24" }} />
          <span style={{ width: 12, height: 12, borderRadius: "50%", backgroundColor: "#34d399" }} />
          <span style={{ marginLeft: 12, fontFamily: "monospace", fontSize: 15, fontWeight: 700, color: "#cbd5e1" }}>
            {filename}
          </span>
        </div>
        <div style={{ display: "flex", alignItems: "center", gap: 6, color: accent, fontSize: 13, fontWeight: 800 }}>
          <Terminal size={15} />
          MANTIQIY QADAM
        </div>
      </div>

      <div style={{ padding: "22px 26px", fontFamily: "monospace", display: "flex", flexDirection: "column", gap: 8 }}>
        {lines.map((rawLine, idx) => {
          const item: CodeLineDatum = typeof rawLine === "string" ? { code: rawLine } : rawLine;
          const startP = 0.08 + idx * 0.11;
          const op = smoothRamp(progress, startP, startP + 0.14, 0.2, 1);
          const bg = item.highlight ? `${accent}1e` : "transparent";
          const borderLeft = item.highlight ? `3px solid ${accent}` : "3px solid transparent";

          return (
            <div
              key={idx}
              style={{
                display: "flex",
                alignItems: "baseline",
                justifyContent: "space-between",
                gap: 16,
                padding: "6px 12px",
                borderRadius: 8,
                backgroundColor: bg,
                borderLeft,
                opacity: op,
              }}
            >
              <div style={{ display: "flex", gap: 16, fontSize: 20, lineHeight: 1.45, color: "#f8fafc" }}>
                <span style={{ color: "#64748b", userSelect: "none", minWidth: 26 }}>{idx + 1}</span>
                <span>{item.code}</span>
              </div>
              {item.comment && (
                <span style={{ color: "#94a3b8", fontSize: 15, flexShrink: 0 }}># {item.comment}</span>
              )}
            </div>
          );
        })}
      </div>

      {output && (
        <div
          style={{
            padding: "14px 26px",
            backgroundColor: "rgba(52, 211, 153, 0.1)",
            borderTop: "1px solid rgba(52, 211, 153, 0.35)",
            fontFamily: "monospace",
            fontSize: 18,
            color: "#6ee7b7",
            fontWeight: 800,
            opacity: smoothRamp(progress, 0.56, 0.74, 0.3, 1),
          }}
        >
          ✓ Natija: {output}
        </div>
      )}
    </div>
  );
};

export interface TimelineStopDatum {
  year: string;
  city?: string;
  title?: string;
  desc: string;
}

export const TimelineTrack: React.FC<{
  stops: TimelineStopDatum[];
  progress: number;
  isVertical: boolean;
  themeName?: string;
}> = ({ stops, progress, isVertical, themeName }) => {
  const theme = resolveTheme(themeName);
  const palette = [theme.accentGold, theme.accentPrimary, theme.accentSecondary, theme.accentSuccess, theme.accentDanger];
  const count = Math.max(1, stops.length);
  const pts = stops.map((_, idx) => {
    const x = count === 1 ? 620 : 120 + (idx / (count - 1)) * 1000;
    const y = idx % 2 === 0 ? 155 : 225;
    return { x, y };
  });

  const pathD =
    pts.length > 1
      ? pts.reduce((acc, pt, i) => {
          if (i === 0) return `M ${pt.x} ${pt.y}`;
          const prev = pts[i - 1];
          const cx = (prev.x + pt.x) / 2;
          return `${acc} Q ${cx} ${i % 2 === 1 ? 95 : 285} ${pt.x} ${pt.y}`;
        }, "")
      : `M 120 190 L 1120 190`;

  const routeLen = 1200;
  const dashOffset = interpolate(progress, [0, 0.85], [routeLen, 0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: Easing.inOut(Easing.quad),
  });

  return (
    <div
      style={{
        ...getCardSurface(theme, theme.accentPrimary),
        width: "100%",
        maxWidth: 1380,
        padding: isVertical ? "20px 22px" : "26px 32px",
      }}
    >
      <svg viewBox="0 0 1240 310" style={{ width: "100%", height: isVertical ? 200 : 280 }}>
        {[80, 160, 240].map((y) => (
          <line key={y} x1="20" y1={y} x2="1220" y2={y} stroke={theme.gridColor} strokeWidth="1.5" strokeDasharray="6 6" />
        ))}
        <path d={pathD} fill="none" stroke={theme.cardBorder} strokeWidth="5" strokeDasharray="10 8" />
        <path
          d={pathD}
          fill="none"
          stroke={theme.accentGold}
          strokeWidth="6"
          strokeLinecap="round"
          strokeDasharray={routeLen}
          strokeDashoffset={dashOffset}
        />
        {pts.map((pt, idx) => {
          const st = stops[idx];
          const col = palette[idx % palette.length];
          const th = count === 1 ? 0 : (idx / (count - 1)) * 0.78;
          const lit = idx === 0 ? 1 : smoothRamp(progress, th, th + 0.14, 0.35, 1);
          return (
            <g key={idx} opacity={lit}>
              <circle cx={pt.x} cy={pt.y} r="22" fill={theme.cardBg} stroke={col} strokeWidth="4" />
              <circle cx={pt.x} cy={pt.y} r="8" fill={col} />
              <text x={pt.x} y={pt.y - 34} textAnchor="middle" fill={theme.textPrimary} fontSize="18" fontWeight="900">
                {(st.city || st.title || "").toUpperCase()}
              </text>
              <text x={pt.x} y={pt.y + 44} textAnchor="middle" fill={col} fontSize="15" fontWeight="800">
                {st.year}
              </text>
            </g>
          );
        })}
      </svg>

      <div
        style={{
          display: "grid",
          gridTemplateColumns: isVertical ? "1fr 1fr" : `repeat(${Math.min(5, Math.max(1, count))}, 1fr)`,
          gap: 16,
          marginTop: 10,
        }}
      >
        {stops.map((st, idx) => {
          const col = palette[idx % palette.length];
          const th = count === 1 ? 0 : (idx / (count - 1)) * 0.78;
          const lit = idx === 0 ? 1 : smoothRamp(progress, th, th + 0.14, 0.42, 1);
          return (
            <div key={idx} style={{ borderTop: `3px solid ${col}`, borderRadius: 10, padding: "12px 12px 6px", opacity: lit }}>
              <div style={{ display: "flex", alignItems: "center", gap: 6, color: col, fontSize: 14, fontWeight: 900 }}>
                <MapPin size={15} />
                {st.year}
              </div>
              <div style={{ fontFamily: theme.headingFont, fontSize: 22, fontWeight: 900, color: theme.textPrimary, marginTop: 4 }}>
                {st.city || st.title}
              </div>
              <div style={{ fontSize: 14, color: theme.textMuted, marginTop: 4, lineHeight: 1.35 }}>{st.desc}</div>
            </div>
          );
        })}
      </div>
    </div>
  );
};
