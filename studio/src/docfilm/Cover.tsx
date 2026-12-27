/**
 * DocCover: the one cover of a film (1920 x 1080) or of a Short (1080 x 1920), from `cover` in shots.json:
 *   { "title": "Rentgen nuri *qanday topilgan?*",   // the question in huge type; *key words* marked the style's way
 *     "answer": "1895-yil", "art": { "kind": "xrayHand", "p": {} } }
 * `art` is an illustration of the scenes (SCENES.md), drawn large on the style's page, or any object of the catalogue
 * (CATALOG.md) in a disc or an arch (`frame`); `popOut` lets a person of the catalogue break out of the frame.
 * `photo` instead of `art`: { "src": "jobs/<job>/<file>.jpg", "x": 100, "y": 70 }, a real picture for a film made of footage
 * (owner, 2026-12-24). It fills its side of the cover and melts into the page towards the words; the style draws nothing of its own there. A patient's face and body
 * are blurred in the file before (src/media/privacy_blur.py `blur_region`).
 * `photo.front`: a second real picture that melts into the first: { "src", "cx", "cy", "w", "h" (its field on the cover, px), "x", "y",
 * "zoom", "soft" } (owner, 2026-12-25: a film's cover merges at least two; a Short's has ONE picture that shows what the Short is about).
 * `words`: how wide the words may stand, px, when two pictures need the rest of a film's cover.
 * `answer` stands in a chip under the question, never wider than the words, `icon` (a name of SCENES.md) before its words: `video` before «Haqiqiy operatsiya».
 * The still is taken at frame 90 of 100 = the art at 90 % of its animation (`k` in the spec moves it).
 * One question the viewer recognises, one answer, art from the video itself. The video's title is not written on it
 * and there is no logo (owner, 2026-12-24).
 */
import React, { useMemo } from "react";
import { AbsoluteFill, CalculateMetadataFunction, Img, staticFile, useVideoConfig } from "remotion";
import { OBJECTS } from "./catalogue";
import { DocProps, EraBackdrop, GoldDefs, ShotClock } from "./kit";
import { SceneryCtx } from "./scenery";
import { ART_KINDS, Art } from "./scenes/art";
import { melt } from "./scenes/footage";
import { Icon } from "./scenes/icons";
import { Kicker, Text, fitText, textW, titleType, useBeat } from "./scenes/ui";
import { ScriptCtx, useTx } from "./script";
import { DocStyle, F, LOOKS, look, pal, setDocStyle } from "./theme";
import { FontGate } from "./video";

const FRAMES = 100;
const POP_UP = 260; // room above the disc for a head that breaks out of it

type Picture = { src: string; x?: number; y?: number; zoom?: number };

export type CoverSpec = {
  title?: string;
  /** the question line by line, the last line is the key (instead of `title`) */
  lines?: string[];
  answer?: string;
  /** an icon of SCENES.md before the answer's words */
  icon?: string;
  /** ribbon under a framed object */
  tag?: string;
  /** the topic in small type above the question */
  brand?: string;
  art?: {
    kind: string; p?: Record<string, any>; k?: number; scale?: number; x?: number; y?: number; era?: "archive" | "modern";
    /** the object's `layer: "fg"` (the person) drawn again on top, bigger, breaking out of the frame's upper half; the
     *  frame then shows `layer: "bg"` only */
    popOut?: { scale: number; x?: number; y?: number };
  };
  /** a file of studio/public; `x`, `y` (%): the part that stays in view, `zoom`, `size`: its width (film) or height (Short) */
  photo?: Picture & {
    size?: number;
    /** how much of the picture is left at the lower edge (0.35); 1 = whole, where the style's dots would show through skin */
    foot?: number;
    /** a second real picture in front of the first (owner, 2026-12-25: one cover tells the whole film): `w` x `h` px
     *  around the point `cx`, `cy` of the cover, `soft` (0.24) of it melts at each edge into the picture behind; it may hang over the cover's edge */
    front?: Picture & { cx: number; cy: number; w: number; h: number; soft?: number };
  };
  /** a film's cover: how wide the words may stand, px, when the second picture has its place between them and the person */
  words?: number;
  /** covers of one series in the same letters (owner, 2026-12-25): the title face, weight, case and side of the style `of`,
   *  `size` px at most; the page, the colours and the marks stay the cover's own */
  letters?: { of: DocStyle; size?: number };
  layout?: "artRight" | "artLeft"; frame?: "disc" | "arch";
  /** era of the page (default: the style's), hour of the dusk sky, scene colour of confetti */
  era?: "archive" | "modern"; hour?: number; scene?: number;
};
type Props = DocProps & { cover?: CoverSpec };

export const coverMetadata: CalculateMetadataFunction<Props> = async ({ props }) => {
  if (!props.propsFile || props.cover) return { props };
  const res = await fetch(staticFile(props.propsFile));
  return { props: { ...props, ...(await res.json()) } };
};

/** The style the cover's words are set in. */
const letters = (cover: CoverSpec) => (cover.letters ? LOOKS[cover.letters.of] : look());

/** The question, as large as its place allows: its lines and their height. */
function useQuestion(cover: CoverSpec, w: number, h: number) {
  const { m } = useBeat();
  const tx = useTx();
  const L = look();
  const T = letters(cover);
  const type = useMemo(() => ({ ...titleType(m), font: T.titleFont(m), weight: T.titleWeight(m), track: T.skin.track, upper: T.name !== "notebook" && T.name !== "messenger", lead: 1.08 }), [m, T]);
  const max = cover.letters?.size ?? 190 * T.skin.max;
  const rows = useMemo(() => {
    if (cover.title) return [fitText(tx(cover.title), { w, h, lines: 5, max, type })];
    const src = (cover.lines ?? []).map((l, i, a) => (i === a.length - 1 ? `*${tx(l)}*` : tx(l)));
    const size = Math.min(h / (src.length * type.lead), ...src.map((l) => fitText(l, { w, lines: 1, max, type }).size));
    return src.map((l) => fitText(l, { w, lines: 1, max: size, type }));
  }, [cover.title, cover.lines, w, h, max, type, tx]);
  return { rows, h: rows.reduce((s, r) => s + r.h, 0) };
}

const Chip: React.FC<{ text: string; icon?: string; x: number; y: number; size: number; centre: boolean; type: ReturnType<typeof look> }> = ({ text, icon, x, y, size, centre, type }) => {
  const L = look();
  const tx = useTx();
  const S = L.skin.surface(L.coverEra);
  return (
    <div style={{ position: "absolute", display: "flex", alignItems: "center", gap: size * 0.32, left: x, top: y, translate: centre ? "-50% 0" : undefined, padding: `${size * 0.3}px ${size * 0.62}px`, borderRadius: Math.min(size, S.radius), background: L.chip, boxShadow: "0 14px 30px rgba(0,0,0,0.26)", fontFamily: type.fonts.head, fontWeight: 800, fontSize: size, lineHeight: 1.1, whiteSpace: "nowrap", color: L.chipInk, textTransform: type.skin.upper ? "uppercase" : undefined }}>
      {icon ? <Icon name={icon} size={size * 0.98} color={L.chipInk} stroke={2.8} /> : null}
      {tx(text)}
    </div>
  );
};

/** An object of the catalogue in a disc or an arch. */
const Framed: React.FC<{ cover: CoverSpec; x: number; y: number }> = ({ cover, x, y }) => {
  const L = look();
  const tx = useTx();
  const art = cover.art!;
  const Obj = OBJECTS[art.kind];
  if (!Obj) throw new Error(`cover: no art '${art.kind}'. Illustrations: ${ART_KINDS.join(", ")}, or any kind of CATALOG.md`);
  const P = pal(L.coverEra);
  const dark = L.coverEra === 0;
  const glow = L.name === "golden" ? "rgba(255,190,60,0.55)" : `${P.glow}66`;
  const arch = cover.frame === "arch";
  const W = arch ? 620 : 680, H = arch ? 760 : 680, R = W / 2;
  const era = art.era === "archive" ? 0 : 1;
  const clock = { durFrames: FRAMES, from: 0, eraAt: () => era, timeline: [] };
  const mask = `radial-gradient(circle ${R}px at ${R}px ${R + POP_UP}px, #000 99.6%, transparent 100%), linear-gradient(to bottom, #000 ${R + POP_UP}px, transparent ${R + POP_UP}px)`;
  const stage = (s: number, dx = 0, dy = 0, top = 0): React.CSSProperties => ({ position: "absolute", left: R - 800 * s + dx, top: top + H / 2 - 350 * s + dy, width: 1600, height: 700, scale: String(s), transformOrigin: "0 0" });
  return (
    <div style={{ position: "absolute", left: x - W / 2, top: y - H / 2, width: W, height: H }}>
      <div style={{ position: "absolute", inset: 0, borderRadius: arch ? `${R}px ${R}px 44px 44px` : "50%", overflow: "hidden", background: L.disc, border: `14px solid ${L.ring}`, boxShadow: dark ? `0 0 60px ${glow}, 0 30px 60px -20px rgba(0,0,0,0.6)` : "0 30px 60px -20px rgba(0,0,0,0.35)" }}>
        <div style={stage(art.scale ?? 0.5, art.x, art.y)}><ShotClock.Provider value={clock}><Obj p={art.popOut ? { ...art.p, layer: "bg" } : art.p ?? {}} /></ShotClock.Provider></div>
      </div>
      {art.popOut ? (
        // disc: inside the disc and above its centre line; arch: below the arch's centre the frame is full width, only the bottom clips
        <div style={{ position: "absolute", left: 0, top: -POP_UP, width: W, height: H + POP_UP, overflow: "hidden", ...(arch ? {} : { WebkitMaskImage: mask, maskImage: mask }) }}>
          <div style={{ ...stage(art.popOut.scale, art.popOut.x, art.popOut.y, POP_UP), filter: "drop-shadow(0 18px 22px rgba(0,0,0,0.55))" }}><ShotClock.Provider value={clock}><Obj p={{ ...art.p, layer: "fg" }} /></ShotClock.Provider></div>
        </div>
      ) : null}
      {cover.tag ? <div style={{ position: "absolute", left: "50%", bottom: -26, translate: "-50% 0", padding: "14px 34px", borderRadius: 14, background: dark ? "#0a0806" : P.ink, border: `3px solid ${dark ? P.accent : P.ink}`, fontFamily: F.head, fontWeight: 900, fontSize: 40, color: dark ? P.accent : "#ffffff", whiteSpace: "nowrap", boxShadow: "0 10px 22px rgba(0,0,0,0.25)" }}>{tx(cover.tag)}</div> : null}
    </div>
  );
};

const Real: React.FC<{ p: Picture }> = ({ p }) => {
  const at = `${p.x ?? 50}% ${p.y ?? 50}%`;
  return <Img src={staticFile(p.src)} style={{ width: "100%", height: "100%", objectFit: "cover", objectPosition: at, scale: String(p.zoom ?? 1), transformOrigin: at }} />;
};

type Front = NonNullable<NonNullable<CoverSpec["photo"]>["front"]>;

/** A field that is whole in its middle and melts at its edges as softly as `melt`; a corner melts twice, so it is round. An
 *  edge on the cover's own edge or beyond it stays whole. */
const field = ({ cx, cy, w, h, soft = 0.24 }: Front, W: number, H: number) =>
  ([["to right", w, cx + w / 2 < W], ["to left", w, cx - w / 2 > 0], ["to bottom", h, cy + h / 2 < H], ["to top", h, cy - h / 2 > 0]] as const)
    .filter(([, , inside]) => inside).map(([to, size]) => melt(size, size * soft, to)).join(", ") || "none";

/** A real picture on its side of the cover: its inner edge melts into the page, its foot sinks a little into it. */
const Photo: React.FC<{ photo: NonNullable<CoverSpec["photo"]>; size: number; flip: boolean }> = ({ photo, size, flip }) => {
  const { width: W, height: H } = useVideoConfig();
  const v = H > W, w = v ? W : size, h = v ? size : H;
  const mask = `${melt(size, size * (v ? 0.3 : 0.28), v ? "to top" : flip ? "to right" : "to left")}, linear-gradient(to bottom, #000 72%, rgba(0,0,0,${photo.foot ?? 0.35}))`;
  const front = photo.front, edge = front ? field(front, W, H) : "none";
  return (
    <>
    <div style={{ position: "absolute", ...(v ? { left: 0, bottom: 0 } : { top: 0, ...(flip ? { left: 0 } : { right: 0 }) }), width: w, height: h, overflow: "hidden", maskImage: mask, WebkitMaskImage: mask, maskComposite: "intersect", WebkitMaskComposite: "source-in" }}>
      <Real p={photo} />
    </div>
    {front ? <div style={{ position: "absolute", left: front.cx - front.w / 2, top: front.cy - front.h / 2, width: front.w, height: front.h, overflow: "hidden", maskImage: edge, WebkitMaskImage: edge, maskComposite: "intersect", WebkitMaskComposite: "source-in" }}><Real p={front} /></div> : null}
    </>
  );
};

const Page: React.FC<{ cover: CoverSpec }> = ({ cover }) => {
  const { width, height } = useVideoConfig();
  const L = look();
  const v = height > width; // everything inside the middle 3:4 band (y 240-1680) that the profile grid keeps
  const own = cover.art && ART_KINDS.includes(cover.art.kind);
  const flip = !v && cover.layout === "artLeft";
  const type = letters(cover);
  const centre = v || type.skin.align === "center"; // a Short's words stand in the middle, as its titles do (owner, 2026-12-25)
  const tx = useTx();
  const brand = cover.brand ? 82 : 0;
  const real = cover.photo, shot = real ? real.size ?? (v ? 1240 : 1200) : 0;
  // arena: the border between the two sides leans, the words stay on their own side of it
  const T = v ? { x: 80, y: 262, w: 920, h: 520 } : real ? { x: flip ? shot + 40 : 90, y: 100, w: cover.words ?? width - shot - 50, h: 880 } : { x: flip ? 960 : 100, y: 100, w: L.name === "arena" ? 780 : 860, h: 880 };
  // the chip is as wide as the words at most, whatever the face of its letters
  const em = cover.answer ? textW(tx(cover.answer), 1, { font: type.fonts.head, weight: 800, track: 0, lead: 1.1, upper: type.skin.upper }) + 1.24 + (cover.icon ? 1.3 : 0) : 0;
  const size = v ? 66 : Math.min(62, T.w / Math.max(em, 1));
  const chip = cover.answer ? size * 1.7 + 44 : 0;
  const q = useQuestion(cover, T.w, T.h - brand - (v ? 0 : chip));
  const ty = T.y + brand + (v ? 0 : Math.max(0, (T.h - brand - chip - q.h) / 2));
  // a Short: the picture takes all the room between the question and the answer, and ends above the answer; a real picture
  // stays free: the answer stands right under the question, as on a film's cover
  const under = !v || !!real;
  const chipY = 1560;
  const top = ty + q.h + 56;
  const A = v ? { x: 60, y: top, w: 960, h: (cover.answer ? chipY - 34 : 1640) - top } : { x: flip ? 40 : 1010, y: 80, w: 870, h: 920 };
  let y = ty;
  return (
    <>
      {real ? <Photo photo={real} size={shot} flip={flip} /> : cover.art ? (own ? <Art a={{ kind: cover.art.kind, p: cover.art.p, s: cover.art.scale, x: cover.art.x, y: cover.art.y }} {...A} at={-1} /> : <Framed cover={cover} x={A.x + A.w / 2} y={A.y + A.h / 2 + (cover.art.popOut ? 60 : 0)} />) : null}
      <Kicker text={cover.brand} x={T.x} y={ty - brand} w={T.w} at={-1} align={centre ? "center" : "left"} />
      {q.rows.map((r, i) => { const at = y; y += r.h; return <Text key={i} fit={r} x={T.x} y={at} w={T.w} at={-1} align={centre ? "center" : "left"} />; })}
      {cover.answer ? <Chip text={cover.answer} icon={cover.icon} x={!under ? width / 2 : centre ? T.x + T.w / 2 : T.x} y={under ? ty + q.h + 40 : chipY} size={size} centre={!under || centre} type={type} /> : null}
    </>
  );
};

export const DocCover: React.FC<Props> = ({ cover, script = "cyrillic", style }) => {
  const L = setDocStyle(style);
  if (!cover) return <AbsoluteFill style={{ background: L.archive.bg1 }} />;
  if (cover.letters) void [letters(cover).titleFont(0), letters(cover).titleFont(1), letters(cover).fonts.head]; // asked for before FontGate waits
  const m = cover.era ? (cover.era === "modern" ? 1 : 0) : L.coverEra;
  return (
    <ScriptCtx.Provider value={script}>
      <FontGate>
        <SceneryCtx.Provider value={{ i: cover.scene ?? 0, prev: cover.scene ?? 0, into: 1, hour: cover.hour ?? 22, side: 0.5 }}>
          <AbsoluteFill>
            <GoldDefs />
            <EraBackdrop m={m} bare={!!cover.photo} />
            <ShotClock.Provider value={{ durFrames: FRAMES, from: 0, eraAt: () => m, timeline: [] }}><Page cover={cover} /></ShotClock.Provider>
          </AbsoluteFill>
        </SceneryCtx.Provider>
      </FontGate>
    </ScriptCtx.Provider>
  );
};
