/** Scenes that measure: bars, columns, a line over time, shares, people, a timeline, two sides compared, cards of facts, steps, passwords. */
import { evolvePath, getLength } from "@remotion/paths";
import React, { useMemo } from "react";
import { Easing } from "remotion";
import { useTx } from "../script";
import { look } from "../theme";
import { Art } from "./art";
import { pointAt } from "./art_kit";
import { SceneDef, SceneProps, cells, useHead } from "./head";
import { Icon } from "./icons";
import { Badge, Box, Card, Count, INOUT, Label, labelH, OUT, bodyType, clamp, decimals, fitText, fmt, inkOn, itemAt, numType, numW, textW, useBeat, useBox, useEnter } from "./ui";

type Bar = { label: string; v: number; text?: string; hi?: boolean; pw?: string };
/** `note`, the small type under a scene, and the room it takes from the picture. */
const noteRoom = (p: Record<string, any>, v: boolean) => (p.note ? (v ? 130 : 84) : 0);
const Foot: React.FC<{ text?: string; B: Box; at?: number }> = ({ text, B, at = 0.72 }) => {
  const { P } = useBeat();
  const h = B.v ? 114 : 68;
  return text ? <Label text={text} x={B.x} y={B.y + B.h - h} w={B.w} h={h} size={B.v ? 48 : 46} lines={2} at={at} align={look().skin.align} color={P.muted} weight={600} /> : null;
};
const niceMax = (v: number) => { const p = 10 ** Math.floor(Math.log10(v)); return Math.ceil((v / p) * 2) / 2 * p; };

// ------------------------------------------------------------------ bars: values side by side, the longest bar fills the row
const Bars: React.FC<SceneProps> = ({ p, title }) => {
  const H = useHead(title, p.kicker, { lines: 2 });
  const B = H.box;
  const b = useBeat();
  const { P } = b;
  const items: Bar[] = p.items ?? [];
  const n = items.length;
  const top = H.y, h = B.y + B.h - top - noteRoom(p, B.v);
  const rowH = Math.min(h / n, B.v ? 220 : 170);
  const y0 = top + (h - rowH * n) * (B.v ? 0.35 : 0.5);
  const thick = Math.min(B.v ? 66 : 74, rowH * 0.52);
  const labelW = B.v ? 0 : p.labelW ?? 430;
  const ty = numType();
  const vs = B.v ? 60 : 62;
  const text = (q: Bar) => q.text ?? fmt(q.v, p.d ?? decimals(q.v)) + (p.unit ? ` ${p.unit}` : "");
  const valueW = Math.max(...items.map((q) => textW(text(q), vs, ty))) + 34;
  const room = (B.v ? B.w : B.w - labelW - 30) - valueW;
  const max = p.max ?? Math.max(...items.map((q) => q.v));
  const size = (v: number) => (p.log ? Math.log10(1 + v) / Math.log10(1 + max) : v / max);
  return (
    <>
      {H.el}
      {items.map((q, i) => {
        const at = itemAt(i, n, p.at);
        const g = b.go(at, 0.9);
        const w = Math.max(10, room * size(q.v) * g);
        const y = y0 + i * rowH;
        const by = B.v ? y + rowH * 0.42 : y + (rowH - thick) / 2;
        const c = q.hi === undefined ? P.accent : q.hi ? P.accent : P.line;
        const x = B.v ? B.x : B.x + labelW + 30;
        return (
          <React.Fragment key={i}>
            <Label text={q.label} x={B.x} y={B.v ? by - 62 : y} w={B.v ? B.w : labelW} h={B.v ? 56 : rowH} size={B.v ? 46 : 48} lines={B.v ? 1 : 2} at={at} align={B.v ? "left" : "right"} valign={B.v ? "bottom" : "middle"} color={P.ink} weight={q.hi ? 800 : 700} />
            <div style={{ position: "absolute", left: x, top: by, width: w, height: thick, borderRadius: look().skin.surface(1).radius > 20 ? thick / 2 : look().name === "editorial" ? 0 : 8, background: c, opacity: clamp(g * 6) }} />
            <div style={{ position: "absolute", left: x + w + 24, top: by, height: thick, display: "flex", alignItems: "center", fontFamily: ty.font, fontWeight: ty.weight, fontSize: vs, whiteSpace: "nowrap", color: q.hi === false ? P.muted : P.ink, opacity: clamp((g - 0.25) * 2.4) }}>{text(q)}</div>
          </React.Fragment>
        );
      })}
      <Foot text={p.note} B={B} />
    </>
  );
};

// ------------------------------------------------------------------ columns: the same thing at several moments
const Columns: React.FC<SceneProps> = ({ p, title }) => {
  const items: Bar[] = p.items ?? [];
  const n = items.length;
  const split = !useBox().v && n <= 3; // a few columns: the words stand beside them, the chart has the full height
  const colW = 640;
  const H = useHead(title, p.kicker, split ? { w: colW, lines: 5, max: 100, align: "left", mid: p.note ? 190 : 0 } : { lines: 2 });
  const B = H.box;
  const b = useBeat();
  const { P } = b;
  const noteH = split ? 0 : noteRoom(p, B.v);
  const A = split ? { x: B.x + colW + 90, y: B.y, w: B.w - colW - 90 } : { x: B.x, y: H.y, w: B.w };
  const base = B.y + B.h - noteH - 92;
  const ty = numType();
  const wide = Math.min(A.w, n * (split ? 420 : B.v ? (n === 2 ? 430 : 300) : 330));
  const C = cells(A.x + (A.w - wide) / 2, wide, n, split ? 100 : B.v ? (n === 2 ? 90 : 34) : 70);
  const label = (q: Bar, v = q.v) => q.text ?? fmt(v, p.d ?? decimals(q.v)) + (p.unit && n < 4 ? ` ${p.unit}` : "");
  const vs = Math.min(split ? 120 : B.v ? 92 : 96, ...items.map((q) => Math.min(C[0].w * 1.16, C[0].w + A.w - wide) / (textW(numW(label(q)), 100, ty) / 100))); // the outer numbers end with the chart
  const room = base - A.y - vs * 1.3;
  const max = p.max ?? Math.max(...items.map((q) => q.v));
  const flat = look().name === "editorial";
  // from the first to the last column: how many times more
  const y1 = base - Math.max(8, room * (items[0].v / max)) - vs * 1.18, y2 = base - room * (items[n - 1].v / max) - vs * 1.18;
  const js = split ? 150 : 118, jump = p.jump && y1 - y2 > js + 130 ? b.go(itemAt(n - 1, n, p.at) + 0.12, 0.5) : 0;
  const jx = C[0].x + C[0].w / 2, jy = y2 + js + 24;
  return (
    <>
      {H.el}
      <div style={{ position: "absolute", left: C[0].x - 20, top: base, width: (C[n - 1].x + C[n - 1].w - C[0].x + 40) * b.go(0.02, 0.6), height: 4, background: P.line }} />
      {items.map((q, i) => {
        const at = itemAt(i, n, p.at);
        const g = b.go(at, 0.9);
        const h = Math.max(8, room * (q.v / max) * g);
        const c = q.hi === false ? P.line : P.accent;
        return (
          <React.Fragment key={i}>
            <div style={{ position: "absolute", left: C[i].x, top: base - h, width: C[i].w, height: h, borderRadius: flat ? 0 : `${Math.min(22, C[i].w / 5)}px ${Math.min(22, C[i].w / 5)}px 0 0`, background: `linear-gradient(180deg, ${c}, ${c} 60%, ${c}d9)`, opacity: clamp(g * 6) }} />
            <div style={{ position: "absolute", left: C[i].x - 60, width: C[i].w + 120, top: base - h - vs * 1.18, textAlign: "center", fontFamily: ty.font, fontWeight: ty.weight, fontSize: vs, lineHeight: 1.1, letterSpacing: "-0.02em", whiteSpace: "nowrap", color: q.hi === false ? P.muted : P.ink, opacity: clamp(g * 4), fontVariantNumeric: "tabular-nums" }}>{label(q, q.v * g)}</div>
            <Label text={q.label} x={C[i].x - 40} y={base + 20} w={C[i].w + 80} h={70} size={split ? 52 : 46} lines={1} at={at} align="center" color={P.ink} weight={q.hi === false ? 600 : 800} />
          </React.Fragment>
        );
      })}
      {jump > 0 ? (
        <>
          <svg width={B.W} height={B.H} style={{ position: "absolute", inset: 0 }}>
            <path d={`M ${jx} ${y1 - 14} L ${jx} ${y1 - 14 + (jy - y1 + 14) * jump} M ${jx - 26} ${y1 - 14 + (jy - y1 + 14) * jump + 28} L ${jx} ${y1 - 14 + (jy - y1 + 14) * jump} L ${jx + 26} ${y1 - 14 + (jy - y1 + 14) * jump + 28}`} fill="none" stroke={P.accent} strokeWidth={10} strokeLinecap="round" strokeLinejoin="round" opacity={clamp(jump * 4)} />
          </svg>
          <Label text={p.jump} x={C[0].x - 60} y={y2} w={C[0].w + 120} h={js} size={js} lines={1} at={itemAt(n - 1, n, p.at) + 0.16} align="center" valign="middle" color={P.accent} type={ty} />
        </>
      ) : null}
      {p.note && split ? <Label text={p.note} x={B.x} y={H.y - 10} w={colW} h={190} size={50} lines={3} at={0.6} color={P.muted} weight={600} /> : <Foot text={p.note} B={B} />}
    </>
  );
};

// ------------------------------------------------------------------ line: a value over time, with notes where something happened
type Mark = { x: number; t: string; up?: boolean; c?: "bad" | "good" };
const Line: React.FC<SceneProps> = ({ p, title }) => {
  const H = useHead(title, p.kicker, { lines: 2 });
  const B = H.box;
  const b = useBeat();
  const tx = useTx();
  const { P, m } = b;
  const pts: [number, number][] = p.points;
  const x0 = p.x0 ?? pts[0][0], x1 = p.x1 ?? pts[pts.length - 1][0];
  const lo = p.min ?? 0, hi = p.max ?? niceMax(Math.max(...pts.map((q) => q[1])));
  const last = pts[pts.length - 1];
  const ty = numType();
  const text = (v: number) => fmt(v, p.d ?? decimals(last[1])) + (p.unit ? ` ${p.unit}` : "");
  const lw = Math.max(textW(numW(text(last[1])), 58, ty), textW(numW(text(pts[0][1])), 58, ty));
  const beside = !B.v && last[1] < pts[0][1]; // a falling line: its value stands beside the point, not over the line
  const area = { x: B.x + (B.v ? 96 : 120), y: H.y + 30, w: B.w - (B.v ? 150 : beside ? 170 + lw : 250), h: B.y + B.h - H.y - 110 };
  const X = (v: number) => area.x + ((v - x0) / (x1 - x0)) * area.w;
  const Y = (v: number) => area.y + area.h - ((v - lo) / (hi - lo)) * area.h;
  const d = useMemo(() => {
    let s = `M ${X(pts[0][0]).toFixed(1)} ${Y(pts[0][1]).toFixed(1)}`;
    for (let i = 1; i < pts.length; i++) {
      const [a, c] = [pts[i - 1], pts[i]];
      if (p.step) s += ` H ${X(c[0]).toFixed(1)} V ${Y(c[1]).toFixed(1)}`;
      else if (p.smooth) { const mx = (X(a[0]) + X(c[0])) / 2; s += ` C ${mx.toFixed(1)} ${Y(a[1]).toFixed(1)} ${mx.toFixed(1)} ${Y(c[1]).toFixed(1)} ${X(c[0]).toFixed(1)} ${Y(c[1]).toFixed(1)}`; }
      else s += ` L ${X(c[0]).toFixed(1)} ${Y(c[1]).toFixed(1)}`;
    }
    return s;
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [area.x, area.y, area.w, area.h, p.points]);
  const len = useMemo(() => getLength(d), [d]);
  const g = INOUT(clamp((b.k - 0.08) / 0.56));
  const ev = evolvePath(g, d);
  const head = pointAt(d, len * g, len);
  const xv = x0 + ((head.x - area.x) / area.w) * (x1 - x0);
  const vv = lo + ((area.y + area.h - head.y) / area.h) * (hi - lo);
  const ticksX: (number | [number, string])[] = p.xt ?? [x0, x1];
  const ticksY: number[] = p.yt ?? [lo, (lo + hi) / 2, hi];
  const f = look().fonts.head;
  const bw = B.v ? 230 : 250;
  const label = text(g < 1 ? vv : last[1]);
  // the line's height at a place, so that the travelling value stays above it
  const yAt = (x: number) => {
    const i = Math.max(1, pts.findIndex((q) => X(q[0]) >= x)), a = pts[i - 1], c = pts[i];
    return Y(a[1] + (c[1] - a[1]) * clamp((x - X(a[0])) / (X(c[0]) - X(a[0]))));
  };
  const lx = beside ? head.x + 34 : Math.min(B.x + B.w - lw - 8, Math.max(area.x, head.x - lw / 2));
  const ly = beside ? head.y - 32 : Math.min(head.y, yAt(Math.max(area.x, lx - 10))) - 100;
  return (
    <>
      {H.el}
      <svg width={B.W} height={B.H} style={{ position: "absolute", inset: 0, overflow: "visible" }}>
        <defs>
          <linearGradient id="lnFill" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor={P.accent} stopOpacity={0.34} /><stop offset="1" stopColor={P.accent} stopOpacity={0.02} /></linearGradient>
          <clipPath id="lnClip"><rect x={area.x} y={area.y - 60} width={Math.max(0, head.x - area.x)} height={area.h + 60} /></clipPath>
        </defs>
        {ticksY.map((v, i) => (
          <g key={i} opacity={b.go(0.02, 0.5)}>
            <line x1={area.x} y1={Y(v)} x2={area.x + area.w} y2={Y(v)} stroke={P.line} strokeWidth={i === 0 ? 4 : 2} opacity={i === 0 ? 0.9 : 0.35} />
            <text x={area.x - 18} y={Y(v) + 13} textAnchor="end" fontFamily={f} fontWeight={700} fontSize={36} fill={P.muted}>{fmt(v, p.yd ?? decimals(v))}</text>
          </g>
        ))}
        {ticksX.map((q, i) => {
          const [v, t] = Array.isArray(q) ? q : [q, String(q)];
          return <text key={i} x={X(v)} y={area.y + area.h + 54} textAnchor="middle" fontFamily={f} fontWeight={700} fontSize={38} fill={P.muted} opacity={b.go(0.03 + i * 0.01, 0.5)}>{tx(t)}</text>;
        })}
        {p.area === false ? null : <path d={`${d} L ${X(last[0])} ${Y(lo)} L ${X(pts[0][0])} ${Y(lo)} Z`} fill="url(#lnFill)" clipPath="url(#lnClip)" />}
        <path d={d} fill="none" stroke={P.accent} strokeWidth={B.v ? 11 : 10} strokeLinejoin="round" strokeLinecap="round" strokeDasharray={ev.strokeDasharray} strokeDashoffset={ev.strokeDashoffset} />
        {(p.marks as Mark[] ?? []).map((q, i) => {
          const near = pts.reduce((a, c) => (Math.abs(c[0] - q.x) < Math.abs(a[0] - q.x) ? c : a));
          const e = clamp((xv - q.x) / ((x1 - x0) * 0.03) + 1);
          const cy = Y(near[1]), cx = X(near[0]);
          const c = q.c === "bad" ? P.red : q.c === "good" ? P.green : P.ink;
          return e > 0 ? <g key={i} opacity={clamp(e)}><circle cx={cx} cy={cy} r={15 * e} fill={m < 0.5 ? P.bg1 : "#ffffff"} stroke={c} strokeWidth={7} /></g> : null;
        })}
        <circle cx={head.x} cy={head.y} r={17} fill={P.accent} />
        <circle cx={head.x} cy={head.y} r={17 + 12 * (0.5 + 0.5 * Math.sin(b.frame / 6))} fill="none" stroke={P.accent} strokeWidth={4} opacity={0.45} />
      </svg>
      {(p.marks as Mark[] ?? []).map((q, i) => {
        const near = pts.reduce((a, c) => (Math.abs(c[0] - q.x) < Math.abs(a[0] - q.x) ? c : a));
        const reached = clamp((xv - q.x) / ((x1 - x0) * 0.03));
        const mx = Math.max(B.x, Math.min(B.x + B.w - bw, X(near[0]) - bw / 2));
        const my = q.up ? Y(near[1]) - 128 : Y(near[1]) + 34;
        return reached > 0 ? <div key={i} style={{ opacity: reached }}><Label text={q.t} x={mx} y={my} w={bw} h={94} size={38} lines={2} at={-1} align="center" valign={q.up ? "bottom" : "top"} color={q.c === "bad" ? P.red : q.c === "good" ? P.green : P.ink} weight={800} /></div> : null;
      })}
      {/* the value travels with the point */}
      <div style={{ position: "absolute", left: lx, top: ly, fontFamily: ty.font, fontWeight: ty.weight, fontSize: 58, lineHeight: "64px", whiteSpace: "nowrap", color: P.ink, opacity: b.go(0.08, 0.3) * (p.value === false ? 0 : 1), fontVariantNumeric: "tabular-nums" }}>{label}</div>
    </>
  );
};

// ------------------------------------------------------------------ share: a part of a whole
const Share: React.FC<SceneProps> = ({ p, title }) => {
  const B = useBox();
  const b = useBeat();
  const { P } = b;
  const D = B.v ? 620 : 700;
  const colW = B.v ? B.w : B.w - D - 110;
  const H = useHead(title, p.kicker, { w: colW, x: B.x, lines: B.v ? 3 : 4, max: B.v ? 100 : 104, h: B.v ? 320 : 430, align: B.v ? undefined : "left", mid: B.v ? undefined : p.rest ? 240 : 120 });
  const cx = B.v ? B.x + B.w / 2 : B.x + B.w - D / 2 - 10, cy = B.v ? H.y + D / 2 - 10 : B.y + B.h / 2;
  const th = 92, R = D / 2 - th / 2, C = 2 * Math.PI * R;
  // the ring fills in step with its number, both when the voice says it (`at`)
  const at: number = p.at ?? 0.1, sec = 1.3, g = Easing.out(Easing.cubic)(clamp((b.frame - at * b.dur) / (sec * b.fps)));
  const v = p.v / 100;
  const legend: [string, string][] = [[p.label, P.accent], [p.rest, P.line]].filter((q) => q[0]) as [string, string][];
  const ly = B.v ? cy + D / 2 + 30 : H.y + 10;
  return (
    <>
      {H.el}
      <svg width={B.W} height={B.H} style={{ position: "absolute", inset: 0 }}>
        <g transform={`rotate(-90 ${cx} ${cy})`}>
          <circle cx={cx} cy={cy} r={R} fill="none" stroke={P.line} strokeOpacity={0.55} strokeWidth={th} strokeDasharray={`${C * b.go(0.02, 0.8)} ${C}`} />
          <circle cx={cx} cy={cy} r={R} fill="none" stroke={P.accent} strokeWidth={th} strokeDasharray={`${C * v * g} ${C}`} />
        </g>
      </svg>
      <Count to={p.v} unit={p.unit ?? "%"} d={p.d} x={cx - R + 30} y={cy - D * 0.15} w={R * 2 - 60} size={D * 0.3} at={at} sec={sec} align="center" unitSize={0.6} />
      {legend.map(([t, c], i) => (
        <React.Fragment key={i}>
          <div style={{ position: "absolute", left: B.x, top: ly + i * (B.v ? 92 : 124) + (B.v ? 12 : 16), width: 40, height: 40, borderRadius: look().name === "editorial" ? 0 : 12, background: c, opacity: b.go(at + 0.2 + i * 0.14, 0.4) }} />
          <Label text={t} x={B.x + 64} y={ly + i * (B.v ? 92 : 124)} w={colW - 64} h={B.v ? 80 : 110} size={B.v ? 48 : 52} lines={2} at={at + 0.2 + i * 0.14} color={P.ink} weight={i ? 600 : 800} />
        </React.Fragment>
      ))}
    </>
  );
};

// ------------------------------------------------------------------ people: how many out of how many
const Man: React.FC<{ s: number; c: string }> = ({ s, c }) => (
  <g transform={`scale(${s})`}><circle cx={12} cy={6} r={5.2} fill={c} /><path d="M 2.6 23.6 C 2.6 15.6 6 12.6 12 12.6 C 18 12.6 21.4 15.6 21.4 23.6 Z" fill={c} /></g>
);
const People: React.FC<SceneProps> = ({ p, title }) => {
  const H = useHead(title, p.kicker, { lines: 2 });
  const B = H.box;
  const b = useBeat();
  const { S, skin } = b;
  const groups: { label: string; total: number; mark: number; text?: string; good?: boolean }[] = p.groups ?? [];
  const n = groups.length;
  const top = H.y, h = B.y + B.h - top - noteRoom(p, B.v);
  const gap = B.v ? 44 : 60;
  const cw = B.v ? B.w : (B.w - gap * (n - 1)) / n, ch = B.v ? (h - gap * (n - 1)) / n : h;
  const flat = skin.card === "press";
  const pad = flat ? 0 : 46;
  const ty = numType();
  const tx = useTx();
  // a film writes the label under the number (the same height in every card), a Short beside it
  const nsz = Math.min(B.v ? 118 : 128, ((cw - pad * 2) * (B.v ? 0.62 : 1)) / Math.max(...groups.map((q) => textW(q.text ?? String(q.mark), 1, ty)))); // "34 out of 34" is a long number: all in one size, inside the card
  const beside = B.v ? Math.min(48, ...groups.map((q) => { const w = cw - pad * 2 - textW(q.text ?? String(q.mark), nsz, ty) - 32; return fitText(tx(q.label), { w, h: nsz + 16, lines: 3, max: 48, min: 26, type: bodyType(700), mark: false }).size; })) : 48; // all the labels in one size
  const lh = B.v ? 0 : Math.max(...groups.map((q) => labelH(tx(q.label), { w: cw - pad * 2, size: 46 })));
  return (
    <>
      {H.el}
      {groups.map((q, i) => {
        const x = B.x + (B.v ? 0 : i * (cw + gap)), y = top + (B.v ? i * (ch + gap) : 0);
        const at: number = p.at?.[i] ?? 0.05 + (i * 0.4) / n;
        const ns = nsz;
        const headH = B.v ? 158 : ns + 8 + lh + 26;
        const gw = cw - pad * 2, gh = ch - headH - pad - 20;
        let cols = 10;
        const fit = (c: number) => Math.min(gw / c, gh / Math.ceil(q.total / c)) * (q.total <= 20 && q.total % c ? 0.6 : 1); // a handful stands in full rows
        for (let c = 5; c <= 60; c++) if (fit(c) > fit(cols)) cols = c;
        const step = Math.min(gw / cols, gh / Math.ceil(q.total / cols));
        const c = q.good ? S.green : S.accent;
        const num = q.text ?? String(q.mark);
        return (
          <Card key={i} x={x} y={y} w={cw} h={ch} at={at} i={i}>
            <div style={{ position: "absolute", left: pad, top: pad * 0.7 + (flat ? 26 : 0), fontFamily: ty.font, fontWeight: ty.weight, fontSize: ns, lineHeight: `${ns}px`, color: c, whiteSpace: "nowrap", letterSpacing: "-0.02em", opacity: b.go(at + 0.08, 0.4) }}>{num}</div>
            {B.v
              ? <Label text={q.label} x={pad + textW(num, ns, ty) + 32} y={pad * 0.7 + (flat ? 26 : 0) - 8} w={gw - textW(num, ns, ty) - 32} h={ns + 16} size={beside} lines={3} at={at + 0.03} card valign="middle" weight={700} />
              : <Label text={q.label} x={pad} y={pad * 0.7 + (flat ? 26 : 0) + ns + 8} w={gw} h={lh + 2} size={46} lines={2} at={at + 0.03} card weight={700} />}
            <svg width={gw} height={gh} style={{ position: "absolute", left: pad, top: headH + pad * 0.4, overflow: "visible" }}>
              <g transform={`translate(${(gw - cols * step) / 2} 0)`}>
                {Array.from({ length: q.total }, (_, k) => {
                  const e = clamp((b.k - at - 0.04 - (k / q.total) * 0.14) / 0.03), on = k < q.mark;
                  const hit = on ? clamp((b.k - at - 0.2 - (k / Math.max(1, q.mark)) * 0.1) / 0.03) : 0;
                  return <g key={k} transform={`translate(${(k % cols) * step + step * 0.08} ${Math.floor(k / cols) * step + step * 0.06 - hit * 3})`} opacity={e}><Man s={(step * 0.84) / 24} c={hit > 0.5 ? c : S.line} /></g>;
                })}
              </g>
            </svg>
          </Card>
        );
      })}
      <Foot text={p.note} B={B} at={0.35} />
    </>
  );
};

// ------------------------------------------------------------------ epochs: moments on a line of time
const Epochs: React.FC<SceneProps> = ({ p, title }) => {
  const H = useHead(title, p.kicker, { lines: 2 });
  const B = H.box;
  const b = useBeat();
  const { P } = b;
  const tx = useTx();
  const items: { year: string; t: string; icon?: string; hi?: boolean }[] = p.items ?? [];
  const n = items.length;
  const top = H.y, h = B.y + B.h - top;
  const ty = numType();
  const g = INOUT(clamp((b.k - 0.04) / 0.72));
  const yw = Math.max(...items.map((q) => textW(tx(q.year), 100, ty))); // all the years in one size
  if (B.v) {
    const row = Math.min(230, h / n), x = B.x + 50, y0 = top + (h - row * n) * 0.3 + 48;
    return (
      <>
        {H.el}
        <div style={{ position: "absolute", left: x - 4, top: y0, width: 8, height: row * (n - 1) * g, borderRadius: 4, background: P.line }} />
        {items.map((q, i) => {
          const at = itemAt(i, n, p.at), e = b.pop(at);
          return (
            <React.Fragment key={i}>
              <div style={{ position: "absolute", left: x - 25, top: y0 + i * row - 25, width: 50, height: 50, borderRadius: 25, background: q.hi ? P.accent : P.bg0, border: `8px solid ${P.accent}`, boxSizing: "border-box", scale: String(Math.max(0.01, e)) }} />
              <Label text={q.year} x={x + 66} y={y0 + i * row - 46} w={B.w - 116} h={84} size={Math.min(78, ((B.w - 116) / yw) * 100)} lines={1} at={at} color={P.accent} type={ty} />
              <Label text={q.t} x={x + 66} y={y0 + i * row + 40} w={B.w - 116} h={row - 96} size={48} lines={2} at={at + 0.02} color={P.ink} weight={700} />
            </React.Fragment>
          );
        })}
      </>
    );
  }
  const C = cells(B.x, B.w, n, 44), y = top + h * 0.42;
  return (
    <>
      {H.el}
      <div style={{ position: "absolute", left: C[0].x, top: y - 4, width: (B.w - 20) * g, height: 8, borderRadius: 4, background: P.line }} />
      {items.map((q, i) => {
        const at = itemAt(i, n, p.at), e = b.pop(at);
        return (
          <React.Fragment key={i}>
            <div style={{ position: "absolute", left: C[i].x, top: y - 27, width: 54, height: 54, borderRadius: 27, background: q.hi ? P.accent : P.bg0, border: `9px solid ${P.accent}`, boxSizing: "border-box", scale: String(Math.max(0.01, e)) }} />
            <Label text={q.year} x={C[i].x} y={y - 176} w={C[i].w} h={126} size={Math.min(92, (C[i].w / yw) * 100)} lines={1} at={at} valign="bottom" color={P.accent} type={ty} />
            <Label text={q.t} x={C[i].x} y={y + 54} w={C[i].w} h={260} size={50} lines={4} at={at + 0.02} color={P.ink} weight={700} />
          </React.Fragment>
        );
      })}
    </>
  );
};

// ------------------------------------------------------------------ versus: two sides, the same questions
const Versus: React.FC<SceneProps> = ({ p, title }) => {
  const H = useHead(title, p.kicker, { lines: 2, max: 92 });
  const B = H.box;
  const b = useBeat();
  const { S, P, skin } = b;
  const enter = useEnter();
  const tx = useTx();
  const rows: { label: string; a: string; b: string; win?: "a" | "b" | "both" }[] = p.rows ?? []; // both: alike, neither is lit
  const n = rows.length;
  const top = H.y, h = B.y + B.h - top;
  const hh = B.v ? 100 : 104, gap = B.v ? 26 : 24;
  const rh = Math.min(B.v ? 270 : 210, (h - hh - gap * n) / n);
  const mid = B.v ? 0 : 420;
  const cw = (B.w - mid) / 2;
  const ty = numType();
  const y0 = top + (h - hh - (rh + gap) * n) * 0.4;
  const flat = skin.card === "press";
  const room = cw - (flat ? 20 : 68);
  const one = Math.min(B.v ? 88 : 96, ...rows.flatMap((r) => [r.a, r.b]).map((q) => (room / textW(tx(q), 100, ty)) * 100)); // on one line, all alike
  const vs = Math.max(B.v ? 58 : 64, one);
  return (
    <>
      {H.el}
      {[p.a, p.b].map((q: any, i: number) => (
        <div key={i} style={{ position: "absolute", left: i ? B.x + B.w - cw : B.x, top: y0, width: cw, height: hh, ...enter(0.03 + i * 0.04, i) }}>
          <Label text={q.name ?? q} x={20} y={0} w={cw - 40} h={hh} size={54} lines={1} at={0.03 + i * 0.04} align="center" valign="middle" color={i ? P.accent : P.muted} weight={800} />
        </div>
      ))}
      {rows.map((r, i) => {
        const at = itemAt(i, n, p.at), y = y0 + hh + i * (rh + gap);
        const cell = (t: string, k: number) => {
          const win = (r.win ?? "b") === (k ? "b" : "a");
          const x = k ? B.w - cw : 0;
          return <Label key={k} text={t} x={x + (flat ? 10 : 34)} y={B.v ? 66 : 0} w={cw - (flat ? 20 : 68)} h={B.v ? rh - 82 : rh} size={vs} lines={one < vs ? 2 : 1} at={at + 0.02 + k * 0.07} align="center" valign="middle" card color={win ? S.accent : S.muted} type={{ ...ty, lead: 1.04 }} />;
        };
        return (
          <Card key={i} x={B.x} y={y} w={B.w} h={rh} at={at} i={i}>
            {cell(r.a, 0)}
            <Label text={r.label} x={B.v ? 30 : cw} y={B.v ? 20 : 0} w={B.v ? B.w - 60 : mid} h={B.v ? 56 : rh} size={42} lines={B.v ? 1 : 3} at={at} align="center" valign="middle" card color={S.ink} weight={700} />
            {cell(r.b, 1)}
          </Card>
        );
      })}
    </>
  );
};

// ------------------------------------------------------------------ grid: two to six facts as cards
const Grid: React.FC<SceneProps> = ({ p, title }) => {
  const H = useHead(title, p.kicker, { lines: 2 });
  const B = H.box;
  const b = useBeat();
  const tx = useTx();
  const { S, skin } = b;
  const items: { icon?: string; n?: string; t: string; tone?: "good" | "bad" | "alt" }[] = p.items ?? [];
  const n = items.length;
  const cols = B.v ? (n <= 3 ? 1 : 2) : n === 4 ? 4 : n > 4 ? 3 : n;
  const rows = Math.ceil(n / cols);
  const top = H.y, h = B.y + B.h - top;
  const gap = 36;
  const flat = skin.card === "press", tall = flat ? 26 : 0;
  const pad = flat ? 0 : 42;
  const ty = numType();
  const cw = (B.w - gap * (cols - 1)) / cols;
  const lying = cols === 1 || (!B.v && rows > 1); // icon beside the text instead of above it
  const most = (h - gap * (rows - 1)) / rows;
  const num = items.some((q) => q.n), ns = 104;
  const lyIs = Math.min(150, most * 0.52);
  const tw = lying ? cw - (pad + lyIs + 36) - pad : cw - pad * 2;
  const room = lying ? most - 30 - (num ? ns : 0) : most - pad * 2 - tall - (num ? ns : 0) - 130;
  const fits = items.map((q) => fitText(tx(q.t), { w: tw, h: Math.max(60, room), lines: lying ? 3 : 5, max: B.v ? (cols === 1 ? 56 : 50) : num ? 52 : 58, type: bodyType(700), mark: false }));
  const size = Math.min(...fits.map((q) => q.size));
  const hs = items.map((q) => fitText(tx(q.t), { w: tw, lines: lying ? 3 : 5, max: size, type: bodyType(700), mark: false }).h), th = Math.max(...hs); // as high as they are drawn: all in one size
  // standing cards: the icon takes what the text leaves, and the cards are as high as what they hold
  const is = lying ? lyIs : Math.min(num ? 150 : 210, most - pad * 2 - tall - (num ? ns + 12 : 0) - th - 36);
  const rh = lying ? Math.min(most, B.v ? 300 : 330) : Math.min(most, pad * 2 + tall + is + 36 + (num ? ns + 12 : 0) + th + (B.v ? 24 : 50));
  const y0 = top + (h - rh * rows - gap * (rows - 1)) * 0.42;
  return (
    <>
      {H.el}
      {items.map((q, i) => {
        const at = itemAt(i, n, p.at);
        const x = B.x + (i % cols) * (cw + gap), y = y0 + Math.floor(i / cols) * (rh + gap);
        const tx0 = lying ? (q.icon ? pad + is + 36 : pad) : pad;
        const nh = q.n ? ns : 0;
        const ty0 = lying ? (rh - nh - hs[i]) / 2 : pad + tall + (q.icon ? is + 36 : 0);
        return (
          <Card key={i} x={x} y={y} w={cw} h={rh} at={at} i={i}>
            {q.icon ? <Badge icon={q.icon} x={pad} y={lying ? (rh - is) / 2 : pad + tall} size={is} at={at + 0.02} tone={q.tone} card i={i} /> : null}
            {q.n ? <Label text={q.n} x={tx0} y={ty0} w={cw - tx0 - pad} h={nh} size={ns - 6} lines={1} at={at + 0.02} card color={q.tone === "bad" ? S.red : q.tone === "good" ? S.green : S.accent} type={ty} valign="middle" /> : null}
            <Label text={q.t} x={tx0} y={ty0 + nh + (nh && !lying ? 12 : 0)} w={cw - tx0 - pad} h={th + 4} size={size} lines={lying ? 3 : 5} at={at + 0.03} card weight={700} />
          </Card>
        );
      })}
    </>
  );
};

// ------------------------------------------------------------------ steps: what follows what
const Steps: React.FC<SceneProps> = ({ p, title }) => {
  const H = useHead(title, p.kicker, { lines: 2 });
  const B = H.box;
  const b = useBeat();
  const { S, P, skin } = b;
  const tx = useTx();
  const items: { icon?: string; t: string; d?: string }[] = p.items ?? [];
  const n = items.length;
  const top = H.y, h = B.y + B.h - top - noteRoom(p, B.v);
  const gap = B.v ? 34 : 74;
  const cw = B.v ? B.w : (B.w - gap * (n - 1)) / n, ch = B.v ? Math.min(300, (h - gap * (n - 1)) / n) : Math.min(600, h);
  const y0 = B.v ? top + (h - ch * n - gap * (n - 1)) * 0.35 : top + (h - ch) * 0.4;
  const flat = skin.card === "press", tall = flat ? 26 : 0;
  const pad = flat ? 0 : 44;
  const ty = numType();
  const is = B.v ? Math.min(150, ch * 0.58) : 170;
  const tx0 = B.v ? pad + is + 38 : pad, tw = cw - tx0 - pad;
  const room = B.v ? ch - 36 : ch - pad * 2 - tall - is - 34;
  // all the steps in one size: the headline and the line under it share the room
  const head = items.map((q) => fitText(tx(q.t), { w: tw, h: q.d ? room * 0.56 : room, lines: q.d ? 2 : 3, max: 60, type: bodyType(800), mark: false }));
  const hs = Math.min(...head.map((q) => q.size));
  const sub = items.map((q) => (q.d ? fitText(tx(q.d), { w: tw, h: room * 0.44, lines: B.v ? 2 : 4, max: 48, type: bodyType(600), mark: false }) : null));
  const ds = Math.min(48, ...sub.map((q) => q?.size ?? 48));
  const lines = (t: string, size: number, weight: number) => fitText(tx(t), { w: tw, lines: 5, max: size, type: bodyType(weight), mark: false }).h;
  return (
    <>
      {H.el}
      {items.map((q, i) => {
        const at = itemAt(i, n, p.at);
        const x = B.v ? B.x : B.x + i * (cw + gap), y = B.v ? y0 + i * (ch + gap) : y0;
        const h1 = lines(q.t, hs, 800), h2 = q.d ? lines(q.d, ds, 600) + 8 : 0;
        const ty0 = B.v ? (ch - h1 - h2) / 2 : pad + tall + is + 34;
        const a = b.go(at + 0.05, 0.4);
        return (
          <React.Fragment key={i}>
            {i < n - 1 ? (
              <svg width={60} height={60} style={{ position: "absolute", left: B.v ? B.x + pad + is / 2 - 30 : x + cw + gap / 2 - 30, top: B.v ? y + ch + gap / 2 - 30 : y0 + ch / 2 - 30, rotate: B.v ? "90deg" : "0deg", opacity: b.go(itemAt(i + 1, n, p.at) - 0.03, 0.3) }}>
                <path d="M 14 12 L 40 30 L 14 48" fill="none" stroke={P.accent} strokeWidth={9} strokeLinecap="round" strokeLinejoin="round" />
              </svg>
            ) : null}
            <Card x={x} y={y} w={cw} h={ch} at={at} i={i}>
              {q.icon ? <Badge icon={q.icon} x={pad} y={B.v ? (ch - is) / 2 : pad + tall} size={is} at={at + 0.02} card i={i} /> : null}
              {B.v ? null : <div style={{ position: "absolute", right: pad || 6, top: pad * 0.7 + tall, fontFamily: ty.font, fontWeight: ty.weight, fontSize: 150, lineHeight: 1, color: S.accent, opacity: 0.26 * a }}>{i + 1}</div>}
              <Label text={q.t} x={tx0} y={ty0} w={tw} h={h1 + 2} size={hs} lines={5} at={at + 0.02} card weight={800} />
              {q.d ? <Label text={q.d} x={tx0} y={ty0 + h1 + 8} w={tw} h={h2} size={ds} lines={5} at={at + 0.04} card color={S.muted} weight={600} /> : null}
            </Card>
          </React.Fragment>
        );
      })}
      <Foot text={p.note} B={B} at={0.35} />
    </>
  );
};

// ------------------------------------------------------------------ duel: two sides face to face over one question
type Side = { name: string; v?: number; text?: string; note?: string; art?: any; icon?: string };
const Duel: React.FC<SceneProps> = ({ p, title }) => {
  const H = useHead(title, p.kicker, { lines: 2, max: 88, plate: true, align: "center" });
  const B = H.box;
  const b = useBeat();
  const { S, P, skin } = b;
  const top = H.y, h = B.y + B.h - top;
  const gap = B.v ? 44 : 90;
  const cw = B.v ? B.w : (B.w - gap) / 2, ch = B.v ? (h - gap) / 2 : h;
  const flat = skin.card === "press";
  const pad = flat ? 0 : 48;
  const win = b.go(p.reveal ?? 0.62, 0.5);
  const R = B.v ? 56 : 58, bx = B.v ? B.x + B.w - R * 2 - 60 : B.x + B.w / 2 - R, by = B.v ? top + ch + gap / 2 - R : top + ch / 2 - R; // the scales between the two, clear of the words
  const card = (q: Side, i: number) => {
    const x = B.x + (B.v ? 0 : i * (cw + gap)), y = top + (B.v ? i * (ch + gap) : 0);
    const at = p.at?.[i] ?? 0.05 + i * 0.22;
    const c = i ? S.alt : S.accent;
    const lost = p.win && p.win !== (i ? "b" : "a") ? win : 0;
    const art = q.art || q.icon;
    const aw = B.v ? 340 : cw * 0.42;
    const tx0 = art ? aw + (flat ? 30 : 20) : pad;
    const ty0 = 0;
    const tw = cw - tx0 - pad;
    const nh = B.v ? ch * 0.36 : 190;
    const total = 74 + nh + (q.note ? 130 : 0);
    const yy = ty0 + (ch - total) / 2;
    return (
      <Card key={i} x={x} y={y} w={cw} h={ch} at={at} i={i} dim={lost * 0.4} tone={p.win && !lost && win > 0 ? (i ? "alt" : "accent") : "plain"}>
        {q.art ? <Art a={q.art} x={flat ? 0 : 20} y={(ch - Math.min(ch - 60, aw * 1.1)) / 2} w={aw - 20} h={Math.min(ch - 60, aw * 1.1)} at={at + 0.03} on="card" /> : null}
        {!q.art && q.icon ? <Badge icon={q.icon} x={pad} y={ch / 2 - aw * 0.32} size={aw * 0.64} at={at + 0.03} tone={i ? "alt" : "accent"} card /> : null}
        <Label text={q.name} x={tx0} y={yy} w={tw} h={70} size={56} lines={1} at={at + 0.02} card color={c} weight={800} valign="middle" />
        {q.v != null ? <Count to={q.v} unit={p.unit} pre={p.pre} d={p.d} x={tx0} y={yy + 76} w={tw} size={nh * 0.92} at={at + 0.06} color={S.ink} card unitSize={0.36} /> : q.text ? <Label text={q.text} x={tx0} y={yy + 76} w={tw} h={nh} size={B.v ? 100 : 120} lines={2} at={at + 0.06} card color={S.ink} type={{ ...numType(), lead: 1.05 }} valign="middle" /> : null}
        {q.note ? <Label text={q.note} x={tx0} y={yy + 76 + nh + 8} w={tw} h={124} size={44} lines={3} at={at + 0.1} card color={S.muted} weight={600} /> : null}
      </Card>
    );
  };
  return (
    <>
      {H.el}
      {card(p.a, 0)}
      {card(p.b, 1)}
      <div style={{ position: "absolute", left: bx, top: by, width: R * 2, height: R * 2, borderRadius: R, background: P.accent, display: "flex", alignItems: "center", justifyContent: "center", scale: String(Math.max(0.01, b.pop((p.at?.[1] ?? 0.27) + 0.02, 11, 190))), boxShadow: "0 10px 24px rgba(0,0,0,0.25)" }}>
        <Icon name="scale" size={60} color={inkOn(P.accent)} />
      </div>
    </>
  );
};

// ------------------------------------------------------------------ score: who won which round
const Score: React.FC<SceneProps> = ({ p, title }) => {
  const H = useHead(title, p.kicker, { lines: 1, max: 88, plate: true, align: "center" });
  const B = H.box;
  const b = useBeat();
  const { S } = b;
  const ty = numType();
  const rounds: { t: string; win: "a" | "b" | "both" }[] = p.rounds ?? [];
  const n = rounds.length;
  const top = H.y, h = B.y + B.h - top;
  const sh = B.v ? 270 : 260;
  const gap = 28;
  const rh = Math.min(150, (h - sh - gap * n) / n);
  let a = 0, c = 0;
  rounds.forEach((r, i) => { if (b.k >= itemAt(i, n, p.at) + 0.05) { if (r.win !== "b") a++; if (r.win !== "a") c++; } });
  const col = (name: string, v: number, k: number) => (
    <>
      <Label text={name} x={k ? B.w / 2 + 90 : 40} y={26} w={B.w / 2 - 130} h={66} size={54} lines={1} at={0.03} align="center" card color={k ? S.alt : S.accent} weight={800} valign="middle" />
      <div style={{ position: "absolute", left: k ? B.w / 2 + 90 : 40, width: B.w / 2 - 130, top: 88, textAlign: "center", fontFamily: ty.font, fontWeight: ty.weight, fontSize: 158, lineHeight: "158px", color: S.ink }}>{v}</div>
    </>
  );
  return (
    <>
      {H.el}
      <Card x={B.x} y={top} w={B.w} h={sh} at={0.02}>
        {col(p.a, a, 0)}
        {col(p.b, c, 1)}
        <div style={{ position: "absolute", left: B.w / 2 - 14, top: 138, width: 28, display: "flex", flexDirection: "column", gap: 26, alignItems: "center" }}>{[0, 1].map((q) => <div key={q} style={{ width: 24, height: 24, borderRadius: 12, background: S.ink, opacity: 0.7 }} />)}</div>
      </Card>
      {rounds.map((r, i) => {
        const at = itemAt(i, n, p.at), y = top + sh + gap + i * (rh + gap);
        const e = b.go(at + 0.05, 0.4);
        const dot = (k: number) => {
          const on = r.win === "both" || r.win === (k ? "b" : "a");
          return <div style={{ position: "absolute", [k ? "right" : "left"]: 40, top: rh / 2 - 40, width: 80, height: 80, borderRadius: 40, background: on ? (k ? S.alt : S.accent) : "transparent", border: on ? "none" : `5px solid ${S.line}`, boxSizing: "border-box", display: "flex", alignItems: "center", justifyContent: "center", scale: String(0.6 + 0.4 * e), opacity: e }}>{on ? <Icon name="check" size={52} color="#ffffff" stroke={3.4} /> : null}</div>;
        };
        return (
          <Card key={i} x={B.x} y={y} w={B.w} h={rh} at={at} i={i}>
            {dot(0)}
            <Label text={r.t} x={150} y={0} w={B.w - 300} h={rh} size={52} lines={2} at={at + 0.01} card align="center" valign="middle" weight={700} />
            {dot(1)}
          </Card>
        );
      })}
    </>
  );
};

// ------------------------------------------------------------------ crack: how long a password holds
const Crack: React.FC<SceneProps> = ({ p, title }) => {
  const H = useHead(title, p.kicker, { lines: 2, max: 92 });
  const B = H.box;
  const b = useBeat();
  const { S, skin, frame, fps, dur } = b;
  const items: { pw: string; note?: string; text: string; tone?: "bad" | "mid" | "good" }[] = p.items ?? [];
  const n = items.length;
  const top = H.y, h = B.y + B.h - top, gap = 28;
  const rh = Math.min(B.v ? 270 : 190, (h - gap * (n - 1)) / n);
  const y0 = top + (h - rh * n - gap * (n - 1)) * 0.4;
  const flat = skin.card === "press";
  const pad = flat ? 0 : 40;
  const f = look().skin.num();
  return (
    <>
      {H.el}
      {items.map((q, i) => {
        const at = itemAt(i, n, p.at), y = y0 + i * (rh + gap);
        const t = (frame - at * dur) / fps;
        const typed = Math.floor(clamp((t - 0.15) / 0.7) * q.pw.length);
        const bar = INOUT(clamp((t - 0.85) / 0.6));
        const done = OUT(clamp((t - 1.35) / 0.35));
        const c = q.tone === "bad" ? S.red : q.tone === "good" ? S.green : S.accent;
        // a Short writes the remark under the password, a film beside it: the row is wide and low
        const fieldW = B.v ? 500 : 620, fh = B.v ? (q.note ? Math.min(92, rh - 110) : rh - 64) : Math.min(108, rh - 40);
        const fy = B.v && q.note ? (rh - fh - 58) / 2 : (rh - fh) / 2;
        const nx = B.v ? pad + 6 : pad + fieldW + 44, nw = B.v ? fieldW : 440;
        const rx = B.v || !q.note ? pad + fieldW + (B.v ? 34 : 60) : nx + nw + 30, rw = B.w - rx - pad;
        return (
          <Card key={i} x={B.x} y={y} w={B.w} h={rh} at={at} i={i}>
            <div style={{ position: "absolute", left: pad, top: fy, width: fieldW, height: fh, borderRadius: Math.min(20, S.radius), background: S.line, overflow: "hidden" }}>
              <div style={{ position: "absolute", left: 0, top: 0, bottom: 0, width: `${bar * 100}%`, background: c, opacity: 0.3 }} />
              <div style={{ position: "absolute", left: 30, top: 0, bottom: 0, display: "flex", alignItems: "center", gap: 24, fontFamily: f, fontWeight: 700, fontSize: Math.min(64, fh * 0.52, (fieldW - 130) / (textW(q.pw, 100, { ...numType(), track: 0 }) / 100)), color: S.ink, whiteSpace: "pre" }}>
                <Icon name="key" size={Math.min(56, fh * 0.46)} color={S.muted} />
                {q.pw.slice(0, typed)}
                {typed < q.pw.length && t > 0 ? <span style={{ width: 5, height: fh * 0.5, background: S.accent }} /> : null}
              </div>
            </div>
            <div style={{ opacity: done }}>
              <Label text={q.text} x={rx} y={0} w={rw} h={rh} size={B.v ? 76 : 96} lines={2} at={-1} card color={c} type={{ ...numType(), lead: 1.06 }} valign="middle" />
            </div>
            {q.note ? <Label text={q.note} x={nx} y={B.v ? fy + fh + 6 : 0} w={nw} h={B.v ? 56 : rh} size={B.v ? 42 : 46} lines={B.v ? 1 : 2} at={at + 0.02} card color={S.muted} weight={600} valign="middle" /> : null}
          </Card>
        );
      })}
    </>
  );
};

const each = (key: string, s: "tap" | "row" | "hi") => (p: Record<string, any>) => (p[key] ?? []).map((_: unknown, i: number) => ({ at: itemAt(i, p[key].length, p.at), s }));
export const CHART_OBJECTS: Record<string, SceneDef> = {
  bars: { C: Bars, cues: each("items", "row") },
  columns: { C: Columns, cues: each("items", "row") },
  line: { C: Line, cues: () => [{ at: 0.08, s: "count" }, { at: 0.64, s: "num", v: 0.55 }] },
  share: { C: Share, cues: (p) => [{ at: p.at ?? 0.1, s: "count" }, { at: (p.at ?? 0.1) + 0.2, s: "num", v: 0.7 }] },
  people: { C: People, cues: (p) => (p.groups ?? []).map((_: unknown, i: number) => ({ at: 0.25 + (i * 0.4) / p.groups.length, s: "row" as const })) },
  epochs: { C: Epochs, cues: each("items", "tap") },
  versus: { C: Versus, cues: each("rows", "row") },
  grid: { C: Grid, cues: each("items", "tap") },
  steps: { C: Steps, cues: each("items", "row") },
  duel: { C: Duel, cues: (p) => [{ at: p.at?.[0] ?? 0.05, s: "row" }, { at: p.at?.[1] ?? 0.27, s: "vs", v: 0.6 }, ...(p.win ? [{ at: p.reveal ?? 0.62, s: "good" as const, v: 0.5 }] : [])] },
  score: { C: Score, cues: each("rounds", "tap") },
  crack: { C: Crack, cues: (p) => (p.items ?? []).flatMap((_: unknown, i: number) => [{ at: itemAt(i, p.items.length, p.at), after: 0.15, s: "typing" as const }, { at: itemAt(i, p.items.length, p.at), after: 1.4, s: "tap" as const }]) },
};
