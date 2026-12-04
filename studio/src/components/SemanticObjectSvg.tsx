import React from "react";
import { Easing, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { resolveTheme } from "../themes";

export type SemanticObjectKind =
  | "mind"
  | "idea"
  | "money"
  | "growth"
  | "strategy"
  | "audience"
  | "time"
  | "problem"
  | "success"
  | "camera_media"
  | "security"
  | "rocket_launch";

interface SemanticObjectSvgProps {
  kind: SemanticObjectKind | string;
  size?: number;
  themeName?: string;
  durationFrames?: number;
}

export const SemanticObjectSvg: React.FC<SemanticObjectSvgProps> = ({
  kind,
  size = 240,
  themeName,
  durationFrames = 90,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const theme = resolveTheme(themeName);
  const dur = Math.max(24, durationFrames);
  const p = Math.min(1, frame / Math.max(1, dur));

  const enter = spring({
    frame,
    fps,
    config: { damping: theme.springDamping, stiffness: theme.springStiffness },
  });
  const floatY = Math.sin(frame * 0.09) * 5;
  const ink = theme.textPrimary;
  const accent = theme.accentPrimary;
  const accent2 = theme.accentSecondary;
  const gold = theme.accentGold;
  const success = theme.accentSuccess;
  const danger = theme.accentDanger;

  const drawProgress = interpolate(p, [0.0, 0.45], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: Easing.out(Easing.cubic),
  });

  const normKind = String(kind || "mind").toLowerCase();

  return (
    <div
      style={{
        width: size,
        height: size,
        position: "relative",
        display: "flex",
        alignItems: "center",
        justifyContent: "center",
        transform: `translate3d(0, ${floatY}px, 0) scale(${0.86 + enter * 0.14})`,
        opacity: 0.25 + Math.min(1, enter) * 0.75,
      }}
    >
      {/* Subtle ambient glow behind animated SVG */}
      <div
        style={{
          position: "absolute",
          inset: "8%",
          borderRadius: "50%",
          background: `radial-gradient(circle, ${accent}${theme.isLight ? "1e" : "30"} 0%, transparent 72%)`,
          pointerEvents: "none",
        }}
      />

      <svg width={size} height={size} viewBox="0 0 220 220" style={{ overflow: "visible" }}>
        {normKind === "mind" && (() => {
          const pulseA = (frame % 48) / 48;
          const nodes = [
            { x: 76, y: 76, delay: 4 },
            { x: 64, y: 112, delay: 9 },
            { x: 84, y: 144, delay: 14 },
            { x: 144, y: 76, delay: 7 },
            { x: 156, y: 112, delay: 12 },
            { x: 136, y: 144, delay: 17 },
          ];
          return (
            <g>
              {/* Expanding cognitive pulse rings */}
              <circle
                cx="110"
                cy="108"
                r={54 + pulseA * 46}
                fill="none"
                stroke={accent}
                strokeWidth="2"
                opacity={(1 - pulseA) * 0.42}
              />
              {/* Left hemisphere */}
              <path
                d="M 108 54 C 76 50, 52 72, 54 100 C 44 110, 46 132, 62 142 C 66 160, 88 168, 108 158 Z"
                fill={`${accent}14`}
                stroke={ink}
                strokeWidth="4.5"
                strokeLinejoin="round"
                strokeDasharray="360"
                strokeDashoffset={360 * (1 - drawProgress)}
              />
              {/* Right hemisphere */}
              <path
                d="M 112 54 C 144 50, 168 72, 166 100 C 176 110, 174 132, 158 142 C 154 160, 132 168, 112 158 Z"
                fill={`${accent2}12`}
                stroke={ink}
                strokeWidth="4.5"
                strokeLinejoin="round"
                strokeDasharray="360"
                strokeDashoffset={360 * (1 - drawProgress)}
              />
              {/* Cortical folds */}
              <path
                d="M 70 86 Q 88 80 94 96 M 66 122 Q 86 118 96 132 M 150 86 Q 132 80 126 96 M 154 122 Q 134 118 124 132"
                fill="none"
                stroke={accent}
                strokeWidth="3.5"
                strokeLinecap="round"
                opacity={drawProgress}
              />
              {/* Inter-hemisphere neural bridges */}
              <line x1="76" y1="76" x2="144" y2="76" stroke={accent} strokeWidth="2.2" opacity={0.45 * drawProgress} />
              <line x1="64" y1="112" x2="156" y2="112" stroke={gold} strokeWidth="2.2" opacity={0.45 * drawProgress} />
              <line x1="84" y1="144" x2="136" y2="144" stroke={accent} strokeWidth="2.2" opacity={0.45 * drawProgress} />
              {/* Neural synapse nodes */}
              {nodes.map((n, i) => {
                const s = spring({ frame: Math.max(0, frame - n.delay), fps, config: { damping: 14, stiffness: 180 } });
                const glow = 0.65 + 0.35 * Math.sin(frame * 0.18 + i);
                return (
                  <g key={i} opacity={s}>
                    <circle cx={n.x} cy={n.y} r={9 * s * glow} fill={accent} opacity="0.28" />
                    <circle cx={n.x} cy={n.y} r={4.5 * s} fill={i % 2 === 0 ? accent : ink} />
                  </g>
                );
              })}
              {/* Brainstem */}
              <path d="M 102 158 L 104 180 L 116 180 L 118 158" fill="none" stroke={ink} strokeWidth="4" strokeLinecap="round" opacity={drawProgress} />
            </g>
          );
        })()}

        {normKind === "idea" && (() => {
          const glowOn = interpolate(p, [0.22, 0.55], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
          const rays = Array.from({ length: 8 }, (_, i) => (i / 8) * Math.PI * 2 - Math.PI / 2);
          return (
            <g>
              {rays.map((a, i) => {
                const rScale = spring({ frame: Math.max(0, frame - 8 - i * 2), fps, config: { damping: 12, stiffness: 190 } });
                const r1 = 62;
                const r2 = 62 + 22 * rScale;
                return (
                  <line
                    key={i}
                    x1={110 + r1 * Math.cos(a)}
                    y1={96 + r1 * Math.sin(a)}
                    x2={110 + r2 * Math.cos(a)}
                    y2={96 + r2 * Math.sin(a)}
                    stroke={i % 2 === 0 ? accent : gold}
                    strokeWidth="4.5"
                    strokeLinecap="round"
                    opacity={glowOn}
                  />
                );
              })}
              {/* Bulb glass */}
              <path
                d="M 86 138 C 72 126, 66 110, 66 94 C 66 68, 86 48, 110 48 C 134 48, 154 68, 154 94 C 154 110, 148 126, 134 138 L 130 152 L 90 152 Z"
                fill={`${accent}${glowOn > 0.4 ? "24" : "08"}`}
                stroke={ink}
                strokeWidth="4.5"
                strokeLinejoin="round"
                strokeDasharray="380"
                strokeDashoffset={380 * (1 - drawProgress)}
              />
              {/* Glowing filament */}
              <path
                d="M 98 150 L 98 112 Q 110 98 122 112 L 122 150"
                fill="none"
                stroke={accent}
                strokeWidth="4"
                strokeLinecap="round"
                opacity={0.35 + glowOn * 0.65}
              />
              {/* Screw base */}
              <rect x="92" y="156" width="36" height="9" rx="4" fill={ink} opacity={drawProgress} />
              <rect x="96" y="168" width="28" height="9" rx="4" fill={accent} opacity={drawProgress} />
            </g>
          );
        })()}

        {normKind === "money" && (() => {
          const arrowRise = interpolate(p, [0.25, 0.72], [38, 0], {
            extrapolateLeft: "clamp",
            extrapolateRight: "clamp",
            easing: Easing.out(Easing.cubic),
          });
          return (
            <g>
              {[0, 1, 2].map((idx) => {
                const s = spring({ frame: Math.max(0, frame - idx * 6), fps, config: { damping: 16, stiffness: 165 } });
                const y = 136 - idx * 24 + (1 - s) * 20;
                return (
                  <g key={idx} opacity={s}>
                    <rect
                      x="52"
                      y={y}
                      width="116"
                      height="30"
                      rx="6"
                      fill={idx === 2 ? accent : theme.cardBg}
                      stroke={idx === 2 ? accent : ink}
                      strokeWidth="3.5"
                    />
                    <circle cx="110" cy={y + 15} r="8" fill={idx === 2 ? "#ffffff" : accent} />
                  </g>
                );
              })}
              {/* Rising profit arrow */}
              <g transform={`translate(0, ${arrowRise})`} opacity={drawProgress}>
                <path d="M 110 74 L 110 34 M 94 50 L 110 32 L 126 50" fill="none" stroke={success} strokeWidth="6" strokeLinecap="round" strokeLinejoin="round" />
              </g>
            </g>
          );
        })()}

        {normKind === "growth" && (() => {
          const heights = [36, 58, 86, 118];
          return (
            <g>
              {heights.map((h, i) => {
                const s = spring({ frame: Math.max(0, frame - i * 5), fps, config: { damping: 15, stiffness: 170 } });
                const bh = h * s;
                return (
                  <rect
                    key={i}
                    x={44 + i * 36}
                    y={168 - bh}
                    width="24"
                    height={bh}
                    rx="4"
                    fill={i === 3 ? accent : ink}
                    opacity={0.35 + (i / 3) * 0.65}
                  />
                );
              })}
              {/* Exponential growth line */}
              <path
                d="M 42 132 Q 108 118 164 46"
                fill="none"
                stroke={accent}
                strokeWidth="5.5"
                strokeLinecap="round"
                strokeDasharray="190"
                strokeDashoffset={190 * (1 - drawProgress)}
              />
              <path
                d="M 146 46 L 166 44 L 164 64"
                fill="none"
                stroke={accent}
                strokeWidth="5.5"
                strokeLinecap="round"
                strokeLinejoin="round"
                opacity={drawProgress}
              />
              <line x1="36" y1="170" x2="184" y2="170" stroke={ink} strokeWidth="3.5" strokeLinecap="round" />
            </g>
          );
        })()}

        {normKind === "strategy" && (() => {
          const dartSlide = interpolate(p, [0.18, 0.50], [64, 0], {
            extrapolateLeft: "clamp",
            extrapolateRight: "clamp",
            easing: Easing.out(Easing.back(1.4)),
          });
          return (
            <g>
              {[72, 50, 28].map((r, i) => {
                const s = spring({ frame: Math.max(0, frame - i * 4), fps, config: { damping: 18, stiffness: 160 } });
                return (
                  <circle
                    key={r}
                    cx="108"
                    cy="112"
                    r={r * s}
                    fill={i === 2 ? `${accent}22` : "none"}
                    stroke={i === 1 ? accent : ink}
                    strokeWidth={i === 2 ? "5" : "4"}
                  />
                );
              })}
              <circle cx="108" cy="112" r={10 * drawProgress} fill={accent} />
              {/* Flying strategy dart locking into bullseye */}
              <g transform={`translate(${dartSlide}, ${-dartSlide})`}>
                <line x1="108" y1="112" x2="172" y2="48" stroke={ink} strokeWidth="5.5" strokeLinecap="round" />
                <polygon points="158,42 178,42 178,62" fill={accent} />
              </g>
            </g>
          );
        })()}

        {normKind === "audience" && (() => {
          const peers = Array.from({ length: 6 }, (_, i) => {
            const a = (i / 6) * Math.PI * 2 - Math.PI / 2;
            return { x: 110 + 68 * Math.cos(a), y: 110 + 68 * Math.sin(a) };
          });
          return (
            <g>
              {peers.map((pt, i) => {
                const s = spring({ frame: Math.max(0, frame - 6 - i * 4), fps, config: { damping: 15, stiffness: 170 } });
                return (
                  <g key={i} opacity={s}>
                    <line
                      x1="110"
                      y1="110"
                      x2={110 + (pt.x - 110) * s}
                      y2={110 + (pt.y - 110) * s}
                      stroke={accent}
                      strokeWidth="3"
                      strokeDasharray="6 4"
                    />
                    <circle cx={pt.x} cy={pt.y} r="15" fill={theme.cardBg} stroke={ink} strokeWidth="3.5" />
                    <circle cx={pt.x} cy={pt.y - 3} r="4.5" fill={accent} />
                    <path d={`M ${pt.x - 7} ${pt.y + 8} Q ${pt.x} ${pt.y + 2} ${pt.x + 7} ${pt.y + 8}`} fill="none" stroke={ink} strokeWidth="2.5" strokeLinecap="round" />
                  </g>
                );
              })}
              {/* Central creator */}
              <circle cx="110" cy="110" r="24" fill={accent} />
              <circle cx="110" cy="105" r="7" fill="#ffffff" />
              <path d="M 97 123 Q 110 113 123 123" fill="none" stroke="#ffffff" strokeWidth="3.5" strokeLinecap="round" />
            </g>
          );
        })()}

        {normKind === "time" && (() => {
          const minDeg = frame * 4.5;
          const hrDeg = 35 + frame * 0.5;
          return (
            <g>
              <circle cx="110" cy="112" r="74" fill="none" stroke={`${ink}24`} strokeWidth="8" />
              <circle
                cx="110"
                cy="112"
                r="74"
                fill="none"
                stroke={accent}
                strokeWidth="8"
                strokeLinecap="round"
                strokeDasharray="465"
                strokeDashoffset={465 * (1 - drawProgress)}
                transform="rotate(-90 110 112)"
              />
              <circle cx="110" cy="112" r="58" fill={theme.cardBg} stroke={ink} strokeWidth="3.5" />
              <line x1="110" y1="112" x2="110" y2="74" stroke={accent} strokeWidth="4.5" strokeLinecap="round" transform={`rotate(${minDeg} 110 112)`} />
              <line x1="110" y1="112" x2="110" y2="86" stroke={ink} strokeWidth="5.5" strokeLinecap="round" transform={`rotate(${hrDeg} 110 112)`} />
              <circle cx="110" cy="112" r="6" fill={accent} />
            </g>
          );
        })()}

        {normKind === "problem" && (() => {
          const shake = Math.sin(frame * 0.7) * Math.max(0, 1 - p * 2.2) * 5;
          return (
            <g transform={`translate(${shake}, 0)`}>
              <polygon
                points="110,44 176,164 44,164"
                fill={`${danger}1a`}
                stroke={ink}
                strokeWidth="5"
                strokeLinejoin="round"
                strokeDasharray="450"
                strokeDashoffset={450 * (1 - drawProgress)}
              />
              <line x1="88" y1="92" x2="132" y2="146" stroke={danger} strokeWidth="8" strokeLinecap="round" strokeDasharray="85" strokeDashoffset={85 * (1 - drawProgress)} />
              <line x1="132" y1="92" x2="88" y2="146" stroke={danger} strokeWidth="8" strokeLinecap="round" strokeDasharray="85" strokeDashoffset={85 * (1 - drawProgress)} />
            </g>
          );
        })()}

        {normKind === "success" && (() => {
          const rot = frame * 0.45;
          return (
            <g>
              <g transform={`rotate(${rot} 110 110)`} opacity={0.35 * drawProgress}>
                <circle cx="110" cy="110" r="74" fill="none" stroke={gold} strokeWidth="2.5" strokeDasharray="8 10" />
              </g>
              <path
                d="M 110 42 L 126 88 L 174 92 L 136 122 L 148 168 L 110 142 L 72 168 L 84 122 L 46 92 L 94 88 Z"
                fill={`${accent}28`}
                stroke={accent}
                strokeWidth="5"
                strokeLinejoin="round"
                strokeDasharray="480"
                strokeDashoffset={480 * (1 - drawProgress)}
              />
              <path d="M 94 112 L 106 124 L 130 98" fill="none" stroke={ink} strokeWidth="6" strokeLinecap="round" strokeLinejoin="round" opacity={drawProgress} />
            </g>
          );
        })()}

        {normKind === "camera_media" && (() => {
          const blink = Math.floor(frame / 12) % 2 === 0;
          return (
            <g>
              {/* Viewfinder corner brackets */}
              <path
                d="M 46 72 L 46 48 L 70 48 M 150 48 L 174 48 L 174 72 M 46 148 L 46 172 L 70 172 M 150 172 L 174 172 L 174 148"
                fill="none"
                stroke={ink}
                strokeWidth="5"
                strokeLinecap="round"
                strokeLinejoin="round"
                opacity={drawProgress}
              />
              {/* Lens rings */}
              <circle cx="110" cy="110" r="44" fill={theme.cardBg} stroke={ink} strokeWidth="4.5" />
              <circle cx="110" cy="110" r="26" fill="none" stroke={accent} strokeWidth="4" strokeDasharray="164" strokeDashoffset={164 * (1 - drawProgress)} />
              <circle cx="110" cy="110" r="10" fill={accent} />
              {/* Blinking studio REC light */}
              <circle cx="152" cy="68" r="7" fill={accent} opacity={blink ? 1 : 0.25} />
            </g>
          );
        })()}

        {normKind === "security" && (() => {
          const lockDrop = interpolate(p, [0.15, 0.45], [-16, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
          return (
            <g>
              <path
                d="M 110 38 L 166 60 L 166 112 C 166 148, 142 170, 110 182 C 78 170, 54 148, 54 112 L 54 60 Z"
                fill={`${accent}18`}
                stroke={ink}
                strokeWidth="5"
                strokeLinejoin="round"
                strokeDasharray="450"
                strokeDashoffset={450 * (1 - drawProgress)}
              />
              <g transform={`translate(0, ${lockDrop})`}>
                <path d="M 92 104 L 92 90 A 18 18 0 0 1 128 90 L 128 104" fill="none" stroke={ink} strokeWidth="5.5" strokeLinecap="round" />
              </g>
              <rect x="82" y="104" width="56" height="40" rx="8" fill={accent} />
              <circle cx="110" cy="124" r="6" fill="#ffffff" />
            </g>
          );
        })()}

        {normKind === "rocket_launch" && (() => {
          const liftY = interpolate(p, [0.15, 0.72], [26, -8], {
            extrapolateLeft: "clamp",
            extrapolateRight: "clamp",
            easing: Easing.out(Easing.cubic),
          });
          const flame = 18 + Math.sin(frame * 0.9) * 8;
          return (
            <g transform={`translate(0, ${liftY})`}>
              {/* Flame plume */}
              <polygon points={`98,144 122,144 110,${148 + flame}`} fill={accent} />
              {/* Fins */}
              <polygon points="84,120 62,144 86,144" fill={accent} />
              <polygon points="136,120 158,144 134,144" fill={accent} />
              {/* Rocket body */}
              <path
                d="M 110 42 C 132 66, 138 104, 134 144 L 86 144 C 82 104, 88 66, 110 42 Z"
                fill={theme.cardBg}
                stroke={ink}
                strokeWidth="4.5"
                strokeLinejoin="round"
              />
              <circle cx="110" cy="96" r="11" fill={accent} />
            </g>
          );
        })()}
      </svg>
    </div>
  );
};
