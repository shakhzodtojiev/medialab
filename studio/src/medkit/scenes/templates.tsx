/**
 * MedKit scene templates. One template per Python `scene_type`, same visual schema as the
 * storyboard JSON (badge, heading, bullets/items/nodes/milestones/bars, art ...), so a storyboard
 * renders in either engine. Item reveal times come from the narration (`at` = scene progress).
 */
import React from "react";
import { interpolate } from "remotion";
import { HeroArt } from "../art/heroes";
import { FONT_HEAD, T, tint } from "../theme";
import { Card, Desc, FocusTitle, Header, Pictogram, Tag, Title, headerBottom, useFocus, useReveal, useScene } from "../ui/kit";
import { clamp, easeOutBack, easeOutCubic, pulse, sub } from "../util";
import { LottieAsset } from "../../shared/FxKit";

type V = Record<string, any>;
const W = 1920;
const BOTTOM = 1028;
const X0 = 96;
const X1 = W - 96;

const itemAt = (item: V, fallback: number) => (item && item.at != null ? clamp(Number(item.at)) : fallback);
const SceneHeader: React.FC<{ v: V }> = ({ v }) => (
  <Header badge={v.badge} heading={v.heading} subheading={v.subheading} emphasis={v.emphasis} lottie={v.lottie} />
);

// ───────────────────────────────── illustrated ─────────────────────────────────
export const IllustratedScene: React.FC<{ v: V; id: string }> = ({ v, id }) => {
  const { progress } = useScene();
  const top = headerBottom(v) + 6;
  const bullets: V[] = v.bullets ?? [];
  const n = bullets.length;
  const artX2 = n ? 958 : X1;
  const artIn = easeOutCubic(sub(progress, 0, 0.1));
  const artSize = Math.min(artX2 - X0, BOTTOM - top) - 44;
  const ats = bullets.map((b, i) => itemAt(b, 0.12 + i * (0.6 / Math.max(1, n))));
  const gap = 22;
  const rowH = n ? Math.min(220, (BOTTOM - top - gap * (n - 1)) / n) : 0;
  const y0 = top + (BOTTOM - top - (rowH * n + gap * (n - 1))) / 2;
  return (
    <>
      <SceneHeader v={v} />
      <Card style={{ left: X0, top, width: artX2 - X0, height: BOTTOM - top, opacity: artIn, translate: `0px ${(1 - artIn) * 30}px` }}>
        <div style={{ position: "absolute", left: (artX2 - X0 - artSize) / 2, top: (BOTTOM - top - artSize) / 2, width: artSize, height: artSize }}>
          {v.art ? <HeroArt params={v.art} uid={id} /> : null}
        </div>
      </Card>
      {bullets.map((b, i) => (
        <BulletRow key={i} b={b} i={i} ats={ats} x={1010} y={y0 + i * (rowH + gap)} w={X1 - 1010} h={rowH} />
      ))}
    </>
  );
};

const BulletRow: React.FC<{ b: V; i: number; ats: number[]; x: number; y: number; w: number; h: number }> = ({ b, i, ats, x, y, w, h }) => {
  const at = ats[i];
  const { a, content } = useReveal(at);
  const { focus, dim } = useFocus(i, ats);
  if (a <= 0.01) return null;
  const icon = h * 0.74;
  return (
    <Card accent={b.accent} focus={focus} style={{ left: x + (1 - a) * 40, top: y, width: w, height: h, opacity: a * dim }}>
      <div style={{ display: "flex", alignItems: "center", height: "100%", padding: "0 26px 0 18px", gap: 26 }}>
        <Pictogram icon={b.icon} accent={b.accent} label={b.icon_label} size={icon} at={at} />
        <div style={{ flex: 1, opacity: content, translate: `${(1 - content) * 12}px 0px` }}>
          <FocusTitle size={34} focus={focus} accent={b.accent}>{b.title}</FocusTitle>
          {b.desc ? <Desc style={{ marginTop: 8 }}>{b.desc}</Desc> : null}
        </div>
      </div>
    </Card>
  );
};

// ───────────────────────────────── grid ─────────────────────────────────
export const GridScene: React.FC<{ v: V }> = ({ v }) => {
  const items: V[] = v.items ?? [];
  const n = items.length;
  const cols = n === 3 ? 3 : n <= 2 ? Math.max(1, n) : 2;
  const rows = Math.ceil(n / cols);
  const top = headerBottom(v) + 10;
  const gap = 30;
  const cardW = (X1 - X0 - gap * (cols - 1)) / cols;
  const cardH = Math.min(cols === 3 ? 560 : 350, (BOTTOM - top - gap * (rows - 1)) / rows);
  const blockH = rows * cardH + (rows - 1) * gap;
  const y0 = top + (BOTTOM - top - blockH) / 2;
  const ats = items.map((it, i) => itemAt(it, 0.1 + i * 0.12));
  return (
    <>
      <SceneHeader v={v} />
      {items.map((it, i) => (
        <GridCard key={i} it={it} i={i} ats={ats} x={X0 + (i % cols) * (cardW + gap)} y={y0 + Math.floor(i / cols) * (cardH + gap)} w={cardW} h={cardH} vertical={cols === 3} />
      ))}
    </>
  );
};

const GridCard: React.FC<{ it: V; i: number; ats: number[]; x: number; y: number; w: number; h: number; vertical: boolean }> = ({ it, i, ats, x, y, w, h, vertical }) => {
  const at = ats[i];
  const { a, content } = useReveal(at);
  const { focus, dim } = useFocus(i, ats);
  if (a <= 0.01) return null;
  const icon = vertical ? Math.min(220, h * 0.42) : h * 0.66;
  return (
    <Card accent={it.accent} focus={focus} style={{ left: x, top: y + (1 - a) * 40, width: w, height: h, opacity: a * dim }}>
      <div style={{ position: "absolute", left: 0, top: 0, bottom: 0, width: 10, background: it.accent }} />
      <div style={{ display: "flex", flexDirection: vertical ? "column" : "row", alignItems: vertical ? "flex-start" : "center", height: "100%", padding: "28px 30px 28px 40px", gap: 20 }}>
        <div style={{ flex: 1, order: vertical ? 2 : 1, opacity: content, translate: `0px ${(1 - content) * 10}px` }}>
          {it.tag ? <Tag text={it.tag} accent={it.accent} /> : null}
          <FocusTitle size={36} focus={focus} accent={it.accent} style={{ marginTop: 16 }}>{it.title}</FocusTitle>
          {it.desc ? <Desc size={24} style={{ marginTop: 10 }}>{it.desc}</Desc> : null}
        </div>
        <div style={{ order: vertical ? 1 : 2 }}>
          <Pictogram icon={it.icon} accent={it.accent} label={it.icon_label} size={icon} at={at} />
        </div>
      </div>
    </Card>
  );
};

// ───────────────────────────────── flowchart ─────────────────────────────────
export const FlowchartScene: React.FC<{ v: V }> = ({ v }) => {
  const { progress } = useScene();
  const nodes: V[] = v.nodes ?? [];
  const n = Math.max(1, nodes.length);
  const top = headerBottom(v) + 10;
  const gap = 64;
  const w = (X1 - X0 - gap * (n - 1)) / n;
  const h = Math.min(520, BOTTOM - top - 40);
  const y = top + (BOTTOM - top - h) / 2;
  const ats = nodes.map((nd, i) => itemAt(nd, 0.1 + i * 0.16));
  return (
    <>
      <SceneHeader v={v} />
      {nodes.slice(1).map((_, i) => {
        const k = easeOutCubic(sub(progress, ats[i + 1] - 0.03, ats[i + 1] + 0.01));
        const xa = X0 + (i + 1) * w + i * gap + 8;
        const len = (gap - 16) * k;
        return k > 0 ? (
          <svg key={i} style={{ position: "absolute", left: xa, top: y + h / 2 - 14, width: gap, height: 28, overflow: "visible" }}>
            <line x1={0} y1={14} x2={len} y2={14} stroke={T.primary} strokeWidth={4} strokeDasharray="10 7" strokeLinecap="round" />
            {k > 0.9 ? <polygon points={`${gap - 16},14 ${gap - 28},6 ${gap - 28},22`} fill={T.primary} /> : null}
          </svg>
        ) : null;
      })}
      {nodes.map((nd, i) => (
        <FlowNode key={i} nd={nd} i={i} ats={ats} x={X0 + i * (w + gap)} y={y} w={w} h={h} />
      ))}
    </>
  );
};

const FlowNode: React.FC<{ nd: V; i: number; ats: number[]; x: number; y: number; w: number; h: number }> = ({ nd, i, ats, x, y, w, h }) => {
  const at = ats[i];
  const { a, pop, content } = useReveal(at);
  const { focus, dim } = useFocus(i, ats);
  if (a <= 0.01) return null;
  return (
    <Card accent={nd.accent} focus={focus} style={{ left: x, top: y + (1 - a) * 40, width: w, height: h, opacity: a * dim }}>
      <div style={{ display: "flex", flexDirection: "column", alignItems: "center", padding: "30px 22px", height: "100%", textAlign: "center" }}>
        <div style={{ width: 52, height: 52, borderRadius: 26, background: nd.accent, color: "#fff", fontFamily: FONT_HEAD, fontWeight: 900, fontSize: 24, display: "flex", alignItems: "center", justifyContent: "center", scale: String(pop) }}>
          {String(i + 1).padStart(2, "0")}
        </div>
        <Pictogram icon={nd.icon} accent={nd.accent} label={nd.icon_label} size={Math.min(190, w * 0.62)} at={at} style={{ marginTop: 22 }} />
        <div style={{ opacity: content, translate: `0px ${(1 - content) * 10}px` }}>
          <FocusTitle size={34} focus={focus} accent={nd.accent} style={{ marginTop: 22 }}>{nd.title}</FocusTitle>
          {nd.desc ? <Desc size={23} style={{ marginTop: 10 }}>{nd.desc}</Desc> : null}
        </div>
      </div>
    </Card>
  );
};

// ───────────────────────────────── comparison ─────────────────────────────────
export const ComparisonScene: React.FC<{ v: V; id: string }> = ({ v, id }) => {
  const { progress, ts } = useScene();
  const top = headerBottom(v) + 6;
  const midW = 120;
  const pw = (X1 - X0 - midW) / 2;
  const vs = easeOutBack(sub(progress, 0.06, 0.16));
  return (
    <>
      <SceneHeader v={v} />
      <ComparePanel side={v.left ?? {}} x={X0} y={top} w={pw} h={BOTTOM - top} at={0} uid={`${id}-l`} fallback={T.danger} />
      <ComparePanel side={v.right ?? {}} x={X0 + pw + midW} y={top} w={pw} h={BOTTOM - top} at={0.04} uid={`${id}-r`} fallback={T.success} />
      <div
        style={{
          position: "absolute", left: X0 + pw + midW / 2 - 46, top: (top + BOTTOM) / 2 - 46, width: 92, height: 92, borderRadius: 46,
          background: T.ink, color: "#fff", fontFamily: FONT_HEAD, fontWeight: 900, fontSize: 34, display: "flex", alignItems: "center", justifyContent: "center",
          scale: String(vs * (1 + 0.04 * pulse(ts, 0.8))), boxShadow: T.shadow,
        }}
      >
        VS
      </div>
    </>
  );
};

const ComparePanel: React.FC<{ side: V; x: number; y: number; w: number; h: number; at: number; uid: string; fallback: string }> = ({ side, x, y, w, h, at, uid, fallback }) => {
  const { a } = useReveal(at, 0.6);
  const facts: V[] = side.facts ?? [];
  const accent = facts[0]?.accent ?? fallback;
  const art = Math.min(w * 0.62, h - 300);
  return (
    <Card accent={accent} active style={{ left: x, top: y + (1 - a) * 30, width: w, height: h, opacity: a, background: tint(accent, 0.955) }}>
      <div style={{ display: "flex", flexDirection: "column", alignItems: "center", paddingTop: 24, height: "100%" }}>
        {side.tag ? <Tag text={side.tag} accent={accent} /> : null}
        <Title size={36} style={{ marginTop: 14 }}>{side.title}</Title>
        <div style={{ width: art, height: art, marginTop: 10 }}>{side.art ? <HeroArt params={side.art} uid={uid} /> : null}</div>
        <div style={{ display: "flex", gap: 22, justifyContent: "center", marginTop: "auto", marginBottom: 24, width: "100%", padding: "0 20px" }}>
          {facts.map((f, i) => (
            <Fact key={i} f={f} at={itemAt(f, 0.2 + i * 0.15)} n={facts.length} w={w} />
          ))}
        </div>
      </div>
    </Card>
  );
};

const Fact: React.FC<{ f: V; at: number; n: number; w: number }> = ({ f, at, n, w }) => {
  const { a } = useReveal(at);
  return (
    <div style={{ display: "flex", flexDirection: "column", alignItems: "center", width: (w - 80) / n, opacity: a, translate: `0px ${(1 - a) * 20}px` }}>
      <Pictogram icon={f.icon} accent={f.accent} label={f.icon_label} size={92} at={at} />
      <div style={{ marginTop: 8, fontFamily: FONT_HEAD, fontWeight: 800, fontSize: 24, color: f.accent, textAlign: "center", lineHeight: 1.15 }}>{f.text}</div>
    </div>
  );
};

// ───────────────────────────────── timeline ─────────────────────────────────
export const TimelineScene: React.FC<{ v: V }> = ({ v }) => {
  const { progress } = useScene();
  const ms: V[] = v.milestones ?? [];
  const n = Math.max(1, ms.length);
  const top = headerBottom(v);
  const lineY = (top + BOTTOM) / 2 + 10;
  const xs = ms.map((_, i) => X0 + 130 + (i * (X1 - X0 - 260)) / Math.max(1, n - 1));
  const ats = ms.map((m, i) => itemAt(m, 0.1 + i * 0.15));
  const lastAt = ats[ats.length - 1] ?? 0.8;
  const draw = easeOutCubic(sub(progress, 0.02, lastAt + 0.05));
  return (
    <>
      <SceneHeader v={v} />
      <div style={{ position: "absolute", left: X0 + 40, top: lineY - 4, width: X1 - X0 - 80, height: 8, borderRadius: 4, background: tint(T.primary, 0.8) }} />
      <div style={{ position: "absolute", left: X0 + 40, top: lineY - 4, width: (X1 - X0 - 80) * draw, height: 8, borderRadius: 4, background: T.primary }} />
      {ms.map((m, i) => (
        <Milestone key={i} m={m} i={i} ats={ats} x={xs[i]} lineY={lineY} up={i % 2 === 0} />
      ))}
    </>
  );
};

const Milestone: React.FC<{ m: V; i: number; ats: number[]; x: number; lineY: number; up: boolean }> = ({ m, i, ats, x, lineY, up }) => {
  const at = ats[i];
  const { a, pop } = useReveal(at);
  const { focus, dim } = useFocus(i, ats);
  if (a <= 0.01) return null;
  const cw = 330;
  const ch = 190;
  const cardY = up ? lineY - 48 - ch : lineY + 48;
  const iconY = up ? lineY + 40 : lineY - 40 - 150;
  return (
    <>
      <div style={{ position: "absolute", left: x - 14, top: lineY - 14, width: 28, height: 28, borderRadius: 14, background: "#fff", border: `6px solid ${m.accent}`, scale: String(pop) }} />
      <div style={{ position: "absolute", left: x - 1.5, top: up ? lineY - 48 : lineY + 14, width: 3, height: 34 * a, background: m.accent }} />
      <Card accent={m.accent} focus={focus} style={{ left: x - cw / 2, top: cardY + (up ? -1 : 1) * (1 - a) * 30, width: cw, height: ch, opacity: a * dim }}>
        <div style={{ padding: "20px 22px", textAlign: "center" }}>
          <div style={{ fontFamily: FONT_HEAD, fontWeight: 900, fontSize: 26, letterSpacing: 1.5, color: m.accent }}>{m.year}</div>
          <FocusTitle size={32} focus={focus} accent={m.accent} style={{ marginTop: 8 }}>{m.title}</FocusTitle>
          {m.desc ? <Desc size={22} style={{ marginTop: 6 }}>{m.desc}</Desc> : null}
        </div>
      </Card>
      <div style={{ position: "absolute", left: x - 75, top: iconY }}>
        <Pictogram icon={m.icon} accent={m.accent} label={m.icon_label} size={150} at={at} />
      </div>
    </>
  );
};

// ───────────────────────────────── stat_chart ─────────────────────────────────
export const StatChartScene: React.FC<{ v: V }> = ({ v }) => {
  const { progress } = useScene();
  const bars: V[] = v.bars ?? [];
  const n = Math.max(1, bars.length);
  const top = headerBottom(v) + 6;
  const cardIn = easeOutCubic(sub(progress, 0, 0.08));
  const pad = 40;
  const rowH = (BOTTOM - top - pad * 2) / n;
  const ats = bars.map((b, i) => itemAt(b, 0.1 + i * 0.18));
  return (
    <>
      <SceneHeader v={v} />
      <Card style={{ left: X0, top, width: X1 - X0, height: BOTTOM - top, opacity: cardIn }}>
        {bars.map((b, i) => (
          <BarRow key={i} b={b} i={i} ats={ats} y={pad + i * rowH} h={rowH} w={X1 - X0} />
        ))}
      </Card>
    </>
  );
};

const BarRow: React.FC<{ b: V; i: number; ats: number[]; y: number; h: number; w: number }> = ({ b, i, ats, y, h, w }) => {
  const at = ats[i];
  const { frame, fps, durFrames, ts } = useScene();
  const { a } = useReveal(at);
  const { focus, dim } = useFocus(i, ats);
  if (a <= 0.01) return null;
  // value grows over 1.2 s with the signature curve; the ring and the bar share it
  const grow = easeOutCubic(clamp((frame - at * durFrames - 0.15 * fps) / (1.2 * fps)));
  const frac = clamp(Number(b.value) / Number(b.max || 100));
  const icon = Math.min(118, h * 0.66);
  const ringR = icon / 2 + 12;
  const box = ringR * 2 + 12;
  const trackX = 50 + box + 34;
  const trackW = w - trackX - 60;
  const shown = Math.round(Number(b.value) * grow);
  const landed = clamp((grow - 0.97) / 0.03);
  const numPop = 1 + 0.12 * landed * Math.max(0, 1 - (frame - at * durFrames - 1.35 * fps) / (0.4 * fps));
  return (
    <div style={{ position: "absolute", left: 0, top: y, width: w, height: h, opacity: a * dim, background: focus > 0.01 ? tint(b.accent, 1 - 0.05 * focus) : "transparent" }}>
      <svg width={box} height={box} style={{ position: "absolute", left: 50, top: (h - box) / 2, overflow: "visible" }}>
        <circle cx={box / 2} cy={box / 2} r={ringR} fill="none" stroke="rgba(148,163,184,0.25)" strokeWidth={8} />
        <circle
          cx={box / 2} cy={box / 2} r={ringR} fill="none" stroke={b.accent} strokeWidth={8} strokeLinecap="round"
          pathLength={1} strokeDasharray={1} strokeDashoffset={1 - frac * grow} transform={`rotate(-90 ${box / 2} ${box / 2})`}
        />
      </svg>
      <div style={{ position: "absolute", left: 50 + (box - icon) / 2, top: (h - icon) / 2 }}>
        <Pictogram icon={b.icon} accent={b.accent} label={b.icon_label} size={icon} at={at} />
      </div>
      <div style={{ position: "absolute", left: trackX, top: h / 2 - 58, width: trackW, display: "flex", justifyContent: "space-between", alignItems: "baseline" }}>
        <FocusTitle size={30} focus={focus} accent={b.accent}>{b.label}</FocusTitle>
        <div style={{ fontFamily: FONT_HEAD, fontWeight: 900, fontSize: 52, color: b.accent, scale: String(numPop), transformOrigin: "right center" }}>
          {shown}
          {b.suffix ?? ""}
        </div>
      </div>
      <div style={{ position: "absolute", left: trackX, top: h / 2 + 8, width: trackW, height: 26, borderRadius: 13, background: "rgba(148,163,184,0.28)" }} />
      <div style={{ position: "absolute", left: trackX, top: h / 2 + 8, width: Math.max(26, trackW * frac * grow), height: 26, borderRadius: 13, background: b.accent, boxShadow: `0 0 ${14 + 10 * pulse(ts, 0.5, at * 7)}px ${tint(b.accent, 0.5)}`, overflow: "hidden" }}>
        {/* ambient layer: idle shine sweep keeps a long, static stat scene alive while the narrator talks */}
        <div style={{ position: "absolute", top: 0, bottom: 0, width: 140, left: `${((ts * 0.35 + at) % 1.4) * 100 - 20}%`, background: "linear-gradient(90deg, rgba(255,255,255,0) 0%, rgba(255,255,255,0.45) 50%, rgba(255,255,255,0) 100%)" }} />
      </div>
    </div>
  );
};

// ───────────────────────────────── outro ─────────────────────────────────
export const OutroScene: React.FC<{ v: V }> = ({ v }) => {
  const { progress, frame } = useScene();
  const cardIn = easeOutBack(sub(progress, 0, 0.1));
  const titleIn = easeOutCubic(sub(progress, 0.05, 0.16));
  const subIn = easeOutCubic(sub(progress, 0.12, 0.24));
  const tk: string[] = v.takeaways ?? [];
  const icons: string[] = v.takeaway_icons ?? [];
  const accents: string[] = v.takeaway_accents ?? [];
  const cw = 1440;
  const ch = 800;
  return (
    <Card active accent={T.gold} style={{ left: (W - cw) / 2, top: (1080 - ch) / 2, width: cw, height: ch, scale: String(0.9 + 0.1 * cardIn), opacity: clamp(cardIn * 1.4) }}>
      <div style={{ display: "flex", flexDirection: "column", alignItems: "center", padding: "34px 70px", height: "100%", textAlign: "center" }}>
        <div style={{ width: 120, height: 120 }}>
          <LottieAsset file="medkit_check.json" loop={false} />
        </div>
        {v.badge ? <Tag text={v.badge} accent={T.gold} style={{ marginTop: 4 }} /> : null}
        <div style={{ marginTop: 18, fontFamily: FONT_HEAD, fontWeight: 900, fontSize: 76, color: T.ink, opacity: titleIn, translate: `0px ${(1 - titleIn) * 24}px`, letterSpacing: 1 }}>{v.title}</div>
        <Desc size={28} style={{ marginTop: 16, opacity: subIn, maxWidth: 1180 }}>{v.subtitle}</Desc>
        <div style={{ display: "flex", gap: 60, marginTop: "auto", marginBottom: 20 }}>
          {tk.map((t, i) => {
            const at = 0.25 + i * 0.1;
            const a = easeOutCubic(sub(progress, at, at + 0.08));
            return (
              <div key={i} style={{ display: "flex", flexDirection: "column", alignItems: "center", width: 340, opacity: a, translate: `0px ${(1 - a) * 30}px` }}>
                <Pictogram icon={icons[i]} accent={accents[i]} size={170} at={at} />
                <Tag text={t} accent={accents[i] ?? T.primary} style={{ marginTop: 14, fontSize: 19, letterSpacing: 0.5, textTransform: "none" }} />
              </div>
            );
          })}
        </div>
        <div style={{ position: "absolute", left: 0, bottom: 0, height: 8, width: `${interpolate(frame, [0, 60], [0, 100], { extrapolateRight: "clamp" })}%`, background: T.gold }} />
      </div>
    </Card>
  );
};

export const TEMPLATES: Record<string, React.FC<{ v: V; id: string }>> = {
  illustrated: IllustratedScene,
  grid: GridScene,
  flowchart: FlowchartScene,
  comparison: ComparisonScene,
  timeline: TimelineScene,
  stat_chart: StatChartScene,
  outro: OutroScene,
};
