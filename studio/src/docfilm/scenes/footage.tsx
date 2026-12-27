/**
 * Real filmed footage beside a title and a drawing. The footage is one layer under the scenes (`FootageTrack`, drawn by
 * video.tsx): it stands on one side of the frame, its inner edge melts into the style's page, and it stays there while the
 * words and the drawing change; a new clip dissolves into the old one, `wide` lets it grow. `footage` itself draws the
 * other side. In a Short `full` lets a clip filmed upright fill the whole frame, the words stand on it (its upper and lower
 * parts are shaded for them) and nothing is drawn beside it; before a bright `wall` the wall goes on above the clip and nothing
 * is shaded where the style's words are dark there. A filmed person is only cut and reframed here; faces are blurred before (src/media/privacy_blur.py).
 */
import { Video } from "@remotion/media";
import React, { useContext, useMemo } from "react";
import { AbsoluteFill, Freeze, Sequence, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import type { CutPlan } from "../cuts";
import { edgeIn, edgeOut } from "../edges";
import { Shot, ShotClock } from "../kit";
import { useTx } from "../script";
import { DARK_INK, look, onInk, pal } from "../theme";
import { Art } from "./art";
import type { SceneDef, SceneProps } from "./head";
import { Icon } from "./icons";
import { Badge, INOUT, Kicker, KICKER_H, Label, Title, Words, clamp, itemAt, useBeat, useBox, useStandingRoom, useTitle } from "./ui";

/** The footage's part of the frame (wide film: its width, Short: its height), and how much of it melts away. */
const PANEL = { film: { normal: 960, wide: 1250, fade: 280 }, short: { normal: 690, wide: 780, fade: 210 } };
const FULL = 1920; // `full`: the height of a Short
/** Words standing on the footage; `bright`: on one with a `wall`. */
const plate = (bright = false) => ({ padding: "10px 26px", borderRadius: Math.min(36, look().skin.surface(0).radius), ...(bright ? { background: "rgba(255,255,255,0.94)", color: "#16202b", boxShadow: "0 6px 18px rgba(20,40,60,0.18)" } : { background: "rgba(10,12,16,0.62)", color: "#ffffff" }), fontFamily: look().fonts.head, fontWeight: 700, fontSize: 34, lineHeight: "46px", whiteSpace: "nowrap" }) as const;
const DISSOLVE = 14; // frames in which one clip gives way to the next
const JUMP = 6; // the same, when a clip only leaves out some of its own seconds: longer, and the one who speaks shows twice
/** Light words on a `wall`: a style whose words stay light by day needs its shade there, too. */
const light = (m: number) => onInk(pal(m).ink) === DARK_INK;
const UNDER = 30; // frames a clip stays under the clinic card that covers it
const span = (p: Record<string, any>, v: boolean): number => (v && p.full) ? FULL : PANEL[v ? "short" : "film"][p.wide ? "wide" : "normal"];

// ------------------------------------------------------------------ the layer of the footage
/** Written by the pipeline: `ratio` = width / height of the clip, `pictures` = the second at which each picture shown was
 *  taken (of a slowed clip and of one with a `view`; a phone takes them unevenly). */
type Piece = { clip: string; from: number; rate: number; ratio: number; pictures?: number[]; a: number; b: number };
type Stand = { at: number; size: number; x: number; y: number; zoom: number; dim: number; down: number; wall?: string; shade: boolean };
/** Something shown on the footage itself: a ring that follows it through the clip, with its name. `keys`: [second of the
 *  clip, x %, y %, radius %] of the clip's picture; `to`: where the name stands. */
type Mark = { t: string; keys: [number, number, number, number?][]; to?: "left" | "right" | "up" | "down" };
type Marked = { a: number; b: number; from: number; rate: number; ratio: number; marks: Mark[] };
type FootageRun = { key: string; a: number; b: number; right: boolean; pieces: Piece[]; stands: Stand[]; marked: Marked[]; stay?: boolean; enter?: CutPlan; exit?: CutPlan; leaves: [number, number] };

/** The frames, counted from the end of its last shot, in which a run goes away. The next title often stands where the footage
 *  stood: at a quiet cut the footage goes with the old words, behind a cover at once, at a mix before the new words show. */
const leaving = (next?: CutPlan): [number, number] => (next?.kind === "quiet" ? [-9, 3] : next?.kind === "over" ? [0, 0] : next?.kind === "mix" ? [0, Math.round(next.frames * 0.4)] : [0, DISSOLVE]);

/** Consecutive footage shots stand on one stage; a clip that runs on from shot to shot is played once, without a cut. Where
 *  the style uncovers the new scene along an edge (a page turns), the footage changes along the same edge: `enter`, `exit`. */
function footageRuns(shots: Shot[], plans: CutPlan[], fps: number, v: boolean): FootageRun[] {
  const runs: FootageRun[] = [];
  // before a Short's clinic card a whole-frame clip stays until the card covers it: the style's page never shows between them
  const card = (i: number) => v && !!shots[i].p?.full && shots[i + 1]?.kind === "clinicCall";
  shots.forEach((s, i) => {
    if (s.kind !== "footage") return;
    const p = s.p ?? {}, a = Math.round(s.start * fps), b = Math.round(s.end * fps), right = p.side === "right", rate = p.rate ?? 1, from = p.from ?? 0;
    const edge = (q?: CutPlan) => (q?.kind === "clip" ? q : undefined), enter = edge(plans[i]);
    let run = runs[runs.length - 1];
    if (!run || run.b !== a || run.right !== right || i === 0 || enter) { run = { key: String(s.id), a, b, right, pieces: [], stands: [], marked: [], enter, leaves: leaving() }; runs.push(run); }
    run.exit = edge(plans[i + 1]);
    run.leaves = leaving(plans[i + 1]);
    run.b = b;
    run.stay = card(i);
    run.stands.push({ at: a - run.a, size: span(p, v), x: p.x ?? 50, y: p.y ?? 50, zoom: p.zoom ?? 1, dim: p.view ? 0.62 : 0, down: v && p.full ? p.down ?? 0 : 0, wall: p.wall, shade: !p.wall || light(s.era === "archive" ? 0 : 1) });
    if (p.marks?.length) run.marked.push({ a: a - run.a, b: b - run.a, from, rate, ratio: p.ratio ?? 9 / 16, marks: p.marks });
    const last = run.pieces[run.pieces.length - 1];
    if (last && last.clip === p.clip && last.rate === rate && Math.abs(last.from + ((last.b - last.a) / fps) * rate - from) < 0.1) {
      last.b = b - run.a;
      last.pictures = last.pictures && p.pictures && [...last.pictures, ...p.pictures.filter((t: number) => t > last.pictures![last.pictures!.length - 1])];
    } else run.pieces.push({ clip: p.clip, from, rate, ratio: p.ratio ?? 9 / 16, pictures: p.pictures, a: a - run.a, b: b - run.a });
  });
  return runs;
}

/** 1 where the footage is whole, then a soft slope to 0: no visible line where the page begins. */
export const melt = (size: number, fade: number, to: string) => {
  const stops = Array.from({ length: 9 }, (_, i) => { const t = i / 8, e = t * t * (3 - 2 * t); return `rgba(0,0,0,${(1 - e).toFixed(3)}) ${(size - fade + fade * t).toFixed(1)}px`; });
  return `linear-gradient(${to}, ${stops.join(", ")})`;
};

/** Under the title and the captions of a `full` clip. */
const SHADE = "linear-gradient(to bottom, rgba(7,10,18,0.78) 0px, rgba(7,10,18,0.7) 400px, rgba(7,10,18,0.5) 520px, rgba(7,10,18,0) 780px, rgba(7,10,18,0) 1180px, rgba(7,10,18,0.5) 1480px, rgba(7,10,18,0.6) 1920px)";
const WALL = 220; // px in which a bright wall that goes on above the clip gives way to the clip's own

/** frames a run is still seen after its last shot; a turning page covers it when it is half over */
const after = (r: FootageRun) => (r.stay ? UNDER : r.exit ? (r.exit.cut === "page" ? Math.ceil(r.exit.frames / 2) : r.exit.frames) : r.leaves[1]);

const Run: React.FC<{ run: FootageRun }> = ({ run }) => {
  const frame = useCurrentFrame();
  const { fps, width: W, height: H } = useVideoConfig();
  const v = H > W;
  // how much of the frame the footage takes now: from the last shot's size to this one's
  let i = run.stands.length - 1;
  while (i > 0 && frame < run.stands[i].at) i--;
  const to = run.stands[i], was = run.stands[Math.max(0, i - 1)], e = INOUT(clamp((frame - to.at) / (0.8 * fps)));
  const now = (k: "size" | "dim") => was[k] + (to[k] - was[k]) * e;
  const size = now("size");
  /** A clip glides from shot to shot while it runs on; a new clip stands in its own place from its first picture. */
  const stand = (q: { a: number; b: number }) => {
    let n = run.stands.length - 1;
    while (n > 0 && (run.stands[n].at >= q.b || frame < run.stands[n].at) && run.stands[n].at > q.a) n--;
    const b = run.stands[n], a = b.at > q.a ? run.stands[n - 1] : b, f = INOUT(clamp((frame - b.at) / (0.8 * fps)));
    return { zoom: a.zoom + (b.zoom - a.zoom) * f, x: a.x + (b.x - a.x) * f, y: a.y + (b.y - a.y) * f, top: (a.down + (b.down - a.down) * f) * full, wall: b.wall, shade: b.shade };
  };
  const w = v ? W : size, h = v ? size : H;
  const { fade, wide } = PANEL[v ? "short" : "film"], full = v ? clamp((size - wide) / (FULL - wide)) : 0; // 1: the whole frame, no edge
  const mask = melt(size + fade * full, fade, v ? "to bottom" : run.right ? "to left" : "to right");
  const gone = frame - (run.b - run.a), [g0, g1] = run.leaves;
  const shown = (run.a === 0 || run.enter ? 1 : INOUT(clamp(frame / DISSOLVE))) * (run.stay || run.exit ? 1 : 1 - INOUT(clamp((gone - g0) / Math.max(1, g1 - g0))));
  const edge = run.enter && frame < run.enter.frames ? edgeIn(run.enter.cut, frame / run.enter.frames, W, H) : run.exit && gone > 0 ? edgeOut(run.exit.cut, clamp(gone / run.exit.frames), W, H) : undefined;
  const side = run.right ? { right: 0 } : { left: 0 };
  return (
    <AbsoluteFill style={edge}>
      <div style={{ position: "absolute", top: 0, ...side, width: w, height: h, overflow: "hidden", opacity: shown, maskImage: mask, WebkitMaskImage: mask }}>
          {run.pieces.map((q, n) => (
            // a clip stays under the next one until that one is whole; the last one goes with the run
            <Sequence key={q.a} name={`footage ${q.clip.split("/").pop()}`} from={q.a} durationInFrames={q.b - q.a + (n < run.pieces.length - 1 ? DISSOLVE : after(run))} layout="none">
              <Clip q={q} comes={n === 0 ? 0 : run.pieces[n - 1].clip === q.clip ? JUMP : DISSOLVE} w={w} h={h} full={full} {...stand(q)} />
            </Sequence>
          ))}
        {full > 0 ? <div style={{ position: "absolute", inset: 0, background: `rgba(7,10,18,${(now("dim") * full).toFixed(3)})` }} /> : null}
      </div>
      <div style={{ position: "absolute", top: 0, ...side, width: w, height: h }}>
        {run.marked.filter((q) => frame >= q.a && frame < q.b).map((q) => {
          const own = stand(run.pieces.find((c) => q.a >= c.a && q.a < c.b)!), at = placed(w, h - own.top, q.ratio, own);
          return q.marks.map((mark, n) => <Ring key={`${q.a}.${n}`} mark={mark} t={q.from + ((frame - q.a) / fps) * q.rate} rate={q.rate} left={(q.b - frame) / fps} place={{ ...at, top: at.top + own.top }} />);
        })}
      </div>
    </AbsoluteFill>
  );
};
/** The clip covers its part of the frame; x, y say which part of it stays in view. */
const place = (w: number, h: number, ratio: number, zoom: number, x: number, y: number) => {
  const cw = Math.max(w, h * ratio) * zoom, ch = cw / ratio;
  return { left: (-x / 100) * (cw - w), top: (-y / 100) * (ch - h), width: cw, height: ch };
};
const placed = (w: number, h: number, ratio: number, s: { zoom: number; x: number; y: number }) => place(w, h, ratio, s.zoom, s.x, s.y);
/** `t`: the clip's second now, `rate`: how many of them pass in one; `left`: seconds until the shot ends (the mark is gone before the picture changes). */
type Place = { left: number; top: number; width: number; height: number };
const Ring: React.FC<{ mark: Mark; t: number; rate: number; left: number; place: Place }> = ({ mark, t, rate, left, place: q }) => {
  const tx = useTx();
  const { keys, to = "right" } = mark, first = keys[0][0], last = keys[keys.length - 1][0];
  const on = INOUT(clamp((t - first) / rate / 0.45)) * INOUT(clamp((last - t) / rate / 0.35)) * clamp(left / 0.3);
  if (on <= 0) return null;
  let i = 0;
  while (i < keys.length - 2 && t >= keys[i + 1][0]) i++;
  const a = keys[i], b = keys[Math.min(i + 1, keys.length - 1)], f = clamp((t - a[0]) / Math.max(1e-6, b[0] - a[0]));
  const at = (n: number, none: number) => ((a[n] ?? none) + ((b[n] ?? none) - (a[n] ?? none)) * f) / 100;
  const cx = q.left + at(1, 0) * q.width, cy = q.top + at(2, 0) * q.height, r = at(3, 9) * q.width * (1.35 - 0.35 * on);
  const d = { left: [-1, 0], right: [1, 0], up: [0, -1], down: [0, 1] }[to], arm = 46, x1 = cx + d[0] * (r + arm), y1 = cy + d[1] * (r + arm);
  return (
    <div style={{ position: "absolute", inset: 0, opacity: on }}>
      <svg width="100%" height="100%" style={{ position: "absolute", inset: 0, overflow: "visible", filter: "drop-shadow(0 1px 5px rgba(0,0,0,0.55))" }}>
        <circle cx={cx} cy={cy} r={r} fill="none" stroke="#ffffff" strokeWidth={4} />
        <line x1={cx + d[0] * r} y1={cy + d[1] * r} x2={x1} y2={y1} stroke="#ffffff" strokeWidth={4} strokeLinecap="round" />
      </svg>
      <div style={{ position: "absolute", left: x1, top: y1, translate: `${(d[0] - 1) * 50}% ${(d[1] - 1) * 50}%`, ...plate() }}>{tx(mark.t)}</div>
    </div>
  );
};
/**
 * The filmed pictures shown at this moment, `at` = the second of the clip each was taken. A slowed clip would stand and jump:
 * the next picture comes in over the one before it, by as much as the moment lies between the two. Each is asked for by the
 * middle of its own time, never by the moment itself: near the edge between two the player would take the neighbour for a frame.
 */
function useFilmed(clip: string, from: number, rate: number, pictures?: number[]): { at: number; opacity: number; el: React.ReactNode }[] {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const own = { src: staticFile(clip), muted: true, objectFit: "fill", style: { position: "absolute", inset: 0, width: "100%", height: "100%" } } as const;
  const melts = rate < 1 && !!pictures && pictures.length > 2, start = Math.round(from * fps);
  // at its own speed the player chooses, and it takes a picture that begins within a millisecond, too
  const t = melts ? from + (frame / fps) * rate : (start + frame * rate) / fps + 0.001;
  let n = 0;
  while (pictures && n < pictures.length - 3 && t >= pictures[n + 1]) n++;
  if (!melts) return [{ at: pictures ? pictures[n] : t, opacity: 1, el: <Video {...own} trimBefore={start} playbackRate={rate} /> }];
  // the player never goes past the frames its sequence has left: late in a video a later second of the clip would stand
  // still, so the moment is asked for as the clip's beginning
  const el = (i: number) => {
    const moment = ((pictures[i] + (pictures[i + 1] ?? pictures[i])) / 2) * fps, first = Math.floor(moment);
    return <Freeze frame={moment - first}><Video {...own} trimBefore={first} /></Freeze>;
  };
  return [{ at: pictures[n], opacity: 1, el: el(n) }, { at: pictures[n + 1], opacity: clamp((t - pictures[n]) / (pictures[n + 1] - pictures[n])), el: el(n + 1) }];
}
/** `comes`: the frames in which it covers the clip before it, with its own wall and shade; `top`: it begins lower. */
const Clip: React.FC<{ q: Piece; comes: number; w: number; h: number; full: number; zoom: number; x: number; y: number; top: number; wall?: string; shade: boolean }> = ({ q, comes, w, h, full, zoom, x, y, top, wall, shade }) => {
  const frame = useCurrentFrame();
  const pictures = useFilmed(q.clip, q.from, q.rate, q.pictures);
  const above = melt(top + WALL, WALL, "to bottom");
  return (
    <div style={{ position: "absolute", inset: 0, opacity: comes ? INOUT(clamp((frame + 1) / comes)) : 1 }}>
      <div style={{ position: "absolute", left: 0, top, width: w, height: h - top, overflow: "hidden" }}>
        <div style={{ position: "absolute", ...place(w, h - top, q.ratio, zoom, x, y) }}>
          {pictures.map((o, i) => <div key={i} style={{ position: "absolute", inset: 0, opacity: o.opacity }}>{o.el}</div>)}
        </div>
      </div>
      {full > 0 && wall ? <div style={{ position: "absolute", inset: 0, opacity: full, background: wall, maskImage: above, WebkitMaskImage: above }} /> : null}
      {full > 0 && shade ? <div style={{ position: "absolute", inset: 0, opacity: full, background: SHADE }} /> : null}
    </div>
  );
};

/**
 * The round picture of the operating room's screen, large and still: the clip once more, moved so that the picture stays in
 * the middle. `keys`: [second, x %, y %, half width %, half height %], found by src/media/screen_view.py. With a `clip` of its
 * own it shows another screen than the footage beside it (the camera's next to the ultrasound's); `name` says which.
 */
const View: React.FC<{ p: Record<string, any>; x: number; y: number; d: number }> = ({ p, x, y, d }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const { dur, go } = useBeat();
  const { from: clock } = useContext(ShotClock);
  const tx = useTx();
  const q = p.view.clip ? p.view : p; // whose picture it is
  const rate = q.rate ?? 1, t = (q.from ?? 0) + (frame / fps) * rate, keys: number[][] = p.view.keys, marks: Mark[] = p.view.marks ?? [];
  const pictures = useFilmed(q.clip, q.from ?? 0, rate, q.pictures);
  /** where the whole filmed picture lies so that the round one in it fills the circle: each picture by its own moment */
  const lay = (at: number) => {
    let i = 0;
    while (i < keys.length - 2 && at >= keys[i + 1][0]) i++;
    const a = keys[i], b = keys[Math.min(i + 1, keys.length - 1)], f = clamp((at - a[0]) / Math.max(1e-6, b[0] - a[0]));
    const [, cx, cy, rx, ry] = a.map((v, n) => v + (b[n] - v) * f);
    const w = (d * EDGE) / (rx / 50), h = (d * EDGE) / (ry / 50);
    return { left: d / 2 - (cx / 100) * w, top: d / 2 - (cy / 100) * h, width: w, height: h };
  };
  const e = clock === 0 || p.keep ? 1 : go(0.02, 0.7);
  return (
    <div style={{ position: "absolute", left: x, top: y, width: d, height: d, opacity: e, scale: String(0.94 + 0.06 * e) }}>
      <div style={{ position: "absolute", inset: 0, borderRadius: "50%", overflow: "hidden", background: "#12100f", boxShadow: "0 0 0 6px #ffffff, 0 22px 60px rgba(0,0,0,0.28)" }}>
        {pictures.map((o, i) => <div key={i} style={{ position: "absolute", ...lay(o.at), opacity: o.opacity }}>{o.el}</div>)}
      </div>
      {marks.map((mark, n) => <Ring key={n} mark={mark} t={t} rate={rate} left={(dur - frame) / fps} place={{ left: 0, top: 0, width: d, height: d }} />)}
      {p.view.name ? <div style={{ position: "absolute", left: "50%", bottom: 26, translate: "-50% 0", ...plate() }}>{tx(p.view.name)}</div> : null}
    </div>
  );
};
const EDGE = 1.08; // a little of the picture's own soft edge is cut off

export const FootageTrack: React.FC<{ shots: Shot[]; plans: CutPlan[] }> = ({ shots, plans }) => {
  const { fps, width, height, durationInFrames } = useVideoConfig();
  const runs = useMemo(() => footageRuns(shots, plans, fps, height > width), [shots, plans, fps, width, height]);
  return (
    <AbsoluteFill>
      {runs.map((r) => <Sequence key={r.key} name="footage" from={r.a} durationInFrames={Math.min(durationInFrames - r.a, r.b - r.a + after(r))}><Run run={r} /></Sequence>)}
    </AbsoluteFill>
  );
};

// ------------------------------------------------------------------ footage: what stands beside it
type Item = { icon?: string; t: string; tone?: "accent" | "alt" | "good" | "bad" };
const Footage: React.FC<SceneProps> = ({ p, title }) => {
  const B = useBox();
  const b = useBeat();
  const tx = useTx();
  const { P, skin } = b;
  const clock = useContext(ShotClock), at0 = clock.from === 0 ? -1 : 0; // the film's first frame is complete at once
  const right = p.side === "right", size = span(p, B.v), full = B.v && !!p.full, bright = full && !!p.wall && !light(clock.eraAt(clock.from + Math.round(clock.durFrames / 2))); // the words stand on the clip itself
  const items: Item[] = p.items ?? [];
  // the free side: it begins where the footage has all but melted away
  const named = !!(p.tag || p.who);
  const C = full ? { x: B.x, y: B.y, w: B.w, h: B.h } : B.v ? { x: B.x, y: size - 96, w: B.w, h: B.y + B.h - size + 96 } : { x: right ? B.x : size + 20, y: B.y, w: B.W - 110 - size - 20, h: B.h };
  const alone = !p.art && !p.view && !items.length && !full;
  const tw = B.v || right || p.kicker || alone ? C.w : 1716 - C.x; // beside the clinic's logo, never under it
  const two = useTitle(full ? title : undefined, { w: tw, lines: 2, max: 102 }); // on a clip that fills the frame: two lines, a third only when they would be small
  const space = { w: tw, ...(alone ? { h: C.h * 0.8, lines: 5, max: B.v ? 104 : 108 } : full ? { h: 300, lines: 3, max: 102 } : B.v ? { h: 190, lines: 2, max: 84 } : { h: 236, lines: 3, max: 78 }) };
  const best = useTitle(title, space), room = useStandingRoom(space), drawn = !!(p.art || p.view);
  const fit = two && two.size >= 72 ? two : best;
  const th = fit?.h ?? 0, kh = p.kicker ? KICKER_H : 0, nh = p.note || (drawn && room.note) ? (B.v ? 76 : 112) : 0;
  const y = alone && !B.v ? C.y + (C.h - th - kh - nh) / 2 : C.y;
  const top = y + kh + (drawn && !full ? Math.max(th, room.title) : th) + (B.v ? 24 : 34), end = B.foot - nh - (full && named ? 96 : 0);
  const row = Math.min(B.v ? 112 : 164, (end - top) / Math.max(1, items.length)), badge = row * 0.62;
  const y0 = top + (B.v ? 0 : Math.max(0, (end - top - row * items.length) * 0.4));
  const al = B.v ? undefined : ("left" as const);
  return (
    <>
      {p.view ? <View p={p} x={C.x + (C.w - Math.min(C.w, end - top)) / 2} y={top + (end - top - Math.min(C.w, end - top)) / 2} d={Math.min(C.w, end - top)} /> : null}
      {p.art ? <Art a={p.art} x={C.x} y={top} w={C.w} h={end - top} at={p.keep ? -1 : 0.05} /> : null}
      <Words>
        <Kicker text={p.kicker} x={C.x} y={y} w={C.w} at={at0} align={al} />
        <Title fit={fit} box={{ x: C.x, y: y + kh, w: tw }} at={at0 || 0.01} align={al} />
        {items.map((q, i) => {
          const at = itemAt(i, items.length, p.at);
          return (
            <React.Fragment key={i}>
              <Badge icon={q.icon ?? "check"} x={C.x} y={y0 + i * row + (row - badge) / 2} size={badge} at={at} tone={q.tone} i={i} />
              <Label text={q.t} x={C.x + badge + 28} y={y0 + i * row} w={C.w - badge - 28} h={row} size={B.v ? 50 : 58} lines={2} at={at} valign="middle" color={P.ink} weight={600} />
            </React.Fragment>
          );
        })}
        {p.note ? <Label text={p.note} x={C.x} y={alone && !B.v ? y + kh + th + 26 : end + 14} w={C.w} h={nh - 14} size={B.v ? 42 : alone ? 50 : 44} lines={2} at={0.35} align={B.v ? skin.align : "left"} color={P.muted} weight={600} /> : null}
        {named ? (
          <div style={{ position: "absolute", ...(full ? { left: `${p.tagX ?? 50}%`, translate: "-50% 0" } : right ? { right: 56 } : { left: 56 }), top: full ? B.foot - 66 : B.v ? 240 : B.foot - 52, ...plate(bright), display: "flex", alignItems: "center", gap: 14, opacity: at0 ? 1 : b.go(0.06, 0.5) }}>
            {p.who ? <Icon name="mic" size={34} color={bright ? P.accent : "#ffffff"} /> : null}
            {[p.who, p.tag].filter(Boolean).map((q: string) => tx(q)).join(" · ")}
          </div>
        ) : null}
      </Words>
    </>
  );
};

export const FOOTAGE_OBJECTS: Record<string, SceneDef> = {
  footage: { C: Footage, cues: (p) => (p.items ?? []).map((_: unknown, i: number) => ({ at: itemAt(i, p.items.length, p.at), s: "tap" as const, v: 0.3 })) },
};
