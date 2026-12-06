/**
 * FootageExplainer: an existing (dubbed) footage clip turned into a designed explainer.
 *
 * Layers (back to front): navy brand backdrop with drifting glow + light leaks at cuts -> the footage as a
 * rounded card (per-scene documentary push-in that eases out across each cut) -> hand-drawn callouts,
 * pulses and Lottie badges placed in FOOTAGE coordinates (1920x1080, they move with the card) -> step
 * tracker on top -> animated intro (kinetic title) and outro (end card).
 *
 * Everything is frame-driven (useCurrentFrame/interpolate/spring): no CSS animation. Motion identity =
 * MedKit (EASE, QUICK/STANDARD/SLOW). Props come from studio/public/jobs/<name>/props.json, written by
 * the job's build script (overlays.json + voice spans). Rules: PROJECT_RULES §14, Rule 4 (no subtitles).
 */
import { Audio } from "@remotion/media";
import React from "react";
import {
  AbsoluteFill,
  CalculateMetadataFunction,
  interpolate,
  OffthreadVideo,
  Sequence,
  spring,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import { HandCircle, HandUnderline, LightLeakOverlay, LottieAsset } from "../../components/FxKit";
import { FONT_HEAD } from "../theme";
import { ClinicEndCard, loadClinicTiming, withClinicSec, type ClinicTiming } from "../ClinicCard";
import { EASE, QUICK, SLOW, STANDARD } from "../ui/kit";

// ─────────────────────────────── types ───────────────────────────────
export type Step = { label: string; start: number; end: number };
export type Callout =
  | { kind: "circle" | "underline"; start: number; end: number; x: number; y: number; w: number; h: number; color?: string }
  | { kind: "pulse"; start: number; end: number; x: number; y: number; r: number; color?: string }
  | { kind: "lottie"; start: number; end: number; x: number; y: number; size: number; file: string };
export type FootageProps = {
  propsFile?: string;
  fps?: number;
  width?: number;
  height?: number;
  footage?: string;
  footageSec?: number;
  outroSec?: number;
  durationSec?: number;
  audio?: string | null;
  steps?: Step[];
  cuts?: number[];
  callouts?: Callout[];
  intro?: { pill: string; title: string; accent: string; until: number };
  outro?: { pill: string; title: string; note: string; lottie?: string };
  /** Clinic contact end card (PROJECT_RULES 8.7); on unless false. */
  clinic?: boolean;
  clinicTiming?: ClinicTiming;
};

export const footageCalculateMetadata: CalculateMetadataFunction<FootageProps> = async ({ props }) => {
  let data: FootageProps = props;
  if (props.propsFile && !props.footage) {
    const res = await fetch(staticFile(props.propsFile));
    data = { ...props, ...(await res.json()) };
  }
  if (data.clinic !== false && !data.clinicTiming) data = { ...data, clinicTiming: await loadClinicTiming() };
  const fps = data.fps ?? 25;
  return {
    props: data,
    fps,
    width: data.width ?? 1920,
    height: data.height ?? 1080,
    durationInFrames: Math.max(1, Math.ceil(withClinicSec(data.durationSec ?? 10, data.clinic, data.clinicTiming) * fps)),
  };
};

// ─────────────────────────────── palette / helpers ───────────────────────────────
const NAVY = "#0b2350";
const NAVY2 = "#163f8c";
const YELLOW = "#ffd21f";
const RED = "#e11d2e";
const GREEN = "#16a34a";
const clamp01 = (v: number) => Math.max(0, Math.min(1, v));
const ease = (t: number) => EASE(clamp01(t));
const smooth = (t: number) => {
  const x = clamp01(t);
  return x * x * (3 - 2 * x);
};

/** Card geometry: the 1920x1080 footage scaled into a card under the step tracker. */
const CARD = { s: 0.87, x: 125, y: 122, r: 26 };

/** Per-scene push-in 1 -> 1.035; across each cut it eases back over 0.5 s, so the scale never jumps. */
function pushScale(t: number, cuts: number[], start: number, end: number): number {
  const bounds = [start, ...cuts.filter((c) => c > start && c < end), end];
  const AMP = 0.035;
  const W = 0.5;
  const at = (tt: number) => {
    for (let i = 0; i < bounds.length - 1; i++) {
      const a = bounds[i];
      const b = bounds[i + 1];
      if (tt >= a && tt < b) return 1 + AMP * smooth((tt - a) / (b - a));
    }
    return 1 + AMP;
  };
  for (const c of bounds.slice(1, -1)) {
    if (Math.abs(t - c) < W / 2) {
      const k = smooth((t - (c - W / 2)) / W);
      return (1 + AMP) * (1 - k) + 1 * k;
    }
  }
  return at(t);
}

// ─────────────────────────────── backdrop ───────────────────────────────
const Backdrop: React.FC<{ t: number }> = ({ t }) => {
  const blobs = [
    { x: 18, y: 78, r: 520, c: "rgba(37,99,235,0.35)", sp: 0.05 },
    { x: 84, y: 16, r: 460, c: "rgba(14,165,233,0.25)", sp: 0.04 },
    { x: 62, y: 92, r: 380, c: "rgba(255,210,31,0.10)", sp: 0.06 },
  ];
  return (
    <AbsoluteFill style={{ background: `radial-gradient(120% 120% at 50% 0%, ${NAVY2} 0%, ${NAVY} 55%, #06142f 100%)`, overflow: "hidden" }}>
      {blobs.map((b, i) => (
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
};

// ─────────────────────────────── step tracker ───────────────────────────────
const Tracker: React.FC<{ steps: Step[]; t: number; show: number }> = ({ steps, t, show }) => {
  const total = steps.length;
  const first = steps[0]?.start ?? 0;
  const last = steps[total - 1]?.end ?? 1;
  const prog = clamp01((t - first) / (last - first));
  return (
    <div
      style={{
        position: "absolute",
        top: 18,
        left: 0,
        right: 0,
        display: "flex",
        justifyContent: "center",
        opacity: show,
        translate: `0px ${(1 - show) * -30}px`,
      }}
    >
      <div style={{ position: "relative", display: "flex", gap: 14, padding: "8px 10px", borderRadius: 999, background: "rgba(255,255,255,0.08)", border: "1.5px solid rgba(255,255,255,0.16)" }}>
        {steps.map((s, i) => {
          const active = t >= s.start && t < s.end;
          const done = t >= s.end;
          const pop = active ? ease((t - s.start) / QUICK) : done ? 1 : 0;
          return (
            <div
              key={s.label}
              style={{
                display: "flex",
                alignItems: "center",
                gap: 10,
                padding: "10px 22px 10px 10px",
                borderRadius: 999,
                background: active ? YELLOW : done ? "rgba(22,163,74,0.9)" : "rgba(255,255,255,0.06)",
                color: active ? NAVY : "#fff",
                opacity: active || done ? 1 : 0.55,
                scale: String(active ? 1 + 0.06 * pop : 1),
                fontFamily: FONT_HEAD,
                fontWeight: 900,
                fontSize: 29,
                letterSpacing: 0.5,
                lineHeight: 1,
                whiteSpace: "nowrap",
              }}
            >
              <span
                style={{
                  width: 36,
                  height: 36,
                  borderRadius: "50%",
                  display: "inline-flex",
                  alignItems: "center",
                  justifyContent: "center",
                  background: active ? NAVY : "rgba(255,255,255,0.2)",
                  color: active ? YELLOW : "#fff",
                  fontSize: 19,
                }}
              >
                {done ? "✓" : i + 1}
              </span>
              {s.label}
            </div>
          );
        })}
        {/* continuous progress hairline: the screen is never frozen */}
        <div style={{ position: "absolute", left: 24, right: 24, bottom: -9, height: 4, borderRadius: 4, background: "rgba(255,255,255,0.15)" }}>
          <div style={{ width: `${prog * 100}%`, height: "100%", borderRadius: 4, background: YELLOW }} />
        </div>
      </div>
    </div>
  );
};

// ─────────────────────────────── callouts (footage coordinates) ───────────────────────────────
const CalloutView: React.FC<{ c: Callout; t: number }> = ({ c, t }) => {
  const inK = ease((t - c.start) / STANDARD);
  const outK = 1 - ease((t - (c.end - QUICK)) / QUICK);
  const vis = Math.min(inK, outK);
  if (t < c.start || t > c.end) return null;
  if (c.kind === "circle" || c.kind === "underline") {
    const draw = clamp01((t - c.start) / 0.7);
    const box = <div style={{ width: c.w, height: c.h }} />;
    return (
      <div style={{ position: "absolute", left: c.x, top: c.y, width: c.w, height: c.h, opacity: outK }}>
        {c.kind === "circle" ? (
          <HandCircle progress={draw} color={c.color ?? RED} strokeWidth={6} padding={{ left: 18, right: 18, top: 14, bottom: 14 }}>
            {box}
          </HandCircle>
        ) : (
          <HandUnderline progress={draw} color={c.color ?? RED} strokeWidth={7} padding={{ top: 4 }}>
            {box}
          </HandUnderline>
        )}
      </div>
    );
  }
  if (c.kind === "pulse") {
    const col = c.color ?? RED;
    const rings = [0, 0.33, 0.66];
    return (
      <div style={{ position: "absolute", left: c.x - c.r * 1.6, top: c.y - c.r * 1.6, width: c.r * 3.2, height: c.r * 3.2, opacity: vis }}>
        <svg viewBox="-160 -160 320 320" style={{ width: "100%", height: "100%", overflow: "visible" }}>
          <circle r={100} fill={col} opacity={0.1} />
          {rings.map((ph) => {
            const k = ((t - c.start) / 1.6 + ph) % 1;
            return <circle key={ph} r={60 + 90 * k} fill="none" stroke={col} strokeWidth={6 * (1 - k) + 1} opacity={0.75 * (1 - k)} />;
          })}
        </svg>
      </div>
    );
  }
  // lottie badge: spring pop, the animation itself runs on the Sequence clock
  return null;
};

const LottieBadge: React.FC<{ c: Extract<Callout, { kind: "lottie" }> }> = ({ c }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const pop = spring({ frame, fps, config: { damping: 12, stiffness: 160, mass: 0.7 } });
  const durF = Math.round((c.end - c.start) * fps);
  const out = interpolate(frame, [durF - Math.round(QUICK * fps), durF], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  return (
    <div
      style={{
        position: "absolute",
        left: c.x,
        top: c.y,
        width: c.size,
        height: c.size,
        scale: String(0.4 + 0.6 * pop),
        opacity: Math.min(1, pop * 1.5) * out,
        borderRadius: "50%",
        background: "#fff",
        boxShadow: "0 12px 28px -10px rgba(15,23,42,0.35)",
      }}
    >
      <LottieAsset file={c.file} loop={false} />
    </div>
  );
};

// ─────────────────────────────── intro / outro ───────────────────────────────
const Pill: React.FC<{ text: string; bg: string; color?: string; size?: number }> = ({ text, bg, color = "#fff", size = 34 }) => (
  <div style={{ padding: "12px 28px", borderRadius: 14, background: bg, color, fontFamily: FONT_HEAD, fontWeight: 900, fontSize: size, letterSpacing: 1, lineHeight: 1 }}>{text}</div>
);

const Words: React.FC<{ text: string; t: number; at: number; color: string; size: number }> = ({ text, t, at, color, size }) => (
  <div style={{ display: "flex", gap: size * 0.28, justifyContent: "center" }}>
    {text.split(" ").map((w, i) => {
      const k = ease((t - at - i * 0.09) / STANDARD);
      return (
        <span key={i} style={{ display: "inline-block", fontFamily: FONT_HEAD, fontWeight: 900, fontSize: size, lineHeight: 1.05, color, opacity: k, translate: `0px ${(1 - k) * 40}px` }}>
          {w}
        </span>
      );
    })}
  </div>
);

const Intro: React.FC<{ intro: NonNullable<FootageProps["intro"]>; t: number }> = ({ intro, t }) => {
  // fully gone before the card arrives (the card fades in over it: no ghost title through the card)
  const exit = ease((t - (intro.until - 0.8)) / 0.42);
  const pill = ease((t - 0.05) / QUICK);
  const ul = clamp01((t - 0.95) / 0.6);
  return (
    <AbsoluteFill style={{ alignItems: "center", justifyContent: "center", opacity: 1 - exit, scale: String(1 + 0.06 * exit) }}>
      <div style={{ display: "flex", flexDirection: "column", alignItems: "center", gap: 34 }}>
        <div style={{ opacity: pill, scale: String(0.8 + 0.2 * pill) }}>
          <Pill text={intro.pill} bg={RED} />
        </div>
        <Words text={intro.title} t={t} at={0.2} color="#fff" size={124} />
        <HandUnderline progress={ul} color={YELLOW} strokeWidth={8} padding={{ top: 6 }}>
          <Words text={intro.accent} t={t} at={0.5} color={YELLOW} size={124} />
        </HandUnderline>
      </div>
    </AbsoluteFill>
  );
};

const Outro: React.FC<{ outro: NonNullable<FootageProps["outro"]>; t: number; from: number }> = ({ outro, t, from }) => {
  const lt = t - from;
  const k = ease(lt / STANDARD);
  return (
    <AbsoluteFill style={{ alignItems: "center", justifyContent: "center" }}>
      <div style={{ display: "flex", flexDirection: "column", alignItems: "center", gap: 30, opacity: k }}>
        {outro.lottie ? (
          <Sequence from={0} layout="none">
            <div style={{ width: 170, height: 170, borderRadius: "50%", background: "#fff", scale: String(0.6 + 0.4 * k) }}>
              <LottieAsset file={outro.lottie} loop={false} />
            </div>
          </Sequence>
        ) : null}
        <Pill text={outro.pill} bg={RED} />
        <Words text={outro.title} t={lt} at={0.15} color="#fff" size={104} />
        <div style={{ maxWidth: 1700, textAlign: "center", fontFamily: FONT_HEAD, fontWeight: 800, fontSize: 44, lineHeight: 1.25, color: "rgba(255,255,255,0.88)", opacity: ease((lt - 0.6) / STANDARD) }}>
          {outro.note}
        </div>
      </div>
    </AbsoluteFill>
  );
};

// ─────────────────────────────── composition ───────────────────────────────
export const FootageExplainer: React.FC<FootageProps> = ({
  footage,
  footageSec = 10,
  audio,
  steps = [],
  cuts = [],
  callouts = [],
  intro,
  outro,
  durationSec = 10,
  clinic,
  clinicTiming,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / fps;
  const introUntil = intro?.until ?? 0;
  // card enters as the intro leaves; leaves into the outro
  const enter = intro ? ease((t - (introUntil - 0.38)) / SLOW) : 1;
  const leave = ease((t - (footageSec - 0.45)) / 0.6);
  const cardOpacity = Math.min(enter * 3, 1) * (1 - leave);
  const cardY = (1 - enter) * 60 + leave * 40;
  const cardScale = (0.94 + 0.06 * enter) * (1 - 0.05 * leave);
  const push = pushScale(t, cuts, introUntil, footageSec);
  const trackerShow = ease((t - (steps[0]?.start ?? 0) + 0.6) / STANDARD) * (1 - leave);

  return (
    <AbsoluteFill>
      <Backdrop t={t} />
      {cuts.map((c, i) => (
        <Sequence key={`leak-${i}`} from={Math.round((c - 0.35) * fps)} durationInFrames={Math.round(0.9 * fps)} layout="none">
          <AbsoluteFill style={{ opacity: 0.28, mixBlendMode: "screen" }}>
            <LightLeakOverlay seed={i + 1} hueShift={(i * 41) % 360} />
          </AbsoluteFill>
        </Sequence>
      ))}

      {intro && t < introUntil + 0.1 ? <Intro intro={intro} t={t} /> : null}
      {footage ? (
        <div
          style={{
            position: "absolute",
            left: CARD.x,
            top: CARD.y,
            width: 1920 * CARD.s,
            height: 1080 * CARD.s,
            borderRadius: CARD.r,
            overflow: "hidden",
            background: "#fff",
            boxShadow: "0 40px 80px -30px rgba(0,0,0,0.65), 0 0 0 3px rgba(255,255,255,0.10)",
            opacity: cardOpacity,
            translate: `0px ${cardY}px`,
            scale: String(cardScale),
          }}
        >
          <div style={{ position: "absolute", left: 0, top: 0, width: 1920, height: 1080, transformOrigin: "0 0", scale: String(CARD.s) }}>
            <div style={{ position: "absolute", inset: 0, scale: String(push) }}>
              <Sequence durationInFrames={Math.round(footageSec * fps)} layout="none">
                <OffthreadVideo src={staticFile(footage)} muted style={{ width: 1920, height: 1080 }} />
              </Sequence>
              {callouts.map((c, i) =>
                c.kind === "lottie" ? (
                  <Sequence key={i} from={Math.round(c.start * fps)} durationInFrames={Math.round((c.end - c.start) * fps)} layout="none">
                    <LottieBadge c={c} />
                  </Sequence>
                ) : (
                  <CalloutView key={i} c={c} t={t} />
                ),
              )}
            </div>
          </div>
        </div>
      ) : null}

      {steps.length ? <Tracker steps={steps} t={t} show={trackerShow} /> : null}
      {outro && t >= footageSec - 0.2 ? (
        <Sequence from={Math.round((footageSec - 0.2) * fps)} layout="none">
          <Outro outro={outro} t={t} from={footageSec - 0.2} />
        </Sequence>
      ) : null}
      <ClinicEndCard filmSec={durationSec} clinic={clinic} timing={clinicTiming} theme="navy" />
      {audio ? <Audio src={staticFile(audio)} /> : null}
    </AbsoluteFill>
  );
};
