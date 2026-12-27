/** Scenes that show: a picture, a picture with numbered parts, before and after, one mistake, a map, the hours of a day. */
import React, { useMemo } from "react";
import { useTx } from "../script";
import { look } from "../theme";
import { Art, ArtSpec } from "./art";
import { SceneDef, SceneProps, useHead } from "./head";
import { Badge, Card, Count, INOUT, Label, Title, bodyType, clamp, inkOn, itemAt, numType, numW, textW, useBeat, useBox, useRise, useStandingRoom, useTitle, Words } from "./ui";

// ------------------------------------------------------------------ picture: one drawing and one line
const Picture: React.FC<SceneProps> = ({ p, title }) => {
  const B = useBox();
  const { P, skin } = useBeat();
  const colW = B.v ? B.w : 820;
  const space = { w: colW, h: B.v ? 330 : 470, lines: B.v ? 3 : 4, max: B.v ? 104 : 112 };
  const fit = useTitle(title, space), room = useStandingRoom(space);
  const NOTE = B.v ? 150 : 200, nh = p.note ? NOTE : 0;
  const total = (fit?.h ?? 0) + (nh ? nh + 30 : 0);
  const y = B.v ? B.y : B.y + (B.h - total) / 2;
  const ay = B.y + room.title + 36; // in a Short the drawing stands between the title and the note
  return (
    <>
      <Art a={p.art} {...(B.v ? { x: B.x, y: ay, w: B.w, h: B.y + B.h - ay - (room.note ? NOTE : 0) } : { x: B.x + colW + 60, y: 92, w: B.w - colW - 60, h: 880 })} at={p.keep ? -1 : 0.03} />
      <Words>
        <Title fit={fit} box={{ x: B.x, y, w: colW }} align={B.v ? undefined : "left"} />
        {p.note ? <Label text={p.note} x={B.x} y={B.v ? B.y + B.h - nh + 20 : y + (fit?.h ?? 0) + 30} w={colW} h={nh - 20} size={B.v ? 52 : 54} lines={B.v ? 3 : 4} at={0.3} align={B.v ? skin.align : "left"} color={P.ink} weight={600} /> : null}
      </Words>
    </>
  );
};

// ------------------------------------------------------------------ callouts: the parts of a picture, numbered
type Part = { t: string; d?: string; x: number; y: number };
const Callouts: React.FC<SceneProps> = ({ p, title }) => {
  const b = useBeat();
  const { P, skin, frame } = b;
  const tx = useTx();
  const H = useHead(title, p.kicker, { lines: 2, max: 92 });
  const B = H.box;
  const parts: Part[] = p.parts ?? [];
  const n = parts.length;
  const top = H.y, h = B.y + B.h - top;
  // a Short: name and explanation on one line when they fit, so the picture gets the room
  const rowZ = Math.min(1, ...parts.map((q) => (B.w - 100) / (textW(tx(q.t), 50, bodyType(800)) + (q.d ? 28 + textW(tx(q.d), 44, bodyType(600)) : 0))));
  const oneLine = B.v && rowZ >= 0.84, ts = 50 * rowZ, dsz = 44 * rowZ;
  const side = B.v ? Math.min(B.w * 0.94, h - n * (oneLine ? 96 : parts.some((q) => q.d) ? 142 : 112) - 16) : h + 20;
  const ax = B.v ? B.x + (B.w - side) / 2 : B.x + 20, ay = B.v ? top - 10 : top - 20;
  const lx = B.v ? B.x : ax + side + 90, lw = B.x + B.w - lx;
  const rh = B.v ? (h - side - 10) / n : Math.min(230, h / n);
  const ly = B.v ? top + side + 10 : top + (h - rh * n) / 2;
  const ty = numType();
  const flat = skin.card === "press";
  const dot = (x: number, y: number, i: number, r: number, at: number) => {
    const e = b.pop(at, 11, 180);
    const wave = ((frame - at * b.dur) % 60) / 60;
    return (
      <div style={{ position: "absolute", left: x - r, top: y - r, width: r * 2, height: r * 2, opacity: clamp(e * 3) }}>
        {wave > 0 ? <div style={{ position: "absolute", inset: -r * 0.8 * wave, borderRadius: "50%", border: `4px solid ${P.accent}`, opacity: 0.6 * (1 - wave) }} /> : null}
        <div style={{ position: "absolute", inset: 0, borderRadius: flat || look().name === "atlas" ? 8 : "50%", background: P.accent, border: `5px solid ${inkOn(P.accent)}`, boxSizing: "border-box", boxShadow: "0 6px 14px rgba(0,0,0,0.3)", display: "flex", alignItems: "center", justifyContent: "center", fontFamily: ty.font, fontWeight: 800, fontSize: r * 1.05, color: inkOn(P.accent), scale: String(Math.max(0.01, e)) }}>{i + 1}</div>
      </div>
    );
  };
  return (
    <>
      <Art a={p.art} x={ax} y={ay} w={side} h={side} at={0.01} />
      {H.el}
      {parts.map((q, i) => {
        const at = itemAt(i, n, p.at);
        const y = ly + i * rh;
        const rise = b.go(at + 0.02, 0.5);
        return (
          <React.Fragment key={i}>
            {dot(ax + (q.x / 100) * side, ay + (q.y / 100) * side, i, B.v ? 32 : 36, at)}
            <div style={{ position: "absolute", left: lx, top: y + (oneLine ? rh / 2 - 37 : B.v ? 14 : rh / 2 - 40), width: 74, height: 74, borderRadius: flat || look().name === "atlas" ? 8 : 40, background: P.accent, color: inkOn(P.accent), display: "flex", alignItems: "center", justifyContent: "center", fontFamily: ty.font, fontWeight: 800, fontSize: 42, opacity: rise, scale: String(0.7 + 0.3 * rise) }}>{i + 1}</div>
            {oneLine ? (
              <>
                <Label text={q.t} x={lx + 100} y={y} w={lw - 100} h={rh} size={ts} lines={1} at={at + 0.01} valign="middle" color={P.ink} weight={800} />
                {q.d ? <Label text={q.d} x={lx + 100 + 28 * rowZ + textW(tx(q.t), ts, bodyType(800))} y={y + 2} w={lw - 96 - 28 * rowZ - textW(tx(q.t), ts, bodyType(800))} h={rh} size={dsz} lines={1} at={at + 0.03} valign="middle" color={P.muted} weight={600} /> : null}
              </>
            ) : null}
            {oneLine ? null : <Label text={q.t} x={lx + 100} y={q.d ? y + (B.v ? 4 : rh / 2 - 74) : y} w={lw - 100} h={q.d ? 70 : B.v ? 104 : rh} size={54} lines={q.d ? 1 : 2} at={at + 0.01} valign={q.d ? "bottom" : "middle"} color={P.ink} weight={800} />}
            {q.d && !oneLine ? <Label text={q.d} x={lx + 100} y={y + (B.v ? 70 : rh / 2 + 4)} w={lw - 100} h={B.v ? Math.max(62, rh - 74) : rh / 2} size={46} lines={B.v ? 1 : 2} at={at + 0.03} color={P.muted} weight={600} /> : null}
          </React.Fragment>
        );
      })}
    </>
  );
};

// ------------------------------------------------------------------ swap: a slider wipes from before to after
const Swap: React.FC<SceneProps> = ({ p, title }) => {
  const H = useHead(title, p.kicker, { lines: 2, max: 92 });
  const B = H.box;
  const b = useBeat();
  const { S, P, frame } = b;
  const tx = useTx();
  const top = H.y, h = B.y + B.h - top;
  const g = INOUT(clamp((b.k - (p.from ?? 0.26)) / 0.4));
  const x = B.w * (0.86 - 0.72 * g) + Math.sin(frame / 30) * 5;
  const r = Math.min(40, S.radius + 6);
  // the first name leaves before the slider's knob would cut it
  const named = (q: { label: string }, k: number) => (k ? 1 : clamp((x - 144 - tx(q.label).length * 30) / 70));
  const side = (q: { art: ArtSpec; label: string; bg?: string }, k: number) => (
    <div style={{ position: "absolute", inset: 0, clipPath: k ? `inset(0 0 0 ${x.toFixed(1)}px)` : `inset(0 ${(B.w - x).toFixed(1)}px 0 0)`, background: q.bg ?? (k ? (b.m < 0.5 ? "#f4f7fb" : "#ffffff") : b.m < 0.5 ? P.card : P.bg1) }}>
      <Art a={q.art} x={B.w * 0.1} y={20} w={B.w * 0.8} h={h - 40} at={-1} />
      <div style={{ position: "absolute", [k ? "right" : "left"]: 28, bottom: 28, opacity: named(q, k), padding: "10px 28px", borderRadius: Math.min(20, S.radius), background: k ? S.accent : "#1a1f2b", fontFamily: look().fonts.head, fontWeight: 800, fontSize: 48, lineHeight: "60px", color: "#ffffff" }}>{tx(q.label)}</div>
    </div>
  );
  const rise = useRise();
  return (
    <>
      {H.el}
      <div style={{ position: "absolute", left: B.x, top, width: B.w, height: h, ...rise(0.01) }}>
        <div style={{ position: "absolute", inset: 0, borderRadius: r, overflow: "hidden", boxShadow: "0 24px 50px rgba(0,0,0,0.26)" }}>
          {side(p.a, 0)}
          {side(p.b, 1)}
        </div>
        <div style={{ position: "absolute", left: x - 5, top: 0, width: 10, height: h, background: "#ffffff", boxShadow: "0 0 18px rgba(0,0,0,0.35)" }} />
        <div style={{ position: "absolute", left: x - 50, top: h / 2 - 50, width: 100, height: 100, borderRadius: 50, background: "#ffffff", boxShadow: "0 8px 22px rgba(0,0,0,0.35)", display: "flex", alignItems: "center", justifyContent: "center" }}>
          <svg width={64} height={40}><path d="M 20 6 L 6 20 L 20 34 M 44 6 L 58 20 L 44 34" fill="none" stroke="#1a1f2b" strokeWidth={7} strokeLinecap="round" strokeLinejoin="round" /></svg>
        </div>
      </div>
    </>
  );
};

// ------------------------------------------------------------------ mistake: what goes wrong, how much it costs, how to do it right
const Mistake: React.FC<SceneProps> = ({ p, title }) => {
  const B = useBox();
  const b = useBeat();
  const { P, skin } = b;
  const colW = B.v ? B.w : 820;
  const bs = B.v ? 128 : 140;
  const fit = useTitle(title, { w: colW - (B.v ? bs + 30 : 0), h: B.v ? 210 : 260, lines: 2, max: B.v ? 84 : 98 });
  const ty = numType();
  const num = (
    <div style={{ width: bs, height: bs, display: "flex", alignItems: "center", justifyContent: "center", borderRadius: look().skin.badge === "square" ? 10 : skin.badge === "sign" ? 20 : bs / 2, background: P.red, color: "#ffffff", fontFamily: ty.font, fontWeight: 800, fontSize: bs * 0.56, scale: String(Math.max(0.01, b.pop(0, 12, 180))) }}>{p.num}</div>
  );
  const val = p.text ?? "";
  const fixH = p.right ? (B.v ? 138 : 156) : 0;
  if (B.v) {
    const headH = Math.max(bs, fit?.h ?? 0);
    const nh = 160;
    const ay = B.y + headH + 6, ah = B.h - headH - nh - fixH - 22;
    const ny = ay + ah + 2;
    return (
      <>
        <div style={{ position: "absolute", left: B.x, top: B.y + (headH - bs) / 2 }}>{num}</div>
        <Title fit={fit} box={{ x: B.x + bs + 30, y: B.y + (headH - (fit?.h ?? 0)) / 2, w: colW - bs - 30 }} align="left" at={0.01} />
        <Art a={p.art} x={B.x} y={ay} w={B.w} h={ah} at={0.03} />
        <Label text={val} x={B.x} y={ny} w={B.w * 0.62} h={nh} size={156} lines={1} at={0.3} color={P.accent} type={ty} valign="middle" />
        {p.unit ? <Label text={p.unit} x={B.x + Math.min(B.w * 0.62, textW(val, 156, ty)) + 30} y={ny} w={B.w - Math.min(B.w * 0.62, textW(val, 156, ty)) - 30} h={nh} size={48} lines={3} at={0.32} color={P.ink} valign="middle" weight={700} /> : null}
        {p.right ? <Fix t={p.right} x={B.x} y={B.y + B.h - fixH} w={B.w} h={fixH} at={0.58} /> : null}
      </>
    );
  }
  const total = bs + 30 + (fit?.h ?? 0) + 200 + (fixH ? fixH + 40 : 0);
  const y = B.y + (B.h - total) / 2;
  const ny = y + bs + 30 + (fit?.h ?? 0) + 10;
  return (
    <>
      <Art a={p.art} x={B.x + colW + 50} y={86} w={B.w - colW - 50} h={890} at={0.03} />
      <div style={{ position: "absolute", left: B.x, top: y }}>{num}</div>
      <Title fit={fit} box={{ x: B.x, y: y + bs + 30, w: colW }} align="left" at={0.01} />
      <Label text={val} x={B.x} y={ny} w={colW * 0.66} h={190} size={176} lines={1} at={0.3} color={P.accent} type={ty} valign="middle" />
      {p.unit ? <Label text={p.unit} x={B.x + Math.min(colW * 0.66, textW(val, 176, ty)) + 34} y={ny} w={colW - Math.min(colW * 0.66, textW(val, 176, ty)) - 34} h={190} size={48} lines={3} at={0.32} color={P.ink} valign="middle" weight={700} /> : null}
      {p.right ? <Fix t={p.right} x={B.x} y={ny + 230} w={colW} h={fixH} at={0.58} /> : null}
    </>
  );
};
const Fix: React.FC<{ t: string; x: number; y: number; w: number; h: number; at: number }> = ({ t, x, y, w, h, at }) => {
  const flat = look().skin.card === "press";
  return (
    <Card x={x} y={y} w={w} h={h} at={at} tone="good">
      <Badge icon="check" x={flat ? 0 : 34} y={h / 2 - 44} size={88} at={at + 0.02} tone="good" card />
      <Label text={t} x={flat ? 112 : 146} y={0} w={w - (flat ? 120 : 180)} h={h} size={50} lines={2} at={at + 0.01} card valign="middle" weight={700} />
    </Card>
  );
};

// ------------------------------------------------------------------ map: shapes of real places (studio/public/geo/*.json)
type Ring = [number, number][];
type Geo = { view: [number, number, number, number]; shapes: Record<string, { type: "area" | "line"; rings: Ring[] }>; places?: { t: string; at: [number, number] }[] };
type Layer = { id: string; c: "water" | "dry" | "land" | "accent" | "alt" | "red" | "green" | "line"; at?: number; out?: number; w?: number; o?: number; dash?: boolean };
const MapScene: React.FC<SceneProps> = ({ p, title }) => {
  const B = useBox();
  const b = useBeat();
  const { P, S, m, k, frame } = b;
  const tx = useTx();
  const geo: Geo = p.geoData;
  const colW = B.v ? B.w : 600;
  const fit = useTitle(title, { w: colW, h: B.v ? 230 : 360, lines: B.v ? 2 : 4, max: B.v ? 92 : 96 });
  const cap = p.big ? (B.v ? 210 : 330) : 0;
  const area = B.v ? { x: B.x, y: B.y + (fit?.h ?? 0) + 40, w: B.w, h: B.h - (fit?.h ?? 0) - 40 - cap } : { x: B.x + colW + 70, y: 92, w: B.w - colW - 70 + 20, h: 880 };
  const from = p.view ?? geo.view, to = p.to ?? from;
  const z = INOUT(clamp((k - 0.1) / 0.7));
  const V = from.map((q: number, i: number) => q + (to[i] - q) * z);
  const c = Math.cos((((geo.view[1] + geo.view[3]) / 2) * Math.PI) / 180);
  const sc = Math.min(area.w / ((V[2] - V[0]) * c), area.h / (V[3] - V[1]));
  const ox = area.x + area.w / 2 - ((V[0] + V[2]) / 2) * c * sc, oy = area.y + area.h / 2 + ((V[1] + V[3]) / 2) * sc;
  const X = (q: number[]) => ox + q[0] * c * sc, Y = (q: number[]) => oy - q[1] * sc;
  // paths in map units; the view moves them by a transform, so they are built once
  const paths = useMemo(() => Object.fromEntries(Object.entries(geo.shapes).map(([id, s]) => [id, s.rings.map((r) => `M ${r.map((q) => `${(q[0] * c * 100).toFixed(2)} ${(-q[1] * 100).toFixed(2)}`).join(" L ")}${s.type === "area" ? " Z" : ""}`).join(" ")])), [geo, c]);
  const dark = m < 0.5;
  const col: Record<Layer["c"], string> = { water: dark ? "#2f9fe8" : "#3d9fe0", dry: dark ? "#c9a76a" : "#e6cd98", land: dark ? "#1a335f" : "#f1ead8", accent: P.accent, alt: P.alt, red: P.red, green: P.green, line: P.line };
  const layers: Layer[] = p.layers ?? [];
  const r = Math.min(34, S.radius + 6);
  const rise = useRise();
  return (
    <>
      <div style={{ position: "absolute", inset: 0, ...rise(-1) }}>
        <svg width={B.W} height={B.H} style={{ position: "absolute", inset: 0 }}>
          <defs><clipPath id="mpC"><rect x={area.x} y={area.y} width={area.w} height={area.h} rx={r} /></clipPath></defs>
          <g clipPath="url(#mpC)">
            <rect x={area.x} y={area.y} width={area.w} height={area.h} fill={col.land} />
            <g transform={`translate(${ox} ${oy}) scale(${sc / 100})`}>
              {layers.map((l, i) => {
                const s = geo.shapes[l.id];
                if (!s) throw new Error(`map: no shape '${l.id}' in ${p.geo}. Shapes: ${Object.keys(geo.shapes).join(", ")}`);
                const e = l.at == null ? 1 : b.go(l.at, 1.1, INOUT);
                const gone = l.out == null ? 0 : b.go(l.out, 1.6, INOUT);
                const o = (l.o ?? 1) * (s.type === "area" ? e : clamp(e * 3)) * (1 - gone);
                if (o <= 0) return null;
                const u = 100 / sc;
                return s.type === "area" && !l.w
                  ? <path key={i} d={paths[l.id]} fill={col[l.c]} opacity={o} />
                  : <path key={i} d={paths[l.id]} fill="none" stroke={col[l.c]} strokeWidth={(l.w ?? 5) * u} strokeLinejoin="round" strokeLinecap="round" pathLength={l.dash ? undefined : 1} strokeDasharray={l.dash ? `${10 * u} ${9 * u}` : `${e} 1`} opacity={o} />;
              })}
            </g>
            {(p.tags ?? []).map((q: { t: string; at: [number, number]; from?: number; c?: string; size?: number }, i: number) => {
              const e = q.from == null ? 1 : b.go(q.from, 0.5);
              return <text key={i} x={X(q.at)} y={Y(q.at)} textAnchor="middle" fontFamily={look().fonts.head} fontWeight={800} fontSize={q.size ?? 42} fill={q.c === "ink" ? (dark ? "#ffffff" : "#16283f") : "#ffffff"} stroke={dark ? "rgba(4,16,31,0.75)" : q.c === "ink" ? "rgba(255,255,255,0.85)" : "rgba(12,50,90,0.6)"} strokeWidth={8} paintOrder="stroke" strokeLinejoin="round" opacity={e}>{tx(q.t)}</text>;
            })}
            {(p.places ?? []).map((name: string, i: number) => {
              const q = (geo.places ?? []).find((w) => w.t === name);
              if (!q) throw new Error(`map: no place '${name}' in ${p.geo}`);
              const e = b.pop(0.14 + i * 0.05);
              return (
                <g key={name} transform={`translate(${X(q.at)} ${Y(q.at)})`} opacity={clamp(e * 2)}>
                  <circle r={15 + 9 * (0.5 + 0.5 * Math.sin(frame / 9 + i))} fill="none" stroke={P.red} strokeWidth={4} opacity={0.6} /><circle r={10} fill={P.red} stroke="#ffffff" strokeWidth={4} />
                  <text x={X(q.at) + 40 + textW(tx(name), 38, bodyType(800)) > area.x + area.w ? -26 : 26} textAnchor={X(q.at) + 40 + textW(tx(name), 38, bodyType(800)) > area.x + area.w ? "end" : "start"} y={14} fontFamily={look().fonts.head} fontWeight={800} fontSize={38} fill={dark ? "#ffffff" : "#16283f"} stroke={dark ? "rgba(4,16,31,0.8)" : "rgba(255,255,255,0.9)"} strokeWidth={8} paintOrder="stroke" strokeLinejoin="round">{tx(name)}</text>
                </g>
              );
            })}
          </g>
          <rect x={area.x} y={area.y} width={area.w} height={area.h} rx={r} fill="none" stroke={P.accent} strokeWidth={4} opacity={0.55} />
        </svg>
      </div>
      <Title fit={fit} box={{ x: B.x, y: B.v ? B.y : B.y + (B.h - (fit?.h ?? 0) - (cap ? cap + 40 : 0)) / 2, w: colW }} align={B.v ? undefined : "left"} />
      {p.big ? (
        <>
          <Count to={p.big.n} from={p.big.from ?? 0} unit={p.big.unit} d={p.big.d} x={B.x} y={B.v ? B.y + B.h - cap + 34 : B.y + (B.h + (fit?.h ?? 0) - cap) / 2 + 30} w={colW} size={B.v ? 108 : 128} at={p.big.at ?? 0.2} sec={1.4} align={B.v ? look().skin.align === "center" ? "center" : "left" : "left"} unitSize={0.44} />
          <Label text={p.big.label} x={B.x} y={B.v ? B.y + B.h - 60 : B.y + (B.h + (fit?.h ?? 0) - cap) / 2 + 176} w={colW} h={B.v ? 62 : 130} size={B.v ? 46 : 48} lines={B.v ? 1 : 3} at={(p.big.at ?? 0.2) + 0.06} align={B.v ? look().skin.align : "left"} color={P.muted} weight={600} />
        </>
      ) : null}
    </>
  );
};

// ------------------------------------------------------------------ clock: the hours of a day and what happens in them
const Clock: React.FC<SceneProps> = ({ p, title }) => {
  const B = useBox();
  const b = useBeat();
  const { P, k, frame } = b;
  const colW = B.v ? B.w : B.w - 760 - 90;
  const fit = useTitle(title, { w: colW, h: B.v ? 230 : 380, lines: B.v ? 2 : 4, max: B.v ? 96 : 108 });
  const nh = p.note ? (B.v ? 150 : 220) : 0;
  const D = B.v ? Math.min(780, B.h - (fit?.h ?? 0) - 50 - nh) : 760; // the hand's ring needs some air
  const cx = B.v ? B.x + B.w / 2 : B.x + B.w - D / 2, cy = B.v ? B.y + (fit?.h ?? 0) + 40 + D / 2 : B.y + B.h / 2;
  const R = D / 2 - 20;
  const h0 = p.from ?? p.hour, h1 = p.hour;
  const h = h0 + (h1 - h0) * INOUT(clamp((k - 0.06) / 0.4));
  const A = (q: number) => ((q % 24) / 24) * Math.PI * 2 - Math.PI / 2;
  const pt = (q: number, r: number) => [cx + Math.cos(A(q)) * r, cy + Math.sin(A(q)) * r];
  const arc = (a: number, z: number, r: number) => { const [x1, y1] = pt(a, r), [x2, y2] = pt(z, r); return `M ${x1} ${y1} A ${r} ${r} 0 ${((z - a + 24) % 24) > 12 ? 1 : 0} 1 ${x2} ${y2}`; };
  const ty = numType();
  const band: [number, number] = p.sleep ?? [23, 7];
  const hh = ((Math.floor(h + 1e-6) % 24) + 24) % 24, mm = Math.floor((((h % 1) + 1) % 1) * 60 + 1e-6);
  const y0 = B.v ? B.y : B.y + (B.h - (fit?.h ?? 0) - (nh ? nh + 30 : 0)) / 2;
  const [hx, hy] = pt(h, R - 28);
  const marks: { h: number; icon?: string }[] = p.marks ?? [];
  const cs = Math.min(136, ((R - 104 - 44) * 200) / textW(numW("00:00"), 100, ty)); // the time stands between the 18 and the 06
  return (
    <>
      <svg width={B.W} height={B.H} style={{ position: "absolute", inset: 0 }}>
        <circle cx={cx} cy={cy} r={R} fill={P.bg1} fillOpacity={0.35} stroke={P.faint} strokeWidth={56} />
        <path d={arc(band[0], band[1], R)} fill="none" stroke={P.alt} strokeOpacity={0.4} strokeWidth={56} />
        <path d={arc(h0, Math.max(h0 + 0.01, h), R)} fill="none" stroke={P.accent} strokeWidth={20} strokeLinecap="round" />
        {Array.from({ length: 24 }, (_, i) => { const [x1, y1] = pt(i, R - 40), [x2, y2] = pt(i, R - (i % 6 ? 54 : 66)); return <line key={i} x1={x1} y1={y1} x2={x2} y2={y2} stroke={P.ink} strokeOpacity={i % 6 ? 0.4 : 0.9} strokeWidth={i % 6 ? 4 : 7} strokeLinecap="round" />; })}
        {[0, 6, 12, 18].map((q) => { const [x, y] = pt(q, R - 104); return <text key={q} x={x} y={y + 15} textAnchor="middle" fontFamily={ty.font} fontWeight={700} fontSize={42} fill={P.muted}>{String(q).padStart(2, "0")}</text>; })}
        <circle cx={hx} cy={hy} r={30} fill={P.accent} /><circle cx={hx} cy={hy} r={30 + 14 * (0.5 + 0.5 * Math.sin(frame / 8))} fill="none" stroke={P.accent} strokeWidth={4} opacity={0.5} />
      </svg>
      <div style={{ position: "absolute", left: cx - 220, top: cy - 78, width: 440, textAlign: "center", fontFamily: ty.font, fontWeight: ty.weight, fontSize: cs, lineHeight: "140px", color: P.ink, fontVariantNumeric: "tabular-nums" }}>{`${String(hh).padStart(2, "0")}:${String(mm).padStart(2, "0")}`}</div>
      {p.label ? <Label text={p.label} x={cx - 190} y={cy + 70} w={380} h={92} size={42} lines={2} at={0.3} align="center" color={P.accent} weight={700} /> : null}
      {marks.map((q, i) => {
        const at = itemAt(i, marks.length, p.at), [x, y] = pt(q.h, R);
        return <React.Fragment key={i}><div style={{ position: "absolute", left: x - 38, top: y - 38, width: 76, height: 76, borderRadius: 38, background: P.bg1, scale: String(Math.max(0.01, b.pop(at, 12, 170))) }} /><Badge icon={q.icon ?? "star"} x={x - 36} y={y - 36} size={72} at={at} /></React.Fragment>;
      })}
      <Title fit={fit} box={{ x: B.x, y: y0, w: colW }} align={B.v ? undefined : "left"} />
      {p.note ? <Label text={p.note} x={B.x} y={B.v ? cy + D / 2 + 20 : y0 + (fit?.h ?? 0) + 30} w={colW} h={nh} size={B.v ? 50 : 54} lines={B.v ? 3 : 4} at={0.4} align={B.v ? look().skin.align : "left"} color={P.ink} type={bodyType(600)} /> : null}
    </>
  );
};

export const SHOW_OBJECTS: Record<string, SceneDef> = {
  picture: { C: Picture, cues: (p) => (p.keep ? [] : [{ at: 0.03, s: "zoom", v: 0.4 }]) },
  callouts: { C: Callouts, cues: (p) => (p.parts ?? []).map((_: unknown, i: number) => ({ at: itemAt(i, p.parts.length, p.at), s: "tap" as const })) },
  swap: { C: Swap, cues: (p) => [{ at: p.from ?? 0.26, after: 0.1, s: "slide" }] },
  mistake: { C: Mistake, cues: (p) => [{ at: 0.02, s: "bad" }, { at: 0.3, after: 0.05, s: "num", v: 0.6 }, ...(p.right ? [{ at: 0.58, after: 0.05, s: "good" as const }] : [])] },
  map: { C: MapScene, cues: (p) => (p.big ? [{ at: p.big.at ?? 0.2, s: "count" as const }, { at: p.big.at ?? 0.2, after: 1.4, s: "num" as const, v: 0.6 }] : [{ at: 0.1, s: "zoom" as const, v: 0.4 }]) },
  clock: { C: Clock, cues: () => [{ at: 0.06, s: "tick" }, { at: 0.46, s: "night" }] },
};
