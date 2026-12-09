/** Easing helpers mirroring src/animation/primitives.py so timing feels identical in both renderers. */
export const clamp = (x: number, lo = 0, hi = 1) => Math.max(lo, Math.min(hi, x));
export const sub = (p: number, a: number, b: number) => (b <= a ? (p >= b ? 1 : 0) : clamp((p - a) / (b - a)));
export const easeOutCubic = (t: number) => 1 - Math.pow(1 - clamp(t), 3);
export const easeInOutCubic = (t: number) => {
  const x = clamp(t);
  return x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2;
};
export const easeOutBack = (t: number) => {
  const x = clamp(t);
  const c1 = 1.70158;
  const c3 = c1 + 1;
  return 1 + c3 * Math.pow(x - 1, 3) + c1 * Math.pow(x - 1, 2);
};
export const pulse = (ts: number, speed = 1, phase = 0) => 0.5 + 0.5 * Math.sin(ts * speed * 2 * Math.PI + phase);

type Pt = [number, number];
export const toPath = (pts: Pt[], close = true) =>
  pts.map((p, i) => `${i ? "L" : "M"}${p[0].toFixed(2)} ${p[1].toFixed(2)}`).join(" ") + (close ? " Z" : "");

export function blob(cx: number, cy: number, rx: number, ry: number, wobble = 0, phase = 0, n = 56): Pt[] {
  const out: Pt[] = [];
  for (let i = 0; i < n; i++) {
    const a = (2 * Math.PI * i) / n;
    const r = 1 + wobble * Math.sin(3 * a + phase) + 0.5 * wobble * Math.sin(5 * a - phase * 1.3);
    out.push([cx + rx * r * Math.cos(a), cy + ry * r * Math.sin(a)]);
  }
  return out;
}

export function bladderShape(cx: number, cy: number, rx: number, ry: number, neckW = 7): Pt[] {
  const pts: Pt[] = [];
  const n = 64;
  for (let i = 0; i <= n; i++) {
    const a = -Math.PI / 2 + (2 * Math.PI * i) / n;
    const x = Math.cos(a);
    const y = Math.sin(a);
    const yy = y * (y < 0 ? 0.92 : 1);
    let px = cx + rx * x;
    let py = cy + ry * yy;
    if (y > 0.72) {
      const pull = (y - 0.72) / 0.28;
      px = Math.abs(x) > 1e-6 ? cx + (px - cx) * (1 - pull) + Math.sign(x) * (neckW / 2) * pull : cx;
      py = py + pull * ry * 0.12;
    }
    pts.push([px, py]);
  }
  return pts;
}

export function checkPath(cx: number, cy: number, s: number, t: number): Pt[] {
  const a: Pt = [cx - s, cy];
  const b: Pt = [cx - s * 0.3, cy + s * 0.7];
  const c: Pt = [cx + s * 1.1, cy - s * 0.8];
  const k = clamp(t);
  if (k < 0.4) {
    const q = k / 0.4;
    return [a, [a[0] + (b[0] - a[0]) * q, a[1] + (b[1] - a[1]) * q]];
  }
  const q = (k - 0.4) / 0.6;
  return [a, b, [b[0] + (c[0] - b[0]) * q, b[1] + (c[1] - b[1]) * q]];
}

export function dropShape(cx: number, cy: number, r: number, n = 28): Pt[] {
  const pts: Pt[] = [];
  for (let i = 0; i <= n; i++) {
    const a = Math.PI * (i / n);
    pts.push([cx - r * Math.cos(a), cy + r * Math.sin(a)]);
  }
  pts.push([cx + r * 0.62, cy - r * 0.55], [cx, cy - r * 1.9], [cx - r * 0.62, cy - r * 0.55]);
  return pts;
}
