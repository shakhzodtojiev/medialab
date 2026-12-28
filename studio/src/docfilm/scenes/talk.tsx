/** Scenes that speak: the hook, a chapter, a big number, a strong sentence, myth and fact, a study, a chat, a quiz, the recap, the end. */
import React from "react";
import { spring } from "remotion";
import { useTx } from "../script";
import { look } from "../theme";
import { Art } from "./art";
import { SceneDef, SceneProps, cells, useHead } from "./head";
import { Badge, Card, Count, Kicker, KICKER_H, Label, labelH, OUT, Text, Title, bodyType, clamp, fitText, fmt, itemAt, numType, numW, textW, titleType, useBeat, useBox, useEnter, useRise, useTitle, type Fit } from "./ui";
import { Icon } from "./icons";

// ------------------------------------------------------------------ open: the hook. Everything is there on the first frame.
const Open: React.FC<SceneProps> = ({ p, title }) => {
  const B = useBox();
  const { k, P } = useBeat();
  const has = !!p.art;
  const colW = B.v ? B.w : has ? 860 : 1500;
  const fit = useTitle(title, { w: colW, h: B.v ? (has ? 372 : 760) : 560, lines: B.v ? (has ? 3 : 5) : has ? 4 : 3, max: B.v ? (has ? 126 : 150) : has ? 136 : 170 });
  const al = has && !B.v ? "left" : undefined; // beside a picture the text stands at the left edge
  const kh = p.kicker ? KICKER_H : 0;
  const note = p.note ? (B.v ? 120 : 130) : 0;
  const total = kh + (fit?.h ?? 0) + (note ? note + 26 : 0);
  const x = B.v || has ? B.x : (B.W - colW) / 2;
  const y = B.v ? (has ? B.y : B.y + (B.h - total) / 2) : B.y + (B.h - total) / 2;
  const zoom = 1.035 - 0.035 * OUT(clamp(k * 1.6));
  const ay = y + total + 16;
  return (
    <>
      {has ? (
        <div style={{ position: "absolute", inset: 0, scale: String(zoom), transformOrigin: B.v ? "50% 60%" : "75% 50%" }}>
          <Art a={p.art} {...(B.v ? { x: B.x, y: ay, w: B.w, h: B.y + B.h + 14 - ay } : { x: 1010, y: 90, w: 800, h: Math.min(880, B.foot - 40) })} at={-1} />
        </div>
      ) : null}
      <Kicker text={p.kicker} x={x} y={y} w={colW} at={-1} align={al} />
      <Title fit={fit} box={{ x, y: y + kh, w: colW }} at={-1} align={al} />
      {p.note ? <Label text={p.note} x={x} y={y + kh + (fit?.h ?? 0) + 26} w={colW} h={note} size={48} weight={600} align={al ?? look().skin.align} at={-1} color={P.muted} /> : null}
    </>
  );
};

// ------------------------------------------------------------------ part: a chapter opens
const Part: React.FC<SceneProps> = ({ p, title }) => {
  const B = useBox();
  const b = useBeat();
  const { P, skin } = b;
  const n = String(p.num ?? "");
  const ty = numType();
  const size = B.v ? 430 : 470;
  const nw = n ? textW(n, size, ty) : 0;
  const colW = B.v ? B.w : B.w - Math.max(nw, 300) - 110;
  const fit = useTitle(title, { w: colW, h: B.v ? 420 : 460, lines: 3, max: B.v ? 124 : 138 });
  const e = b.pop(0.02, 16, 120);
  const line = b.go(0.08, 0.7);
  const hTotal = B.v ? (n ? size * 0.86 : 0) + 60 + (fit?.h ?? 0) + (p.note ? 130 : 0) : Math.max(size * 0.8, (fit?.h ?? 0) + (p.note ? 120 : 0));
  const y0 = B.y + (B.h - hTotal) / 2;
  const cx = B.v && skin.align === "center";
  const tx = B.v ? B.x : B.x + Math.max(nw, 300) + 110;
  const ty0 = B.v ? y0 + (n ? size * 0.86 + 60 : 0) : B.y + (B.h - (fit?.h ?? 0) - (p.note ? 120 : 0)) / 2;
  return (
    <>
      {n ? (
        <div style={{ position: "absolute", left: cx ? 0 : B.x, width: cx ? B.W : undefined, textAlign: cx ? "center" : undefined, top: (B.v ? y0 : B.y + (B.h - size * 0.8) / 2) - size * 0.12, fontFamily: ty.font, fontWeight: ty.weight, fontSize: size, lineHeight: `${size}px`, letterSpacing: "-0.03em", color: P.accent, opacity: clamp(e * 1.4), translate: `0 ${((1 - e) * 120).toFixed(1)}px` }}>
          {n}
        </div>
      ) : null}
      {!B.v && n ? <div style={{ position: "absolute", left: tx - 56, top: B.y + B.h / 2 - 210 * line, width: 6, height: 420 * line, borderRadius: 3, background: P.ink, opacity: 0.85 }} /> : null}
      {B.v ? <div style={{ position: "absolute", left: cx ? B.W / 2 - 110 * line : B.x, top: ty0 - 36, width: 220 * line, height: 7, borderRadius: 3, background: P.ink, opacity: 0.85 }} /> : null}
      <Title fit={fit} box={{ x: tx, y: ty0, w: colW }} at={0.08} align={B.v ? undefined : "left"} />
      {p.note ? <Label text={p.note} x={tx} y={ty0 + (fit?.h ?? 0) + 26} w={colW} h={96} size={48} weight={600} at={0.2} align={B.v ? skin.align : "left"} color={P.muted} /> : null}
    </>
  );
};

// ------------------------------------------------------------------ big: one number the viewer should remember
const Big: React.FC<SceneProps> = ({ p, title }) => {
  const B = useBox();
  const b = useBeat();
  const tx = useTx();
  const { P, skin } = b;
  const has = !!p.art;
  const al = has && !B.v ? "left" : skin.align;
  const colW = B.v ? B.w : has ? 860 : 1560;
  const x = B.v || has ? B.x : (B.W - colW) / 2;
  const fit = useTitle(title, { w: colW, h: B.v ? (has ? 190 : 240) : 210, lines: 2, max: has || B.v ? 80 : 84 });
  const num = B.v ? (has ? 236 : 300) : has ? 270 : 380;
  const full = textW(numW((p.pre ?? "") + fmt(p.n, p.d ?? (String(p.n).split(".")[1] ?? "").length)), num, numType()) + (p.unit ? (p.unit === "+" || p.unit === "%" ? textW(p.unit, num * 0.72, numType()) + num * 0.03 : textW(p.unit, num * 0.46, numType()) + num * 0.14) : 0);
  const ns = num * Math.min(1, colW / full);
  const ls = B.v ? (has ? 54 : 58) : has ? 54 : 60, ll = B.v && !has ? 3 : 2;
  const lh = p.label ? labelH(tx(p.label), { w: colW, size: ls, lines: ll }) : 0;
  const under = lh ? (B.v && has ? 10 : 22) + ns * 0.08 : 0; // a comma hangs below the line
  const head = fit ? fit.h + (B.v && has ? 14 : 34) : 0;
  const total = head + ns + (lh ? lh + under : 0);
  const artH = B.v && has ? B.h - total - 30 + 20 : 0; // down to the captions
  const y = B.y + (B.v && has ? 0 : (B.h - total) / 2);
  const ny = y + head;
  return (
    <>
      {has ? <Art a={p.art} {...(B.v ? { x: B.x, y: y + total + 30, w: B.w, h: artH } : { x: 1050, y: 120, w: 750, h: 820 })} at={0.06} /> : null}
      <Title fit={fit} box={{ x, y, w: colW }} align={al} />
      <Count to={p.n} from={p.from ?? 0} d={p.d} pre={p.pre} unit={p.unit} x={x} y={ny} w={colW} size={ns} at={0.1} sec={p.sec ?? 1.2} align={al} />
      {p.label ? <Label text={p.label} x={x} y={ny + ns + under} w={colW} h={lh + 2} size={ls} lines={ll} at={0.26} align={al} color={P.ink} weight={700} /> : null}
    </>
  );
};

// ------------------------------------------------------------------ say: one strong sentence, or a quotation (`by`)
const Say: React.FC<SceneProps> = ({ p, title }) => {
  const B = useBox();
  const b = useBeat();
  const { P, skin } = b;
  const w = B.v ? B.w : 1500;
  const x = (B.W - w) / 2;
  const icon = p.icon ? (B.v ? 190 : 170) : 0;
  const fit = useTitle(title, { w, h: B.v ? 720 : 540, lines: B.v ? 6 : 4, max: B.v ? 116 : 124 });
  const by = p.by ? 96 : 0, note = p.note ? (B.v ? 170 : 120) : 0;
  const total = (icon ? icon + 40 : 0) + (fit?.h ?? 0) + (by ? by + 20 : 0) + (note ? note + 30 : 0);
  const y = B.y + (B.h - total) / 2;
  const ty = y + (icon ? icon + 40 : 0);
  return (
    <>
      {icon ? <Badge icon={p.icon} x={skin.align === "center" ? (B.W - icon) / 2 : x} y={y} size={icon} at={0} tone={p.tone} /> : null}
      {p.by && !icon ? <div style={{ position: "absolute", left: skin.align === "center" ? 0 : x - 8, width: skin.align === "center" ? B.W : undefined, textAlign: skin.align === "center" ? "center" : undefined, top: ty - 170, fontFamily: titleType(b.m).font, fontWeight: 900, fontSize: 260, lineHeight: 1, color: P.accent, opacity: 0.35 * b.go(0, 0.5) }}>“</div> : null}
      <Title fit={fit} box={{ x, y: ty, w }} at={icon ? 0.06 : 0} />
      {p.by ? <Label text={p.by} x={x} y={ty + (fit?.h ?? 0) + 26} w={w} h={by} size={48} at={0.3} align={skin.align} color={P.accent} weight={800} /> : null}
      {p.note ? <Label text={p.note} x={x} y={ty + (fit?.h ?? 0) + (by ? by + 20 : 0) + 34} w={w} h={note} size={50} lines={3} at={0.34} align={skin.align} color={P.muted} weight={600} /> : null}
    </>
  );
};

// ------------------------------------------------------------------ myth: what people say, then what is true
const Myth: React.FC<SceneProps> = ({ p, title }) => {
  const H = useHead(title, p.kicker, { lines: 2, max: 88 });
  const B = H.box;
  const b = useBeat();
  const tx = useTx();
  const { S, skin } = b;
  const turn = p.turn ?? 0.42;
  const gone = b.go(turn, 0.5);
  const top = title ? H.y : B.y;
  const h = B.y + B.h - top;
  const gap = B.v ? 40 : 56;
  const A = B.v ? { x: B.x, y: top, w: B.w, h: (h - gap) * 0.44 } : { x: B.x, y: top, w: (B.w - gap) / 2, h };
  const C = B.v ? { x: B.x, y: top + A.h + gap, w: B.w, h: (h - gap) * 0.56 } : { x: B.x + A.w + gap, y: top, w: A.w, h };
  const pad = B.v ? 56 : 64;
  const labels = p.labels ?? ["Афсона", "Ҳақиқат"];
  const flat = skin.card === "press";
  const head = (t: string, tone: "bad" | "good", at: number, r: typeof A) => (
    <>
      <Badge icon={tone === "bad" ? "cross" : "check"} x={flat ? 0 : pad} y={pad * 0.8} size={92} at={at} tone={tone} card />
      <div style={{ position: "absolute", left: (flat ? 0 : pad) + 116, top: pad * 0.8, height: 92, display: "flex", alignItems: "center", fontFamily: look().fonts.head, fontWeight: 800, fontSize: 48, color: tone === "bad" ? S.red : S.green, width: r.w - pad * 2 - 116, whiteSpace: "nowrap" }}>{tx(t)}</div>
    </>
  );
  const tOff = pad * 0.8 + 92 + 34;
  return (
    <>
      {H.el}
      <Card {...A} at={0.04} i={0} tone="bad" dim={gone}>
        {head(labels[0], "bad", 0.06, A)}
        <Label text={p.myth} x={flat ? 0 : pad} y={tOff} w={A.w - (flat ? 0 : pad * 2)} h={A.h - tOff - pad * 0.7} size={B.v ? 74 : 92} lines={6} at={0.08} card valign={B.v ? "top" : "middle"} />
      </Card>
      {gone > 0 || b.k >= turn ? (
        <Card {...C} at={turn} i={1} tone="good">
          {head(labels[1], "good", turn + 0.02, C)}
          <Label text={p.fact} x={flat ? 0 : pad} y={tOff} w={C.w - (flat ? 0 : pad * 2)} h={C.h - tOff - pad * 0.7} size={B.v ? 76 : 92} lines={7} at={turn + 0.03} card valign={B.v ? "top" : "middle"} />
        </Card>
      ) : null}
    </>
  );
};

// ------------------------------------------------------------------ study: the evidence card
const Study: React.FC<SceneProps> = ({ p, title }) => {
  const H = useHead(title, p.kicker, { lines: 2, max: 88 });
  const B = H.box;
  const b = useBeat();
  const { S, skin } = b;
  const top = title ? H.y : B.y;
  const h = B.y + B.h - top;
  const flat = skin.card === "press";
  const pad = flat ? 0 : B.v ? 54 : 66;
  const inner = B.w - pad * 2;
  // the people of the study as dots: as many as fit, in the study's proportions
  const dots = Math.min(p.dots ?? Math.min(p.n ?? 0, 240), 300);
  const split = B.v ? inner : inner * (p.n ? 0.44 : 0.36);
  const facts: [string, string][] = (p.facts ?? []).slice(0, 3);
  const headH = 108;
  const nH = p.n ? 150 : 0;
  const dotRoom = B.v ? h * 0.3 : h - pad * 2 - headH - nH - 40;
  let cols = B.v ? 24 : 18;
  while (cols < 60 && Math.ceil(dots / cols) * (split / cols) > dotRoom) cols++;
  const step = split / cols;
  const rows = Math.ceil(dots / cols);
  const paperH = !p.n && B.v ? h * 0.36 : 0; // a study without a head count shows its paper
  const dotsH = dots ? rows * step + 20 : paperH;
  const rx = B.v ? pad : pad + split + 90;
  const rw = B.v ? inner : inner - split - 90;
  const ry = B.v ? pad + headH + nH + dotsH + 40 : pad + headH + 30;
  const rh = h - ry - pad;
  return (
    <>
      {H.el}
      <Card x={B.x} y={top} w={B.w} h={h} at={0.02}>
        <Badge icon={p.icon ?? "microscope"} x={pad} y={pad * 0.8 + (flat ? 34 : 0)} size={88} at={0.05} card />
        <Label text={p.where ?? ""} x={pad + 112} y={pad * 0.8 + (flat ? 34 : 0) - 4} w={inner - 112} h={52} size={44} lines={1} at={0.06} card weight={800} valign="middle" />
        <Label text={p.year ?? ""} x={pad + 112} y={pad * 0.8 + (flat ? 34 : 0) + 46} w={inner - 112} h={46} size={38} lines={1} at={0.08} card color={S.muted} weight={600} valign="middle" />
        {p.n ? (
          <>
            <Count to={p.n} x={pad} y={pad + headH + (flat ? 34 : 0)} w={split} size={B.v ? 128 : 138} at={0.1} card unit={p.nUnit ?? "kishi"} unitSize={0.4} />
            <svg width={split} height={dotsH} style={{ position: "absolute", left: pad, top: pad + headH + nH + (flat ? 34 : 0), overflow: "visible" }}>
              {Array.from({ length: dots }, (_, i) => {
                const e = clamp((b.k - 0.12 - (i / dots) * 0.16) / 0.03);
                return <circle key={i} cx={(i % cols) * step + step / 2} cy={Math.floor(i / cols) * step + step / 2} r={step * 0.31 * e} fill={S.accent} opacity={0.72} />; // one colour: every dot is a person, none of them a finding
              })}
            </svg>
          </>
        ) : (
          <Art a={p.art ?? { kind: "journal", p: { name: p.where } }} x={pad} y={pad + headH + 10} w={split} h={B.v ? paperH : h - pad * 2 - headH - 10} at={0.08} on="card" />
        )}
        <Label text={p.result} x={rx} y={ry + (flat ? 20 : 0)} w={rw} h={rh - (facts.length ? 210 : 0)} size={B.v ? 64 : 70} lines={7} at={0.36} card weight={800} valign={B.v ? "top" : "middle"} />
        {facts.map(([n, t], i) => {
          const c = cells(rx, rw, facts.length, 36)[i];
          return (
            <React.Fragment key={i}>
              <div style={{ position: "absolute", left: c.x, top: h - pad - 190, width: c.w, height: 2, background: S.line, opacity: b.go(0.5 + i * 0.05) }} />
              <Label text={n} x={c.x} y={h - pad - 176} w={c.w} h={84} size={76} lines={1} at={0.5 + i * 0.05} card color={S.accent} type={numType()} />
              <Label text={t} x={c.x} y={h - pad - 88} w={c.w} h={88} size={40} lines={2} at={0.52 + i * 0.05} card color={S.muted} weight={600} />
            </React.Fragment>
          );
        })}
      </Card>
    </>
  );
};

// ------------------------------------------------------------------ chat: a conversation, message after message
type Msg = { t: string; me?: boolean; time?: string; link?: boolean; bad?: boolean };
const Chat: React.FC<SceneProps> = ({ p, title }) => {
  const B = useBox();
  const b = useBeat();
  const { S, m, frame, fps, dur } = b;
  const tx = useTx();
  const dark = m < 0.5 && look().name !== "notebook"; // its page is light in both ages
  const leftW = 640;
  const fit = useTitle(title, { w: B.v ? B.w : leftW, h: B.v ? 230 : 460, lines: B.v ? 2 : 5, max: B.v ? 88 : 92 });
  const msgs: Msg[] = p.msgs ?? [];
  const n = msgs.length;
  const x = B.v ? B.x : B.x + leftW + 80, w = B.v ? B.w : B.w - leftW - 80;
  const top = B.v ? B.y + (fit ? fit.h + 40 : 0) : B.y + 46; // below the corner logo
  const h = B.y + B.h - top + (B.v ? 0 : 30);
  const barH = 112;
  const maxW = w * 0.8;
  const ty = bodyType(600);
  const room = h - barH - 46;
  const largest = B.v ? 50 : 48, gap = B.v ? 22 : 14, air = B.v ? 56 : 46; // the wide frame is low: messages stand closer
  const set = (max: number) => msgs.map((q) => fitText(tx(q.t), { w: maxW - 84, lines: 5, max, min: 36, type: ty, mark: false }));
  const heights = (f: Fit[]) => f.map((q, i) => q.h + air + (msgs[i].time ? 34 : 0));
  // the whole conversation in view when a slightly smaller letter allows it, else the list scrolls
  const sizes = [largest, largest - 2, largest - 4, largest - 6].map(set);
  const fits = sizes.find((f) => heights(f).reduce((s, q) => s + q + gap, -gap) <= room) ?? sizes[0];
  const H = heights(fits);
  const at = (i: number) => itemAt(i, n, p.at);
  const typing = 0.55; // seconds of "typing…" before a message of the other side
  // the list grows from the top; when it is full it scrolls, and never leaves a sliver of a message under the name bar
  let y = 0;
  const pos = H.map((q) => { const r = y; y += q + gap; return r; });
  const grown = msgs.map((_, i) => OUT(clamp((frame - at(i) * dur) / (0.34 * fps))));
  const rest = pos.map((q, i) => {
    const s = Math.max(0, q + H[i] - room), j = pos.findIndex((r) => r >= s);
    return s > 0 && j > 0 && pos[j] - s < H[j - 1] / 2 ? pos[j] : s;
  });
  const scroll = rest.reduce((s, r, i) => s + (r - (i ? rest[i - 1] : 0)) * grown[i], 0);
  const next = msgs.findIndex((_, i) => frame < at(i) * dur);
  const showTyping = next >= 0 && !msgs[next].me && frame > at(next) * dur - typing * fps;
  const me = dark ? "#2b6ea6" : "#dff3c8", meInk = dark ? "#ffffff" : "#12210c";
  const enter = useEnter();
  return (
    <>
      <Title fit={fit} box={{ x: B.x, y: B.v ? B.y : B.y + (B.h - (fit?.h ?? 0)) / 2, w: B.v ? B.w : leftW }} align={B.v ? undefined : "left"} />
      <div style={{ position: "absolute", left: x, top, width: w, height: h, borderRadius: 44, overflow: "hidden", background: dark ? "rgba(12,20,28,0.62)" : "rgba(255,255,255,0.5)", border: `2px solid ${dark ? "rgba(255,255,255,0.12)" : "rgba(15,40,70,0.12)"}`, ...enter(-1) }}>
        <div style={{ position: "absolute", left: 0, right: 0, top: 0, height: barH, background: dark ? "#223344" : "#ffffff", display: "flex", alignItems: "center", gap: 22, padding: "0 34px" }}>
          <div style={{ width: 72, height: 72, borderRadius: 36, background: p.color ?? "#e08a1e", display: "flex", alignItems: "center", justifyContent: "center" }}><Icon name={p.icon ?? "gift"} size={40} color="#ffffff" /></div>
          <div style={{ fontFamily: look().fonts.head, whiteSpace: "nowrap" }}>
            <div style={{ fontWeight: 800, fontSize: 40, lineHeight: 1.15, color: dark ? "#ffffff" : "#0f1c2a" }}>{tx(p.name ?? "")}</div>
            <div style={{ fontWeight: 600, fontSize: 30, lineHeight: 1.2, color: dark ? "#8fb0cc" : "#5f7486" }}>{tx(showTyping ? "ёзмоқда…" : p.status ?? "")}</div>
          </div>
        </div>
        <div style={{ position: "absolute", left: 34, right: 34, top: barH, bottom: 0, overflow: "hidden" }}>
          <div style={{ position: "absolute", left: 0, right: 0, top: 24 - scroll }}>
            {msgs.map((q, i) => {
              const e = spring({ frame: frame - at(i) * dur, fps, config: { damping: 15, stiffness: 190, mass: 0.6 } });
              if (frame < at(i) * dur) return null;
              const bw = Math.min(maxW, Math.max(fits[i].w + 84, q.time ? 220 : 120));
              return (
                <div key={i} style={{ position: "absolute", top: pos[i], [q.me ? "right" : "left"]: 0, width: bw, height: H[i], borderRadius: 34, [q.me ? "borderBottomRightRadius" : "borderBottomLeftRadius"]: 8, background: q.me ? me : q.bad ? (dark ? "#5a2630" : "#ffe3df") : dark ? "#223344" : "#ffffff", boxShadow: "0 3px 7px rgba(10,30,50,0.16)", transformOrigin: q.me ? "100% 100%" : "0 100%", scale: String(0.7 + 0.3 * e), opacity: clamp(e * 2.4) }}>
                  <Text fit={fits[i]} x={40} y={air / 2 - 2} w={bw - 80} at={-1} align="left" color={q.link ? (dark ? "#7cc4ff" : "#1f6fb5") : q.me ? meInk : dark ? "#ffffff" : "#0f1c2a"} card quiet />
                  {q.time ? <div style={{ position: "absolute", right: 28, bottom: 12, fontFamily: look().fonts.head, fontWeight: 600, fontSize: 26, color: q.me ? (dark ? "#bcd9ee" : "#5a7a48") : dark ? "#8fb0cc" : "#7d8f9e" }}>{q.time}</div> : null}
                </div>
              );
            })}
          </div>
        </div>
        {showTyping ? (
          <div style={{ position: "absolute", left: 34, bottom: 26, width: 132, height: 70, borderRadius: 35, background: dark ? "#223344" : "#ffffff", display: "flex", gap: 12, alignItems: "center", justifyContent: "center", boxShadow: "0 3px 7px rgba(10,30,50,0.16)" }}>
            {[0, 1, 2].map((q) => <div key={q} style={{ width: 15, height: 15, borderRadius: 8, background: S.muted, opacity: 0.45 + 0.55 * (0.5 + 0.5 * Math.sin(frame / 3.4 - q * 1.1)) }} />)}
          </div>
        ) : null}
      </div>
    </>
  );
};

// ------------------------------------------------------------------ quiz: a question, time to think, the answer
const Quiz: React.FC<SceneProps> = ({ p, title }) => {
  const B = useBox();
  const b = useBeat();
  const { S, P, k, dur, fps, frame, skin } = b;
  const opts: string[] = p.options ?? [];
  const n = opts.length;
  const reveal = p.reveal ?? 0.6, start = 0.2;
  const colW = B.v ? B.w : 820;
  const kh = p.kicker ? KICKER_H : 0;
  const fit = useTitle(title, { w: colW, h: B.v ? 330 : 430, lines: B.v ? 3 : 4, max: B.v ? 100 : 108 });
  const ring = B.v ? 150 : 190;
  const top = B.v ? B.y + kh + (fit?.h ?? 0) + 40 : B.y;
  const factH = p.fact ? (B.v ? 190 : 0) : 0;
  const ox = B.v ? B.x : B.x + colW + 90, ow = B.v ? B.w : B.w - colW - 90;
  const oh = (B.v ? B.y + B.h - top - factH : B.h) - 0;
  const gap = 28;
  const rowH = Math.min(B.v ? 170 : 200, (oh - gap * (n - 1)) / n);
  const oy = B.v ? top : B.y + (B.h - rowH * n - gap * (n - 1)) / 2;
  const open = b.go(reveal, 0.4);
  const tk = clamp((k - start) / (reveal - start));
  const secs = Math.ceil(((1 - tk) * (reveal - start) * dur) / fps);
  const yT = B.v ? B.y : B.y + (B.h - kh - (fit?.h ?? 0) - ring - 50) / 2;
  const R = ring / 2 - 12, C = 2 * Math.PI * R;
  const rx = B.v ? B.x + B.w - ring : B.x, ry = B.v ? B.y + B.h - ring + 10 : yT + kh + (fit?.h ?? 0) + 50;
  return (
    <>
      <Kicker text={p.kicker} x={B.x} y={yT} w={colW} align={B.v ? undefined : "left"} />
      <Title fit={fit} box={{ x: B.x, y: yT + kh, w: colW }} align={B.v ? undefined : "left"} at={0.01} />
      {opts.map((o, i) => {
        const good = i === p.right;
        const y = oy + i * (rowH + gap);
        const at = 0.07 + i * 0.035;
        const c = good && open > 0 ? "good" : "plain";
        const pulse = good && k > reveal ? 1 + 0.03 * Math.sin(Math.min(1, (frame - reveal * dur) / (0.4 * fps)) * Math.PI) : 1;
        return (
          <Card key={i} x={ox} y={y} w={ow} h={rowH} at={at} i={i} tone={c} dim={good ? 0 : open} style={{ scale: String(pulse) }}>
            <div style={{ position: "absolute", left: skin.card === "press" ? 0 : 36, top: rowH / 2 - 42, width: 84, height: 84, borderRadius: skin.badge === "square" ? 14 : 42, background: good && open > 0 ? S.green : S.accent, display: "flex", alignItems: "center", justifyContent: "center", fontFamily: numType().font, fontWeight: 800, fontSize: 48, color: "#ffffff" }}>
              {good && open > 0 ? <Icon name="check" size={56} color="#ffffff" stroke={3.4} /> : "ABCD"[i]}
            </div>
            <Label text={o} x={skin.card === "press" ? 116 : 152} y={0} w={ow - 190} h={rowH} size={B.v ? 66 : 68} lines={2} at={at + 0.02} card valign="middle" weight={800} />
          </Card>
        );
      })}
      {/* the time to think runs out, then the ring gives way to the fact */}
      <div style={{ position: "absolute", left: rx, top: ry, width: ring, height: ring, opacity: (1 - open) * b.go(0.14, 0.4) }}>
        <svg width={ring} height={ring}>
          <circle cx={ring / 2} cy={ring / 2} r={R} fill="none" stroke={P.faint} strokeWidth={16} />
          <circle cx={ring / 2} cy={ring / 2} r={R} fill="none" stroke={P.accent} strokeWidth={16} strokeLinecap="round" strokeDasharray={`${C * (1 - tk)} ${C}`} transform={`rotate(-90 ${ring / 2} ${ring / 2})`} />
        </svg>
        <div style={{ position: "absolute", inset: 0, display: "flex", alignItems: "center", justifyContent: "center", fontFamily: numType().font, fontWeight: numType().weight, fontSize: ring * 0.42, color: P.ink }}>{Math.max(1, secs)}</div>
      </div>
      {p.fact && k >= reveal ? <Label text={p.fact} x={B.x} y={B.v ? B.y + B.h - factH + 26 : ry - 6} w={B.v ? B.w : colW} h={B.v ? factH - 26 : ring + 60} size={B.v ? 52 : 56} lines={4} at={reveal + 0.05} align={B.v ? skin.align : "left"} color={P.ink} weight={700} /> : null}
    </>
  );
};

// ------------------------------------------------------------------ recap: what to remember
const Recap: React.FC<SceneProps> = ({ p, title }) => {
  const H = useHead(title, p.kicker, { lines: 2, max: 100 });
  const B = H.box;
  const b = useBeat();
  const { skin } = b;
  const items: any[] = p.items ?? [];
  const n = items.length;
  const top = H.y;
  const h = B.y + B.h - top;
  const loose = skin.card === "tape" || skin.card === "sheet"; // tape and the lower sheet reach over the edge
  const gap = loose ? 46 : B.v ? 30 : 28;
  const two = !B.v && n > 3;
  const rows = two ? Math.ceil(n / 2) : n;
  const rh = Math.min(B.v ? 230 : 200, (h - gap * (rows - 1)) / rows);
  const cw = two ? (B.w - 40) / 2 : B.w;
  const flat = skin.card === "press";
  const y0 = top + (h - rh * rows - gap * (rows - 1)) * (B.v ? 0.3 : 0.4);
  return (
    <>
      {H.el}
      {items.map((it, i) => {
        const at = itemAt(i, n, p.at);
        const t = typeof it === "string" ? it : it.t;
        const icon = typeof it === "string" ? "check" : it.icon ?? "check";
        const x = B.x + (two ? (i % 2) * (cw + 40) : 0), y = y0 + (two ? Math.floor(i / 2) : i) * (rh + gap);
        return (
          <Card key={i} x={x} y={y} w={cw} h={rh} at={at} i={i}>
            <Badge icon={icon} x={flat ? 0 : 40} y={rh / 2 - 50} size={100} at={at + 0.02} tone={it.tone ?? (icon === "check" ? "good" : icon === "cross" ? "bad" : "accent")} card />
            <Label text={t} x={flat ? 130 : 176} y={0} w={cw - (flat ? 130 : 220)} h={rh} size={B.v ? 56 : 58} lines={3} at={at + 0.01} card valign="middle" weight={700} />
          </Card>
        );
      })}
    </>
  );
};

// ------------------------------------------------------------------ outro: the last thought, and a question back to the viewer
const Outro: React.FC<SceneProps> = ({ p, title }) => {
  const B = useBox();
  const b = useBeat();
  const { skin, frame } = b;
  const w = B.v ? B.w : 1460;
  const x = (B.W - w) / 2;
  const fit = useTitle(title, { w, h: B.v ? 560 : 430, lines: B.v ? 5 : 3, max: B.v ? 124 : 138 });
  const ask = p.ask ? (B.v ? 220 : 170) : 0;
  const icon = p.icon ? 170 : 0;
  const total = (icon ? icon + 44 : 0) + (fit?.h ?? 0) + (ask ? ask + 64 : 0);
  const y = B.y + (B.h - total) / 2;
  const ay = y + (icon ? icon + 44 : 0) + (fit?.h ?? 0) + 64;
  const rise = useRise();
  const cw = Math.min(w, 1180);
  const cx = skin.align === "center" ? (B.W - cw) / 2 : x;
  const nod = 1 + 0.012 * Math.sin(frame / 14);
  return (
    <>
      {icon ? <Badge icon={p.icon} x={skin.align === "center" ? (B.W - icon) / 2 : x} y={y} size={icon} at={0} tone={p.tone} /> : null}
      <Title fit={fit} box={{ x, y: y + (icon ? icon + 44 : 0), w }} at={0.02} />
      {p.ask ? (
        <div style={{ position: "absolute", inset: 0, ...rise(0.3) }}>
          <div style={{ position: "absolute", inset: 0, scale: String(nod), transformOrigin: `${cx + cw / 2}px ${ay + ask / 2}px` }}>
            <Card x={cx} y={ay} w={cw} h={ask} at={0.3} tone="accent">
              <Badge icon="message" x={skin.card === "press" ? 0 : 40} y={ask / 2 - 48} size={96} at={0.34} card />
              <Label text={p.ask} x={skin.card === "press" ? 124 : 168} y={0} w={cw - (skin.card === "press" ? 124 : 210)} h={ask} size={56} lines={2} at={0.34} card valign="middle" weight={800} />
            </Card>
          </div>
        </div>
      ) : null}
    </>
  );
};

export const TALK_OBJECTS: Record<string, SceneDef> = {
  open: { C: Open, cues: () => [{ at: 0, after: 0.12, s: "hi", v: 0.5 }] },
  part: { C: Part, cues: () => [{ at: 0.02, after: 0.1, s: "land", v: 0.6 }] },
  big: { C: Big, cues: (p) => [{ at: 0.1, s: "count" }, { at: 0.1, after: p.sec ?? 1.2, s: "num" }] },
  say: { C: Say, cues: () => [{ at: 0.02, s: "hi" }] },
  myth: { C: Myth, cues: (p) => [{ at: 0.06, s: "bad" }, { at: p.turn ?? 0.42, after: 0.06, s: "good" }] },
  study: { C: Study, cues: () => [{ at: 0.02, s: "paper" }, { at: 0.36, s: "hi" }] },
  chat: { C: Chat, cues: (p) => (p.msgs ?? []).map((_: Msg, i: number) => ({ at: itemAt(i, p.msgs.length, p.at), s: "msg" as const })) },
  quiz: { C: Quiz, cues: (p) => [{ at: 0.07, s: "row" }, { at: p.reveal ?? 0.6, s: "result" }] },
  recap: { C: Recap, cues: (p) => (p.items ?? []).map((_: unknown, i: number) => ({ at: itemAt(i, p.items.length, p.at), s: "tap" as const, v: 0.5 })) },
  outro: { C: Outro, cues: (p) => [{ at: 0.02, after: 0.1, s: "sparkle" }, ...(p.ask ? [{ at: 0.34, s: "msg" as const, v: 0.4 }] : [])] },
};
