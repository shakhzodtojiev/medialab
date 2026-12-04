import React from "react";
import {
  AbsoluteFill,
  Easing,
  interpolate,
  spring,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import {
  ArrowRight,
  BookOpen,
  CheckCircle2,
  Compass,
  Cpu,
  Globe,
  Heart,
  MapPin,
  Search,
  Sparkles,
  Target,
  Terminal,
  TrendingUp,
  XCircle,
} from "lucide-react";
import { RedPushpin } from "../components/Backdrop";
import {
  CardSurface,
  FlowPipelineDiagram,
  SceneHeader,
  smoothRamp,
  TimelineTrack,
} from "../components/MotionPrimitives";
import { getCardSurface, resolveTheme } from "../themes";
import { TimelineScene } from "../types";

export interface SceneProps {
  scene: TimelineScene;
  themeName?: string;
}

/* -------------------------------------------------------------------------- */
/* 1. HOOK: Centered Smartphone + Telemetry Orbit -> 1200y Xorazm Origin      */
/* -------------------------------------------------------------------------- */
export const HookScene: React.FC<SceneProps> = ({ scene, themeName }) => {
  const rawFrame = useCurrentFrame();
  const { fps, width, height } = useVideoConfig();
  const isVertical = height > width;
  const theme = resolveTheme(themeName);
  const v = scene.visual || {};
  const dur = Math.max(1, scene.durationFrames);
  const frame = Math.min(rawFrame, dur);
  const p = Math.min(1, frame / dur);

  const centerEnter = spring({ frame, fps, config: { damping: 20, stiffness: 110 } });
  const xorazmFocus = smoothRamp(p, 0.48, 0.62, 0, 1);
  const heartFocus = smoothRamp(p, 0.34, 0.44, 0, 1);

  const leftCards: Array<{ tag: string; title: string; desc: string; col?: string }> = v.cards || [
    { tag: "NAVIGATSIYA", title: "GPS Xaritalar", desc: "Soniyada optimal yo'lni hisoblaydi", col: theme.accentPrimary },
    { tag: "QIDIRUV", title: "8.5 mlrd so'rov / kun", desc: "Milliardslab sahifadan aniq javob", col: theme.accentGold },
  ];
  const origin = v.origin || {};
  const yearStart = Number(origin.year_start ?? 2026);
  const yearEnd = Number(origin.year_end ?? 826);

  const lineDash = interpolate(p, [0.48, 0.78], [320, 0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: Easing.inOut(Easing.cubic),
  });
  const yearVal = Math.round(
    interpolate(p, [0.52, 0.86], [yearStart, yearEnd], {
      extrapolateLeft: "clamp",
      extrapolateRight: "clamp",
      easing: Easing.inOut(Easing.quad),
    })
  );
  const heartBeat = 1 + 0.065 * Math.sin(frame * 0.18) * heartFocus;

  return (
    <AbsoluteFill
      style={{
        display: "flex",
        flexDirection: "column",
        alignItems: "center",
        justifyContent: "center",
        gap: isVertical ? 26 : 36,
        padding: isVertical ? "56px 5%" : "40px 5%",
      }}
    >
      <SceneHeader
        badge={v.badge || "1200 YILLIK SIR · TELEFON VA XORAZM"}
        heading={v.heading || "Har bir ilovaning yuragi 1200 yil oldin Xorazmda tug'ilgan"}
        accent={theme.accentPrimary}
        themeName={themeName}
      />

      <div
        style={{
          display: "flex",
          flexDirection: isVertical ? "column" : "row",
          alignItems: "center",
          justifyContent: "center",
          gap: isVertical ? 20 : 32,
          width: "100%",
          maxWidth: 1520,
        }}
      >
        <div
          style={{
            display: isVertical ? "grid" : "flex",
            gridTemplateColumns: isVertical ? "1fr 1fr" : undefined,
            flexDirection: isVertical ? undefined : "column",
            gap: isVertical ? 14 : 20,
            width: isVertical ? "94%" : 320,
          }}
        >
          {leftCards.map((item, idx) => {
            const col = item.col || (idx === 0 ? theme.accentPrimary : theme.accentGold);
            const s = spring({ frame: Math.max(0, frame - 6 - idx * 8), fps, config: { damping: 20, stiffness: 115 } });
            return (
              <div
                key={item.tag}
                style={{
                  ...CardSurface,
                  borderRadius: 20,
                  border: `2px solid ${col}`,
                  padding: isVertical ? "14px 16px" : "18px 22px",
                  opacity: 0.45 + s * 0.55,
                  transform: `scale(${0.92 + s * 0.08})`,
                }}
              >
                <div style={{ fontSize: 12, fontWeight: 850, color: col, letterSpacing: "0.1em" }}>
                  {item.tag}
                </div>
                <div style={{ fontSize: isVertical ? 19 : 22, fontWeight: 900, color: "#ffffff", marginTop: 4 }}>{item.title}</div>
                <div style={{ fontSize: isVertical ? 13 : 14, color: "#cbd5e1", marginTop: 4 }}>{item.desc}</div>
              </div>
            );
          })}
        </div>

        {/* Center Hero: Modern 2D Smartphone */}
        <div
          style={{
            ...CardSurface,
            width: isVertical ? 290 : 320,
            height: isVertical ? 410 : 520,
            borderRadius: 42,
            border: "5px solid #38bdf8",
            backgroundColor: "#0a1228",
            boxShadow: "0 24px 70px rgba(56,189,248,0.18)",
            padding: isVertical ? 18 : 22,
            display: "flex",
            flexDirection: "column",
            justifyContent: "space-between",
            opacity: 0.5 + centerEnter * 0.5,
            transform: `scale(${0.93 + centerEnter * 0.07})`,
            flexShrink: 0,
          }}
        >
          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", color: "#94a3b8", fontSize: 13, fontWeight: 700 }}>
            <span>09:41</span>
            <div style={{ width: 68, height: 10, borderRadius: 99, backgroundColor: "#1e293b" }} />
            <span>5G</span>
          </div>

          <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 14 }}>
            {[
              { label: "Xarita", sub: "GPS", col: "#38bdf8", Icon: Compass },
              { label: "Qidiruv", sub: "Web", col: "#fbbf24", Icon: Search },
              { label: "Tavsiya", sub: "Feed", col: "#34d399", Icon: Sparkles },
              { label: "AI", sub: "Model", col: "#a78bfa", Icon: Cpu },
            ].map((app, i) => {
              const s = spring({ frame: Math.max(0, frame - 4 - i * 5), fps, config: { damping: 18, stiffness: 120 } });
              const AppIcon = app.Icon;
              return (
                <div
                  key={app.label}
                  style={{
                    borderRadius: 18,
                    border: `2px solid ${app.col}`,
                    backgroundColor: "rgba(15, 25, 52, 0.92)",
                    padding: "14px 10px",
                    display: "flex",
                    flexDirection: "column",
                    alignItems: "center",
                    gap: 4,
                    opacity: 0.4 + s * 0.6,
                    transform: `scale(${0.90 + s * 0.10})`,
                  }}
                >
                  <AppIcon size={28} color={app.col} />
                  <span style={{ color: "#ffffff", fontSize: 14, fontWeight: 800 }}>{app.label}</span>
                  <span style={{ color: app.col, fontSize: 11, fontWeight: 700 }}>{app.sub}</span>
                </div>
              );
            })}
          </div>

          <div
            style={{
              borderRadius: 20,
              border: `2px solid ${heartFocus > 0.5 ? "#f43f5e" : "rgba(56,189,248,0.45)"}`,
              backgroundColor: "rgba(22, 12, 34, 0.95)",
              padding: "14px 14px",
              display: "flex",
              alignItems: "center",
              justifyContent: "center",
              gap: 12,
            }}
          >
            <div style={{ transform: `scale(${heartBeat})` }}>
              <Heart size={32} color="#f43f5e" fill="#f43f5e" />
            </div>
            <div>
              <div style={{ fontSize: 12, fontWeight: 850, color: "#fb7185", letterSpacing: "0.08em" }}>
                {v.heart_tag || "YURAK TIZIMI"}
              </div>
              <div style={{ fontFamily: "monospace", fontSize: 16, fontWeight: 900, color: "#ffffff" }}>
                {v.heart_title || "010110 · ALGORITM"}
              </div>
            </div>
          </div>
        </div>

        {!isVertical && (
          <svg width="150" height="80" viewBox="0 0 150 80" style={{ flexShrink: 0, opacity: 0.25 + xorazmFocus * 0.75 }}>
            <path d="M 8 40 Q 75 8 142 40" fill="none" stroke="rgba(251,191,36,0.22)" strokeWidth="4" />
            <path
              d="M 8 40 Q 75 8 142 40"
              fill="none"
              stroke="#fbbf24"
              strokeWidth="4.5"
              strokeDasharray="320"
              strokeDashoffset={lineDash}
              strokeLinecap="round"
            />
            <circle cx="8" cy="40" r="6" fill="#f43f5e" />
            <circle cx="142" cy="40" r="6" fill="#fbbf24" />
          </svg>
        )}

        {/* Right Stage: 1200y Xorazm Origin (smooth brightness ramp, zero drop) */}
        <div
          style={{
            ...CardSurface,
            width: isVertical ? 340 : 410,
            borderRadius: 28,
            border: "2.5px solid #fbbf24",
            padding: "24px 28px",
            display: "flex",
            flexDirection: "column",
            alignItems: "center",
            gap: 14,
            opacity: 0.40 + xorazmFocus * 0.60,
            transform: `scale(${0.94 + xorazmFocus * 0.06})`,
          }}
        >
          <svg width="160" height="150" viewBox="0 0 190 175">
            <circle cx="95" cy="88" r="76" fill="rgba(251,191,36,0.08)" stroke="#fbbf24" strokeWidth="2" strokeDasharray="7 5" />
            <polygon points="76,154 114,154 106,36 84,36" fill="#d97706" stroke="#fbbf24" strokeWidth="2.5" />
            <rect x="82" y="64" width="26" height="8" rx="2" fill="#38bdf8" />
            <rect x="80" y="92" width="30" height="8" rx="2" fill="#38bdf8" />
            <rect x="78" y="120" width="34" height="8" rx="2" fill="#38bdf8" />
            <path d="M 82 36 Q 95 12 108 36 Z" fill="#38bdf8" stroke="#7dd3fc" strokeWidth="2" />
            <rect x="34" y="142" width="122" height="20" rx="4" fill="#1e293b" stroke="#fbbf24" strokeWidth="2" />
          </svg>
          <div style={{ textAlign: "center" }}>
            <div style={{ fontFamily: "monospace", fontSize: 42, fontWeight: 950, color: "#fbbf24" }}>
              {yearVal}-YIL
            </div>
            <div style={{ fontSize: 26, fontWeight: 900, color: "#ffffff" }}>
              {origin.title || "XORAZM · IX ASR"}
            </div>
            <div style={{ fontSize: 15, color: "#cbd5e1", marginTop: 4 }}>
              {origin.subtitle || "1200+ yil oldin yaratilgan mantiqiy asos"}
            </div>
          </div>
          <div style={{ display: "flex", gap: 10, flexWrap: "wrap", justifyContent: "center" }}>
            <span style={{ padding: "5px 12px", borderRadius: 99, border: "1px solid #fbbf24", color: "#fbbf24", fontSize: 13, fontWeight: 700 }}>
              {origin.era_badge || "780–850 yillar"}
            </span>
            <span style={{ padding: "5px 12px", borderRadius: 99, border: "1px solid #38bdf8", color: "#7dd3fc", fontSize: 13, fontWeight: 700 }}>
              {origin.place_badge || "Xiva / Bag'dod"}
            </span>
          </div>
        </div>
      </div>
    </AbsoluteFill>
  );
};

/* -------------------------------------------------------------------------- */
/* 2. ETYMOLOGY: Centered Scholar Dossier + 4-Era Lexical Bridge              */
/* -------------------------------------------------------------------------- */
export const EtymologyScene: React.FC<SceneProps> = ({ scene, themeName }) => {
  const rawFrame = useCurrentFrame();
  const { fps, width, height } = useVideoConfig();
  const isVertical = height > width;
  const theme = resolveTheme(themeName);
  const v = scene.visual || {};
  const steps: Array<{ era: string; term: string; note: string }> = v.steps || [];
  const scholar = v.scholar || null;
  const dur = Math.max(1, scene.durationFrames);
  const frame = Math.min(rawFrame, dur);

  const emblemEnter = spring({ frame, fps, config: { damping: 20, stiffness: 110 } });

  return (
    <AbsoluteFill
      style={{
        display: "flex",
        flexDirection: "column",
        alignItems: "center",
        justifyContent: "center",
        gap: isVertical ? 20 : 34,
        padding: isVertical ? "56px 5%" : "40px 5%",
      }}
    >
      <SceneHeader
        badge={scholar ? scholar.badge || v.badge || "ETIMOLOGIYA" : v.badge || "IX ASR · MUHAMMAD IBN MUSO AL-XORAZMIY"}
        heading={v.heading || "Bir nom — to'rt davr"}
        accent={theme.accentGold}
        themeName={themeName}
      />

      <div
        style={{
          ...CardSurface,
          borderRadius: 26,
          border: `2.5px solid ${theme.accentGold}`,
          padding: isVertical ? "18px 20px" : "26px 40px",
          display: "flex",
          flexDirection: isVertical ? "column" : "row",
          alignItems: "center",
          gap: isVertical ? 14 : 32,
          width: "100%",
          maxWidth: 1120,
          opacity: 0.45 + emblemEnter * 0.55,
          transform: `scale(${0.94 + emblemEnter * 0.06})`,
        }}
      >
        <svg width={isVertical ? "90" : "130"} height={isVertical ? "90" : "130"} viewBox="0 0 110 110" style={{ flexShrink: 0 }}>
          <circle cx="55" cy="58" r="44" fill="rgba(251,191,36,0.1)" stroke={theme.accentGold} strokeWidth="3.5" />
          <circle cx="55" cy="58" r="30" fill="none" stroke={theme.accentPrimary} strokeWidth="2" strokeDasharray="5 4" />
          <circle cx="55" cy="10" r="6" fill="none" stroke={theme.accentGold} strokeWidth="3" />
          <line x1="22" y1="58" x2="88" y2="58" stroke={theme.accentGold} strokeWidth="2.5" />
          <line x1="55" y1="24" x2="55" y2="92" stroke={theme.accentGold} strokeWidth="2.5" />
          <circle cx="55" cy="58" r="6" fill={theme.accentPrimary} />
        </svg>
        <div style={{ flex: 1 }}>
          <div style={{ fontSize: 13, fontWeight: 850, color: theme.accentGold, letterSpacing: "0.12em" }}>
            {(scholar && scholar.era) || "BUYUK QOMUSIY OLIM · 780–850 YILLAR"}
          </div>
          <div style={{ fontSize: isVertical ? 26 : 38, fontWeight: 900, color: "#ffffff", marginTop: 4 }}>
            {(scholar && scholar.name) || "Muhammad ibn Muso al-Xorazmiy"}
          </div>
          <div style={{ fontSize: isVertical ? 15 : 17, color: "#cbd5e1", marginTop: 6, lineHeight: 1.4 }}>
            {(scholar && scholar.summary) ||
              "«Algoritm» atamasi olimning lotincha «Algoritmi» nomidan, «Algebra» esa uning mashhur «Kitob al-Jabr» asaridan kelib chiqqan."}
          </div>
          <div style={{ display: "flex", flexWrap: "wrap", gap: 8, marginTop: 12 }}>
            {((scholar && scholar.facts) || ["Tug'ilgan joyi: Xorazm", "Ilmiy markaz: Bayt al-Hikma", "Asosiy fan: Matematika & Astronomiya"]).map((fact: string) => (
              <span
                key={fact}
                style={{
                  padding: "5px 12px",
                  borderRadius: 99,
                  backgroundColor: "rgba(56,189,248,0.12)",
                  border: "1px solid rgba(56,189,248,0.45)",
                  color: "#7dd3fc",
                  fontSize: 13,
                  fontWeight: 700,
                }}
              >
                {fact}
              </span>
            ))}
          </div>
        </div>
      </div>

      <div
        style={{
          display: "flex",
          flexDirection: isVertical ? "column" : "row",
          alignItems: "center",
          justifyContent: "center",
          gap: isVertical ? 12 : 16,
          width: "100%",
          maxWidth: 1380,
        }}
      >
        {steps.map((step, idx) => {
          const appear = spring({
            frame: Math.max(0, frame - idx * 12),
            fps,
            config: { damping: 20, stiffness: 115 },
          });
          const isLast = idx === steps.length - 1;
          const accent = isLast ? "#34d399" : idx === 0 ? "#fbbf24" : "#38bdf8";

          return (
            <React.Fragment key={idx}>
              <div
                style={{
                  ...CardSurface,
                  flex: isVertical ? undefined : 1,
                  width: isVertical ? "90%" : undefined,
                  padding: "20px 22px",
                  borderRadius: 20,
                  border: `2.5px solid ${accent}`,
                  opacity: 0.3 + appear * 0.7,
                  transform: `scale(${0.92 + appear * 0.08})`,
                }}
              >
                <div style={{ color: accent, fontSize: 13, fontWeight: 850, letterSpacing: "0.12em" }}>
                  {step.era}
                </div>
                <div style={{ color: "#ffffff", fontSize: 30, fontWeight: 900, marginTop: 4 }}>
                  {step.term}
                </div>
                <div style={{ color: "#cbd5e1", fontSize: 15, marginTop: 6, lineHeight: 1.38 }}>
                  {step.note}
                </div>
              </div>
              {!isVertical && idx < steps.length - 1 && (
                <div style={{ opacity: 0.3 + appear * 0.7, flexShrink: 0 }}>
                  <ArrowRight size={26} color="#fbbf24" />
                </div>
              )}
            </React.Fragment>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};

/* -------------------------------------------------------------------------- */
/* 3. NUMERAL CLASH: Centered Comparison Arena + Al-Jabr Deep Dive            */
/* -------------------------------------------------------------------------- */
export const NumeralClashScene: React.FC<SceneProps> = ({ scene, themeName }) => {
  const rawFrame = useCurrentFrame();
  const { fps, width, height } = useVideoConfig();
  const isVertical = height > width;
  const theme = resolveTheme(themeName);
  const v = scene.visual || {};
  const left = v.left || {};
  const right = v.right || {};
  const isNumeralDefault = scene.sceneType === "numeral_clash";
  const dur = Math.max(1, scene.durationFrames);
  const frame = Math.min(rawFrame, dur);
  const p = Math.min(1, frame / dur);

  const lEnter = spring({ frame, fps, config: { damping: theme.springDamping, stiffness: theme.springStiffness } });
  const rEnter = spring({ frame: Math.max(0, frame - 6), fps, config: { damping: theme.springDamping, stiffness: theme.springStiffness } });
  const algFocus = smoothRamp(p, 0.58, 0.72, 0, 1);

  const crossProgress = interpolate(p, [0.38, 0.56], [240, 0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: Easing.inOut(Easing.cubic),
  });

  const leftBullets: string[] =
    left.bullets ||
    (isNumeralDefault
      ? [
          "• Nol (0) raqami mavjud emas",
          "• Katta sonlarni ko'paytirish va bo'lish o'ta qiyin",
          "• Ilmiy va savdo hisob-kitoblarni sekinlashtirgan",
        ]
      : left.desc
        ? [left.desc]
        : []);

  const rightBullets: string[] =
    right.bullets ||
    (isNumeralDefault
      ? [
          "• «Sifr» (0) — pozitsion sanoq tizimining kaliti",
          "• Istalgan katta sonni bir necha belgida aniq yozish",
        ]
      : right.desc
        ? [right.desc]
        : []);

  const callout =
    v.callout ||
    (isNumeralDefault
      ? {
          tag: "«AL-KITOB AL-MUXTASAR FI HISOB AL-JABR VA AL-MUQOBALA» (820-YIL)",
          formula: "ax² + bx = c",
          note: "«Al-Jabr» so'zidan zamonaviy Algebra fani vujudga keldi",
        }
      : null);

  return (
    <AbsoluteFill
      style={{
        display: "flex",
        flexDirection: "column",
        alignItems: "center",
        justifyContent: "center",
        gap: isVertical ? 20 : 30,
        padding: isVertical ? "56px 5%" : "40px 5%",
      }}
    >
      <SceneHeader
        badge={v.badge || "SANOQ INQILOBI · O'NLIK TIZIM VA ALGEBRA"}
        heading={v.heading || "Nima uchun o'nlik tizim g'alaba qozondi?"}
        accent={theme.accentSuccess}
        themeName={themeName}
      />

      <div
        style={{
          display: "grid",
          gridTemplateColumns: isVertical ? "1fr" : "1fr 1fr",
          gap: isVertical ? 16 : 34,
          width: "100%",
          maxWidth: 1360,
        }}
      >
        <div
          style={{
            ...getCardSurface(theme, theme.accentDanger),
            padding: isVertical ? "20px 24px" : "26px 30px",
            opacity: 0.4 + lEnter * 0.6,
            transform: `scale(${0.93 + lEnter * 0.07})`,
          }}
        >
          <div style={{ display: "flex", alignItems: "center", gap: 8, color: theme.accentDanger, fontSize: 14, fontWeight: 850 }}>
            <XCircle size={18} />
            {left.tag || "AVVALGI TIZIM"}
          </div>
          <div style={{ fontFamily: theme.headingFont, fontSize: isVertical ? 28 : 32, fontWeight: 900, color: theme.textPrimary, marginTop: 8 }}>{left.title}</div>

          {(left.hero || left.symbol) && (
            <div style={{ position: "relative", display: "inline-block", marginTop: 14 }}>
              <div style={{ fontFamily: theme.monoFont, fontSize: isVertical ? 32 : 44, fontWeight: 950, color: theme.accentDanger }}>
                {left.hero || left.symbol}{isNumeralDefault ? " = ???" : ""}
              </div>
              <svg width="100%" height="100%" viewBox="0 0 220 60" style={{ position: "absolute", inset: 0 }}>
                <line x1="8" y1="8" x2="212" y2="52" stroke={theme.accentDanger} strokeWidth="7" strokeLinecap="round" strokeDasharray="240" strokeDashoffset={crossProgress} />
                <line x1="212" y1="8" x2="8" y2="52" stroke={theme.accentDanger} strokeWidth="7" strokeLinecap="round" strokeDasharray="240" strokeDashoffset={crossProgress} />
              </svg>
            </div>
          )}

          {leftBullets.length > 0 && (
            <div style={{ display: "flex", flexDirection: "column", gap: 8, marginTop: 14 }}>
              {leftBullets.map((pt) => (
                <div key={pt} style={{ fontSize: 16, color: theme.textMuted }}>{pt}</div>
              ))}
            </div>
          )}
        </div>

        <div
          style={{
            ...getCardSurface(theme, theme.accentSuccess),
            padding: isVertical ? "20px 24px" : "26px 30px",
            opacity: 0.4 + rEnter * 0.6,
            transform: `scale(${0.93 + rEnter * 0.07})`,
          }}
        >
          <div style={{ display: "flex", alignItems: "center", gap: 8, color: theme.accentSuccess, fontSize: 14, fontWeight: 850 }}>
            <CheckCircle2 size={18} />
            {right.tag || "YANGI YONDASHUV"}
          </div>
          <div style={{ fontFamily: theme.headingFont, fontSize: isVertical ? 28 : 32, fontWeight: 900, color: theme.textPrimary, marginTop: 8 }}>{right.title}</div>
          {(right.hero || right.symbol) && (
            <div style={{ fontFamily: theme.monoFont, fontSize: isVertical ? 32 : 44, fontWeight: 950, color: theme.accentSuccess, marginTop: 14 }}>
              {right.hero || right.symbol}
              {isNumeralDefault && (
                <>
                  {" "}= <span style={{ color: theme.accentGold }}>2036</span>
                </>
              )}
            </div>
          )}

          {isNumeralDefault && (
            <div style={{ display: "flex", gap: 8, flexWrap: "wrap", marginTop: 14 }}>
              {["0", "1", "2", "3", "4", "5", "6", "7", "8", "9"].map((d) => (
                <span
                  key={d}
                  style={{
                    width: 34,
                    height: 34,
                    borderRadius: 9,
                    backgroundColor: d === "0" ? "#fbbf24" : "rgba(52, 211, 153, 0.2)",
                    color: d === "0" ? "#081022" : "#a7f3d0",
                    fontFamily: "monospace",
                    fontSize: 18,
                    fontWeight: 900,
                    display: "inline-flex",
                    alignItems: "center",
                    justifyContent: "center",
                  }}
                >
                  {d}
                </span>
              ))}
            </div>
          )}

          {rightBullets.length > 0 && (
            <div style={{ display: "flex", flexDirection: "column", gap: 8, marginTop: 14 }}>
              {rightBullets.map((pt) => (
                <div key={pt} style={{ fontSize: 16, color: theme.textMuted }}>{pt}</div>
              ))}
            </div>
          )}
        </div>
      </div>

      {callout && (
        <div
          style={{
            ...getCardSurface(theme, theme.accentGold),
            padding: isVertical ? "16px 22px" : "20px 38px",
            display: "flex",
            alignItems: "center",
            gap: 24,
            maxWidth: 980,
            opacity: 0.42 + algFocus * 0.58,
            transform: `scale(${0.95 + algFocus * 0.05})`,
          }}
        >
          <BookOpen size={44} color={theme.accentGold} />
          <div>
            {(callout.tag || callout.label) && (
              <div style={{ fontSize: 14, fontWeight: 850, color: theme.accentGold, letterSpacing: "0.12em" }}>
                {callout.tag || callout.label}
              </div>
            )}
            <div style={{ display: "flex", alignItems: "baseline", gap: 20, flexWrap: "wrap", marginTop: 4 }}>
              {callout.formula && (
                <span style={{ fontFamily: theme.monoFont, fontSize: isVertical ? 28 : 34, fontWeight: 950, color: theme.textPrimary }}>
                  {callout.formula}
                </span>
              )}
              <span style={{ fontSize: 18, fontWeight: 700, color: theme.textPrimary }}>{callout.note || callout.value}</span>
            </div>
          </div>
        </div>
      )}
    </AbsoluteFill>
  );
};

/* -------------------------------------------------------------------------- */
/* 4. ROUTE MAP: Large Centered Map Canvas + Smooth Landmark Ramps            */
/* -------------------------------------------------------------------------- */
export const RouteMapScene: React.FC<SceneProps> = ({ scene, themeName }) => {
  const rawFrame = useCurrentFrame();
  const { width, height } = useVideoConfig();
  const isVertical = height > width;
  const theme = resolveTheme(themeName);
  const v = scene.visual || {};
  const stops: Array<{ year: string; city?: string; title?: string; desc: string }> =
    v.stops || v.milestones || [];
  const dur = Math.max(1, scene.durationFrames);
  const frame = Math.min(rawFrame, dur);
  const p = Math.min(1, frame / dur);

  // Generic data-driven timeline for non-geographical storyboards
  if (scene.sceneType === "timeline" && !v.stops) {
    return (
      <AbsoluteFill
        style={{
          display: "flex",
          flexDirection: "column",
          alignItems: "center",
          justifyContent: "center",
          gap: isVertical ? 24 : 30,
          padding: isVertical ? "60px 5%" : "40px 5%",
        }}
      >
        <SceneHeader
          badge={v.badge || "XRONOLOGIYA"}
          heading={v.heading || "Tarixiy rivojlanish yo'li"}
          accent={theme.accentPrimary}
          themeName={themeName}
        />
        <TimelineTrack stops={stops} progress={p} isVertical={isVertical} themeName={themeName} />
      </AbsoluteFill>
    );
  }

  const colors = ["#fbbf24", "#38bdf8", "#a78bfa", "#34d399"];
  const thresholds = [0.0, 0.42, 0.64, 0.78];
  const routeLen = 1150;
  const dashOffset = interpolate(p, [0, 0.88], [routeLen, 0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: Easing.inOut(Easing.quad),
  });

  const coords = [
    { x: 185, y: 245, label: "XORAZM", sub: "780-yil" },
    { x: 470, y: 275, label: "BAG'DOD", sub: "820-yil" },
    { x: 770, y: 170, label: "YEVROPA", sub: "1140-yil" },
    { x: 1065, y: 215, label: "DUNYO", sub: "Bugun" },
  ];

  return (
    <AbsoluteFill
      style={{
        display: "flex",
        flexDirection: "column",
        alignItems: "center",
        justifyContent: "center",
        gap: isVertical ? 24 : 30,
        padding: isVertical ? "70px 5%" : "40px 5%",
      }}
    >
      <SceneHeader
        badge={v.badge || "TARIXIY YO'NALISH"}
        heading={v.heading || "Xorazmdan butun dunyoga"}
        accent="#38bdf8"
      />

      <div
        style={{
          ...CardSurface,
          width: "100%",
          maxWidth: 1380,
          borderRadius: 28,
          border: "2.5px solid rgba(56,189,248,0.55)",
          padding: "26px 32px",
        }}
      >
        <svg viewBox="0 0 1240 370" style={{ width: "100%", height: isVertical ? 280 : 370 }}>
          {[90, 185, 280].map((y) => (
            <line key={y} x1="20" y1={y} x2="1220" y2={y} stroke="rgba(148,163,184,0.1)" strokeWidth="1.5" strokeDasharray="6 6" />
          ))}

          <path d="M 75 140 Q 215 80 340 150 Q 380 250 265 305 Q 125 290 75 140 Z" fill="rgba(251,191,36,0.09)" stroke="rgba(251,191,36,0.4)" strokeWidth="2" />
          <path d="M 380 185 Q 495 150 585 215 Q 570 315 440 315 Q 355 265 380 185 Z" fill="rgba(56,189,248,0.09)" stroke="rgba(56,189,248,0.4)" strokeWidth="2" />
          <path d="M 655 85 Q 825 50 915 145 Q 875 235 720 225 Q 625 170 655 85 Z" fill="rgba(167,139,250,0.09)" stroke="rgba(167,139,250,0.4)" strokeWidth="2" />
          <circle cx="1065" cy="200" r="108" fill="rgba(52,211,153,0.09)" stroke="rgba(52,211,153,0.4)" strokeWidth="2" />
          <ellipse cx="1065" cy="200" rx="108" ry="44" fill="none" stroke="rgba(52,211,153,0.28)" strokeWidth="1.5" />
          <ellipse cx="1065" cy="200" rx="48" ry="108" fill="none" stroke="rgba(52,211,153,0.28)" strokeWidth="1.5" />

          <path d="M 185 245 Q 325 155 470 275 Q 620 120 770 170 Q 920 125 1065 215" fill="none" stroke="rgba(148,163,184,0.25)" strokeWidth="5" strokeDasharray="10 8" />
          <path
            d="M 185 245 Q 325 155 470 275 Q 620 120 770 170 Q 920 125 1065 215"
            fill="none"
            stroke="#fbbf24"
            strokeWidth="6.5"
            strokeLinecap="round"
            strokeDasharray={routeLen}
            strokeDashoffset={dashOffset}
          />

          {coords.map((c, idx) => {
            const th = thresholds[idx];
            const lit = idx === 0 ? 1 : smoothRamp(p, th - 0.06, th + 0.04, 0.35, 1);
            const r = idx === 0 ? 22 : smoothRamp(p, th - 0.06, th + 0.04, 16, 24);
            const col = colors[idx];
            return (
              <g key={idx} opacity={lit}>
                <circle cx={c.x} cy={c.y} r={r} fill="rgba(8,13,28,0.92)" stroke={col} strokeWidth="4" />
                <circle cx={c.x} cy={c.y} r="8" fill={col} />
                <text x={c.x} y={c.y - 36} textAnchor="middle" fill="#ffffff" fontSize="18" fontWeight="900">
                  {c.label}
                </text>
                <text x={c.x} y={c.y + 46} textAnchor="middle" fill={col} fontSize="15" fontWeight="800">
                  {c.sub}
                </text>
              </g>
            );
          })}
        </svg>

        <div
          style={{
            display: "grid",
            gridTemplateColumns: isVertical ? "1fr 1fr" : "repeat(4, 1fr)",
            gap: 18,
            marginTop: 12,
          }}
        >
          {stops.map((st, idx) => {
            const col = colors[idx % colors.length];
            const th = thresholds[idx] ?? 0;
            const lit = idx === 0 ? 1 : smoothRamp(p, th - 0.06, th + 0.04, 0.42, 1);
            return (
              <div
                key={idx}
                style={{
                  borderTop: `3px solid ${col}`,
                  borderRadius: 10,
                  padding: "12px 12px 6px",
                  opacity: lit,
                }}
              >
                <div style={{ display: "flex", alignItems: "center", gap: 6, color: col, fontSize: 14, fontWeight: 900 }}>
                  <MapPin size={15} />
                  {st.year}
                </div>
                <div style={{ fontSize: 23, fontWeight: 900, color: "#ffffff", marginTop: 4 }}>
                  {st.city || st.title}
                </div>
                <div style={{ fontSize: 14, color: "#cbd5e1", marginTop: 4, lineHeight: 1.35 }}>{st.desc}</div>
              </div>
            );
          })}
        </div>
      </div>
    </AbsoluteFill>
  );
};

/* -------------------------------------------------------------------------- */
/* 5. TURING BINARY: Seamless 76px Binary Tape + Centered Architecture        */
/* -------------------------------------------------------------------------- */
export const TuringBinaryScene: React.FC<SceneProps> = ({ scene, themeName }) => {
  const rawFrame = useCurrentFrame();
  const { fps, width, height } = useVideoConfig();
  const isVertical = height > width;
  const theme = resolveTheme(themeName);
  const v = scene.visual || {};
  const nodes: Array<{ title: string; desc: string; tag?: string }> = v.nodes || [];
  const dur = Math.max(1, scene.durationFrames);
  const frame = Math.min(rawFrame, dur);

  // Generic animated node-edge flowchart when sceneType === "flowchart"
  if (scene.sceneType === "flowchart" && !v.show_tape) {
    return (
      <AbsoluteFill
        style={{
          display: "flex",
          flexDirection: "column",
          alignItems: "center",
          justifyContent: "center",
          gap: isVertical ? 26 : 36,
          padding: isVertical ? "60px 5%" : "40px 5%",
        }}
      >
        <SceneHeader
          badge={v.badge || "JARAYON OQIMI"}
          heading={v.heading || "Bosqichma-bosqich mantiq"}
          accent={theme.accentSecondary}
          themeName={themeName}
        />
        <FlowPipelineDiagram
          nodes={nodes}
          isVertical={isVertical}
          palette={[theme.accentSecondary, theme.accentGold, theme.accentPrimary, theme.accentSuccess]}
          themeName={themeName}
        />
      </AbsoluteFill>
    );
  }

  // Exact 76px cell stride (boxSizing: border-box, width: 60 + marginRight: 16)
  const unit = ["0", "1", "0", "1"];
  const cellStep = 76;
  const tape = Array.from({ length: 6 }, () => unit).flat();
  const shift = (frame * 2.2) % (cellStep * unit.length);

  return (
    <AbsoluteFill
      style={{
        display: "flex",
        flexDirection: "column",
        alignItems: "center",
        justifyContent: "center",
        gap: isVertical ? 26 : 34,
        padding: isVertical ? "70px 5%" : "40px 5%",
      }}
    >
      <SceneHeader
        badge={v.badge || "KOMPYUTER DAVRI"}
        heading={v.heading || "Alan Tyuring va 0/1 mantiq tasmasi"}
        accent="#a78bfa"
      />

      <div
        style={{
          display: "flex",
          flexDirection: isVertical ? "column" : "row",
          alignItems: "center",
          justifyContent: "center",
          gap: 24,
          width: "100%",
          maxWidth: 1380,
        }}
      >
        <div
          style={{
            ...CardSurface,
            borderRadius: 22,
            border: "2.5px solid #a78bfa",
            padding: "20px 24px",
            textAlign: "center",
            width: isVertical ? "90%" : 280,
            flexShrink: 0,
          }}
        >
          <svg width="120" height="76" viewBox="0 0 110 72">
            <rect x="8" y="28" width="94" height="36" rx="6" fill="#1e293b" stroke="#a78bfa" strokeWidth="2.5" />
            {[28, 55, 82].map((cx, i) => (
              <g key={i}>
                <circle cx={cx} cy="22" r="13" fill="#fbbf24" />
                <circle cx={cx} cy="22" r="5" fill="#081022" />
              </g>
            ))}
          </svg>
          <div style={{ fontSize: 13, fontWeight: 850, color: "#a78bfa", marginTop: 6 }}>1936-YIL · NAZARIYA</div>
          <div style={{ fontSize: 23, fontWeight: 900, color: "#ffffff" }}>Alan Tyuring</div>
          <div style={{ fontSize: 14, color: "#cbd5e1", marginTop: 4 }}>
            Har qanday algoritmni 0/1 lentada bajarish g'oyasi
          </div>
        </div>

        <div style={{ flex: 1, minWidth: 0, width: isVertical ? "90%" : undefined, display: "flex", flexDirection: "column", gap: 14 }}>
          <div
            style={{
              ...CardSurface,
              position: "relative",
              height: 122,
              borderRadius: 22,
              border: "2.5px solid rgba(167,139,250,0.55)",
              overflow: "hidden",
              display: "flex",
              alignItems: "center",
            }}
          >
            <div
              style={{
                position: "absolute",
                left: "50%",
                transform: "translateX(-50%)",
                width: 74,
                height: 88,
                borderRadius: 14,
                border: "3px solid #fbbf24",
                backgroundColor: "rgba(251,191,36,0.14)",
                zIndex: 5,
              }}
            />
            <div style={{ display: "flex", transform: `translate3d(${-shift}px, 0, 0)` }}>
              {tape.map((bit, i) => (
                <div
                  key={i}
                  style={{
                    boxSizing: "border-box",
                    width: 60,
                    height: 70,
                    marginRight: 16,
                    borderRadius: 12,
                    border: `2px solid ${bit === "1" ? "#38bdf8" : "rgba(148,163,184,0.4)"}`,
                    backgroundColor: bit === "1" ? "rgba(56,189,248,0.18)" : "rgba(15,23,42,0.88)",
                    color: bit === "1" ? "#7dd3fc" : "#cbd5e1",
                    fontFamily: "monospace",
                    fontSize: 36,
                    fontWeight: 900,
                    display: "flex",
                    alignItems: "center",
                    justifyContent: "center",
                    flexShrink: 0,
                  }}
                >
                  {bit}
                </div>
              ))}
            </div>
          </div>

          <div style={{ display: "flex", justifyContent: "space-between", padding: "0 12px", fontSize: 14, fontWeight: 700 }}>
            <span style={{ color: "#94a3b8" }}>0 = O'chirilgan (0V)</span>
            <span style={{ color: "#fbbf24" }}>Ikkilik sanoq (Binary Code)</span>
            <span style={{ color: "#38bdf8" }}>1 = Yoqilgan (5V)</span>
          </div>
        </div>

        <div
          style={{
            ...CardSurface,
            borderRadius: 22,
            border: "2.5px solid #38bdf8",
            padding: "20px 24px",
            textAlign: "center",
            width: isVertical ? "90%" : 280,
            flexShrink: 0,
          }}
        >
          <svg width="120" height="76" viewBox="0 0 110 72">
            <rect x="18" y="10" width="74" height="44" rx="5" fill="#0f172a" stroke="#38bdf8" strokeWidth="2.5" />
            <text x="55" y="38" textAnchor="middle" fill="#38bdf8" fontFamily="monospace" fontSize="16" fontWeight="bold">
              010110
            </text>
            <polygon points="8,56 102,56 108,66 2,66" fill="#334155" />
          </svg>
          <div style={{ fontSize: 13, fontWeight: 850, color: "#38bdf8", marginTop: 6 }}>BUGUN · PROTSESSOR</div>
          <div style={{ fontSize: 23, fontWeight: 900, color: "#ffffff" }}>Kompyuter tili</div>
          <div style={{ fontSize: 14, color: "#cbd5e1", marginTop: 4 }}>
            Soniyada milliardlab mantiqiy amal bajaradi
          </div>
        </div>
      </div>

      <div
        style={{
          display: "grid",
          gridTemplateColumns: isVertical ? "1fr" : `repeat(${Math.min(3, Math.max(1, nodes.length))}, 1fr)`,
          gap: 22,
          width: "100%",
          maxWidth: 1380,
        }}
      >
        {nodes.map((nd, idx) => {
          const s = spring({ frame: Math.max(0, frame - idx * 10), fps, config: { damping: 20, stiffness: 115 } });
          const col = idx === 1 ? "#fbbf24" : idx === 2 ? "#38bdf8" : "#a78bfa";
          return (
            <div
              key={idx}
              style={{
                ...CardSurface,
                borderRadius: 20,
                border: `2px solid ${col}`,
                padding: "20px 24px",
                textAlign: "center",
                opacity: 0.35 + s * 0.65,
                transform: `scale(${0.93 + s * 0.07})`,
              }}
            >
              <div style={{ display: "inline-flex", alignItems: "center", gap: 6, color: col, fontSize: 14, fontWeight: 850 }}>
                {idx === 0 ? <Terminal size={16} /> : <Cpu size={16} />}
                0{idx + 1} · {nd.title.toUpperCase()}
              </div>
              <div style={{ fontSize: 17, color: "#e2e8f0", marginTop: 6 }}>{nd.desc}</div>
            </div>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};

/* -------------------------------------------------------------------------- */
/* 6. MODERN APPS: Smooth Ramped 3-Panel Dashboard (Zero Hard Snaps)          */
/* -------------------------------------------------------------------------- */
export const ModernAppsScene: React.FC<SceneProps> = ({ scene, themeName }) => {
  const rawFrame = useCurrentFrame();
  const { width, height } = useVideoConfig();
  const isVertical = height > width;
  const theme = resolveTheme(themeName);
  const v = scene.visual || {};
  const dur = Math.max(1, scene.durationFrames);
  const frame = Math.min(rawFrame, dur);
  const p = Math.min(1, frame / dur);

  // Smooth overlapping highlight envelopes instead of hard 1-frame module flips
  const f0 = interpolate(p, [0, 0.40, 0.50], [1, 1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.inOut(Easing.cubic) });
  const f1 = interpolate(p, [0.40, 0.50, 0.66, 0.76], [0, 1, 1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.inOut(Easing.cubic) });
  const f2 = interpolate(p, [0.66, 0.76, 1], [0, 1, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.inOut(Easing.cubic) });

  const routeDash = interpolate(p, [0.04, 0.44], [290, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.inOut(Easing.quad) });
  const searchFull = String(v.search_query || "Al-Xorazmiy siri");
  const queryLen = Math.floor(interpolate(p, [0.42, 0.68], [0, searchFull.length + 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }));
  const queryStr = searchFull.slice(0, queryLen);
  const searchPlaceholder = String(v.search_placeholder || (v.search_query ? "..." : "Algoritm..."));
  const searchResultTitle = String(v.search_result_title || "1. Al-Xorazmiy va Algoritmlar");
  const searchResultDesc = String(v.search_result_desc || "100 mlrd+ indeksli sahifa ichidan");
  const aiPulse = 0.55 + 0.45 * Math.sin(frame * 0.16);

  return (
    <AbsoluteFill
      style={{
        display: "flex",
        flexDirection: "column",
        alignItems: "center",
        justifyContent: "center",
        gap: isVertical ? 18 : 36,
        padding: isVertical ? "56px 5%" : "40px 5%",
      }}
    >
      <SceneHeader
        badge={v.badge || "ZAMONAVIY DUNYO"}
        heading={v.heading || "Hayotimizni boshqarayotgan kuchlar"}
        accent={theme.accentPrimary}
        themeName={themeName}
      />

      <div
        style={{
          display: "grid",
          gridTemplateColumns: isVertical ? "1fr" : "repeat(3, 1fr)",
          gap: isVertical ? 18 : 26,
          width: "100%",
          maxWidth: 1440,
        }}
      >
        {/* 1. Maps */}
        <div
          style={{
            ...CardSurface,
            borderRadius: 26,
            border: `2.5px solid rgba(56,189,248,${0.32 + f0 * 0.68})`,
            padding: "26px 26px",
            opacity: 0.62 + f0 * 0.38,
            transform: `scale(${0.98 + f0 * 0.04})`,
          }}
        >
          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
            <span style={{ color: "#38bdf8", fontSize: 13, fontWeight: 850, letterSpacing: "0.1em" }}>1. XARITALAR</span>
            <span style={{ padding: "4px 10px", borderRadius: 99, backgroundColor: "rgba(56,189,248,0.16)", color: "#7dd3fc", fontSize: 12, fontWeight: 800 }}>
              Dijkstra / A*
            </span>
          </div>
          <div style={{ fontSize: 28, fontWeight: 900, color: "#ffffff", marginTop: 6 }}>Eng qisqa yo'l</div>

          <svg viewBox="0 0 280 175" style={{ width: "100%", height: isVertical ? 112 : 175, marginTop: isVertical ? 8 : 14 }}>
            {[40, 100, 160, 220].map((x) => (
              <line key={x} x1={x} y1="12" x2={x} y2="160" stroke="rgba(148,163,184,0.18)" strokeWidth="2" />
            ))}
            {[35, 80, 125].map((y) => (
              <line key={y} x1="15" y1={y} x2="265" y2={y} stroke="rgba(148,163,184,0.18)" strokeWidth="2" />
            ))}
            <rect x="52" y="42" width="38" height="30" rx="5" fill="#1e293b" />
            <rect x="112" y="88" width="38" height="30" rx="5" fill="#1e293b" />
            <rect x="172" y="42" width="38" height="30" rx="5" fill="#1e293b" />
            <path d="M 40 125 L 100 125 L 100 80 L 160 80 L 160 35 L 220 35" fill="none" stroke="rgba(251,191,36,0.22)" strokeWidth="5" />
            <path
              d="M 40 125 L 100 125 L 100 80 L 160 80 L 160 35 L 220 35"
              fill="none"
              stroke="#fbbf24"
              strokeWidth="5.5"
              strokeLinecap="round"
              strokeDasharray="290"
              strokeDashoffset={routeDash}
            />
            <circle cx="40" cy="125" r="8" fill="#38bdf8" />
            <circle cx="220" cy="35" r="9" fill="#f43f5e" />
          </svg>

          <div style={{ display: "flex", justifyContent: "space-between", marginTop: 12, paddingTop: 12, borderTop: "1px solid rgba(148,163,184,0.2)" }}>
            <span style={{ fontSize: 15, color: "#cbd5e1" }}>Tirbandliksiz marshrut</span>
            <span style={{ fontSize: 15, fontWeight: 850, color: "#34d399" }}>-32% vaqt</span>
          </div>
        </div>

        {/* 2. Search */}
        <div
          style={{
            ...CardSurface,
            borderRadius: 26,
            border: `2.5px solid rgba(251,191,36,${0.32 + f1 * 0.68})`,
            padding: "26px 26px",
            opacity: 0.62 + f1 * 0.38,
            transform: `scale(${0.98 + f1 * 0.04})`,
          }}
        >
          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
            <span style={{ color: "#fbbf24", fontSize: 13, fontWeight: 850, letterSpacing: "0.1em" }}>2. INTERNET QIDIRUVI</span>
            <span style={{ padding: "4px 10px", borderRadius: 99, backgroundColor: "rgba(251,191,36,0.16)", color: "#fde047", fontSize: 12, fontWeight: 800 }}>
              PageRank
            </span>
          </div>
          <div style={{ fontSize: 28, fontWeight: 900, color: "#ffffff", marginTop: 6 }}>Milliardslab sahifa</div>

          <div style={{ marginTop: isVertical ? 12 : 22, display: "flex", flexDirection: "column", gap: isVertical ? 10 : 14, minHeight: isVertical ? 110 : 165 }}>
            <div
              style={{
                borderRadius: 999,
                border: "2px solid #fbbf24",
                backgroundColor: "#0f172a",
                padding: "12px 18px",
                display: "flex",
                alignItems: "center",
                gap: 10,
                color: "#ffffff",
                fontSize: 17,
                fontWeight: 750,
              }}
            >
              <Search size={19} color="#fbbf24" />
              <span>{queryStr || searchPlaceholder}</span>
            </div>
            <div style={{ padding: "10px 14px", borderRadius: 12, backgroundColor: "rgba(56,189,248,0.14)", border: "1px solid rgba(56,189,248,0.4)" }}>
              <div style={{ fontSize: 13, fontWeight: 800, color: "#7dd3fc" }}>{searchResultTitle}</div>
              <div style={{ fontSize: 12, color: "#94a3b8", marginTop: 2 }}>{searchResultDesc}</div>
            </div>
            <div style={{ height: 14, borderRadius: 6, backgroundColor: "rgba(148,163,184,0.2)", width: "78%" }} />
          </div>

          <div style={{ display: "flex", justifyContent: "space-between", marginTop: 12, paddingTop: 12, borderTop: "1px solid rgba(148,163,184,0.2)" }}>
            <span style={{ fontSize: 15, color: "#cbd5e1" }}>Aniq saralash</span>
            <span style={{ fontSize: 15, fontWeight: 850, color: "#fbbf24" }}>0.02 soniya</span>
          </div>
        </div>

        {/* 3. AI */}
        <div
          style={{
            ...CardSurface,
            borderRadius: 26,
            border: `2.5px solid rgba(167,139,250,${0.32 + f2 * 0.68})`,
            padding: "26px 26px",
            opacity: 0.62 + f2 * 0.38,
            transform: `scale(${0.98 + f2 * 0.04})`,
          }}
        >
          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
            <span style={{ color: "#a78bfa", fontSize: 13, fontWeight: 850, letterSpacing: "0.1em" }}>3. SUN'IY INTELLEKT</span>
            <span style={{ padding: "4px 10px", borderRadius: 99, backgroundColor: "rgba(167,139,250,0.16)", color: "#ddd6fe", fontSize: 12, fontWeight: 800 }}>
              Deep Learning
            </span>
          </div>
          <div style={{ fontSize: 28, fontWeight: 900, color: "#ffffff", marginTop: 6 }}>Aqlli neyron tarmoq</div>

          <svg viewBox="0 0 280 175" style={{ width: "100%", height: isVertical ? 112 : 175, marginTop: isVertical ? 8 : 14 }}>
            {[45, 130].map((y1) =>
              [35, 88, 140].map((y2) => (
                <line key={`${y1}-${y2}`} x1="50" y1={y1} x2="140" y2={y2} stroke="#a78bfa" strokeWidth="2.2" opacity={0.45 + f2 * 0.55 * aiPulse} />
              ))
            )}
            {[35, 88, 140].map((y2) => (
              <line key={y2} x1="140" y1={y2} x2="230" y2="88" stroke="#34d399" strokeWidth="2.8" opacity={0.45 + f2 * 0.55 * aiPulse} />
            ))}
            {[45, 130].map((y) => (
              <circle key={y} cx="50" cy={y} r="13" fill="#38bdf8" />
            ))}
            {[35, 88, 140].map((y) => (
              <circle key={y} cx="140" cy={y} r="13" fill="#a78bfa" />
            ))}
            <circle cx="230" cy="88" r="16" fill="#34d399" />
          </svg>

          <div style={{ display: "flex", justifyContent: "space-between", marginTop: 12, paddingTop: 12, borderTop: "1px solid rgba(148,163,184,0.2)" }}>
            <span style={{ fontSize: 15, color: "#cbd5e1" }}>Tibbiyot · Tarjima · Fan</span>
            <span style={{ fontSize: 15, fontWeight: 850, color: "#a78bfa" }}>ML / AI</span>
          </div>
        </div>
      </div>
    </AbsoluteFill>
  );
};

/* -------------------------------------------------------------------------- */
/* 7. OUTRO: Smooth Centered Summary (Zero Unsolicited Subscribe CTAs)         */
/* -------------------------------------------------------------------------- */
export const OutroScene: React.FC<SceneProps> = ({ scene, themeName }) => {
  const rawFrame = useCurrentFrame();
  const { fps, width, height } = useVideoConfig();
  const isVertical = height > width;
  const theme = resolveTheme(themeName);
  const v = scene.visual || {};
  const takeaways: string[] = v.takeaways || [];
  const dur = Math.max(1, scene.durationFrames);
  const frame = Math.min(rawFrame, dur);
  const p = Math.min(1, frame / dur);

  const isEditorialWhite = theme.backdropPattern === "chevron";
  const isBrandWeave = theme.backdropPattern === "weave";
  const isPinboard = theme.backdropPattern === "pinboard";
  const enter = spring({ frame, fps, config: { damping: theme.springDamping, stiffness: theme.springStiffness } });
  const subReveal = smoothRamp(p, 0.56, 0.68, 0, 1);
  const ctaText = typeof v.cta === "string" ? v.cta.trim() : "";
  const showBridge = v.show_bridge !== false;

  if (isPinboard) {
    const rawTitle = String(v.title || "Strategiya — Asosiy Natija");
    const icons = [Target, TrendingUp, CheckCircle2];
    return (
      <AbsoluteFill
        style={{
          display: "flex",
          flexDirection: "column",
          alignItems: "center",
          justifyContent: "center",
          padding: isVertical ? "74px 7%" : "52px 10%",
          textAlign: "center",
        }}
      >
        <div
          style={{
            position: "relative",
            width: isVertical ? "92%" : 660,
            maxWidth: "94%",
            backgroundColor: "#6e7175",
            borderRadius: 4,
            padding: isVertical ? "44px 30px 34px" : "46px 46px 36px",
            boxShadow: "0 28px 60px rgba(17, 17, 19, 0.30)",
            opacity: 0.35 + enter * 0.65,
            transform: `translate3d(0, ${(1 - enter) * 18}px, 0) scale(${0.94 + enter * 0.06})`,
            textAlign: "left",
          }}
        >
          <RedPushpin
            size={44}
            style={{ position: "absolute", top: -18, left: "50%", transform: "translateX(-50%)" }}
          />
          <div
            style={{
              fontFamily: theme.headingFont,
              fontSize: isVertical ? 40 : 48,
              fontWeight: 900,
              letterSpacing: "-0.04em",
              color: "#ffffff",
              lineHeight: 1.04,
              textAlign: "center",
            }}
          >
            {rawTitle}
          </div>
          <div
            style={{
              height: 5,
              width: "100%",
              backgroundColor: "#18181b",
              margin: isVertical ? "16px 0 20px" : "18px 0 22px",
            }}
          />

          <div style={{ display: "flex", flexDirection: "column", gap: 14 }}>
            {(takeaways.length > 0 ? takeaways : [v.subtitle || "Tez start", "Aniq strategiya"]).map((tk, i) => {
              const Icon = icons[i % icons.length];
              const rowEnter = spring({
                frame: Math.max(0, frame - 8 - i * 6),
                fps,
                config: { damping: theme.springDamping, stiffness: theme.springStiffness },
              });
              return (
                <div
                  key={i}
                  style={{
                    display: "flex",
                    alignItems: "center",
                    gap: 14,
                    opacity: 0.3 + rowEnter * 0.7,
                    transform: `translate3d(${(1 - rowEnter) * 16}px, 0, 0)`,
                  }}
                >
                  <Icon size={isVertical ? 28 : 30} color="#111113" strokeWidth={2.4} style={{ flexShrink: 0 }} />
                  <span
                    style={{
                      fontFamily: theme.bodyFont,
                      fontSize: isVertical ? 24 : 26,
                      fontWeight: 600,
                      letterSpacing: "-0.025em",
                      color: "#ffffff",
                      lineHeight: 1.2,
                    }}
                  >
                    {tk}
                  </span>
                </div>
              );
            })}
          </div>

          {v.subtitle && takeaways.length > 0 && (
            <div
              style={{
                marginTop: 18,
                paddingTop: 12,
                borderTop: "1px solid rgba(255,255,255,0.22)",
                fontFamily: theme.monoFont,
                fontSize: 13,
                fontWeight: 700,
                color: "#f4f4f5",
                textAlign: "center",
                letterSpacing: "0.04em",
              }}
            >
              {v.subtitle}
            </div>
          )}
        </div>
      </AbsoluteFill>
    );
  }

  if (isBrandWeave) {
    return (
      <AbsoluteFill
        style={{
          display: "flex",
          flexDirection: "column",
          alignItems: "center",
          justifyContent: "center",
          gap: isVertical ? 22 : 26,
          padding: isVertical ? "72px 7%" : "56px 10%",
          textAlign: "center",
        }}
      >
        <div
          style={{
            padding: "5px 14px",
            backgroundColor: theme.accentPrimary,
            color: "#ffffff",
            fontFamily: theme.monoFont,
            fontSize: 13,
            fontWeight: 800,
            letterSpacing: "0.1em",
            textTransform: "uppercase",
            opacity: enter,
          }}
        >
          {v.badge || "XULOSA"}
        </div>

        <div
          style={{
            fontFamily: theme.headingFont,
            fontSize: isVertical ? 50 : 66,
            fontWeight: 900,
            letterSpacing: "-0.045em",
            color: theme.textPrimary,
            lineHeight: 1.02,
            maxWidth: 960,
            textShadow: "0 0 32px rgba(255,255,255,0.34)",
            opacity: 0.35 + enter * 0.65,
            transform: `translate3d(0, ${(1 - enter) * 16}px, 0)`,
          }}
        >
          {v.title || "BREND — STRATEGIYA NATIJASI"}
        </div>

        {v.subtitle && (
          <div
            style={{
              fontFamily: theme.bodyFont,
              fontSize: isVertical ? 22 : 24,
              fontWeight: 500,
              letterSpacing: "-0.025em",
              color: theme.textMuted,
              maxWidth: 820,
              lineHeight: 1.35,
              opacity: enter,
            }}
          >
            {v.subtitle}
          </div>
        )}

        {takeaways.length > 0 && (
          <div style={{ display: "flex", flexWrap: "wrap", justifyContent: "center", gap: 10, marginTop: 6 }}>
            {takeaways.map((tk, i) => (
              <span
                key={i}
                style={{
                  ...getCardSurface(theme),
                  padding: "8px 18px",
                  fontFamily: theme.monoFont,
                  fontSize: 14,
                  fontWeight: 700,
                  color: theme.textPrimary,
                }}
              >
                {tk}
              </span>
            ))}
          </div>
        )}
      </AbsoluteFill>
    );
  }

  if (isEditorialWhite) {
    const arrowLen = 220;
    const arrowDash = interpolate(p, [0.18, 0.65], [arrowLen, 0], {
      extrapolateLeft: "clamp",
      extrapolateRight: "clamp",
      easing: Easing.inOut(Easing.cubic),
    });
    return (
      <AbsoluteFill
        style={{
          display: "flex",
          flexDirection: "column",
          alignItems: "center",
          justifyContent: "center",
          gap: isVertical ? 22 : 28,
          padding: isVertical ? "60px 6%" : "40px 6%",
          textAlign: "center",
        }}
      >
        <div
          style={{
            fontFamily: theme.headingFont,
            fontStyle: "italic",
            fontWeight: 500,
            fontSize: isVertical ? 36 : 42,
            color: theme.textPrimary,
            opacity: enter,
          }}
        >
          {v.badge || "XULOSA"}
        </div>

        <svg width="96" height="80" viewBox="0 0 110 92">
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

        <div
          style={{
            ...getCardSurface(theme),
            padding: isVertical ? "28px 26px" : "36px 54px",
            width: "100%",
            maxWidth: 940,
            opacity: 0.4 + enter * 0.6,
            transform: `scale(${0.94 + enter * 0.06})`,
          }}
        >
          <div
            style={{
              fontFamily: theme.headingFont,
              fontStyle: "italic",
              fontWeight: 900,
              fontSize: isVertical ? 48 : 62,
              color: theme.textPrimary,
              lineHeight: 1.08,
            }}
          >
            {v.title || "DIZAYN — SUKUTDAGI TIL"}
          </div>
          {v.subtitle && (
            <div
              style={{
                marginTop: 14,
                fontFamily: theme.bodyFont,
                fontStyle: "italic",
                fontSize: isVertical ? 23 : 26,
                color: theme.textMuted,
                lineHeight: 1.38,
              }}
            >
              {v.subtitle}
            </div>
          )}
          {takeaways.length > 0 && (
            <div style={{ marginTop: 22, display: "flex", flexWrap: "wrap", justifyContent: "center", gap: 12 }}>
              {takeaways.map((tk, i) => (
                <span
                  key={i}
                  style={{
                    padding: "8px 20px",
                    borderRadius: 999,
                    backgroundColor: "#f4f4f5",
                    border: "1px solid rgba(24,24,27,0.12)",
                    color: theme.textPrimary,
                    fontSize: 16,
                    fontWeight: 700,
                    fontStyle: "italic",
                  }}
                >
                  {tk}
                </span>
              ))}
            </div>
          )}
        </div>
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
        gap: isVertical ? 26 : 34,
        padding: isVertical ? "56px 5%" : "40px 5%",
      }}
    >
      <SceneHeader
        badge={v.badge || "XULOSA"}
        heading={v.title || "MANTIQ — KELAJAK TILI"}
        accent={theme.accentGold}
        themeName={themeName}
      />

      <div
        style={{
          ...getCardSurface(theme, theme.accentGold),
          padding: isVertical ? "24px 24px" : "34px 52px",
          textAlign: "center",
          width: "100%",
          maxWidth: 960,
          opacity: 0.45 + enter * 0.55,
          transform: `scale(${0.94 + enter * 0.06})`,
        }}
      >
        {showBridge && (
          <div style={{ display: "flex", justifyContent: "center", alignItems: "center", gap: 36, marginBottom: 22 }}>
            <div style={{ textAlign: "center" }}>
              <svg width="78" height="78" viewBox="0 0 78 78">
                <path d="M 14 70 L 14 36 Q 39 6 64 36 L 64 70" fill="none" stroke={theme.accentGold} strokeWidth="5" />
                <circle cx="39" cy="40" r="10" fill={theme.accentGold} />
              </svg>
              <div style={{ fontSize: 13, fontWeight: 800, color: theme.accentGold }}>
                {v.left_label || "780 · XORAZM"}
              </div>
            </div>

            <div style={{ display: "flex", flexDirection: "column", alignItems: "center", gap: 4 }}>
              <span style={{ fontFamily: theme.monoFont, fontSize: 14, fontWeight: 800, color: theme.accentPrimary }}>
                {v.span_label || "1200+ YIL"}
              </span>
              <ArrowRight size={32} color={theme.accentPrimary} />
            </div>

            <div style={{ textAlign: "center" }}>
              <Globe size={66} color={theme.accentPrimary} />
              <div style={{ fontSize: 13, fontWeight: 800, color: theme.accentPrimary, marginTop: 8 }}>
                {v.right_label || "RAQAMLI KELAJAK"}
              </div>
            </div>
          </div>
        )}

        {v.subtitle && (
          <div style={{ fontSize: isVertical ? 23 : 26, fontWeight: 650, color: theme.textPrimary, lineHeight: 1.38 }}>
            {v.subtitle}
          </div>
        )}

        {takeaways.length > 0 && (
          <div style={{ marginTop: 22, display: "flex", flexWrap: "wrap", justifyContent: "center", gap: 12 }}>
            {takeaways.map((tk, i) => (
              <div
                key={i}
                style={{
                  padding: "9px 20px",
                  borderRadius: 999,
                  border: `2px solid ${theme.accentPrimary}`,
                  backgroundColor: theme.badgeBg,
                  color: theme.accentPrimary,
                  fontSize: 17,
                  fontWeight: 800,
                }}
              >
                {tk}
              </div>
            ))}
          </div>
        )}
      </div>

      {ctaText && (
        <div
          style={{
            display: "flex",
            alignItems: "center",
            gap: 14,
            padding: "16px 38px",
            borderRadius: 999,
            backgroundColor: theme.badgeBg,
            border: `2.5px solid ${theme.accentGold}`,
            boxShadow: theme.cardShadow,
            opacity: subReveal,
            transform: `scale(${0.90 + subReveal * 0.10})`,
          }}
        >
          <Sparkles size={28} color={theme.accentGold} />
          <span style={{ fontSize: 28, fontWeight: 900, color: theme.textPrimary, letterSpacing: "0.04em" }}>
            {ctaText}
          </span>
        </div>
      )}
    </AbsoluteFill>
  );
};
