/**
 * ClinicCard: the clinic contact end card of every film.
 *
 * - Same look as the film it closes: theme "light" = MedKit (MedExplainer),
 *   theme "premium" = DocFilm (white, black type, champagne gold).
 * - Fully voiced (the films' ElevenLabs voice, src/films/clinic_card.py): each row appears when its line
 *   starts and is highlighted while it is spoken; then the card holds for reading while the film's own
 *   music keeps playing under it (no new music).
 * - Idle motion (ringing phone, pulse ring, drifting glow, turning sun) so no second is frozen (freeze QA).
 * Frame-driven only. Local clock: frame 0 = start of the card.
 */
import { Globe, MapPin, Phone, Sun } from "lucide-react";
import QRCode from "qrcode";
import React, { useMemo } from "react";
import { AbsoluteFill, CalculateMetadataFunction, Sequence, spring, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { HandUnderline } from "../shared/FxKit";
import { CLINIC, type Clinic } from "./brand";
import { FONT_HEAD, T } from "./theme";
import { Backdrop, EASE, QUICK, STANDARD } from "./ui/kit";

// ─────────────────────────────── timing ───────────────────────────────
export type ClinicSeg = { id: "name" | "call" | "phone" | "site" | "address" | "wish"; start: number; end: number };
export type ClinicTiming = { durationSec: number; segments: ClinicSeg[] };
export type ClinicTheme = "light" | "premium";

/** Used only until timing.json exists (silent preview). */
const FALLBACK: ClinicTiming = {
  durationSec: 8,
  segments: [
    { id: "name", start: 0.3, end: 0.9 },
    { id: "call", start: 0.4, end: 1.5 },
    { id: "phone", start: 1.1, end: 2.0 },
    { id: "site", start: 1.35, end: 2.0 },
    { id: "address", start: 1.6, end: 2.5 },
    { id: "wish", start: 2.8, end: 3.0 },
  ],
};
export const CLINIC_TIMING_FILE = "jobs/clinic_card/timing.json";
/** The card fades in over the film's last half second (= OVERLAP_SEC in clinic_card.py). */
export const CLINIC_OVERLAP_SEC = 0.5;

export async function loadClinicTiming(): Promise<ClinicTiming> {
  try {
    const res = await fetch(staticFile(CLINIC_TIMING_FILE));
    if (!res.ok) return FALLBACK;
    return (await res.json()) as ClinicTiming;
  } catch {
    return FALLBACK;
  }
}

/** The end card's place in a film, in frames. */
const clinicSpan = (filmSec: number, fps: number, timing?: ClinicTiming) => ({
  from: Math.round((filmSec - CLINIC_OVERLAP_SEC) * fps),
  frames: Math.ceil((timing ?? FALLBACK).durationSec * fps),
});

/**
 * A video's length in frames, its clinic end card with it (on unless clinic === false). It ends on the last frame of the
 * last thing it shows, card or shot, rounded the same way: a length rounded up by itself left one empty page at the end.
 */
export const filmFrames = (filmSec: number, fps: number, clinic?: boolean, timing?: ClinicTiming) => {
  if (clinic === false) return Math.max(1, Math.round(filmSec * fps));
  const card = clinicSpan(filmSec, fps, timing);
  return card.from + card.frames;
};

// ─────────────────────────────── palettes ───────────────────────────────
const GLOBE_BLUE = "#163f8c"; // light card globe icon (unchanged look of the HoLEP film)
const RED = "#e11d2e";

type Pal = {
  head: string; accent: string; underline: string; pillBg: string; pillInk: string;
  phoneBg: string; phoneInk: string; phoneIconBg: string; phoneIcon: string;
  rowBg: string; rowInk: string; rowBorder: string; shadow: string; qrInk: string; wish: string; sun: string; glow: string;
};
const INK = "#0a0a0a";
const GOLD = "#c9a96e";
const GOLD_DEEP = "#a8864a";
const PAL: Record<ClinicTheme, Pal> = {
  premium: {
    head: INK, accent: GOLD_DEEP, underline: GOLD, pillBg: INK, pillInk: GOLD,
    phoneBg: INK, phoneInk: "#fff", phoneIconBg: GOLD, phoneIcon: INK,
    rowBg: "#fff", rowInk: INK, rowBorder: "rgba(10,10,10,0.12)", shadow: "0 24px 50px -28px rgba(0,0,0,0.35)",
    qrInk: INK, wish: "#6b6b6b", sun: GOLD, glow: GOLD,
  },
  light: {
    head: T.ink, accent: T.primary, underline: T.gold, pillBg: T.primary, pillInk: "#fff",
    phoneBg: T.primary, phoneInk: "#fff", phoneIconBg: "#fff", phoneIcon: T.primary,
    rowBg: T.card, rowInk: T.ink, rowBorder: T.cardBorder, shadow: T.shadow,
    qrInk: T.ink, wish: T.muted, sun: T.gold, glow: T.gold,
  },
};

const clamp01 = (v: number) => Math.max(0, Math.min(1, v));
const ease = (t: number) => EASE(clamp01(t));
/** 0..1 while a line is spoken (eased in/out): drives the highlight. */
const speaking = (t: number, s?: ClinicSeg) => (s ? Math.max(0, Math.min(ease((t - s.start) / QUICK), 1 - ease((t - s.end) / STANDARD))) : 0);

// ─────────────────────────────── pieces ───────────────────────────────
const Qr: React.FC<{ url: string; t: number; at: number; size: number; ink: string }> = ({ url, t, at, size, ink }) => {
  const qr = useMemo(() => QRCode.create(url, { errorCorrectionLevel: "M" }), [url]);
  const n = qr.modules.size;
  const cell = size / n;
  const rects: React.ReactNode[] = [];
  for (let y = 0; y < n; y++) {
    for (let x = 0; x < n; x++) {
      if (!qr.modules.get(y, x)) continue;
      const k = ease((t - at - ((x + y) / (2 * n)) * 0.8) / 0.18); // diagonal build over 0.8 s
      if (k <= 0) continue;
      const s = cell * (0.35 + 0.65 * k);
      rects.push(<rect key={`${x}-${y}`} x={x * cell + (cell - s) / 2} y={y * cell + (cell - s) / 2} width={s + 0.6} height={s + 0.6} fill={ink} opacity={k} />);
    }
  }
  return (
    <svg width={size} height={size} viewBox={`0 0 ${size} ${size}`} shapeRendering="crispEdges">
      {rects}
    </svg>
  );
};

const Row: React.FC<{ t: number; at: number; hi: number; pal: Pal; bg: string; border: string; icon: React.ReactNode; iconBg: string; children: React.ReactNode }> = ({
  t, at, hi, pal, bg, border, icon, iconBg, children,
}) => {
  const k = ease((t - at) / STANDARD);
  return (
    <div
      style={{
        position: "relative",
        display: "flex",
        alignItems: "center",
        gap: 28,
        padding: "22px 36px 22px 22px",
        borderRadius: 30,
        background: bg,
        border: `2px solid ${border}`,
        boxShadow: `${pal.shadow}, 0 0 0 ${5 * hi}px ${pal.glow}`,
        opacity: k,
        translate: `${(1 - k) * -60}px 0px`,
        scale: String(1 + 0.035 * hi),
      }}
    >
      <div style={{ flex: "none", width: 96, height: 96, borderRadius: "50%", background: iconBg, display: "flex", alignItems: "center", justifyContent: "center" }}>{icon}</div>
      {children}
    </div>
  );
};


const PremiumBackdrop: React.FC<{ t: number }> = ({ t }) => (
  <AbsoluteFill style={{ background: "radial-gradient(120% 120% at 50% 30%, #ffffff 0%, #ffffff 40%, #ececec 100%)" }}>
    {[
      { x: 12, y: 88, r: 520, c: "rgba(201,169,110,0.16)", sp: 0.05 },
      { x: 90, y: 10, r: 460, c: "rgba(201,169,110,0.12)", sp: 0.04 },
    ].map((b, i) => (
      <div
        key={i}
        style={{
          position: "absolute",
          left: `calc(${b.x + 4 * Math.sin(t * b.sp * 6.283 + i)}% - ${b.r}px)`,
          top: `calc(${b.y + 3 * Math.cos(t * b.sp * 6.283 + i * 2)}% - ${b.r}px)`,
          width: b.r * 2,
          height: b.r * 2,
          borderRadius: "50%",
          background: `radial-gradient(circle, ${b.c} 0%, rgba(0,0,0,0) 70%)`,
        }}
      />
    ))}
  </AbsoluteFill>
);

// ─────────────────────────────── card ───────────────────────────────
export type ClinicCardProps = { clinic?: Clinic; theme?: ClinicTheme; timing?: ClinicTiming };

export const ClinicCard: React.FC<ClinicCardProps> = ({ clinic = CLINIC, theme = "light", timing = FALLBACK }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / fps;
  const pal = PAL[theme];
  const seg = (id: ClinicSeg["id"]) => timing.segments.find((s) => s.id === id);
  const sName = seg("name");
  const sCall = seg("call");
  const sPhone = seg("phone");
  const sSite = seg("site");
  const sAddr = seg("address");
  const sWish = seg("wish");
  const at = (s: ClinicSeg | undefined, fallback: number) => Math.max(0.15, (s?.start ?? fallback) - 0.15);

  const pillAt = Math.max(0.2, (sName?.start ?? 0.3) - 0.3);
  const pill = ease((t - pillAt) / QUICK);
  const pillHi = speaking(t, sName);
  const callAt = Math.max(0.3, (sCall?.start ?? 0.4) - 0.1);
  const ul = clamp01((t - callAt - 0.6) / 0.6);
  const words = (text: string, from: number, color: string) =>
    text.split(" ").map((w, i) => {
      const k = ease((t - from - i * 0.08) / STANDARD);
      return (
        <span key={i} style={{ display: "inline-block", marginRight: "0.26em", color, opacity: k, translate: `0px ${(1 - k) * 36}px` }}>
          {w}
        </span>
      );
    });

  const phoneAt = at(sPhone, 1.1);
  const since = Math.max(0, t - phoneAt - 0.4);
  const ringT = since % 1.6;
  const ring = t > phoneAt + 0.4 && ringT < 0.5 ? Math.sin(ringT * 2 * Math.PI * 6) * 14 * (1 - ringT / 0.5) : 0;
  const pulseK = ringT / 1.6;
  const siteAt = at(sSite, 1.35);
  const qrPop = spring({ frame: frame - Math.round(siteAt * fps), fps, config: { damping: 14, stiffness: 140 } });
  const wish = ease((t - at(sWish, 2.8)) / STANDARD);
  const siteHi = speaking(t, sSite);

  return (
    <AbsoluteFill style={{ fontFamily: FONT_HEAD, overflow: "hidden", opacity: ease(t / CLINIC_OVERLAP_SEC) }}>
      {theme === "light" ? <Backdrop /> : <PremiumBackdrop t={t} />}

      <AbsoluteFill style={{ flexDirection: "column", alignItems: "center", justifyContent: "center", gap: 46, translate: `0px ${Math.sin(t * 1.1) * 7}px` }}>
        <div style={{ display: "flex", flexDirection: "column", alignItems: "center", gap: 22 }}>
          <div
            style={{
              padding: "12px 30px",
              borderRadius: 14,
              background: pal.pillBg,
              color: pal.pillInk,
              fontWeight: 900,
              fontSize: 38,
              letterSpacing: 1,
              lineHeight: 1,
              whiteSpace: "nowrap",
              opacity: pill,
              scale: String((0.85 + 0.15 * pill) * (1 + 0.05 * pillHi)),
              boxShadow: `0 0 0 ${5 * pillHi}px ${pal.glow}`,
            }}
          >
            {clinic.name}
          </div>
          <div style={{ fontWeight: 900, fontSize: 66, lineHeight: 1.1, textAlign: "center", whiteSpace: "nowrap" }}>
            {words(clinic.call, callAt, pal.head)}
            <HandUnderline progress={ul} color={pal.underline} strokeWidth={7} padding={{ top: 4 }}>
              <span>{words(clinic.callAccent, callAt + 0.25, pal.accent)}</span>
            </HandUnderline>
          </div>
        </div>

        <div style={{ display: "flex", alignItems: "center", gap: 56 }}>
          <div style={{ display: "flex", flexDirection: "column", gap: 22 }}>
            <Row
              t={t}
              at={phoneAt}
              hi={speaking(t, sPhone)}
              pal={pal}
              bg={pal.phoneBg}
              border="rgba(255,255,255,0)"
              iconBg={pal.phoneIconBg}
              icon={
                <div style={{ position: "relative", width: 96, height: 96, display: "flex", alignItems: "center", justifyContent: "center" }}>
                  <div style={{ position: "absolute", inset: 0, borderRadius: "50%", border: `5px solid ${pal.phoneIconBg}`, scale: String(1 + 0.45 * pulseK), opacity: t > phoneAt + 0.4 ? 0.6 * (1 - pulseK) : 0 }} />
                  <Phone size={50} color={pal.phoneIcon} strokeWidth={2.6} style={{ rotate: `${ring}deg` }} />
                </div>
              }
            >
              <span style={{ fontWeight: 900, fontSize: 84, color: pal.phoneInk, letterSpacing: 1, whiteSpace: "nowrap" }}>{clinic.phone}</span>
              {/* idle shine sweeping across the phone (keeps the reading hold alive, freeze QA) */}
              <div style={{ position: "absolute", inset: 0, borderRadius: 30, overflow: "hidden", pointerEvents: "none" }}>
                <div
                  style={{
                    position: "absolute",
                    top: -20,
                    bottom: -20,
                    width: 140,
                    left: `${-20 + 140 * (((Math.max(0, t - phoneAt - 1) % 3) / 3) * 1.0)}%`,
                    rotate: "18deg",
                    background: "linear-gradient(90deg, rgba(255,255,255,0) 0%, rgba(255,255,255,0.45) 50%, rgba(255,255,255,0) 100%)",
                    opacity: t > phoneAt + 1 ? 1 : 0,
                  }}
                />
              </div>
            </Row>
            <Row t={t} at={siteAt} hi={siteHi} pal={pal} bg={pal.rowBg} border={pal.rowBorder} iconBg={theme === "premium" ? "#f3ead9" : "#e0ebff"} icon={<Globe size={50} color={theme === "premium" ? GOLD_DEEP : GLOBE_BLUE} strokeWidth={2.4} />}>
              <span style={{ fontWeight: 900, fontSize: 54, color: pal.rowInk, whiteSpace: "nowrap" }}>{clinic.site}</span>
            </Row>
            <Row t={t} at={at(sAddr, 1.6)} hi={speaking(t, sAddr)} pal={pal} bg={pal.rowBg} border={pal.rowBorder} iconBg={theme === "premium" ? "#f3ead9" : "#ffe4e6"} icon={<MapPin size={50} color={theme === "premium" ? GOLD_DEEP : RED} strokeWidth={2.4} />}>
              <div style={{ display: "flex", flexDirection: "column", fontWeight: 800, fontSize: 36, lineHeight: 1.25, color: pal.rowInk, whiteSpace: "nowrap" }}>
                {clinic.address.map((l) => (
                  <span key={l}>{l}</span>
                ))}
              </div>
            </Row>
          </div>

          <div
            style={{
              display: "flex",
              flexDirection: "column",
              alignItems: "center",
              gap: 14,
              padding: 26,
              borderRadius: 34,
              background: "#fff",
              border: `2px solid ${pal.rowBorder}`,
              boxShadow: `${pal.shadow}, 0 0 0 ${5 * siteHi}px ${pal.glow}`,
              opacity: Math.min(1, qrPop * 1.5),
              scale: String((0.7 + 0.3 * qrPop) * (1 + 0.035 * siteHi)),
            }}
          >
            <Qr url={clinic.siteUrl} t={t} at={siteAt + 0.2} size={330} ink={pal.qrInk} />
            <span style={{ fontWeight: 900, fontSize: 34, color: pal.qrInk }}>{clinic.qrCaption}</span>
          </div>
        </div>

        <div style={{ display: "flex", alignItems: "center", gap: 16, opacity: wish, translate: `0px ${(1 - wish) * 20}px` }}>
          <Sun size={44} color={pal.sun} strokeWidth={2.6} style={{ rotate: `${t * 30}deg` }} />
          <span style={{ fontWeight: 800, fontSize: 40, color: pal.wish }}>{clinic.wish}</span>
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

/** Standalone preview composition (`ClinicCard` in Studio). */
export const clinicCalculateMetadata: CalculateMetadataFunction<ClinicCardProps> = async ({ props }) => {
  const timing = props.timing ?? (await loadClinicTiming());
  return { props: { ...props, timing }, durationInFrames: Math.ceil(timing.durationSec * 25) };
};

/** Drop-in for any film composition: the clinic card at the end of a film of `filmSec` seconds. */
export const ClinicEndCard: React.FC<{ filmSec: number; clinic?: boolean; timing?: ClinicTiming; theme: ClinicTheme; data?: Clinic }> = ({ filmSec, clinic, timing, theme, data = CLINIC }) => {
  const { fps } = useVideoConfig();
  if (clinic === false) return null;
  const { from, frames } = clinicSpan(filmSec, fps, timing);
  return (
    <Sequence name="clinic end card" from={from} durationInFrames={frames}>
      <ClinicCard clinic={data} theme={theme} timing={timing ?? FALLBACK} />
    </Sequence>
  );
};
