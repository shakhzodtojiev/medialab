/**
 * MedKit UI primitives shared by every template: scene clock, backdrop, header, card, pictogram, tag.
 * All motion is derived from useCurrentFrame() so renders are frame-exact.
 */
import { noise2D } from "@remotion/noise";
import React, { createContext, useContext } from "react";
import { HandHighlight, HandUnderline, LottieAsset } from "../../shared/FxKit";
import { MedIcon } from "../art/icons";
import { AbsoluteFill, Easing, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { FONT_BODY, FONT_HEAD, T, mix, tint } from "../theme";
import { clamp, easeOutBack, easeOutCubic } from "../util";

/**
 * Motion identity (motion-design skill, "Corporate" personality for a medical explainer):
 *   signature easing  EASE = cubic-bezier(0.2, 0, 0, 1)  -> 80% of all motion
 *   durations         QUICK 0.25 s, STANDARD 0.45 s (cards), SLOW 1.2 s (art draw-in)
 *   entrance          rise 40 px + fade, content lands 0.12 s after its card
 *   staging           the card the narrator is on gets focus; earlier cards step back
 */
export const EASE = Easing.bezier(0.2, 0, 0, 1);
export const QUICK = 0.25;
export const STANDARD = 0.45;
export const SLOW = 1.2;

/** Scene timing: length of the scene in frames (from the Python timeline). */
export const SceneClock = createContext<{ durFrames: number }>({ durFrames: 1 });

/** progress 0..1 through the scene (the unit every `at` cue uses) and seconds since scene start. */
export function useScene() {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const { durFrames } = useContext(SceneClock);
  return { frame, fps, progress: clamp(frame / durFrames), ts: frame / fps, durFrames };
}

/** Spring-in factor (0..1, may overshoot) for an item revealed at scene progress `at`. */
export function usePop(at: number, damping = 14) {
  const { frame, fps, durFrames } = useScene();
  return spring({ frame: frame - Math.round(at * durFrames), fps, config: { damping, stiffness: 140, mass: 0.8 } });
}

/** Shared background. `offset` = the Sequence's start frame, so a copy drawn inside a scene
 *  (under a clip-path transition) is pixel-identical to the global one: no seam at the wipe edge. */
export const Backdrop: React.FC<{ offset?: number }> = ({ offset = 0 }) => {
  const frame = useCurrentFrame() + offset;
  const blobs = [
    { c: tint(T.primary, 0.86), x: 18, y: 22, r: 520, s: "a" },
    { c: tint(T.success, 0.88), x: 84, y: 78, r: 560, s: "b" },
    { c: tint(T.gold, 0.9), x: 78, y: 12, r: 380, s: "c" },
  ];
  return (
    <AbsoluteFill style={{ background: `linear-gradient(180deg, ${T.bgTop} 0%, ${T.bgBottom} 100%)` }}>
      {blobs.map((b) => (
        <div
          key={b.s}
          style={{
            position: "absolute",
            left: `${b.x + noise2D(b.s, frame * 0.0025, 0) * 6}%`,
            top: `${b.y + noise2D(b.s, 0, frame * 0.0025) * 6}%`,
            width: b.r,
            height: b.r,
            translate: "-50% -50%",
            borderRadius: "50%",
            background: `radial-gradient(circle, ${b.c} 0%, rgba(255,255,255,0) 70%)`,
            opacity: 0.9,
          }}
        />
      ))}
      <AbsoluteFill
        style={{
          backgroundImage: `radial-gradient(${T.grid} 1.6px, transparent 1.6px)`,
          backgroundSize: "38px 38px",
          backgroundPosition: `${(frame * 0.15) % 38}px 0px`,
        }}
      />
    </AbsoluteFill>
  );
};

/** Badge + heading (word-by-word rise) + drawn underline (+ optional subheading). Returns its block. */
/** Key word of a heading: explicit `emphasis`, else the longest word (5+ letters). */
export function emphasisIndex(words: string[], emphasis?: string): number {
  const clean = (w: string) => w.replace(/[^\p{L}\p{N}-]/gu, "");
  if (emphasis) {
    const i = words.findIndex((w) => clean(w).toLowerCase() === emphasis.toLowerCase());
    if (i >= 0) return i;
  }
  let best = -1;
  words.forEach((w, i) => {
    if (clean(w).length >= 5 && (best < 0 || clean(w).length > clean(words[best]).length)) best = i;
  });
  return best;
}

export const Header: React.FC<{ badge?: string; heading?: string; subheading?: string; accent?: string; emphasis?: string; lottie?: string }> = ({
  badge,
  heading,
  subheading,
  accent = T.primary,
  emphasis,
  lottie,
}) => {
  const { frame, fps } = useScene();
  const words = String(heading || "").split(" ");
  const key = emphasisIndex(words, emphasis);
  const mark = interpolate(frame, [Math.round(0.7 * fps), Math.round(1.3 * fps)], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const badgeIn = spring({ frame, fps, config: { damping: 18 } });
  const line = interpolate(frame, [8, 26], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const subIn = easeOutCubic(interpolate(frame, [14, 30], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }));
  return (
    <div style={{ position: "absolute", top: 38, left: 0, right: 0, display: "flex", flexDirection: "column", alignItems: "center" }}>
      <div style={{ display: "flex", alignItems: "center", gap: 10 }}>
      {lottie ? (
        <div style={{ width: 64, height: 64, opacity: badgeIn }}>
          <LottieAsset file={lottie} />
        </div>
      ) : null}
      {badge ? (
        <div
          style={{
            fontFamily: FONT_HEAD,
            fontWeight: 800,
            fontSize: 19,
            letterSpacing: 2.2,
            textTransform: "uppercase",
            color: accent,
            background: tint(accent, 0.88),
            border: `1.5px solid ${tint(accent, 0.55)}`,
            padding: "6px 18px",
            borderRadius: 999,
            opacity: badgeIn,
            translate: `0px ${(1 - badgeIn) * -14}px`,
          }}
        >
          {badge}
        </div>
      ) : null}
      </div>
      <div style={{ marginTop: 14, display: "flex", gap: 14, flexWrap: "wrap", justifyContent: "center", maxWidth: 1600 }}>
        {words.map((w, i) => {
          const k = spring({ frame: frame - 3 - i * 2, fps, config: { damping: 16, stiffness: 160 } });
          return (
            <span
              key={i}
              style={{
                fontFamily: FONT_HEAD,
                fontWeight: 800,
                fontSize: 54,
                lineHeight: 1.1,
                color: T.ink,
                opacity: clamp(k),
                translate: `0px ${(1 - k) * 26}px`,
                display: "inline-block",
              }}
            >
              {i === key ? (
                <HandHighlight progress={mark} color={tint(accent, 0.72)} iterations={1} padding={{ left: 4, right: 4, top: 0, bottom: 0 }}>
                  {w}
                </HandHighlight>
              ) : (
                w
              )}
            </span>
          );
        })}
      </div>
      <div style={{ marginTop: 12, height: 6, width: 150 * line, borderRadius: 3, background: accent }} />
      {subheading ? (
        <div
          style={{
            marginTop: 14,
            fontFamily: FONT_BODY,
            fontSize: 27,
            color: T.muted,
            opacity: subIn,
            maxWidth: 1500,
            textAlign: "center",
          }}
        >
          {subheading}
        </div>
      ) : null}
    </div>
  );
};

export const headerBottom = (visual: Record<string, any>) => (visual.subheading ? 236 : 196);

/**
 * Card. `focus` (0..1, smooth) replaces the old on/off `active`: border colour, ring and lift
 * blend in over STANDARD, so attention moves with the narrator instead of jumping.
 */
export const Card: React.FC<{
  style?: React.CSSProperties;
  accent?: string;
  active?: boolean;
  focus?: number;
  children?: React.ReactNode;
}> = ({ style, accent = T.primary, active = false, focus, children }) => {
  const f = clamp(focus ?? (active ? 1 : 0));
  return (
    <div
      style={{
        position: "absolute",
        background: T.card,
        borderRadius: 24,
        border: `${2 + 1.5 * f}px solid ${f > 0.01 ? mix("#cbd5e1", accent, f) : T.cardBorder}`,
        boxShadow: f > 0.01 ? `${T.shadow}, 0 0 0 ${8 * f}px ${tint(accent, 0.86)}` : T.shadow,
        overflow: "hidden",
        ...style,
      }}
    >
      {children}
    </div>
  );
};

/**
 * Focus of item i: eases in when the narrator reaches it (ats[i]) and out when the next one starts.
 * Returns { focus, dim }: dim (0.84..1) lets earlier items step back without hiding them.
 */
export function useFocus(i: number, ats: number[]) {
  const { frame, fps, durFrames } = useScene();
  const d = STANDARD * fps;
  const on = EASE(clamp((frame - ats[i] * durFrames) / d));
  const nextAt = ats.slice(i + 1).find((a) => a > ats[i]);
  const off = nextAt == null ? 0 : EASE(clamp((frame - nextAt * durFrames) / d));
  const focus = clamp(on - off);
  return { focus, dim: 1 - 0.16 * off };
}

/** Title that gets a hand-drawn underline while its card has focus (draws in, then undraws). */
export const FocusTitle: React.FC<{ children: React.ReactNode; focus: number; accent: string; size?: number; style?: React.CSSProperties }> = ({
  children,
  focus,
  accent,
  size = 32,
  style,
}) => (
  <Title size={size} style={style}>
    <HandUnderline progress={focus} color={accent} strokeWidth={4} iterations={1} padding={{ top: 2 }}>
      {children}
    </HandUnderline>
  </Title>
);

/** Python pictogram PNG with a spring pop and a gentle idle float. */
export const Pictogram: React.FC<{ icon?: string; accent?: string; label?: string; size: number; at?: number; float?: boolean; style?: React.CSSProperties }> = ({
  icon,
  accent = T.primary,
  label,
  size,
  at = 0,
  float = true,
  style,
}) => {
  const { ts } = useScene();
  const pop = usePop(at, 11);
  if (!icon) return null;
  return (
    <MedIcon
      name={icon}
      accent={accent}
      label={label}
      size={size}
      style={{
        flexShrink: 0,
        scale: String(0.4 + 0.6 * pop),
        opacity: clamp(pop * 1.6),
        translate: float ? `0px ${Math.sin(ts * 1.6 + at * 9) * 3}px` : undefined,
        filter: "drop-shadow(0 8px 14px rgba(15,23,42,0.14))",
        ...style,
      }}
    />
  );
};

export const Tag: React.FC<{ text: string; accent: string; style?: React.CSSProperties }> = ({ text, accent, style }) => (
  <span
    style={{
      fontFamily: FONT_HEAD,
      fontWeight: 800,
      fontSize: 16,
      letterSpacing: 1.6,
      textTransform: "uppercase",
      color: accent,
      background: tint(accent, 0.88),
      border: `1.5px solid ${tint(accent, 0.6)}`,
      padding: "4px 12px",
      borderRadius: 999,
      ...style,
    }}
  >
    {text}
  </span>
);

/**
 * Reveal of an item cued at scene progress `at`: `a` eases 0->1 over `dur` seconds with the
 * signature curve, `content` follows 0.12 s later (content lands after its card), `pop` overshoots.
 */
export function useReveal(at: number, dur = STANDARD) {
  const { frame, fps, durFrames, progress } = useScene();
  const t0 = at * durFrames;
  const a = EASE(clamp((frame - t0) / (dur * fps)));
  const content = EASE(clamp((frame - t0 - 0.12 * fps) / (dur * fps)));
  const pop = easeOutBack(clamp((frame - t0) / (dur * 1.3 * fps)));
  return { a, content, pop, shown: progress >= at };
}

export const Title: React.FC<{ children: React.ReactNode; size?: number; style?: React.CSSProperties }> = ({ children, size = 32, style }) => (
  <div style={{ fontFamily: FONT_HEAD, fontWeight: 800, fontSize: size, color: T.ink, lineHeight: 1.15, ...style }}>{children}</div>
);

export const Desc: React.FC<{ children: React.ReactNode; size?: number; style?: React.CSSProperties }> = ({ children, size = 23, style }) => (
  <div style={{ fontFamily: FONT_BODY, fontWeight: 400, fontSize: size, color: T.muted, lineHeight: 1.3, ...style }}>{children}</div>
);
