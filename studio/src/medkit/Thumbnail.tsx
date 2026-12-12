/**
 * MedThumbnail: YouTube cover for a MedKit film, drawn with the film's own art (no third-party footage).
 * Audience-first: older men with the condition. One question they recognise, one answer, three
 * concrete benefits; huge type (readable on a phone at 160 px wide), max ~12 words.
 *
 * Render (4K): npx remotion still src/index.ts MedThumbnail out.png --frame=59 --scale=2 --props='{"variant":"question"}'
 * Frame 59: the art's draw-in and the icon pops have settled (SceneClock durFrames = 50).
 */
import React from "react";
import { BedDouble, Briefcase, Clock, Moon, Zap } from "lucide-react";
import { AbsoluteFill, Img, staticFile } from "remotion";
import { MedIcon } from "./art/icons";
import { Anatomy } from "./art/heroes";
import { FONT_HEAD } from "./theme";
import { SceneClock } from "./ui/kit";

/** Layouts for the film's ONE cover (default question):
 *  question = the symptom question (dark), solution = before → after (light), recovery = recovery numbers (yellow),
 *  process = "how the operation goes" (dark; the step-by-step footage film). */
export type ThumbVariant = "question" | "solution" | "recovery" | "process";
export const THUMB_VARIANTS: ThumbVariant[] = ["question", "solution", "recovery", "process"];
/** brandName: channel name pill top-left; logo: optional round logo in public/ beside it (no logo); localTag: ribbon on the art (the operation name). */
export type ThumbProps = { variant?: ThumbVariant; logo?: string; localTag?: string; brandName?: string };


const NAVY = "#0b2350";
const NAVY2 = "#163f8c";
const YELLOW = "#ffd21f";
const RED = "#e11d2e";
const GREEN = "#16a34a";
const INK = "#0f172a";

const Check: React.FC<{ size: number; bg?: string }> = ({ size, bg = GREEN }) => (
  <svg width={size} height={size} viewBox="0 0 24 24" style={{ flex: "none" }}>
    <circle cx="12" cy="12" r="12" fill={bg} />
    <path d="M6.5 12.5l3.6 3.6 7.4-8" stroke="#fff" strokeWidth={3} fill="none" strokeLinecap="round" strokeLinejoin="round" />
  </svg>
);

const Benefits: React.FC<{ dark: boolean }> = ({ dark }) => (
  <div style={{ display: "flex", gap: 22 }}>
    {["Кесиксиз", "Кам қон", "1–2 кунда уйга"].map((t) => (
      <div
        key={t}
        style={{
          display: "flex",
          alignItems: "center",
          gap: 14,
          padding: "14px 26px 14px 16px",
          borderRadius: 999,
          background: dark ? "rgba(255,255,255,0.12)" : "#ffffff",
          border: dark ? "2px solid rgba(255,255,255,0.28)" : "2px solid #cbd5e1",
          boxShadow: dark ? undefined : "0 10px 24px -14px rgba(15,23,42,0.35)",
          color: dark ? "#fff" : INK,
          fontFamily: FONT_HEAD,
          fontWeight: 800,
          fontSize: 40,
          lineHeight: 1,
          whiteSpace: "nowrap",
        }}
      >
        <Check size={42} />
        {t}
      </div>
    ))}
  </div>
);

const Pill: React.FC<{ text: string; bg: string; color?: string; size?: number }> = ({ text, bg, color = "#fff", size = 44 }) => (
  <div
    style={{
      alignSelf: "flex-start",
      padding: "12px 28px",
      borderRadius: 14,
      background: bg,
      color,
      fontFamily: FONT_HEAD,
      fontWeight: 900,
      fontSize: size,
      letterSpacing: 1,
      lineHeight: 1,
    }}
  >
    {text}
  </div>
);

const Logo: React.FC<{ src?: string; size: number }> = ({ src, size }) =>
  src ? (
    <Img
      src={staticFile(src)}
      style={{ width: size, height: size, borderRadius: "50%", border: `${Math.round(size * 0.05)}px solid #fff`, boxShadow: "0 12px 28px -10px rgba(0,0,0,0.5)", flex: "none" }}
    />
  ) : null;

const BrandRow: React.FC<{ logo?: string; pill: React.ReactNode }> = ({ logo, pill }) => (
  <div style={{ display: "flex", alignItems: "center", gap: 26 }}>
    <Logo src={logo} size={128} />
    {pill}
  </div>
);

const Ribbon: React.FC<{ text?: string }> = ({ text }) =>
  text ? (
    <div
      style={{
        position: "absolute",
        left: "50%",
        bottom: -34,
        translate: "-50% 0",
        padding: "16px 36px",
        borderRadius: 16,
        background: RED,
        color: "#fff",
        fontFamily: FONT_HEAD,
        fontWeight: 900,
        fontSize: 52,
        lineHeight: 1,
        whiteSpace: "nowrap",
        boxShadow: "0 14px 30px -12px rgba(0,0,0,0.55)",
      }}
    >
      {text}
    </div>
  ) : null;

/** Anatomy hero on a white disc: enlarged prostate squeezing the urethra (growth 1) or freed (growth 0). */
const AnatomyDisc: React.FC<{ size: number; growth: number; check?: boolean; ring: string }> = ({ size, growth, check, ring }) => (
  <div
    style={{
      width: size,
      height: size,
      borderRadius: "50%",
      background: "#ffffff",
      border: `${Math.round(size * 0.022)}px solid ${ring}`,
      boxShadow: "0 30px 60px -20px rgba(0,0,0,0.45)",
      overflow: "hidden",
      position: "relative",
    }}
  >
    <div style={{ position: "absolute", left: "2%", top: "5%", width: "100%", height: "100%" }}>
      <Anatomy params={{ growth, labels: {}, check: !!check }} uid={`th-${growth}`} />
    </div>
  </div>
);

/** Variant 1, the question: dark, high-contrast, the night symptom the narration opens with. */
const Savol: React.FC<ThumbProps> = ({ logo, localTag, brandName }) => (
  <AbsoluteFill style={{ background: `radial-gradient(120% 120% at 75% 40%, ${NAVY2} 0%, ${NAVY} 60%, #06142f 100%)`, display: "flex", flexDirection: "row", alignItems: "center", justifyContent: "center", gap: 80 }}>
    <div style={{ display: "flex", flexDirection: "column", justifyContent: "center", gap: 38 }}>
      <BrandRow logo={logo} pill={<Pill text={brandName ?? ""} bg={RED} />} />
      <div style={{ fontFamily: FONT_HEAD, fontWeight: 900, color: "#fff", fontSize: 112, lineHeight: 1.04, textTransform: "uppercase", whiteSpace: "nowrap" }}>
        Кечаси тез-тез
        <br />
        ҳожатга
        <br />
        <span style={{ color: YELLOW }}>турасизми?</span>
      </div>
      <div
        style={{
          alignSelf: "flex-start",
          display: "flex",
          alignItems: "center",
          gap: 20,
          padding: "20px 34px 20px 22px",
          borderRadius: 18,
          background: YELLOW,
          color: INK,
          fontFamily: FONT_HEAD,
          fontWeight: 900,
          fontSize: 58,
          lineHeight: 1,
        }}
      >
        <Check size={60} bg={GREEN} />
        ЛАЗЕР БИЛАН ДАВОЛАШ
      </div>
      <Benefits dark />
    </div>
    <div style={{ position: "relative", flex: "none" }}>
      <AnatomyDisc size={640} growth={1} ring={YELLOW} />
      <Ribbon text={localTag} />
      <div style={{ position: "absolute", right: -30, top: -40, width: 200, height: 200 }}>
        <MedIcon name="moon_night" accent="#d97706" style={{ width: "100%", height: "100%", filter: "drop-shadow(0 16px 26px rgba(0,0,0,0.45))" }} />
      </div>
    </div>
  </AbsoluteFill>
);

/** Variant 2, the answer: light (the film's look), before → after anatomy. */
const Yechim: React.FC<ThumbProps> = ({ logo, localTag, brandName }) => (
  <AbsoluteFill style={{ background: "linear-gradient(180deg, #f8fafc 0%, #e2e8f0 100%)", display: "flex", flexDirection: "row", alignItems: "center", justifyContent: "center", gap: 80 }}>
    <div style={{ display: "flex", flexDirection: "column", justifyContent: "center", gap: 34 }}>
      <BrandRow logo={logo} pill={<Pill text={brandName ?? ""} bg={NAVY2} />} />
      <div style={{ fontFamily: FONT_HEAD, fontWeight: 900, color: INK, fontSize: 92, lineHeight: 1.04, textTransform: "uppercase", whiteSpace: "nowrap" }}>
        Простата
        <br />
        <span style={{ color: RED }}>катталашганми?</span>
      </div>
      <div
        style={{
          alignSelf: "flex-start",
          padding: "22px 36px",
          borderRadius: 20,
          background: NAVY,
          color: "#fff",
          fontFamily: FONT_HEAD,
          fontWeight: 900,
          fontSize: 62,
          lineHeight: 1.08,
        }}
      >
        КЕСМАСДАН,
        <br />
        <span style={{ color: YELLOW }}>ЛАЗЕР БИЛАН</span> ОЛИНАДИ
      </div>
      <Benefits dark={false} />
    </div>
    <div style={{ flex: "none", display: "flex", flexDirection: "column", justifyContent: "center", alignItems: "center", gap: 70 }}>
    <div style={{ display: "flex", alignItems: "center", gap: 6 }}>
      {[
        { g: 1, label: "ОЛДИН", col: RED, check: false },
        { g: 0, label: "КЕЙИН", col: GREEN, check: true },
      ].map((p, i) => (
        <React.Fragment key={p.label}>
          {i === 1 ? (
            <svg width={70} height={70} viewBox="0 0 24 24">
              <path d="M4 12h14M13 6l6 6-6 6" stroke={INK} strokeWidth={3.2} fill="none" strokeLinecap="round" strokeLinejoin="round" />
            </svg>
          ) : null}
          <div style={{ display: "flex", flexDirection: "column", alignItems: "center", gap: 22 }}>
            <AnatomyDisc size={290} growth={p.g} ring={p.col} />
            <Pill text={p.label} bg={p.col} size={46} />
          </div>
        </React.Fragment>
      ))}
    </div>
    {localTag ? <div style={{ position: "relative", height: 50, width: 10 }}><Ribbon text={localTag} /></div> : null}
    </div>
  </AbsoluteFill>
);

/** Variant 3, the recovery numbers: bright yellow, three facts from the film (result + recovery scenes). */
const STATS = [
  { Icon: Clock, big: "1–2 СОАТ", small: "амалиёт давом этади" },
  { Icon: BedDouble, big: "1–2 КУН", small: "шифохонада" },
  { Icon: Briefcase, big: "1–2 ҲАФТА", small: "ишга қайтиш" },
];
const Tiklanish: React.FC<ThumbProps> = ({ logo, localTag, brandName }) => (
  <AbsoluteFill
    style={{
      background: `radial-gradient(110% 110% at 30% 30%, #ffe45c 0%, ${YELLOW} 55%, #f5b800 100%)`,
      display: "flex",
      flexDirection: "row",
      alignItems: "center",
      justifyContent: "center",
      gap: 80,
    }}
  >
    <div style={{ display: "flex", flexDirection: "column", justifyContent: "center", gap: 38 }}>
      <BrandRow logo={logo} pill={<Pill text={brandName ?? ""} bg={NAVY} />} />
      <div style={{ fontFamily: FONT_HEAD, fontWeight: 900, color: NAVY, fontSize: 112, lineHeight: 1.04, textTransform: "uppercase", whiteSpace: "nowrap" }}>
        Амалиётдан
        <br />
        кейин қачон
        <br />
        <span style={{ color: RED }}>тузаласиз?</span>
      </div>
      {localTag ? <Pill text={localTag} bg={RED} size={56} /> : null}
    </div>
    <div style={{ flex: "none", display: "flex", flexDirection: "column", gap: 26 }}>
      {STATS.map(({ Icon, big, small }) => (
        <div
          key={big}
          style={{
            display: "flex",
            alignItems: "center",
            gap: 28,
            padding: "24px 40px 24px 28px",
            borderRadius: 28,
            background: "#ffffff",
            boxShadow: "0 22px 40px -20px rgba(80,50,0,0.55)",
          }}
        >
          <div style={{ width: 120, height: 120, borderRadius: "50%", background: NAVY, display: "flex", alignItems: "center", justifyContent: "center", flex: "none" }}>
            <Icon size={68} color="#fff" strokeWidth={2.4} />
          </div>
          <div style={{ display: "flex", flexDirection: "column", gap: 8 }}>
            <div style={{ fontFamily: FONT_HEAD, fontWeight: 900, fontSize: 72, lineHeight: 1, color: NAVY, whiteSpace: "nowrap" }}>{big}</div>
            <div style={{ fontFamily: FONT_HEAD, fontWeight: 800, fontSize: 38, lineHeight: 1, color: "#475569", whiteSpace: "nowrap" }}>{small}</div>
          </div>
        </div>
      ))}
    </div>
  </AbsoluteFill>
);

/** Variant 4, the procedure walk-through ("HoLEP амалиёти қандай ўтади?"): the footage film's navy look,
 *  two facts from that film's narration (1–2 hours; one night in hospital), own anatomy art + laser badge. */
const PROC_STATS = [
  { Icon: Clock, big: "1–2 СОАТ", small: "амалиёт" },
  { Icon: Moon, big: "1 КЕЧА", small: "шифохонада" },
];
const Jarayon: React.FC<ThumbProps> = ({ logo, brandName }) => (
  <AbsoluteFill style={{ background: `radial-gradient(120% 120% at 75% 40%, ${NAVY2} 0%, ${NAVY} 60%, #06142f 100%)`, display: "flex", flexDirection: "row", alignItems: "center", justifyContent: "center", gap: 80 }}>
    <div style={{ display: "flex", flexDirection: "column", justifyContent: "center", gap: 40 }}>
      <BrandRow logo={logo} pill={<Pill text={brandName ?? ""} bg={RED} />} />
      <div style={{ fontFamily: FONT_HEAD, fontWeight: 900, color: "#fff", fontSize: 98, lineHeight: 1.04, whiteSpace: "nowrap" }}>
        HoLEP АМАЛИЁТИ
        <br />
        <span style={{ color: YELLOW }}>ҚАНДАЙ ЎТАДИ?</span>
      </div>
      <div style={{ display: "flex", gap: 26 }}>
        {PROC_STATS.map(({ Icon, big, small }) => (
          <div key={big} style={{ display: "flex", alignItems: "center", gap: 20, padding: "18px 32px 18px 18px", borderRadius: 24, background: YELLOW, boxShadow: "0 20px 36px -18px rgba(0,0,0,0.6)" }}>
            <div style={{ width: 84, height: 84, borderRadius: "50%", background: NAVY, display: "flex", alignItems: "center", justifyContent: "center", flex: "none" }}>
              <Icon size={48} color={YELLOW} strokeWidth={2.6} />
            </div>
            <div style={{ display: "flex", flexDirection: "column", gap: 6 }}>
              <div style={{ fontFamily: FONT_HEAD, fontWeight: 900, fontSize: 56, lineHeight: 1, color: NAVY, whiteSpace: "nowrap" }}>{big}</div>
              <div style={{ fontFamily: FONT_HEAD, fontWeight: 800, fontSize: 32, lineHeight: 1, color: NAVY, whiteSpace: "nowrap" }}>{small}</div>
            </div>
          </div>
        ))}
      </div>
    </div>
    <div style={{ position: "relative", flex: "none" }}>
      <AnatomyDisc size={640} growth={1} ring={YELLOW} />
      <Ribbon text="ҚАДАМ-БА-ҚАДАМ" />
      <div style={{ position: "absolute", right: -30, top: -40, width: 200, height: 200, borderRadius: "50%", background: GREEN, border: "8px solid #fff", display: "flex", alignItems: "center", justifyContent: "center", boxShadow: "0 16px 30px -10px rgba(0,0,0,0.5)" }}>
        <Zap size={100} color="#fff" fill={YELLOW} strokeWidth={2} />
      </div>
    </div>
  </AbsoluteFill>
);

export const MedThumbnail: React.FC<ThumbProps> = ({ variant = "question", logo, localTag = "HoLEP АМАЛИЁТИ", brandName = "ПРОСТАТА БЕЗИ АДЕНОМАСИ" }) => (
  <SceneClock.Provider value={{ durFrames: 50 }}>
    {variant === "solution" ? (
      <Yechim logo={logo} localTag={localTag} brandName={brandName} />
    ) : variant === "process" ? (
      <Jarayon logo={logo} localTag={localTag} brandName={brandName} />
    ) : variant === "recovery" ? (
      <Tiklanish logo={logo} localTag={localTag} brandName={brandName} />
    ) : (
      <Savol logo={logo} localTag={localTag} brandName={brandName} />
    )}
  </SceneClock.Provider>
);
