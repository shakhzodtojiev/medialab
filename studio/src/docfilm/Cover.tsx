/**
 * DocCover: the film's ONE cover (PROJECT_RULES 8.6) in the DocFilm premium look, driven by `cover` in shots.json:
 *   { "lines": ["КЕЧАЮ КУНДУЗ", "ҲОЖАТГА", "БОРАСИЗМИ?"],   // huge question, last line gold
 *     "answer": "…", "tag": "…" (ribbon on the art), "brand": pill text (default channel name),
 *     "art": { "kind": <any catalogue kind>, "p": {...}, "scale": 0.5, "x": 0, "y": 0, "era": "modern" } }
 * The still is taken at frame 90 of 100 = the object at 90 % of its animation (`k` in the spec moves it).
 * Audience-first (older men): one question they recognise, one answer, art from the film itself. No logo.
 * Render: uv run python -m src.animation.docfilm cover <job>
 */
import React from "react";
import { AbsoluteFill, CalculateMetadataFunction, staticFile } from "remotion";
import { DocProps, EraBackdrop, GoldDefs, ShotClock } from "./kit";
import { LIFE_OBJECTS } from "./life";
import { OBJECTS as BASE_OBJECTS } from "./objects";
import { F } from "./theme";

const OBJECTS = { ...BASE_OBJECTS, ...LIFE_OBJECTS };
const ART_FRAMES = 100;
const POP_UP = 260; // room above the disc for a pop-out head

export type CoverSpec = {
  lines: string[]; answer?: string; tag?: string; brand?: string;
  art?: { kind: string; p?: Record<string, any>; k?: number; scale?: number; x?: number; y?: number; era?: "archive" | "modern";
    /** 3D pop-out: the object's `layer: "fg"` (the person) drawn again on top, bigger, breaking out of the ring's
     *  upper half; the disc then shows `layer: "bg"` only. */
    popOut?: { scale: number; x?: number; y?: number } };
  /** "artLeft" puts the art left of the text (default right); `frame` "arch" = tall arch instead of the disc.
   *  Use a different layout/frame/scene per film so covers never look alike (owner 2026-12-11). */
  layout?: "artRight" | "artLeft"; frame?: "disc" | "arch";
};
type Props = DocProps & { cover?: CoverSpec };

export const coverCalculateMetadata: CalculateMetadataFunction<Props> = async ({ props }) => {
  if (props.propsFile && !props.cover) {
    const res = await fetch(staticFile(props.propsFile));
    return { props: { ...props, ...(await res.json()) } };
  }
  return { props };
};

const GOLD_TEXT: React.CSSProperties = {
  color: "transparent",
  backgroundImage: "linear-gradient(180deg, #ffe27a 0%, #ffc94a 45%, #f0a318 100%)",
  WebkitBackgroundClip: "text",
  backgroundClip: "text",
  textShadow: "none", // a dark text-shadow would show through the transparent, gradient-clipped glyphs
  filter: "drop-shadow(0 0 18px rgba(255,190,60,0.55))",
};

export const DocCover: React.FC<Props> = ({ cover }) => {
  if (!cover) return <AbsoluteFill style={{ background: "#060403" }} />;
  const art = cover.art;
  const Obj = art ? OBJECTS[art.kind] : null;
  const artEra = art?.era === "archive" ? 0 : 1;
  const lines = cover.lines;
  const arch = cover.frame === "arch";
  const W = arch ? 620 : 680, H = arch ? 760 : 680, R = W / 2;
  const size = Math.min(118, Math.floor(1000 / Math.max(...lines.map((l) => l.length)) * 1.6));
  return (
    <AbsoluteFill>
      <GoldDefs />
      <EraBackdrop m={0} />
      <AbsoluteFill style={{ display: "flex", flexDirection: cover.layout === "artLeft" ? "row-reverse" : "row", alignItems: "center", justifyContent: "center", gap: 70 }}>
        <div style={{ display: "flex", flexDirection: "column", gap: 34, maxWidth: 980 }}>
          <div style={{ alignSelf: "flex-start", padding: "12px 28px", borderRadius: 999, border: "3px solid #ffc94a", background: "rgba(255,201,74,0.10)", boxShadow: "0 0 24px rgba(255,190,60,0.4)", fontFamily: F.head, fontWeight: 900, fontSize: 32, letterSpacing: 2, color: "#ffc94a" }}>
            {cover.brand ?? "ПРОСТАТА БЕЗИ АДЕНОМАСИ"}
          </div>
          <div style={{ fontFamily: F.head, fontWeight: 900, fontSize: size, lineHeight: 1.04, textTransform: "uppercase", whiteSpace: "nowrap", color: "#ffffff", textShadow: "0 6px 28px rgba(0,0,0,0.6)" }}>
            {lines.map((l, i) => (
              <div key={i} style={i === lines.length - 1 ? GOLD_TEXT : undefined}>
                {l}
              </div>
            ))}
          </div>
          {cover.answer ? (
            <div style={{ alignSelf: "flex-start", padding: "18px 34px", borderRadius: 18, background: "linear-gradient(100deg, #f0ad1f, #ffd35c 50%, #e09a12)", boxShadow: "0 0 34px rgba(255,190,60,0.55)", fontFamily: F.head, fontWeight: 900, fontSize: 52, lineHeight: 1, color: "#15110a" }}>
              {cover.answer}
            </div>
          ) : null}
        </div>
        {Obj ? (
          <div style={{ position: "relative", flex: "none", width: W, height: H, marginTop: arch ? 60 : 0 }}>
            <div style={{ position: "absolute", inset: 0, borderRadius: arch ? `${R}px ${R}px 44px 44px` : "50%", overflow: "hidden", background: "radial-gradient(circle at 50% 40%, #ffffff 0%, #fffaf0 55%, #f3e1b6 100%)", border: "14px solid #ffc94a", boxShadow: "0 0 60px rgba(255,190,60,0.55), 0 30px 60px -20px rgba(0,0,0,0.6)" }}>
              <div style={{ position: "absolute", left: R - 800 * (art?.scale ?? 0.5) + (art?.x ?? 0), top: H / 2 - 350 * (art?.scale ?? 0.5) + (art?.y ?? 0), width: 1600, height: 700, transform: `scale(${art?.scale ?? 0.5})`, transformOrigin: "0 0" }}>
                <ShotClock.Provider value={{ durFrames: ART_FRAMES, from: 0, eraAt: () => artEra, timeline: [] }}>
                  <Obj p={art?.popOut ? { ...(art.p ?? {}), layer: "bg" } : art?.p ?? {}} />
                </ShotClock.Provider>
              </div>
            </div>
            {art?.popOut ? (
              <div
                style={{
                  position: "absolute", left: 0, top: -POP_UP, width: W, height: H + POP_UP, overflow: "hidden",
                  // disc: inside the disc + above its centre line. arch: below the arch's centre the frame is full width,
                  // so only the bottom (container) clips; above it the head and shoulders break out.
                  ...(arch ? {} : {
                    WebkitMaskImage: `radial-gradient(circle ${R}px at ${R}px ${R + POP_UP}px, #000 99.6%, transparent 100%), linear-gradient(to bottom, #000 ${R + POP_UP}px, transparent ${R + POP_UP}px)`,
                    maskImage: `radial-gradient(circle ${R}px at ${R}px ${R + POP_UP}px, #000 99.6%, transparent 100%), linear-gradient(to bottom, #000 ${R + POP_UP}px, transparent ${R + POP_UP}px)`,
                  }),
                }}
              >
                <div style={{ position: "absolute", left: R - 800 * art.popOut.scale + (art.popOut.x ?? 0), top: POP_UP + H / 2 - 350 * art.popOut.scale + (art.popOut.y ?? 0), width: 1600, height: 700, transform: `scale(${art.popOut.scale})`, transformOrigin: "0 0", filter: "drop-shadow(0 18px 22px rgba(0,0,0,0.55)) drop-shadow(0 0 16px rgba(255,190,60,0.35))" }}>
                  <ShotClock.Provider value={{ durFrames: ART_FRAMES, from: 0, eraAt: () => artEra, timeline: [] }}>
                    <Obj p={{ ...(art.p ?? {}), layer: "fg" }} />
                  </ShotClock.Provider>
                </div>
              </div>
            ) : null}
            {cover.tag ? (
              <div style={{ position: "absolute", left: "50%", bottom: -26, transform: "translateX(-50%)", padding: "14px 34px", borderRadius: 14, background: "#0a0806", border: "3px solid #ffc94a", fontFamily: F.head, fontWeight: 900, fontSize: 40, color: "#ffc94a", whiteSpace: "nowrap", boxShadow: "0 0 26px rgba(255,190,60,0.45)" }}>
                {cover.tag}
              </div>
            ) : null}
          </div>
        ) : null}
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

