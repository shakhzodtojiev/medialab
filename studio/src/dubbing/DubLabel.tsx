/**
 * DubLabel: a name tag, a chapter card or the list of chapters of a dubbed video, in Uzbek, on a transparent canvas of
 * 1920x1080. ffmpeg lays it over the one drawn in the original (src/dubbing/labels.py), so every box here is at least as
 * large as the original's in every frame: `motion` is the original's own way in, measured frame by frame.
 */
import { loadFont as loadInter } from "@remotion/google-fonts/Inter";
import { loadFont as loadMono } from "@remotion/google-fonts/JetBrainsMono";
import { measureText } from "@remotion/layout-utils";
import React, { useEffect, useState } from "react";
import { AbsoluteFill, CalculateMetadataFunction, continueRender, delayRender, interpolate, useCurrentFrame } from "remotion";

const inter = loadInter("normal", { weights: ["700"], subsets: ["latin", "latin-ext"] });
const mono = loadMono("normal", { weights: ["500", "700"], subsets: ["latin", "latin-ext"] });

export type DubLabelProps = {
  kind: "name" | "level" | "list";
  /** The original's box: x, y, width, height (with its coloured strip) in 1920x1080. */
  box: [number, number, number, number];
  title?: string;
  sub?: string;
  /** Per frame. name: [white width, coloured height]; level: [distance from its place, strip width]; list: [top edge]. */
  motion: number[][];
  frames: number;
  items?: { tag: string; title: string; y: number; lit: [number, number] }[];
};

export const dubLabelMetadata: CalculateMetadataFunction<DubLabelProps> = ({ props }) => ({ durationInFrames: Math.max(1, props.frames) });

const useFonts = () => {
  const [ready, setReady] = useState(false);
  const [handle] = useState(() => delayRender("label fonts"));
  useEffect(() => {
    Promise.all([inter.waitUntilDone(), mono.waitUntilDone()]).then(() => {
      setReady(true);
      continueRender(handle);
    });
  }, [handle]);
  return ready;
};

const SANS: React.CSSProperties = { fontFamily: inter.fontFamily, fontWeight: 700, whiteSpace: "nowrap", position: "absolute", color: "#000", lineHeight: 1 };
const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const widthOf = (text: string, size: number, track: number) =>
  measureText({ text, fontFamily: inter.fontFamily, fontWeight: 700, fontSize: size, letterSpacing: `${track}em` }).width;

const Name: React.FC<DubLabelProps> = ({ box: [x, y, w, h], title = "", sub = "", motion }) => {
  const frame = useCurrentFrame();
  const wide = Math.max(w, widthOf(title, 80, -0.03) + 44, widthOf(sub, 36, -0.02) + 40);
  const [white, strip] = motion[Math.min(frame, motion.length - 1)];
  const last = motion[motion.length - 1][0];
  const end = motion.length - 1;
  const settled = frame >= end;
  /** The words slide in with the plate; a label that is there at once has them in place. */
  const slide = (from: number, px: number) => (end > from ? interpolate(frame, [from, end], [px, 0], clamp) : 0);
  // a little ahead of the original, so that nothing of it shows at the edge
  const open = settled ? wide - 10 : Math.min(wide - 10, (white / last) * (wide - 10) + 44);
  return (
    <>
      <div style={{ position: "absolute", left: x, top: y + h - Math.min(h, strip + 12), width: wide, height: Math.min(h, strip + 12), background: "rgb(181,197,219)", overflow: "hidden" }}>
        <div style={{ ...SANS, fontSize: 36, letterSpacing: "-0.02em", left: 17, bottom: 18 - slide(4, 50) }}>{sub}</div>
      </div>
      <div style={{ position: "absolute", left: x, top: y + 8, width: open, height: 102, background: "#fff", overflow: "hidden" }}>
        <div style={{ ...SANS, fontSize: 80, letterSpacing: "-0.03em", left: 16 - slide(3, 150), top: 12 }}>{title}</div>
      </div>
    </>
  );
};

const Tag: React.FC<{ text: string; size: number; weight: number; color?: string; style: React.CSSProperties }> = ({ text, size, weight, color = "#000", style }) => (
  <div style={{ position: "absolute", fontFamily: mono.fontFamily, fontWeight: weight, fontSize: size, lineHeight: 1, letterSpacing: "0.02em", whiteSpace: "nowrap", color, borderBottom: `2px solid ${color}`, paddingBottom: size * 0.2, ...style }}>{text}</div>
);

const Level: React.FC<DubLabelProps> = ({ box: [x, y, w, h], title = "", sub = "", motion }) => {
  const frame = useCurrentFrame();
  const wide = Math.max(w, widthOf(title, 105, -0.035) + 64);
  const [away, strip] = motion[Math.min(frame, motion.length - 1)];
  const last = motion[motion.length - 1][1];
  const moving = away > 0;
  // while it flies in, the original is blurred at both ends: a margin above and below hides that too
  const above = Math.min(26, away);
  const below = away > 30 ? 90 : 0;
  return (
    <div style={{ position: "absolute", left: x - 1, top: y + away - above, width: wide + 2, height: h + above + below, background: "#fff" }}>
      <div style={{ position: "absolute", inset: 0, top: above }}>
        <Tag text={sub} size={27} weight={700} style={{ left: 34, top: 20 }} />
        <div style={{ ...SANS, fontSize: 105, letterSpacing: "-0.035em", left: 30, top: h - 46 - 105 }}>{title}</div>
      </div>
      {!moving || strip > 0 ? (
        <div style={{ position: "absolute", left: 0, top: h - 30 + above, width: strip >= last ? wide + 2 : Math.min(wide + 2, (strip / last) * wide + 60), height: 30, background: "rgb(153,177,208)" }} />
      ) : null}
    </div>
  );
};

const List: React.FC<DubLabelProps> = ({ box: [x, y, w, h], motion, items = [] }) => {
  const frame = useCurrentFrame();
  const top = motion[Math.min(frame, motion.length - 1)][0];
  const size = Math.min(52, ...items.map((it) => (52 * (w - 66 - 22)) / widthOf(it.title, 52, -0.035)));
  return (
    <div style={{ position: "absolute", left: x, top: Math.max(y, top - 6), width: w, height: h + 10, background: "#fff", overflow: "hidden" }}>
      {items.map((it, i) => {
        const lit = interpolate(frame, [it.lit[0] - 6, it.lit[0], it.lit[1], it.lit[1] + 6], [0, 1, 1, 0], clamp);
        const start = motion.length + i * 2;
        const shown = interpolate(frame, [start, start + 5], [0, 1], clamp);
        const grey = Math.round(155 * (1 - lit));
        const pale = Math.round(175 * (1 - lit));
        const arrow = lit > 0.5 ? "rgb(18,170,226)" : "rgb(200,200,200)";
        return (
          <div key={it.tag} style={{ position: "absolute", left: 0, top: it.y - y, opacity: shown }}>
            <svg width={24} height={24} viewBox="0 0 24 24" style={{ position: "absolute", left: 20, top: 26 }}>
              <path d="M3 3 L19 19 M20 5 V20 H6" stroke={arrow} strokeWidth={5} fill="none" />
            </svg>
            <Tag text={it.tag} size={20} weight={500} color={`rgb(${pale},${pale},${pale})`} style={{ left: 68, top: 0 }} />
            <div style={{ ...SANS, fontSize: size, letterSpacing: "-0.035em", left: 66, top: 34, color: `rgb(${grey},${grey},${grey})` }}>{it.title}</div>
          </div>
        );
      })}
    </div>
  );
};

export const DubLabel: React.FC<DubLabelProps> = (props) => {
  const ready = useFonts();
  if (!ready) return null;
  const Kind = { name: Name, level: Level, list: List }[props.kind];
  return (
    <AbsoluteFill>
      <Kind {...props} />
    </AbsoluteFill>
  );
};
