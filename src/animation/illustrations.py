"""
Animated vector illustrations for medical / health explainer scenes.

Two families, both drawn procedurally with PIL (no stock images, no licensing issues):

* ICONS  (`render_icon`)  - small animated pictograms for cards, bullets and timelines
  (weak stream, night urination, pills, catheter, water glass, thermometer, ...).
* HEROES (`render_hero`)  - large animated scenes that show what the narration says
  (urinary anatomy with a growing prostate squeezing the urethra, morcellation inside
  the bladder, TURP vs HoLEP cross-sections).

Everything is drawn in a 100 x 100 unit box on a supersampled canvas and box-reduced,
so edges stay anti-aliased at 4K. Drawing uses PIL's overwrite semantics: later opaque
shapes replace earlier ones; translucent effects are composited on their own layer.
`t` is the entrance progress (0..1, already eased by the caller or not), `ts` the
absolute time in seconds for looping motion, `prog` the scene progress for heroes.
"""

from __future__ import annotations

import math
from functools import lru_cache
from typing import Any, Callable, Dict, Iterable, List, Optional, Sequence, Tuple

from PIL import Image, ImageDraw

from src.animation.primitives import Theme, clamp, ease_in_out_cubic, ease_out_back, ease_out_cubic, load_font, sub_progress

RGB = Tuple[int, int, int]
Pt = Tuple[float, float]

SS = 2  # supersampling factor

# Anatomy palette (light, friendly medical-illustration colours)
WALL = (238, 166, 152)
WALL_DARK = (196, 92, 86)
URINE = (250, 214, 92)
URINE_DARK = (226, 176, 40)
PROSTATE = (230, 132, 104)
PROSTATE_BIG = (214, 102, 80)
PROSTATE_LINE = (160, 64, 56)
CAPSULE = (150, 66, 60)
METAL = (148, 163, 184)
METAL_DARK = (71, 85, 105)
LASER = (34, 197, 94)
BLOOD = (205, 32, 44)
BLOOD_DARK = (140, 16, 28)
WATER = (56, 160, 230)
WHITE = (255, 255, 255)
INK = (30, 41, 59)
GOLD = (245, 176, 36)
NAVY = (51, 65, 135)
GREEN = (22, 163, 74)
RED = (220, 38, 38)


def _mix(a: RGB, b: RGB, t: float) -> RGB:
    return tuple(int(round(a[i] + (b[i] - a[i]) * t)) for i in range(3))  # type: ignore[return-value]


def _pulse(ts: float, speed: float = 1.0, phase: float = 0.0) -> float:
    """0..1 smooth loop."""
    return 0.5 + 0.5 * math.sin((ts * speed + phase) * 2.0 * math.pi)


class Pen:
    """Unit-space (0..100) drawing helper over a supersampled RGBA canvas."""

    def __init__(self, size_px: int, ss: int = SS, aspect: float = 1.0):
        self.size_px = max(8, int(size_px))
        self.ss = ss
        self.W = self.size_px * ss
        self.H = int(round(self.W * aspect))
        self.k = self.W / 100.0
        self.img = Image.new("RGBA", (self.W, self.H), (0, 0, 0, 0))
        self.d = ImageDraw.Draw(self.img)

    # -- coordinates --------------------------------------------------------
    def p(self, x: float, y: float) -> Pt:
        return (x * self.k, y * self.k)

    def pts(self, pts: Iterable[Pt]) -> List[Pt]:
        return [self.p(x, y) for x, y in pts]

    def wpx(self, w: float) -> int:
        return max(1, int(round(w * self.k)))

    # -- primitives ---------------------------------------------------------
    def circle(self, cx: float, cy: float, r: float, fill=None, outline=None, width: float = 0) -> None:
        if r <= 0:
            return
        self.d.ellipse([*self.p(cx - r, cy - r), *self.p(cx + r, cy + r)], fill=fill, outline=outline,
                       width=self.wpx(width) if outline else 0)

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, fill=None, outline=None, width: float = 0) -> None:
        if rx <= 0 or ry <= 0:
            return
        self.d.ellipse([*self.p(cx - rx, cy - ry), *self.p(cx + rx, cy + ry)], fill=fill, outline=outline,
                       width=self.wpx(width) if outline else 0)

    def rrect(self, x1: float, y1: float, x2: float, y2: float, r: float, fill=None, outline=None, width: float = 0) -> None:
        if x2 <= x1 or y2 <= y1:
            return
        self.d.rounded_rectangle([*self.p(x1, y1), *self.p(x2, y2)], radius=self.wpx(r), fill=fill,
                                 outline=outline, width=self.wpx(width) if outline else 0)

    def line(self, pts: Sequence[Pt], fill, width: float, caps: bool = True) -> None:
        if len(pts) < 2:
            return
        P = self.pts(pts)
        self.d.line(P, fill=fill, width=self.wpx(width), joint="curve")
        if caps:
            r = width / 2.0
            for x, y in (pts[0], pts[-1]):
                self.circle(x, y, r, fill=fill)

    def poly(self, pts: Sequence[Pt], fill=None, outline=None, width: float = 0) -> None:
        if len(pts) < 3:
            return
        P = self.pts(pts)
        self.d.polygon(P, fill=fill)
        if outline and width > 0:
            self.d.line(P + [P[0]], fill=outline, width=self.wpx(width), joint="curve")

    def arc(self, cx: float, cy: float, r: float, start: float, end: float, fill, width: float) -> None:
        if end <= start or r <= 0:
            return
        self.d.arc([*self.p(cx - r, cy - r), *self.p(cx + r, cy + r)], start=start, end=end, fill=fill,
                   width=self.wpx(width))

    def text(self, x: float, y: float, txt: str, size: float, fill, style: str = "rounded", anchor: str = "mm") -> None:
        font = load_font(max(6, int(size * self.k)), style)
        self.d.text(self.p(x, y), txt, font=font, fill=fill, anchor=anchor)

    def layer(self) -> "Pen":
        """A blank same-size pen for translucent effects (composite back with `merge`)."""
        other = Pen.__new__(Pen)
        other.size_px, other.ss, other.W, other.H, other.k = self.size_px, self.ss, self.W, self.H, self.k
        other.img = Image.new("RGBA", (self.W, self.H), (0, 0, 0, 0))
        other.d = ImageDraw.Draw(other.img)
        return other

    def merge(self, other: "Pen", mask: Optional["Pen"] = None) -> None:
        src = other.img
        if mask is not None:
            a = Image.composite(src.getchannel("A"), Image.new("L", src.size, 0), mask.img.getchannel("A"))
            src = src.copy()
            src.putalpha(a)
        self.img.alpha_composite(src)

    def result(self, alpha: float = 1.0) -> Image.Image:
        out = self.img.reduce(self.ss) if self.ss > 1 else self.img
        if alpha < 0.999:
            a = out.getchannel("A").point(lambda v: int(v * clamp(alpha)))
            out.putalpha(a)
        return out


# -- shape helpers ----------------------------------------------------------

def blob(cx: float, cy: float, rx: float, ry: float, wobble: float = 0.0, phase: float = 0.0, n: int = 56,
         squash_top: float = 0.0) -> List[Pt]:
    out = []
    for i in range(n):
        a = 2 * math.pi * i / n
        r = 1.0 + wobble * math.sin(3 * a + phase) + 0.5 * wobble * math.sin(5 * a - phase * 1.3)
        y = math.sin(a)
        if squash_top and y < 0:
            y *= 1.0 - squash_top
        out.append((cx + rx * r * math.cos(a), cy + ry * r * y))
    return out


def drop_shape(cx: float, cy: float, r: float, n: int = 28) -> List[Pt]:
    """Tear drop pointing up, centred on its round belly."""
    pts = []
    for i in range(n + 1):
        a = math.pi * (i / n)  # lower half circle, left -> right through the bottom
        pts.append((cx - r * math.cos(a), cy + r * math.sin(a)))
    pts.append((cx + r * 0.62, cy - r * 0.55))
    pts.append((cx, cy - r * 1.9))
    pts.append((cx - r * 0.62, cy - r * 0.55))
    return pts


def star4(cx: float, cy: float, r: float) -> List[Pt]:
    pts = []
    for i in range(8):
        a = math.pi / 4 * i - math.pi / 2
        rr = r if i % 2 == 0 else r * 0.32
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    return pts


def check_path(cx: float, cy: float, s: float, t: float) -> List[Pt]:
    a, b, c = (cx - s, cy), (cx - s * 0.3, cy + s * 0.7), (cx + s * 1.1, cy - s * 0.8)
    t = clamp(t)
    if t < 0.4:
        k = t / 0.4
        return [a, (a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k)]
    k = (t - 0.4) / 0.6
    return [a, b, (b[0] + (c[0] - b[0]) * k, b[1] + (c[1] - b[1]) * k)]


def arrow(p: Pen, x1: float, y1: float, x2: float, y2: float, col, w: float = 3.0, head: float = 6.0) -> None:
    ang = math.atan2(y2 - y1, x2 - x1)
    bx, by = x2 - head * 0.8 * math.cos(ang), y2 - head * 0.8 * math.sin(ang)
    p.line([(x1, y1), (bx, by)], col, w)
    left = (x2 - head * math.cos(ang - 0.5), y2 - head * math.sin(ang - 0.5))
    right = (x2 - head * math.cos(ang + 0.5), y2 - head * math.sin(ang + 0.5))
    p.poly([(x2, y2), left, right], fill=col)


def bladder_shape(cx: float, cy: float, rx: float, ry: float, neck_w: float = 7.0) -> List[Pt]:
    """Rounded bladder with a funnel-shaped neck at the bottom centre."""
    pts: List[Pt] = []
    n = 64
    for i in range(n + 1):
        a = -math.pi / 2 + 2 * math.pi * i / n  # start at top
        x = math.cos(a)
        y = math.sin(a)
        # flatter top, fuller bottom
        yy = y * (0.92 if y < 0 else 1.0)
        px, py = cx + rx * x, cy + ry * yy
        # pull the lowest part into a neck
        if y > 0.72:
            pull = (y - 0.72) / 0.28
            px = cx + (px - cx) * (1 - pull) + math.copysign(neck_w / 2, x) * pull if abs(x) > 1e-6 else cx
            py = py + pull * ry * 0.12
        pts.append((px, py))
    return pts


# =============================================================================
# ICONS
# =============================================================================

class IconCtx:
    def __init__(self, theme: Theme, color: RGB, label: str = ""):
        self.theme = theme
        self.col = tuple(color)
        self.tint = _mix(self.col, WHITE, 0.86)
        self.ring = _mix(self.col, WHITE, 0.55)
        self.label = label


def _disc(p: Pen, c: IconCtx) -> None:
    p.circle(50, 50, 48, fill=c.tint)
    p.circle(50, 50, 48, outline=c.ring, width=1.6)


def _ic_moon_night(p: Pen, t: float, ts: float, c: IconCtx) -> None:
    _disc(p, c)
    p.circle(46, 52, 25, fill=GOLD)
    p.circle(57, 43, 22, fill=c.tint)
    for i, (sx, sy, sr) in enumerate(((74, 28, 6.5), (78, 56, 4.5), (66, 74, 5.0))):
        k = 0.55 + 0.45 * _pulse(ts, 0.7, i * 0.33)
        p.poly(star4(sx, sy, sr * k), fill=GOLD)
    for i in range(2):
        ph = (ts * 0.35 + i * 0.5) % 1.0
        size = 9 + 5 * ph
        col = _mix(NAVY, c.tint, ph * ph)
        p.text(24 + ph * 8, 40 - ph * 22, "z", size, col, "rounded")


def _ic_weak_stream(p: Pen, t: float, ts: float, c: IconCtx) -> None:
    _disc(p, c)
    p.rrect(10, 24, 54, 38, 7, fill=WALL, outline=WALL_DARK, width=1.4)
    p.rrect(44, 27, 54, 35, 3, fill=WALL_DARK)
    for k in range(3):
        ph = (ts * 0.75 + k / 3.0) % 1.0
        if ph > 0.72:
            continue
        y = 44 + ph * 38
        p.poly(drop_shape(50, y, 3.2 + 0.6 * (1 - ph)), fill=URINE_DARK)
    p.ellipse(50, 86, 16, 3.2, fill=_mix(URINE, c.tint, 0.35))
    # "weak" gauge: three bars, one filled
    for i in range(3):
        p.rrect(66 + i * 7, 60 - i * 7, 71 + i * 7, 74, 1.5, fill=c.col if i == 0 else c.ring)


def _ic_urgency(p: Pen, t: float, ts: float, c: IconCtx) -> None:
    _disc(p, c)
    p.circle(46, 54, 27, fill=WHITE, outline=c.col, width=4)
    for i in range(12):
        a = i * math.pi / 6
        p.line([(46 + 22 * math.cos(a), 54 + 22 * math.sin(a)), (46 + 25 * math.cos(a), 54 + 25 * math.sin(a))], c.ring, 1.6, caps=False)
    am = ts * 2.2 * math.pi * 0.9
    ah = ts * 2.2 * math.pi * 0.08
    p.line([(46, 54), (46 + 19 * math.sin(am), 54 - 19 * math.cos(am))], INK, 3)
    p.line([(46, 54), (46 + 12 * math.sin(ah), 54 - 12 * math.cos(ah))], INK, 4)
    p.circle(46, 54, 3.2, fill=c.col)
    k = 0.85 + 0.15 * _pulse(ts, 1.6)
    p.circle(76, 26, 12 * k, fill=RED)
    p.text(76, 26.5, "!", 17 * k, WHITE, "rounded")


def _bladder_with_fluid(p: Pen, cx: float, cy: float, rx: float, ry: float, level: float, ts: float,
                        wall=WALL, outline=WALL_DARK, fluid=URINE, width: float = 2.4) -> None:
    """Bladder outline with a sloshing fluid level (0 empty .. 1 full)."""
    shape = bladder_shape(cx, cy, rx, ry, neck_w=rx * 0.34)
    p.poly(shape, fill=wall)
    inner = bladder_shape(cx, cy + 0.4, rx * 0.84, ry * 0.82, neck_w=rx * 0.22)
    p.poly(inner, fill=_mix(wall, WHITE, 0.55))
    mask = p.layer()
    mask.poly(inner, fill=(255, 255, 255, 255))
    fl = p.layer()
    top = cy + ry * 0.82 - level * ry * 1.66
    wave = []
    for i in range(41):
        x = cx - rx + 2 * rx * i / 40
        wave.append((x, top + 1.4 * math.sin(ts * 3.2 + i * 0.45)))
    fl.poly(wave + [(cx + rx, cy + ry * 1.3), (cx - rx, cy + ry * 1.3)], fill=fluid)
    p.merge(fl, mask)
    p.poly(shape, outline=outline, width=width)


def _ic_bladder_residual(p: Pen, t: float, ts: float, c: IconCtx) -> None:
    _disc(p, c)
    ph = (ts * 0.35) % 1.0
    level = 0.78 - 0.28 * ease_in_out_cubic(clamp(ph / 0.6))  # empties a little, then stalls
    _bladder_with_fluid(p, 50, 46, 27, 25, level, ts)
    # dashed "should be empty" line near the bottom
    for i in range(5):
        p.line([(30 + i * 9, 62), (34 + i * 9, 62)], RED, 1.6, caps=False)
    p.rrect(46, 70, 54, 84, 3, fill=WALL, outline=WALL_DARK, width=1.2)


def _ic_pills(p: Pen, t: float, ts: float, c: IconCtx) -> None:
    _disc(p, c)
    ang = math.radians(-35 + 6 * math.sin(ts * 1.4))
    ca, sa = math.cos(ang), math.sin(ang)

    def rot(x, y):
        return (44 + x * ca - y * sa, 46 + x * sa + y * ca)

    half1 = [rot(x, y) for x, y in ((-22, -9), (0, -9), (0, 9), (-22, 9))]
    half2 = [rot(x, y) for x, y in ((0, -9), (22, -9), (22, 9), (0, 9))]
    p.poly(half1, fill=c.col)
    p.poly(half2, fill=WHITE, outline=c.ring, width=1.2)
    for sx in (-22, 22):
        x, y = rot(sx, 0)
        p.circle(x, y, 9, fill=c.col if sx < 0 else WHITE)
    p.circle(*rot(22, 0), 9, outline=c.ring, width=1.2)
    p.circle(70, 72, 11, fill=WHITE, outline=c.ring, width=1.4)
    p.line([(63, 72), (77, 72)], c.ring, 1.6)
    k = ease_out_back(clamp(t * 1.4 - 0.3))
    if k > 0:
        p.circle(76, 26, 11 * k, fill=RED)
        p.line([(71.5, 21.5), (80.5, 30.5)], WHITE, 3)
        p.line([(80.5, 21.5), (71.5, 30.5)], WHITE, 3)


def _ic_retention(p: Pen, t: float, ts: float, c: IconCtx) -> None:
    _disc(p, c)
    _bladder_with_fluid(p, 50, 40, 26, 22, 0.92, ts)
    p.rrect(45.5, 58, 54.5, 86, 3, fill=WALL, outline=WALL_DARK, width=1.2)
    k = 0.85 + 0.15 * _pulse(ts, 1.4)
    p.rrect(36, 67 - 3 * k, 64, 67 + 3 * k, 2, fill=RED)
    p.circle(76, 74, 9 * k, fill=RED)
    p.line([(72, 70), (80, 78)], WHITE, 2.6)
    p.line([(80, 70), (72, 78)], WHITE, 2.6)


def _ic_stone_infection(p: Pen, t: float, ts: float, c: IconCtx) -> None:
    _disc(p, c)
    _bladder_with_fluid(p, 50, 50, 32, 28, 0.6, ts, width=2.0)
    for i, (sx, sy, r) in enumerate(((42, 66, 5.5), (54, 68, 4.2), (60, 63, 3.4))):
        jig = 0.8 * math.sin(ts * 5 + i * 2)
        pts = blob(sx + jig, sy, r, r * 0.8, wobble=0.16, phase=i, n=9)
        p.poly(pts, fill=(120, 113, 108), outline=(80, 74, 70), width=0.8)
    for i, (bx, by) in enumerate(((38, 38), (60, 34))):
        dx = 2.5 * math.sin(ts * 1.3 + i * 2)
        dy = 2.0 * math.cos(ts * 1.1 + i)
        p.ellipse(bx + dx, by + dy, 6, 3.6, fill=GREEN)
        tail = [(bx + dx + 6 + j * 2.2, by + dy + 1.6 * math.sin(ts * 9 + j)) for j in range(5)]
        p.line(tail, GREEN, 1.1)


def _ic_size_large(p: Pen, t: float, ts: float, c: IconCtx) -> None:
    _disc(p, c)
    k = 0.82 + 0.18 * _pulse(ts, 0.45)
    p.poly(blob(50, 52, 24 * k, 19 * k, wobble=0.04, phase=ts * 0.6), fill=PROSTATE, outline=PROSTATE_LINE, width=1.6)
    p.line([(50, 52 - 17 * k), (50, 52 + 17 * k)], PROSTATE_LINE, 1.2)
    p.circle(50, 52, 3.2, fill=_mix(WALL, WHITE, 0.4), outline=PROSTATE_LINE, width=0.8)
    for s in (-1, 1):
        arrow(p, 50 + s * 26 * k, 52, 50 + s * 37, 52, c.col, 2.4, 5)
    p.text(50, 84, c.label or "80+", 13, c.col, "rounded")


def _ic_lab_tubes(p: Pen, t: float, ts: float, c: IconCtx) -> None:
    _disc(p, c)
    p.rrect(20, 62, 80, 70, 2, fill=METAL_DARK)
    for i, (x, col, lvl) in enumerate(((32, URINE, 0.55), (50, BLOOD, 0.7), (68, (124, 58, 237), 0.45))):
        p.rrect(x - 6, 20, x + 6, 66, 6, fill=WHITE, outline=METAL, width=1.4)
        top = 64 - lvl * 40
        p.rrect(x - 4.8, top, x + 4.8, 64.8, 4.8, fill=col)
        ph = (ts * 0.6 + i * 0.37) % 1.0
        p.circle(x + 1.5 * math.sin(ph * 9), 62 - ph * (62 - top), 1.3, fill=_mix(col, WHITE, 0.6))
        p.rrect(x - 7, 17, x + 7, 22, 1.5, fill=c.col)


def _ic_ultrasound(p: Pen, t: float, ts: float, c: IconCtx) -> None:
    _disc(p, c)
    p.ellipse(62, 64, 16, 12, fill=PROSTATE, outline=PROSTATE_LINE, width=1.4)
    for i in range(3):
        ph = (ts * 0.8 + i / 3.0) % 1.0
        r = 8 + ph * 34
        col = _mix(c.col, c.tint, ph)
        p.arc(30, 30, r, 15, 75, col, 2.2)
    hx, hy = 30, 30
    pts = [(hx - 6, hy - 18), (hx + 6, hy - 18), (hx + 9, hy + 2), (hx - 9, hy + 2)]
    ang = math.radians(-45)
    ca, sa = math.cos(ang), math.sin(ang)
    rp = [(hx + (x - hx) * ca - (y - hy) * sa, hy + (x - hx) * sa + (y - hy) * ca) for x, y in pts]
    p.poly(rp, fill=METAL_DARK)
    p.circle(hx, hy, 6, fill=c.col)
    # measurement dashes over the organ
    w = 14 * ease_out_cubic(clamp(t * 1.5 - 0.3))
    if w > 0.5:
        p.line([(62 - w, 64), (62 + w, 64)], WHITE, 1.6)


def _ic_flow_meter(p: Pen, t: float, ts: float, c: IconCtx) -> None:
    _disc(p, c)
    cx, cy, r = 50, 62, 30
    for i, col in enumerate((RED, GOLD, GREEN)):
        p.arc(cx, cy, r, 180 + i * 60, 180 + (i + 1) * 60 - 2, col, 6)
    a = math.radians(180 + 30 + 110 * (0.5 + 0.5 * math.sin(ts * 1.2)))
    p.line([(cx, cy), (cx + (r - 8) * math.cos(a), cy + (r - 8) * math.sin(a))], INK, 3)
    p.circle(cx, cy, 4, fill=INK)
    ph = (ts * 0.9) % 1.0
    p.poly(drop_shape(50, 74 + ph * 10, 3.5), fill=URINE_DARK)


def _ic_blood_thinner(p: Pen, t: float, ts: float, c: IconCtx) -> None:
    _disc(p, c)
    k = 0.92 + 0.08 * _pulse(ts, 1.0)
    p.poly(drop_shape(40, 56, 15 * k), fill=BLOOD)
    p.circle(35, 54, 3.5, fill=_mix(BLOOD, WHITE, 0.55))
    p.circle(66, 64, 12, fill=WHITE, outline=c.ring, width=1.4)
    p.line([(58, 64), (74, 64)], c.ring, 1.6)
    tk = ease_out_back(clamp(t * 1.4 - 0.2))
    if tk > 0:
        s = 13 * tk
        p.poly([(72, 22 - s * 0.2), (72 + s, 22 + s * 1.5), (72 - s, 22 + s * 1.5)], fill=GOLD)
        p.text(72, 22 + s * 0.85, "!", 12 * tk, INK, "rounded")


def _ic_laser(p: Pen, t: float, ts: float, c: IconCtx) -> None:
    _disc(p, c)
    p.line([(16, 82), (50, 48)], METAL_DARK, 6)
    p.line([(50, 48), (58, 40)], METAL, 3)
    glow = p.layer()
    k = 0.75 + 0.25 * _pulse(ts, 2.2)
    for r, a in ((18, 50), (12, 90), (7, 170)):
        glow.circle(60, 38, r * k, fill=(*LASER, a))
    p.merge(glow)
    p.circle(60, 38, 4, fill=WHITE)
    for i in range(6):
        a = ts * 3 + i * math.pi / 3
        rr = 13 + 4 * _pulse(ts, 1.5, i * 0.2)
        p.line([(60 + 7 * math.cos(a), 38 + 7 * math.sin(a)), (60 + rr * math.cos(a), 38 + rr * math.sin(a))], LASER, 1.4)


def _ic_morcellator(p: Pen, t: float, ts: float, c: IconCtx) -> None:
    _disc(p, c)
    p.rrect(12, 44, 60, 56, 5, fill=METAL, outline=METAL_DARK, width=1.4)
    p.rrect(56, 42, 64, 58, 3, fill=METAL_DARK)
    a0 = ts * 8
    for i in range(3):
        a = a0 + i * 2 * math.pi / 3
        p.line([(60, 50), (60 + 7 * math.cos(a), 50 + 7 * math.sin(a))], WHITE, 1.6)
    for i in range(4):
        ph = (ts * 0.45 + i / 4.0) % 1.0
        x = 88 - ph * 26
        y = 50 + (1 - ph) * 14 * math.sin(i * 2.1)
        r = 6.5 * (1 - 0.6 * ph)
        p.poly(blob(x, y, r, r * 0.8, wobble=0.12, phase=i, n=10), fill=PROSTATE, outline=PROSTATE_LINE, width=0.6)
    for i in range(3):
        ph = (ts * 1.1 + i / 3.0) % 1.0
        p.circle(56 - ph * 40, 50, 1.4, fill=PROSTATE)


def _ic_microscope(p: Pen, t: float, ts: float, c: IconCtx) -> None:
    _disc(p, c)
    p.rrect(26, 78, 74, 84, 2, fill=INK)
    p.line([(64, 78), (64, 50), (56, 32)], INK, 5)
    p.rrect(28, 60, 66, 64, 1.5, fill=METAL_DARK)
    ang = math.radians(-30)
    tube = [(40, 20), (50, 20), (50, 52), (40, 52)]
    rt = [(45 + (x - 45) * math.cos(ang) - (y - 36) * math.sin(ang), 36 + (x - 45) * math.sin(ang) + (y - 36) * math.cos(ang)) for x, y in tube]
    p.poly(rt, fill=c.col)
    p.circle(37, 55, 4, fill=METAL_DARK)
    k = _pulse(ts, 0.8)
    p.poly(star4(30, 22, 4 + 3 * k), fill=GOLD)
    p.rrect(34, 57, 50, 60, 1, fill=_mix(PROSTATE, WHITE, 0.3))


def _ic_catheter(p: Pen, t: float, ts: float, c: IconCtx) -> None:
    _disc(p, c)
    path = [(30, 14), (30, 30), (36, 40), (50, 42), (58, 50), (58, 56)]
    p.line(path, _mix(GOLD, WHITE, 0.3), 4.2)
    p.line(path, (234, 196, 120), 2.4)
    bag = [(44, 56), (72, 56), (74, 86), (42, 86)]
    p.poly(bag, fill=WHITE, outline=METAL, width=1.6)
    lvl = 0.35 + 0.25 * _pulse(ts, 0.15)
    top = 85 - lvl * 26
    p.poly([(43 + (top - 56) / 30 * -1, top), (73, top), (73.6, 85), (42.6, 85)], fill=URINE)
    for i in range(2):
        ph = (ts * 0.7 + i * 0.5) % 1.0
        idx = ph * (len(path) - 1)
        j = min(int(idx), len(path) - 2)
        f = idx - j
        x = path[j][0] + (path[j + 1][0] - path[j][0]) * f
        y = path[j][1] + (path[j + 1][1] - path[j][1]) * f
        p.circle(x, y, 1.6, fill=URINE_DARK)
    for i in range(3):
        p.line([(66, 64 + i * 6), (71, 64 + i * 6)], METAL, 1.0, caps=False)


def _ic_water_glass(p: Pen, t: float, ts: float, c: IconCtx) -> None:
    _disc(p, c)
    glass = [(30, 26), (70, 26), (65, 84), (35, 84)]
    p.poly(glass, fill=(240, 249, 255))
    lvl = 0.35 + 0.45 * ease_out_cubic(clamp(t * 1.2)) + 0.03 * math.sin(ts * 2)
    top = 83 - lvl * 55
    wl = 30 + (top - 26) / 58 * 5
    wave = [(wl + i * (100 - 2 * wl) / 16, top + 1.2 * math.sin(ts * 4 + i * 0.7)) for i in range(17)]
    p.poly(wave + [(65, 83.5), (35, 83.5)], fill=WATER)
    p.poly(glass, outline=_mix(WATER, INK, 0.3), width=2.0)
    p.line([(38, 34), (40, 74)], WHITE, 2.0)
    ph = (ts * 0.8) % 1.0
    if ph < 0.75:
        p.poly(drop_shape(50, 6 + ph * (top - 8), 3.4), fill=WATER)


def _ic_no_lifting(p: Pen, t: float, ts: float, c: IconCtx) -> None:
    _disc(p, c)
    bob = 1.5 * math.sin(ts * 2)
    p.rrect(30, 50 + bob, 70, 56 + bob, 2, fill=INK)
    for x in (22, 32, 68, 78):
        h = 16 if x in (22, 78) else 24
        p.rrect(x - 4, 53 - h / 2 + bob, x + 4, 53 + h / 2 + bob, 2, fill=METAL_DARK)
    k = ease_out_cubic(clamp(t * 1.3))
    p.circle(50, 52, 34, outline=RED, width=5)
    if k > 0:
        a = math.radians(-135)
        x1, y1 = 50 + 34 * math.cos(a), 52 + 34 * math.sin(a)
        x2, y2 = 50 - 34 * math.cos(a), 52 - 34 * math.sin(a)
        p.line([(x1, y1), (x1 + (x2 - x1) * k, y1 + (y2 - y1) * k)], RED, 5)


def _ic_briefcase(p: Pen, t: float, ts: float, c: IconCtx) -> None:
    _disc(p, c)
    p.rrect(38, 24, 62, 36, 4, outline=INK, width=3)
    p.rrect(20, 32, 80, 76, 6, fill=c.col)
    p.rrect(20, 48, 80, 52, 0, fill=_mix(c.col, INK, 0.3))
    p.rrect(45, 45, 55, 55, 2, fill=GOLD)
    k = ease_out_back(clamp(t * 1.4 - 0.3))
    if k > 0:
        p.circle(76, 74, 12 * k, fill=GREEN)
        p.line(check_path(76, 74, 5 * k, 1.0), WHITE, 2.6)


def _ic_bicycle(p: Pen, t: float, ts: float, c: IconCtx) -> None:
    _disc(p, c)
    a0 = ts * 4
    for wx in (28, 72):
        p.circle(wx, 62, 15, outline=INK, width=3)
        for i in range(4):
            a = a0 + i * math.pi / 4
            p.line([(wx - 13 * math.cos(a), 62 - 13 * math.sin(a)), (wx + 13 * math.cos(a), 62 + 13 * math.sin(a))], METAL, 1.0, caps=False)
    frame = [(28, 62), (46, 62), (62, 40), (40, 40), (28, 62)]
    p.line(frame, c.col, 3.4)
    p.line([(46, 62), (40, 40), (38, 32)], c.col, 3.4)
    p.line([(62, 40), (72, 62)], c.col, 3.4)
    p.line([(62, 40), (60, 30), (68, 28)], INK, 3)
    p.line([(33, 32), (43, 32)], INK, 3.4)


def _ic_calendar(p: Pen, t: float, ts: float, c: IconCtx) -> None:
    _disc(p, c)
    p.rrect(22, 26, 78, 80, 6, fill=WHITE, outline=c.ring, width=1.6)
    p.rrect(22, 26, 78, 40, 6, fill=c.col)
    p.rrect(22, 34, 78, 40, 0, fill=c.col)
    for x in (36, 64):
        p.rrect(x - 2.5, 20, x + 2.5, 32, 2, fill=INK)
    lab = c.label or "✓"
    if lab == "✓":
        p.line(check_path(50, 60, 10, ease_out_cubic(clamp(t * 1.3))), GREEN, 4.5)
    else:
        p.text(50, 61, lab, 22 if len(lab) <= 2 else 15, INK, "rounded")
    k = _pulse(ts, 0.6)
    p.circle(70, 74, 4 + 1.5 * k, fill=GREEN)


def _ic_flame(p: Pen, t: float, ts: float, c: IconCtx) -> None:
    _disc(p, c)

    def flame(cx, base, w, hgt, ph):
        pts = []
        for i in range(25):
            a = math.pi * i / 24
            x = cx - w * math.cos(a)
            y = base - w * 0.9 * math.sin(a)
            pts.append((x, y))
        tipx = cx + 3 * math.sin(ts * 5 + ph)
        pts.append((cx + w * 0.55, base - hgt * 0.55))
        pts.append((tipx, base - hgt))
        pts.append((cx - w * 0.6, base - hgt * 0.5))
        return pts

    k = 1.0 + 0.06 * math.sin(ts * 7)
    p.poly(flame(50, 76, 20, 58 * k, 0), fill=(249, 115, 22))
    p.poly(flame(50, 76, 12, 38 * (2 - k), 1.5), fill=(250, 204, 21))
    p.poly(flame(50, 76, 5, 18, 3), fill=WHITE)


def _ic_blood_drop(p: Pen, t: float, ts: float, c: IconCtx) -> None:
    _disc(p, c)
    for i in range(2):
        ph = (ts * 0.6 + i * 0.5) % 1.0
        col = _mix(BLOOD, c.tint, 0.35 + 0.65 * ph)
        p.ellipse(50, 80, 10 + ph * 22, 3 + ph * 5, outline=col, width=1.6)
    bob = 2 * math.sin(ts * 2)
    p.poly(drop_shape(50, 52 + bob, 17), fill=BLOOD)
    p.ellipse(44, 52 + bob, 3.2, 5, fill=_mix(BLOOD, WHITE, 0.55))


def _ic_frequency(p: Pen, t: float, ts: float, c: IconCtx) -> None:
    _disc(p, c)
    a0 = math.degrees(ts * 1.4) % 360
    for i in range(3):
        s = a0 + i * 120
        p.arc(50, 50, 30, s, s + 80, c.col, 4.5)
        a = math.radians(s + 80)
        tip = (50 + 30 * math.cos(a), 50 + 30 * math.sin(a))
        ta = a + math.pi / 2
        p.poly([(tip[0] + 6 * math.cos(ta), tip[1] + 6 * math.sin(ta)),
                (tip[0] + 5 * math.cos(a), tip[1] + 5 * math.sin(a)),
                (tip[0] - 5 * math.cos(a), tip[1] - 5 * math.sin(a))], fill=c.col)
    p.poly(drop_shape(50, 55, 10), fill=URINE_DARK)


def _ic_pelvic_exercise(p: Pen, t: float, ts: float, c: IconCtx) -> None:
    _disc(p, c)
    p.rrect(12, 74, 88, 78, 2, fill=c.ring)
    lift = 10 * (0.5 + 0.5 * math.sin(ts * 2.2))
    head = (22, 68)
    shoulder = (30, 70)
    hip = (54, 62 - lift)
    knee = (66, 50)
    foot = (74, 72)
    p.circle(*head, 5.5, fill=INK)
    p.line([shoulder, hip], c.col, 6)
    p.line([hip, knee, foot], c.col, 5)
    p.line([shoulder, (40, 73)], INK, 3.4)
    for i in range(2):
        ph = (ts * 1.1 + i * 0.5) % 1.0
        p.arc(hip[0], hip[1] - 6, 6 + ph * 8, 200, 340, _mix(c.col, c.tint, ph), 1.6)


def _ic_thermometer(p: Pen, t: float, ts: float, c: IconCtx) -> None:
    _disc(p, c)
    p.rrect(42, 14, 58, 74, 8, fill=WHITE, outline=METAL_DARK, width=1.6)
    p.circle(50, 76, 11, fill=RED, outline=METAL_DARK, width=1.6)
    lvl = 0.55 + 0.38 * ease_out_cubic(clamp(t * 1.2)) + 0.03 * math.sin(ts * 3)
    top = 72 - lvl * 54
    p.rrect(46, top, 54, 76, 4, fill=RED)
    p.circle(50, 76, 8, fill=RED)
    mark = 72 - 0.8 * 54
    p.line([(60, mark), (68, mark)], RED, 2.2)
    p.text(76, mark, c.label or "38°", 10, RED, "rounded")
    for i in range(4):
        y = 26 + i * 10
        p.line([(42, y), (46, y)], METAL, 1.0, caps=False)
    k = _pulse(ts, 1.2)
    p.arc(50, 76, 15 + 4 * k, 200, 340, _mix(RED, c.tint, 0.4 + 0.5 * k), 1.6)


def _ic_clot(p: Pen, t: float, ts: float, c: IconCtx) -> None:
    _disc(p, c)
    bob = 1.6 * math.sin(ts * 2)
    p.poly(drop_shape(50, 54 + bob, 19), fill=BLOOD)
    for i, (x, y, r) in enumerate(((44, 58, 5.5), (55, 52, 4.0), (52, 64, 3.5))):
        p.poly(blob(x, y + bob, r, r * 0.8, wobble=0.2, phase=ts + i, n=10), fill=BLOOD_DARK)
    p.ellipse(42, 48 + bob, 3, 4.6, fill=_mix(BLOOD, WHITE, 0.5))


def _ic_blocked(p: Pen, t: float, ts: float, c: IconCtx) -> None:
    _disc(p, c)
    p.rrect(14, 42, 56, 58, 8, fill=WALL, outline=WALL_DARK, width=1.4)
    for i in range(3):
        ph = (ts * 0.8 + i / 3.0) % 1.0
        p.circle(18 + ph * 32, 50, 2.0, fill=URINE_DARK)
    k = 0.88 + 0.12 * _pulse(ts, 1.5)
    p.rrect(54, 34, 61, 66, 2, fill=RED)
    p.circle(76, 50, 12 * k, fill=RED)
    p.line([(71, 45), (81, 55)], WHITE, 3)
    p.line([(81, 45), (71, 55)], WHITE, 3)


def _ic_pain_bolt(p: Pen, t: float, ts: float, c: IconCtx) -> None:
    _disc(p, c)
    k = 0.9 + 0.1 * _pulse(ts, 2.0)
    bolt = [(56, 14), (30, 54), (48, 54), (40, 86), (72, 42), (53, 42), (62, 14)]
    p.poly([(50 + (x - 50) * k, 50 + (y - 50) * k) for x, y in bolt], fill=GOLD, outline=_mix(GOLD, INK, 0.35), width=1.4)
    for i in range(6):
        a = i * math.pi / 3 + 0.4
        r1 = 36 + 5 * _pulse(ts, 2.0, i * 0.1)
        p.line([(50 + 30 * math.cos(a), 50 + 30 * math.sin(a)), (50 + r1 * math.cos(a), 50 + r1 * math.sin(a))], RED, 2.2)


def _ic_retrograde(p: Pen, t: float, ts: float, c: IconCtx) -> None:
    _disc(p, c)
    _bladder_with_fluid(p, 42, 38, 22, 20, 0.45, ts, width=1.8)
    p.rrect(38, 54, 46, 88, 3, fill=WALL, outline=WALL_DARK, width=1.2)
    p.line([(70, 86), (70, 62), (64, 54), (54, 50)], c.col, 3.4)
    p.poly([(48, 48), (56, 44), (55, 55)], fill=c.col)
    ph = (ts * 0.6) % 1.0
    path = [(70, 86), (70, 62), (64, 54), (54, 50)]
    idx = ph * 3
    j = min(int(idx), 2)
    f = idx - j
    p.circle(path[j][0] + (path[j + 1][0] - path[j][0]) * f, path[j][1] + (path[j + 1][1] - path[j][1]) * f, 2.4, fill=WHITE)


def _ic_drip(p: Pen, t: float, ts: float, c: IconCtx) -> None:
    _disc(p, c)
    p.rrect(40, 14, 60, 36, 6, fill=WALL, outline=WALL_DARK, width=1.4)
    ph = (ts * 0.5) % 1.0
    if ph < 0.4:
        r = 3 + 5 * (ph / 0.4)
        p.poly(drop_shape(50, 38 + r, r), fill=URINE_DARK)
    else:
        k = (ph - 0.4) / 0.6
        p.poly(drop_shape(50, 46 + k * 30, 8 - 2 * k), fill=URINE_DARK)
    p.ellipse(50, 84, 14 + 6 * ph, 3, fill=_mix(URINE, c.tint, 0.4))
    p.text(78, 30, c.label or "", 11, c.col, "rounded")


def _ic_narrowing(p: Pen, t: float, ts: float, c: IconCtx) -> None:
    _disc(p, c)
    up, lo = [], []
    for i in range(21):
        x = 12 + i * 3.8
        pinch = 1.0 - 0.6 * math.exp(-((x - 50) / 10) ** 2)
        up.append((x, 50 - 13 * pinch))
        lo.append((x, 50 + 13 * pinch))
    p.poly(up + lo[::-1], fill=_mix(WALL, WHITE, 0.4))
    p.line(up, WALL_DARK, 2.4)
    p.line(lo, WALL_DARK, 2.4)
    for i in range(4):
        ph = (ts * 0.6 + i / 4.0) % 1.0
        x = 14 + ph * 72
        pinch = 1.0 - 0.6 * math.exp(-((x - 50) / 10) ** 2)
        p.circle(x, 50 + (i - 1.5) * 4 * pinch, 1.8, fill=URINE_DARK)
    for s in (-1, 1):
        arrow(p, 50, 50 + s * 34, 50, 50 + s * 12, RED, 2.4, 5)


def _ic_repeat_surgery(p: Pen, t: float, ts: float, c: IconCtx) -> None:
    _disc(p, c)
    a0 = math.degrees(ts * 0.8) % 360
    p.arc(50, 50, 30, a0, a0 + 290, c.col, 4.5)
    a = math.radians(a0 + 290)
    tip = (50 + 30 * math.cos(a), 50 + 30 * math.sin(a))
    ta = a + math.pi / 2
    p.poly([(tip[0] + 7 * math.cos(ta), tip[1] + 7 * math.sin(ta)), (tip[0] + 6 * math.cos(a), tip[1] + 6 * math.sin(a)),
            (tip[0] - 6 * math.cos(a), tip[1] - 6 * math.sin(a))], fill=c.col)
    p.line([(36, 64), (58, 42)], METAL_DARK, 5)
    p.poly([(58, 42), (68, 30), (64, 46)], fill=METAL)


def _ic_shield_check(p: Pen, t: float, ts: float, c: IconCtx) -> None:
    _disc(p, c)
    sh = [(50, 14), (78, 24), (76, 52), (50, 86), (24, 52), (22, 24)]
    p.poly(sh, fill=c.col)
    glow = p.layer()
    k = _pulse(ts, 0.8)
    glow.poly([(50, 20), (72, 28), (70, 50), (50, 78), (30, 50), (28, 28)], fill=(255, 255, 255, int(40 + 30 * k)))
    p.merge(glow)
    p.line(check_path(50, 50, 13, ease_out_cubic(clamp(t * 1.3))), WHITE, 5.5)


def _ic_doctor(p: Pen, t: float, ts: float, c: IconCtx) -> None:
    _disc(p, c)
    p.poly([(22, 92), (26, 68), (40, 60), (60, 60), (74, 68), (78, 92)], fill=WHITE, outline=METAL, width=1.4)
    p.poly([(44, 60), (50, 74), (56, 60)], fill=c.col)
    p.circle(50, 40, 15, fill=(240, 200, 170))
    p.poly([(35, 38), (38, 26), (50, 22), (62, 26), (65, 38), (60, 32), (40, 32)], fill=INK)
    sw = 1.5 * math.sin(ts * 1.5)
    p.line([(40, 62), (38, 76 + sw), (46, 84 + sw)], METAL_DARK, 2.2)
    p.circle(47, 85 + sw, 3.2, fill=METAL_DARK)
    p.rrect(62, 72, 72, 76, 1, fill=RED)
    p.rrect(65, 69, 69, 79, 1, fill=RED)


def _ic_hospital_bed(p: Pen, t: float, ts: float, c: IconCtx) -> None:
    _disc(p, c)
    p.rrect(18, 54, 84, 62, 2, fill=c.col)
    p.rrect(18, 40, 23, 74, 2, fill=INK)
    p.rrect(79, 50, 84, 74, 2, fill=INK)
    p.rrect(25, 46, 40, 54, 4, fill=WHITE, outline=METAL, width=1.2)
    p.rrect(38, 47, 78, 54, 3, fill=_mix(c.col, WHITE, 0.6))
    k = ease_out_back(clamp(t * 1.4 - 0.3))
    if k > 0:
        arrow(p, 70, 30, 46, 30, GREEN, 3.4 * k, 7 * k)
    p.text(50, 84, c.label or "", 11, c.col, "rounded")


def _ic_less_blood(p: Pen, t: float, ts: float, c: IconCtx) -> None:
    _disc(p, c)
    k = 1.0 - 0.18 * ease_out_cubic(clamp(t * 1.2))
    p.poly(drop_shape(42, 56, 17 * k), fill=BLOOD)
    p.ellipse(37, 54, 3, 4.6, fill=_mix(BLOOD, WHITE, 0.55))
    off = 3 * math.sin(ts * 2.5)
    arrow(p, 72, 30 + off, 72, 66 + off, GREEN, 4, 9)


ICONS: Dict[str, Callable[[Pen, float, float, IconCtx], None]] = {
    name[4:]: fn for name, fn in globals().items() if name.startswith("_ic_") and callable(fn)
}


def render_icon(name: str, size_px: int, t: float, ts: float, theme: Theme, color: Optional[RGB] = None,
                label: str = "", alpha: float = 1.0) -> Optional[Image.Image]:
    fn = ICONS.get(name)
    if fn is None or size_px < 8 or alpha <= 0.01:
        return None
    pen = Pen(size_px)
    fn(pen, clamp(t), ts, IconCtx(theme, color or theme.accent_primary, label))
    return pen.result(alpha)


def paste_icon(overlay: Image.Image, name: str, cx: float, cy: float, size_px: float, t: float, ts: float,
               theme: Theme, color: Optional[RGB] = None, label: str = "", alpha: float = 1.0,
               pop: float = 1.0) -> None:
    """Render an icon centred at (cx, cy) and composite it onto the overlay."""
    s = int(size_px * (0.6 + 0.4 * clamp(pop)) if pop < 1.0 else size_px)
    img = render_icon(name, s, t, ts, theme, color, label, alpha)
    if img is None:
        return
    overlay.alpha_composite(img, dest=(int(round(cx - img.width / 2)), int(round(cy - img.height / 2))))


# =============================================================================
# HEROES
# =============================================================================

def _label(p: Pen, x: float, y: float, tx: float, ty: float, txt: str, col: RGB, t: float, size: float = 4.2,
           anchor: str = "lm") -> None:
    """Leader line from anatomy point (x,y) to a text label at (tx,ty)."""
    if t <= 0.02 or not txt:
        return
    k = ease_out_cubic(clamp(t))
    f0 = load_font(max(6, int(size * p.k)), "rounded")
    bb0 = p.d.textbbox(p.p(tx, ty), txt, font=f0, anchor=anchor)
    over0 = bb0[2] + 1.44 * p.k - (p.W - 0.6 * p.k)
    if over0 > 0:
        tx -= over0 / p.k
    ex, ey = x + (tx - x) * k, y + (ty - y) * k
    p.circle(x, y, 1.1, fill=INK)
    p.line([(x, y), (ex, ey)], INK, 0.45, caps=False)
    if k > 0.85:
        f = load_font(max(6, int(size * p.k)), "rounded")
        bb = p.d.textbbox(p.p(tx, ty), txt, font=f, anchor=anchor)
        pad = 0.9 * p.k
        over = bb[2] + pad * 1.6 - (p.W - 0.6 * p.k)
        if over > 0:  # keep the label inside the canvas: slide it left
            tx -= over / p.k
            bb = p.d.textbbox(p.p(tx, ty), txt, font=f, anchor=anchor)
        p.d.rounded_rectangle([bb[0] - pad * 1.6, bb[1] - pad, bb[2] + pad * 1.6, bb[3] + pad], radius=int(pad * 1.5),
                              fill=WHITE, outline=col, width=max(1, int(0.35 * p.k)))
        p.d.text(p.p(tx, ty), txt, font=f, fill=INK, anchor=anchor)


def _stream(p: Pen, x: float, y0: float, flow: float, ts: float, length: float = 14.0) -> None:
    """Urine leaving the urethra: continuous stream when strong, sparse drips when weak."""
    if flow > 0.6:
        w = 1.0 + 1.6 * flow
        wav = [(x + 0.6 * math.sin(ts * 9 + i), y0 + i * length / 8) for i in range(9)]
        p.line(wav, URINE_DARK, w)
        p.ellipse(x, y0 + length + 1.5, 4 + 3 * flow, 1.2, fill=_mix(URINE, WHITE, 0.3))
    else:
        n = 2 if flow > 0.3 else 1
        for k in range(n):
            ph = (ts * (0.5 + flow) + k / n) % 1.0
            if ph > 0.8:
                continue
            p.poly(drop_shape(x, y0 + 2 + ph * length, 1.0 + 0.4 * flow), fill=URINE_DARK)


def hero_anatomy(p: Pen, prog: float, ts: float, theme: Theme, params: Dict[str, Any]) -> None:
    """Bladder + prostate + urethra. growth 0 = healthy, 1 = enlarged (BPH) squeezing the urethra."""
    g0 = float(params.get("growth_from", params.get("growth", 1.0)))
    g1 = float(params.get("growth", 1.0))
    gw = params.get("grow_window", (0.08, 0.55))
    g = g0 + (g1 - g0) * ease_in_out_cubic(sub_progress(prog, float(gw[0]), float(gw[1])))
    fill = float(params.get("bladder_fill", 0.55 + 0.25 * g))
    flow = clamp(1.0 - 0.85 * g)
    t_in = ease_out_cubic(sub_progress(prog, 0.0, 0.18))
    lab = params.get("labels", {}) or {}

    cx = 42.0
    # soft backdrop glow
    glow = p.layer()
    glow.circle(cx, 46, 40, fill=(*_mix(theme.accent_primary, WHITE, 0.85), 255))
    p.merge(glow)

    # urethra (behind prostate)
    lumen = 2.6 * (1.0 - 0.72 * g)
    p.rrect(cx - 4.2, 56, cx + 4.2, 88, 3, fill=WALL, outline=WALL_DARK, width=0.6)
    # bladder
    _bladder_with_fluid(p, cx, 34, 27, 22, fill, ts, width=1.1)
    # prostate around the urethra, pushing up into the bladder neck as it grows
    pr_rx, pr_ry = 9.5 + 8.5 * g, 7.0 + 6.0 * g
    pr_cy = 64.0 - 1.5 * g
    pcol = _mix(PROSTATE, PROSTATE_BIG, g)
    p.poly(blob(cx, pr_cy, pr_rx, pr_ry, wobble=0.035 * g, phase=ts * 0.5), fill=pcol, outline=PROSTATE_LINE, width=0.7)
    # lobes hint
    p.line([(cx - pr_rx * 0.55, pr_cy - pr_ry * 0.5), (cx - pr_rx * 0.25, pr_cy + pr_ry * 0.6)], _mix(pcol, PROSTATE_LINE, 0.4), 0.5, caps=False)
    p.line([(cx + pr_rx * 0.55, pr_cy - pr_ry * 0.5), (cx + pr_rx * 0.25, pr_cy + pr_ry * 0.6)], _mix(pcol, PROSTATE_LINE, 0.4), 0.5, caps=False)
    # urethral channel through the prostate (narrowed) and below it
    p.rrect(cx - lumen, 54, cx + lumen, 90, lumen, fill=_mix(WALL, WHITE, 0.5), outline=WALL_DARK, width=0.4)
    # urine drops travelling down the channel
    n_drops = 1 + int(round(3 * flow))
    for k in range(n_drops):
        ph = (ts * (0.35 + 0.75 * flow) + k / n_drops) % 1.0
        y = 56 + ph * 33
        p.ellipse(cx, y, max(0.6, lumen * 0.65), 1.4, fill=URINE_DARK)
    _stream(p, cx, 90.5, flow, ts, length=7.5)

    # squeeze arrows when enlarged
    if g > 0.35:
        a = clamp((g - 0.35) / 0.4) * t_in
        k = 0.5 + 0.5 * _pulse(ts, 1.4)
        col = _mix(RED, WHITE, 1 - a)
        for s in (-1, 1):
            x0 = cx + s * (pr_rx + 6.5 + 1.2 * k)
            arrow(p, x0, pr_cy, x0 - s * 4.5, pr_cy, col, 1.1, 2.6)

    # labels on the right
    la = float(params.get("labels_at", 0.12))
    _label(p, cx + 20, 26, 74, 18, str(lab.get("bladder", "")), theme.accent_primary, sub_progress(prog, la, la + 0.16))
    _label(p, cx + pr_rx * 0.8, pr_cy, 74, 52 if g < 0.6 else 56, str(lab.get("prostate", "")), theme.accent_gold,
           sub_progress(prog, la + 0.06, la + 0.22))
    _label(p, cx + 3.5, 82, 74, 84, str(lab.get("urethra", "")), theme.accent_secondary, sub_progress(prog, la + 0.12, la + 0.28))
    if params.get("check") and prog > 0.4:
        k = ease_out_back(sub_progress(prog, 0.4, 0.6))
        p.circle(80, 70 - 8, 7.5 * k, fill=GREEN)
        p.line(check_path(80, 62, 3.2 * k, sub_progress(prog, 0.45, 0.65)), WHITE, 1.8)


def hero_morcellation(p: Pen, prog: float, ts: float, theme: Theme, params: Dict[str, Any]) -> None:
    """Freed tissue floats in the bladder; the morcellator minces and suctions it; then the lab."""
    lab = params.get("labels", {}) or {}
    cx, cy = 40.0, 40.0
    glow = p.layer()
    glow.circle(cx, cy + 4, 40, fill=(*_mix(theme.accent_primary, WHITE, 0.86), 255))
    p.merge(glow)
    # urethra + instrument sheath from below
    p.rrect(cx - 4.5, 62, cx + 4.5, 96, 3, fill=WALL, outline=WALL_DARK, width=0.6)
    _bladder_with_fluid(p, cx, cy, 32, 26, 0.85, ts, fluid=(253, 236, 200), width=1.1)
    p.rrect(cx - 2.6, 52, cx + 2.6, 97, 1.6, fill=METAL, outline=METAL_DARK, width=0.5)
    tip_y = 52.0
    p.rrect(cx - 3.4, tip_y - 2, cx + 3.4, tip_y + 3, 1.2, fill=METAL_DARK)
    for i in range(3):
        a = ts * 9 + i * 2 * math.pi / 3
        p.line([(cx, tip_y), (cx + 3.2 * math.cos(a), tip_y + 1.6 * math.sin(a))], WHITE, 0.6, caps=False)

    # tissue chunks: removed one after another during prog 0.15..0.75
    chunks = [(-16, 34, 6.5), (14, 30, 7.0), (-6, 24, 5.0), (20, 44, 5.5), (-20, 46, 5.0), (6, 38, 4.5)]
    mw = params.get("mince_window", (0.12, 0.75))
    m0, m1 = float(mw[0]), float(mw[1])
    step = (m1 - m0 - 0.12) / max(1, len(chunks) - 1)
    for i, (dx, y, r) in enumerate(chunks):
        s0 = m0 + i * step
        k = ease_in_out_cubic(sub_progress(prog, s0, s0 + 0.12))
        if k >= 0.999:
            continue
        bx = cx + dx + 1.2 * math.sin(ts * 0.9 + i)
        by = y + 1.0 * math.cos(ts * 0.8 + i * 1.7)
        x = bx + (cx - bx) * k
        yy = by + (tip_y - 1 - by) * k
        rr = r * (1 - 0.85 * k)
        p.poly(blob(x, yy, rr, rr * 0.82, wobble=0.14, phase=i * 1.3 + ts * 0.4, n=14), fill=PROSTATE, outline=PROSTATE_LINE, width=0.4)
        if 0.05 < k < 0.95:
            for j in range(3):
                q = (k + j * 0.12) % 1.0
                p.circle(cx + (x - cx) * (1 - q), yy + (tip_y - yy) * q, 0.6, fill=PROSTATE_LINE)
    # minced particles flowing down the tube
    if m0 < prog < m1 + 0.06:
        for j in range(5):
            q = (ts * 1.2 + j / 5.0) % 1.0
            p.circle(cx, 56 + q * 38, 0.75, fill=PROSTATE)

    _label(p, cx + 24, 30, 76, 16, str(lab.get("tissue", "")), theme.accent_gold, sub_progress(prog, 0.1, 0.3))
    _label(p, cx + 2.6, 70, 76, 62, str(lab.get("tool", "")), theme.accent_primary, sub_progress(prog, 0.18, 0.38))

    # lab inset
    lab_at = float(params.get("lab_at", 0.58))
    tl = ease_out_back(sub_progress(prog, lab_at, lab_at + 0.14))
    if tl > 0.01:
        icon = Pen(int(26 * p.k / p.ss * tl) + 8)
        _ic_microscope(icon, 1.0, ts, IconCtx(theme, theme.accent_success))
        img = icon.result()
        big = img.resize((int(26 * p.k * tl), int(26 * p.k * tl)), Image.LANCZOS)
        p.img.alpha_composite(big, dest=(int(p.k * (84 - 13 * tl)), int(p.k * (82 - 13 * tl))))
        _label(p, 84, 70, 84, 66, "", theme.accent_success, 0)
        if tl > 0.8 and lab.get("lab"):
            f = load_font(max(6, int(4.0 * p.k)), "rounded")
            p.d.text(p.p(84, 98), str(lab["lab"]), font=f, fill=INK, anchor="mm")


def hero_prostate_section(p: Pen, prog: float, ts: float, theme: Theme, params: Dict[str, Any]) -> None:
    """Cross-section: TURP scrapes a channel (tissue left behind) vs HoLEP enucleates the whole adenoma."""
    mode = str(params.get("mode", "holep"))
    cx, cy, R = 50.0, 46.0, 36.0
    t_in = ease_out_cubic(sub_progress(prog, 0.0, 0.15))
    work = ease_in_out_cubic(sub_progress(prog, float(params.get("start", 0.18)), float(params.get("end", 0.62))))
    p.circle(cx, cy, R + 3.5, fill=CAPSULE)
    p.circle(cx, cy, R, fill=_mix(WALL, WHITE, 0.55))
    if mode == "turp":
        # adenoma stays, a ragged central channel is carved out
        p.poly(blob(cx, cy, R - 0.5, R - 0.5, wobble=0.0, n=72), fill=PROSTATE)
        ch = 4 + 13 * work
        pts = []
        for i in range(48):
            a = 2 * math.pi * i / 48
            rr = ch * (1 + 0.12 * math.sin(7 * a) + 0.06 * math.sin(13 * a + 1))
            pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
        p.poly(pts, fill=_mix(WALL, WHITE, 0.4), outline=PROSTATE_LINE, width=0.6)
        if work > 0.2:
            # wire loop chips flying away
            for i in range(3):
                q = (ts * 0.8 + i / 3.0) % 1.0
                a = i * 2.1 + 0.6
                p.circle(cx + (ch + q * 6) * math.cos(a), cy + (ch + q * 6) * math.sin(a), 1.2 * (1 - q), fill=PROSTATE_LINE)
        if prog > 0.68:
            k = 0.5 + 0.5 * _pulse(ts, 0.9)
            a2 = ease_out_cubic(sub_progress(prog, 0.68, 0.8))
            for i in range(4):
                a = i * math.pi / 2 + math.pi / 4
                r1 = ch + 9 + 2 * k
                arrow(p, cx + r1 * math.cos(a), cy + r1 * math.sin(a), cx + (ch + 3) * math.cos(a), cy + (ch + 3) * math.sin(a),
                      _mix(RED, WHITE, 1 - a2), 1.0, 2.4)
    else:
        inner = R - 0.5
        tissue_r = inner * (1 - work)
        if tissue_r > 1.2:
            # the whole adenoma shrinks away from the capsule (enucleated, then removed)
            p.poly(blob(cx, cy, tissue_r, tissue_r * 0.96, wobble=0.04 * work, phase=ts * 0.6, n=72), fill=PROSTATE)
            p.circle(cx, cy, max(0.0, 4 * (1 - work)), fill=_mix(WALL, WHITE, 0.4))
        if 0.02 < work < 0.98:
            a = ts * 3.2
            lx, ly = cx + (inner - 1) * math.cos(a), cy + (inner - 1) * math.sin(a)
            glow = p.layer()
            glow.circle(lx, ly, 4.5, fill=(*LASER, 120))
            glow.arc(cx, cy, inner - 1, math.degrees(a) - 60, math.degrees(a), (*LASER, 200), 1.4)
            p.merge(glow)
            p.circle(lx, ly, 1.3, fill=WHITE)
        if prog > 0.66:
            k = ease_out_back(sub_progress(prog, 0.66, 0.8))
            p.circle(cx, cy, 9 * k, fill=GREEN)
            p.line(check_path(cx, cy, 4 * k, sub_progress(prog, 0.7, 0.85)), WHITE, 2.0)
    p.circle(cx, cy, R + 3.5, outline=_mix(CAPSULE, INK, 0.3), width=0.8)
    lab = params.get("labels", {}) or {}
    f = load_font(max(6, int(4.2 * p.k)), "rounded")
    if lab.get("capsule") and t_in > 0.5:
        p.d.text(p.p(cx, cy + R + 9), str(lab["capsule"]), font=f, fill=INK, anchor="mm")


HEROES: Dict[str, Callable[[Pen, float, float, Theme, Dict[str, Any]], None]] = {
    "anatomy": hero_anatomy,
    "morcellation": hero_morcellation,
    "prostate_section": hero_prostate_section,
}


def render_hero(name: str, size_px: int, prog: float, ts: float, theme: Theme, params: Optional[Dict[str, Any]] = None,
                alpha: float = 1.0) -> Optional[Image.Image]:
    fn = HEROES.get(name)
    if fn is None or size_px < 16 or alpha <= 0.01:
        return None
    pen = Pen(size_px)
    fn(pen, clamp(prog), ts, theme, dict(params or {}))
    return pen.result(alpha)


def paste_hero(overlay: Image.Image, name: str, cx: float, cy: float, size_px: float, prog: float, ts: float,
               theme: Theme, params: Optional[Dict[str, Any]] = None, alpha: float = 1.0) -> None:
    img = render_hero(name, int(size_px), prog, ts, theme, params, alpha)
    if img is None:
        return
    overlay.alpha_composite(img, dest=(int(round(cx - img.width / 2)), int(round(cy - img.height / 2))))
