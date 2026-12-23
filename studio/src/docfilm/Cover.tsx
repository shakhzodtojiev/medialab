/**
 * DocCover: the film's ONE cover in the DocFilm premium look, driven by `cover` in shots.json:
 *   { "lines": ["КЕЧАЮ КУНДУЗ", "ҲОЖАТГА", "БОРАСИЗМИ?"],   // huge question, last line gold
 *     "answer": "…", "tag": "…" (ribbon on the art), "brand": pill text (default channel name),
 *     "art": { "kind": <any catalogue kind>, "p": {...}, "scale": 0.5, "x": 0, "y": 0, "era": "modern" } }
 * The still is taken at frame 90 of 100 = the object at 90 % of its animation (`k` in the spec moves it).
 * Audience-first (older men): one question they recognise, one answer, art from the film itself. No logo.
 * Render: uv run python -m src.films.docfilm cover <job>
 */
import { ScriptCtx } from "./script";
import React from "react";
import { AbsoluteFill, CalculateMetadataFunction, staticFile, useVideoConfig } from "remotion";
import { DocProps, EraBackdrop, GoldDefs, ShotClock } from "./kit";
import { LIFE_OBJECTS } from "./life";
import { STONE_OBJECTS } from "./stone";
import { KIDNEY_OBJECTS } from "./kidney";
import { KIDNEY_PEOPLE_OBJECTS } from "./kidney_people";
import { KIDNEY_MORE_OBJECTS } from "./kidney_more";
import { OBJECTS as BASE_OBJECTS } from "./objects";
import { F, Look, pal, setDocStyle } from "./theme";

const OBJECTS = { ...BASE_OBJECTS, ...LIFE_OBJECTS, ...STONE_OBJECTS, ...KIDNEY_OBJECTS, ...KIDNEY_PEOPLE_OBJECTS, ...KIDNEY_MORE_OBJECTS };
const ART_FRAMES = 100;
const POP_UP = 260; // room above the disc for a pop-out head

export type CoverSpec = {
  lines: string[]; answer?: string; tag?: string; brand?: string;
  /** the video's full title ("video nomini to'liq yoz"), shown as a header; the part after
   *  " — " in gold. Horizontal: one line along the top. Vertical: wraps, in place of the brand pill. */
  title?: string;
  art?: { kind: string; p?: Record<string, any>; k?: number; scale?: number; x?: number; y?: number; era?: "archive" | "modern";
    /** 3D pop-out: the object's `layer: "fg"` (the person) drawn again on top, bigger, breaking out of the ring's
     *  upper half; the disc then shows `layer: "bg"` only. */
    popOut?: { scale: number; x?: number; y?: number } };
  /** "artLeft" puts the art left of the text (default right); `frame` "arch" = tall arch instead of the disc.
   *  Use a different layout/frame/scene per film so covers never look alike. */
  layout?: "artRight" | "artLeft"; frame?: "disc" | "arch";
};
type Props = DocProps & { cover?: CoverSpec; title?: string };

export const coverCalculateMetadata: CalculateMetadataFunction<Props> = async ({ props }) => {
  if (props.propsFile && !props.cover) {
    const res = await fetch(staticFile(props.propsFile));
    return { props: { ...props, ...(await res.json()) } };
  }
  return { props };
};

/** The cover's key line: gradient-clipped on a dark cover, the accent colour on a light one. */
const keyText = (L: Look): React.CSSProperties =>
  L.coverEra === 1
    ? { color: pal(1).accent, textShadow: "none" }
    : {
        color: "transparent",
        backgroundImage: L.textGrad,
        WebkitBackgroundClip: "text",
        backgroundClip: "text",
        textShadow: "none", // a dark text-shadow would show through the transparent, gradient-clipped glyphs
        filter: L.name === "golden" ? "drop-shadow(0 0 18px rgba(255,190,60,0.55))" : `drop-shadow(0 0 16px ${pal(0).glow}66)`,
      };

export const DocCover: React.FC<Props> = ({ cover: spec, title, script = "cyrillic", style }) => {
  const L = setDocStyle(style);
  const CP = pal(L.coverEra);
  const dark = L.coverEra === 0;
  const glow = L.name === "golden" ? "rgba(255,190,60,0.55)" : `${CP.glow}66`;
  // the film title from props.json is the cover header unless the spec sets its own
  const cover = spec ? { ...spec, title: spec.title ?? title } : spec;
  // Vertical (Instagram reel cover, 1080x1920): question on top, art below, answer under it, all inside the
  // centre 3:4 band (y 240..1680) that the Instagram profile grid keeps.
  const { width, height } = useVideoConfig();
  const vert = height > width;
  if (!cover) return <AbsoluteFill style={{ background: "#060403" }} />;
  const art = cover.art;
  const Obj = art ? OBJECTS[art.kind] : null;
  const artEra = art?.era === "archive" ? 0 : 1;
  const lines = cover.lines;
  const arch = cover.frame === "arch";
  const W = arch ? 620 : 680, H = arch ? 760 : 680, R = W / 2;
  const size = Math.min(vert ? 112 : cover.title ? 118 : 136, Math.floor((vert ? 880 : 1000) / Math.max(...lines.map((l) => l.length)) * 1.6));
  const [t1, t2] = (cover.title ?? "").toUpperCase().split(" — ");
  // horizontal: one line along the top; vertical: the first part (balanced) + " —", the part after it in gold below.
  const titleEl = cover.title ? (
    <div style={{ fontFamily: F.head, fontWeight: 900, fontSize: vert ? 54 : 42, lineHeight: 1.12, letterSpacing: 1, color: CP.ink, textAlign: "center", whiteSpace: vert ? undefined : "nowrap", maxWidth: vert ? 960 : undefined, textShadow: dark ? "0 4px 18px rgba(0,0,0,0.7)" : "none" }}>
      {vert ? (
        <>
          <div style={{ textWrap: "balance" } as React.CSSProperties}>{t1}{t2 ? " —" : ""}</div>
          {t2 ? <div style={{ color: CP.accent }}>{t2}</div> : null}
        </>
      ) : (
        <>
          {t1}
          {t2 ? <span style={{ color: CP.accent }}>{" — "}{t2}</span> : null}
        </>
      )}
    </div>
  ) : null;
  return (
    <ScriptCtx.Provider value={script}>
    <AbsoluteFill>
      <GoldDefs />
      {titleEl && !vert ? (
        <div style={{ position: "absolute", left: 0, right: 0, top: 40, display: "flex", justifyContent: "center", zIndex: 2 }}>{titleEl}</div>
      ) : null}
      <EraBackdrop m={L.coverEra} />
      <AbsoluteFill style={{ display: "flex", flexDirection: vert ? "column" : cover.layout === "artLeft" ? "row-reverse" : "row", alignItems: "center", justifyContent: "center", gap: vert ? 0 : 70, transform: vert ? `scale(${cover.title ? 0.88 : 0.93})` : undefined, paddingTop: !vert && cover.title ? 90 : 0 }}>
        <div style={{ display: "flex", flexDirection: "column", gap: 34, maxWidth: 980, alignItems: vert ? "center" : undefined, textAlign: vert ? "center" : undefined }}>
          {vert && titleEl ? titleEl : (
          <div style={{ alignSelf: vert ? "center" : "flex-start", padding: "12px 28px", borderRadius: 999, border: `3px solid ${CP.accent}`, background: CP.faint, boxShadow: dark ? `0 0 24px ${glow}` : "none", fontFamily: F.head, fontWeight: 900, fontSize: 32, letterSpacing: 2, color: CP.accent }}>
            {cover.brand ?? "ПРОСТАТА БЕЗИ АДЕНОМАСИ"}
          </div>
          )}
          <div style={{ fontFamily: L.name === "notebook" ? L.titleFont(1) : L.name === "editorial" ? L.titleFont(1) : F.head, fontWeight: L.name === "notebook" ? 700 : 900, fontSize: L.name === "notebook" ? Math.round(size * 1.15) : L.name === "editorial" ? Math.round(size * 0.9) : size, lineHeight: 1.04, textTransform: "uppercase", whiteSpace: "nowrap", color: CP.ink, textShadow: dark ? "0 6px 28px rgba(0,0,0,0.6)" : "none" }}>
            {lines.map((l, i) => (
              <div key={i} style={i === lines.length - 1 ? keyText(L) : undefined}>
                {l}
              </div>
            ))}
          </div>
          {cover.answer && !vert ? (
            <div style={{ alignSelf: "flex-start", padding: "18px 34px", borderRadius: 18, background: L.chip, boxShadow: dark ? `0 0 34px ${glow}` : "0 10px 24px rgba(0,0,0,0.15)", fontFamily: F.head, fontWeight: 900, fontSize: 52, lineHeight: 1, color: L.chipInk }}>
              {cover.answer}
            </div>
          ) : null}
        </div>
        {Obj ? (
          <div style={{ position: "relative", flex: "none", width: W, height: H, marginTop: vert ? (art?.popOut ? 120 : 60) : arch ? 60 : 0 }}>
            <div style={{ position: "absolute", inset: 0, borderRadius: arch ? `${R}px ${R}px 44px 44px` : "50%", overflow: "hidden", background: L.disc, border: `14px solid ${L.ring}`, boxShadow: dark ? `0 0 60px ${glow}, 0 30px 60px -20px rgba(0,0,0,0.6)` : "0 30px 60px -20px rgba(0,0,0,0.35)" }}>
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
              <div style={{ position: "absolute", left: "50%", bottom: -26, transform: "translateX(-50%)", padding: "14px 34px", borderRadius: 14, background: dark ? "#0a0806" : CP.ink, border: `3px solid ${dark ? CP.accent : CP.ink}`, fontFamily: F.head, fontWeight: 900, fontSize: 40, color: dark ? CP.accent : "#ffffff", whiteSpace: "nowrap", boxShadow: dark ? `0 0 26px ${glow}` : "0 10px 22px rgba(0,0,0,0.2)" }}>
                {cover.tag}
              </div>
            ) : null}
          </div>
        ) : null}
        {cover.answer && vert ? (
          <div style={{ marginTop: cover.tag ? 64 : 40, padding: "18px 34px", borderRadius: 18, background: L.chip, boxShadow: dark ? `0 0 34px ${glow}` : "0 10px 24px rgba(0,0,0,0.15)", fontFamily: F.head, fontWeight: 900, fontSize: 52, lineHeight: 1, color: L.chipInk, whiteSpace: "nowrap" }}>
            {cover.answer}
          </div>
        ) : null}
      </AbsoluteFill>
    </AbsoluteFill>
    </ScriptCtx.Provider>
  );
};

