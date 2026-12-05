"""
Reusable 2D motion-graphics scene renderers for informational explainer videos.
All scenes adapt dynamically to both 16:9 horizontal and 9:16 vertical canvases.
"""

from __future__ import annotations

import math
from typing import Any, Callable, Dict, List, Tuple

from PIL import Image, ImageDraw

from src.animation.primitives import (
    Theme,
    clamp,
    draw_ambient_particles,
    draw_animated_arrow,
    draw_badge,
    draw_card,
    draw_glow_circle,
    draw_wrapped_text,
    ease_in_out_cubic,
    ease_out_back,
    ease_out_cubic,
    lerp,
    load_font,
    rgba_with_alpha,
    sub_progress,
)


def _scale_unit(w: int, h: int) -> float:
    return min(w, h) / 1080.0


def _item_at(item: Dict[str, Any], default: float) -> float:
    """Reveal point (scene progress 0..1) of a card/bullet: narration-synced `at` or a stagger."""
    try:
        return clamp(float(item["at"])) if item.get("at") is not None else default
    except (TypeError, ValueError):
        return default


def _icon(overlay: Image.Image, item: Dict[str, Any], cx: float, cy: float, size: float, t_alpha: float,
          t_pop: float, time_sec: float, theme: Theme, color: Tuple[int, int, int]) -> bool:
    """Draw the item's animated pictogram (if it names one). Returns True when drawn."""
    name = item.get("icon")
    if not name:
        return False
    from src.animation.illustrations import paste_icon

    paste_icon(overlay, str(name), cx, cy, size, t_pop, time_sec, theme, color=color,
               label=str(item.get("icon_label", "")), alpha=t_alpha, pop=t_pop)
    return True


def _draw_scene_header(
    draw: ImageDraw.ImageDraw,
    w: int,
    h: int,
    visual: Dict[str, Any],
    progress: float,
    theme: Theme,
) -> float:
    """Draws top badge + title and returns the y-coordinate below the header."""
    u = _scale_unit(w, h)
    t_head = ease_out_cubic(sub_progress(progress, 0.0, 0.22))
    slide_y = (1.0 - t_head) * 24.0 * u

    y = h * 0.08 + slide_y
    badge = visual.get("badge")
    if badge:
        f_badge = load_font(int(22 * u), "sans")
        draw_badge(draw, str(badge).upper(), w / 2.0, y + 18 * u, f_badge, theme.accent_primary, alpha=t_head)
        y += 58 * u

    heading = visual.get("heading", "")
    if heading:
        f_title = load_font(int((52 if w >= h else 44) * u), "rounded")
        y = draw_wrapped_text(
            draw,
            str(heading),
            w / 2.0,
            y,
            w * 0.84,
            f_title,
            theme.text_primary,
            align="center",
            alpha=t_head,
        )
        # Animated accent underline
        line_w = 180 * u * ease_out_cubic(sub_progress(progress, 0.08, 0.30))
        y += 12 * u
        draw.rounded_rectangle(
            [w / 2.0 - line_w / 2.0, y, w / 2.0 + line_w / 2.0, y + 5 * u],
            radius=int(3 * u),
            fill=rgba_with_alpha(theme.accent_primary, t_head),
        )
        y += 28 * u
    return y


def render_title_scene(
    overlay: Image.Image,
    visual: Dict[str, Any],
    progress: float,
    time_sec: float,
    theme: Theme,
) -> None:
    w, h = overlay.size
    u = _scale_unit(w, h)
    draw = ImageDraw.Draw(overlay)
    draw_ambient_particles(draw, w, h, time_sec, theme, count=24)

    cx, cy = w / 2.0, h * 0.48
    t_ring = ease_out_cubic(sub_progress(progress, 0.0, 0.35))

    # Concentric orbital geometry
    for idx, radius_ratio in enumerate((0.28, 0.39, 0.50)):
        r = min(w, h) * radius_ratio * (0.85 + 0.15 * t_ring)
        col = theme.accent_primary if idx % 2 == 0 else theme.accent_secondary
        draw.ellipse(
            [cx - r, cy - r, cx + r, cy + r],
            outline=(col[0], col[1], col[2], int((55 - idx * 14) * t_ring)),
            width=max(2, int(2 * u)),
        )
        # Orbiting node
        angle = time_sec * (0.45 - idx * 0.12) + idx * 2.1
        ox = cx + r * math.cos(angle)
        oy = cy + r * math.sin(angle)
        draw_glow_circle(draw, ox, oy, 6 * u, col, alpha_scale=t_ring, rings=2)

    t_badge = ease_out_cubic(sub_progress(progress, 0.04, 0.24))
    if visual.get("badge"):
        f_badge = load_font(int(24 * u), "sans")
        draw_badge(
            draw,
            str(visual["badge"]).upper(),
            cx,
            cy - 145 * u + (1.0 - t_badge) * 20 * u,
            f_badge,
            theme.accent_gold,
            alpha=t_badge,
        )

    t_title = ease_out_cubic(sub_progress(progress, 0.10, 0.34))
    f_hero = load_font(int((76 if w >= h else 62) * u), "rounded")
    title = str(visual.get("title", "ALGORITM"))
    next_y = draw_wrapped_text(
        draw,
        title,
        cx,
        cy - 75 * u + (1.0 - t_title) * 30 * u,
        w * 0.80,
        f_hero,
        theme.text_primary,
        align="center",
        alpha=t_title,
    )

    subtitle = visual.get("subtitle", "")
    if subtitle:
        t_sub = ease_out_cubic(sub_progress(progress, 0.22, 0.48))
        f_sub = load_font(int((32 if w >= h else 28) * u), "sans")
        draw_wrapped_text(
            draw,
            str(subtitle),
            cx,
            next_y + 22 * u + (1.0 - t_sub) * 18 * u,
            w * 0.72,
            f_sub,
            theme.text_muted,
            align="center",
            alpha=t_sub,
        )


def render_etymology_scene(
    overlay: Image.Image,
    visual: Dict[str, Any],
    progress: float,
    time_sec: float,
    theme: Theme,
) -> None:
    """Sequential chain of word/concept evolution cards with glowing arrows."""
    w, h = overlay.size
    u = _scale_unit(w, h)
    draw = ImageDraw.Draw(overlay)
    draw_ambient_particles(draw, w, h, time_sec, theme, count=16)

    top_y = _draw_scene_header(draw, w, h, visual, progress, theme)
    steps: List[Dict[str, str]] = visual.get("steps", [])
    if not steps:
        return

    n = len(steps)
    horizontal = w >= h
    f_term = load_font(int(34 * u), "rounded")
    f_era = load_font(int(20 * u), "mono")
    f_note = load_font(int(22 * u), "sans")

    if horizontal:
        margin_x = w * 0.06
        gap = 56 * u
        card_w = (w - 2 * margin_x - gap * (n - 1)) / n
        card_h = min(360 * u, h - top_y - h * 0.14)
        cy = top_y + (h - top_y - h * 0.08 - card_h) / 2.0

        for idx, item in enumerate(steps):
            start_p = 0.08 + idx * (0.42 / max(1, n))
            t_card = ease_out_back(sub_progress(progress, start_p, start_p + 0.16))
            t_alpha = ease_out_cubic(sub_progress(progress, start_p, start_p + 0.13))
            x1 = margin_x + idx * (card_w + gap)
            x2 = x1 + card_w
            offset_y = (1.0 - clamp(t_card)) * 35 * u
            accent = theme.accent_gold if idx == n - 1 else theme.accent_primary
            draw_card(
                draw,
                [x1, cy + offset_y, x2, cy + card_h + offset_y],
                theme,
                alpha=t_alpha,
                border_color=accent,
            )

            draw_badge(
                draw,
                str(item.get("era", f"#{idx + 1}")),
                (x1 + x2) / 2.0,
                cy + 48 * u + offset_y,
                f_era,
                accent,
                alpha=t_alpha,
                pad_x=16,
                pad_y=7,
            )
            term_y = draw_wrapped_text(
                draw,
                str(item.get("term", "")),
                (x1 + x2) / 2.0,
                cy + 110 * u + offset_y,
                card_w - 36 * u,
                f_term,
                theme.text_primary,
                alpha=t_alpha,
            )
            draw_wrapped_text(
                draw,
                str(item.get("note", "")),
                (x1 + x2) / 2.0,
                term_y + 18 * u,
                card_w - 40 * u,
                f_note,
                theme.text_muted,
                alpha=t_alpha,
            )

            if idx < n - 1:
                arr_p = sub_progress(progress, start_p + 0.08, start_p + 0.24)
                draw_animated_arrow(
                    draw,
                    (x2 + 8 * u, cy + card_h / 2.0),
                    (x2 + gap - 8 * u, cy + card_h / 2.0),
                    arr_p,
                    theme.accent_primary,
                    alpha=t_alpha,
                    width=max(3, int(4 * u)),
                    pulse_phase=time_sec * 1.4 - idx * 0.25,
                )
    else:
        margin_x = w * 0.10
        card_w = w - 2 * margin_x
        avail_h = h - top_y - h * 0.08
        gap = 38 * u
        card_h = min(200 * u, (avail_h - gap * (n - 1)) / n)
        for idx, item in enumerate(steps):
            start_p = 0.12 + idx * (0.58 / max(1, n))
            t_alpha = ease_out_cubic(sub_progress(progress, start_p, start_p + 0.16))
            y1 = top_y + idx * (card_h + gap)
            y2 = y1 + card_h
            accent = theme.accent_gold if idx == n - 1 else theme.accent_primary
            draw_card(draw, [margin_x, y1, margin_x + card_w, y2], theme, alpha=t_alpha, border_color=accent)
            draw_wrapped_text(
                draw,
                f"{item.get('era', '')}  •  {item.get('term', '')}",
                w / 2.0,
                y1 + 26 * u,
                card_w - 48 * u,
                f_term,
                theme.text_primary,
                alpha=t_alpha,
            )
            draw_wrapped_text(
                draw,
                str(item.get("note", "")),
                w / 2.0,
                y1 + 96 * u,
                card_w - 48 * u,
                f_note,
                theme.text_muted,
                alpha=t_alpha,
            )
            if idx < n - 1:
                arr_p = sub_progress(progress, start_p + 0.08, start_p + 0.24)
                draw_animated_arrow(
                    draw,
                    (w / 2.0, y2 + 4 * u),
                    (w / 2.0, y2 + gap - 4 * u),
                    arr_p,
                    theme.accent_primary,
                    alpha=t_alpha,
                )


def render_timeline_scene(
    overlay: Image.Image,
    visual: Dict[str, Any],
    progress: float,
    time_sec: float,
    theme: Theme,
) -> None:
    """Animated historical timeline with staggered milestone cards."""
    w, h = overlay.size
    u = _scale_unit(w, h)
    draw = ImageDraw.Draw(overlay)
    draw_ambient_particles(draw, w, h, time_sec, theme, count=16)

    top_y = _draw_scene_header(draw, w, h, visual, progress, theme)
    milestones: List[Dict[str, str]] = visual.get("milestones", [])
    if not milestones:
        return

    n = len(milestones)
    f_year = load_font(int(30 * u), "mono")
    f_label = load_font(int(26 * u), "rounded")
    f_desc = load_font(int(20 * u), "sans")

    track_y = top_y + (h - top_y) * 0.46
    x_start = w * 0.10
    x_end = w * 0.90

    t_track = ease_in_out_cubic(sub_progress(progress, 0.06, 0.56))
    draw.rounded_rectangle(
        [x_start, track_y - 4 * u, x_end, track_y + 4 * u],
        radius=int(4 * u),
        fill=(255, 255, 255, 40),
    )
    active_x = lerp(x_start, x_end, t_track)
    draw.rounded_rectangle(
        [x_start, track_y - 4 * u, active_x, track_y + 4 * u],
        radius=int(4 * u),
        fill=rgba_with_alpha(theme.accent_primary, 0.95),
    )

    card_w = min(310 * u, (x_end - x_start) / max(1, n) * 0.92)
    card_h = 205 * u

    for idx, m in enumerate(milestones):
        frac = 0.5 if n == 1 else idx / (n - 1)
        nx = lerp(x_start + 55 * u, x_end - 55 * u, frac)
        appear_at = _item_at(m, 0.08 + frac * 0.40)
        t_node = ease_out_back(sub_progress(progress, appear_at, appear_at + 0.16))
        t_alpha = ease_out_cubic(sub_progress(progress, appear_at, appear_at + 0.14))

        above = idx % 2 == 0
        cy_card = (track_y - 48 * u - card_h) if above else (track_y + 48 * u)
        shift = (1.0 - clamp(t_node)) * (-24 * u if above else 24 * u)

        # Connector stem
        if t_alpha > 0.05:
            stem_y1 = track_y
            stem_y2 = (cy_card + card_h) if above else cy_card
            draw.line([(nx, stem_y1), (nx, stem_y2 + shift)], fill=rgba_with_alpha(theme.accent_primary, t_alpha), width=3)

        draw_glow_circle(draw, nx, track_y, 11 * u * clamp(t_node), theme.accent_gold, alpha_scale=t_alpha, rings=2)
        if m.get("icon") and t_alpha > 0.01:
            isz = min(card_w * 0.62, 180 * u)
            icy = (track_y + 40 * u + isz / 2.0) if above else (track_y - 40 * u - isz / 2.0)
            _icon(overlay, m, nx, icy, isz, t_alpha, clamp(t_node), time_sec, theme, theme.accent_primary)

        x1 = nx - card_w / 2.0
        x2 = nx + card_w / 2.0
        draw_card(
            draw,
            [x1, cy_card + shift, x2, cy_card + card_h + shift],
            theme,
            alpha=t_alpha,
            border_color=theme.accent_gold if idx == n - 1 else theme.card_border,
        )
        draw_wrapped_text(
            draw,
            str(m.get("year", "")),
            nx,
            cy_card + 18 * u + shift,
            card_w - 28 * u,
            f_year,
            theme.accent_gold,
            alpha=t_alpha,
        )
        next_y = draw_wrapped_text(
            draw,
            str(m.get("title", "")),
            nx,
            cy_card + 60 * u + shift,
            card_w - 28 * u,
            f_label,
            theme.text_primary,
            alpha=t_alpha,
        )
        draw_wrapped_text(
            draw,
            str(m.get("desc", "")),
            nx,
            next_y + 8 * u,
            card_w - 28 * u,
            f_desc,
            theme.text_muted,
            alpha=t_alpha,
        )


def render_comparison_scene(
    overlay: Image.Image,
    visual: Dict[str, Any],
    progress: float,
    time_sec: float,
    theme: Theme,
) -> None:
    """Side-by-side contrast cards (e.g., Roman numerals vs Hindu-Arabic numerals)."""
    w, h = overlay.size
    u = _scale_unit(w, h)
    draw = ImageDraw.Draw(overlay)
    draw_ambient_particles(draw, w, h, time_sec, theme, count=14)

    top_y = _draw_scene_header(draw, w, h, visual, progress, theme)
    left = visual.get("left", {})
    right = visual.get("right", {})

    t_left = ease_out_cubic(sub_progress(progress, 0.12, 0.34))
    t_right = ease_out_cubic(sub_progress(progress, 0.28, 0.52))
    t_vs = ease_out_back(sub_progress(progress, 0.22, 0.42))

    horizontal = w >= h
    f_label = load_font(int(28 * u), "sans")
    f_big = load_font(int(72 * u), "mono")
    f_desc = load_font(int(24 * u), "sans")

    if horizontal:
        margin_x = w * 0.08
        gap = 96 * u
        card_w = (w - 2 * margin_x - gap) / 2.0
        has_art = bool(left.get("art") or right.get("art"))
        card_h = min(480 * u if not has_art else 700 * u, h - top_y - h * 0.05)
        y1 = top_y + (h - top_y - h * 0.04 - card_h) / 2.0

        # Left card
        lx1 = margin_x - (1.0 - t_left) * 40 * u
        draw_card(draw, [lx1, y1, lx1 + card_w, y1 + card_h], theme, alpha=t_left, border_color=theme.accent_danger)
        draw_badge(draw, str(left.get("tag", "ESKI")), lx1 + card_w / 2.0, y1 + 54 * u, load_font(int(20 * u), "sans"), theme.accent_danger, alpha=t_left)
        draw_wrapped_text(draw, str(left.get("title", "")), lx1 + card_w / 2.0, y1 + 104 * u, card_w - 48 * u, f_label, theme.text_primary, alpha=t_left)
        if left.get("art"):
            _comparison_art(overlay, left, lx1, y1, card_w, card_h, progress, time_sec, theme, t_left, u, f_desc)
        else:
            draw_wrapped_text(draw, str(left.get("hero", "")), lx1 + card_w / 2.0, y1 + 175 * u, card_w - 48 * u, f_big, theme.accent_danger, alpha=t_left)
            draw_wrapped_text(draw, str(left.get("desc", "")), lx1 + card_w / 2.0, y1 + 315 * u, card_w - 56 * u, f_desc, theme.text_muted, alpha=t_left)

        # Right card
        rx1 = margin_x + card_w + gap + (1.0 - t_right) * 40 * u
        draw_card(draw, [rx1, y1, rx1 + card_w, y1 + card_h], theme, alpha=t_right, border_color=theme.accent_success)
        draw_badge(draw, str(right.get("tag", "YANGI")), rx1 + card_w / 2.0, y1 + 54 * u, load_font(int(20 * u), "sans"), theme.accent_success, alpha=t_right)
        draw_wrapped_text(draw, str(right.get("title", "")), rx1 + card_w / 2.0, y1 + 104 * u, card_w - 48 * u, f_label, theme.text_primary, alpha=t_right)
        if right.get("art"):
            _comparison_art(overlay, right, rx1, y1, card_w, card_h, progress, time_sec, theme, t_right, u, f_desc)
        else:
            draw_wrapped_text(draw, str(right.get("hero", "")), rx1 + card_w / 2.0, y1 + 175 * u, card_w - 48 * u, f_big, theme.accent_success, alpha=t_right)
            draw_wrapped_text(draw, str(right.get("desc", "")), rx1 + card_w / 2.0, y1 + 315 * u, card_w - 56 * u, f_desc, theme.text_muted, alpha=t_right)

        # Center animated arrow / VS badge
        draw_animated_arrow(
            draw,
            (lx1 + card_w + 14 * u, y1 + card_h / 2.0),
            (rx1 - 14 * u, y1 + card_h / 2.0),
            sub_progress(progress, 0.25, 0.48),
            theme.accent_gold,
            alpha=clamp(t_vs),
            width=max(4, int(5 * u)),
            pulse_phase=time_sec * 1.5,
        )
    else:
        margin_x = w * 0.08
        card_w = w - 2 * margin_x
        card_h = (h - top_y - h * 0.12) / 2.0 - 24 * u
        for idx, (item, t_a, col) in enumerate([(left, t_left, theme.accent_danger), (right, t_right, theme.accent_success)]):
            y1 = top_y + idx * (card_h + 48 * u)
            draw_card(draw, [margin_x, y1, margin_x + card_w, y1 + card_h], theme, alpha=t_a, border_color=col)
            draw_wrapped_text(draw, str(item.get("title", "")), w / 2.0, y1 + 28 * u, card_w - 40 * u, f_label, theme.text_primary, alpha=t_a)
            draw_wrapped_text(draw, str(item.get("hero", "")), w / 2.0, y1 + 88 * u, card_w - 40 * u, f_big, col, alpha=t_a)
            draw_wrapped_text(draw, str(item.get("desc", "")), w / 2.0, y1 + 195 * u, card_w - 48 * u, f_desc, theme.text_muted, alpha=t_a)


def _comparison_art(overlay: Image.Image, side: Dict[str, Any], x1: float, y1: float, card_w: float, card_h: float,
                    progress: float, time_sec: float, theme: Theme, t_a: float, u: float, f_desc) -> None:
    """Comparison card body: an animated hero illustration + mini icon facts underneath."""
    from src.animation.illustrations import paste_hero

    art = dict(side.get("art") or {})
    name = str(art.pop("name", "prostate_section"))
    facts: List[Dict[str, Any]] = side.get("facts", [])
    art_top = y1 + 140 * u
    art_bottom = y1 + card_h - (150 * u if facts else 30 * u)
    size = max(40.0, min(card_w * 0.62, art_bottom - art_top))
    paste_hero(overlay, name, x1 + card_w / 2.0, art_top + size / 2.0, size, progress, time_sec, theme, art, alpha=t_a)
    if facts:
        draw = ImageDraw.Draw(overlay)
        n = len(facts)
        cell = card_w / n
        isz = 84 * u
        f_fact = load_font(int(21 * u), "sans")
        for i, fact in enumerate(facts):
            at = _item_at(fact, 0.4 + i * 0.08)
            tf = ease_out_cubic(sub_progress(progress, at, at + 0.10)) * t_a
            fx = x1 + cell * (i + 0.5)
            fy = y1 + card_h - 112 * u
            _icon(overlay, fact, fx, fy, isz, tf, ease_out_back(sub_progress(progress, at, at + 0.12)), time_sec, theme,
                  tuple(fact.get("color") or theme.accent_primary))
            draw_wrapped_text(draw, str(fact.get("text", "")), fx, fy + isz / 2.0 + 8 * u, cell - 16 * u, f_fact,
                              theme.text_primary, alpha=tf)


def render_flowchart_scene(
    overlay: Image.Image,
    visual: Dict[str, Any],
    progress: float,
    time_sec: float,
    theme: Theme,
) -> None:
    """Step-by-step algorithmic pipeline with traveling execution pulse."""
    w, h = overlay.size
    u = _scale_unit(w, h)
    draw = ImageDraw.Draw(overlay)
    draw_ambient_particles(draw, w, h, time_sec, theme, count=16)

    top_y = _draw_scene_header(draw, w, h, visual, progress, theme)
    nodes: List[Dict[str, str]] = visual.get("nodes", [])
    if not nodes:
        return

    n = len(nodes)
    f_num = load_font(int(22 * u), "mono")
    f_title = load_font(int(28 * u), "rounded")
    f_desc = load_font(int(21 * u), "sans")

    margin_x = w * 0.06
    gap = 52 * u
    node_w = (w - 2 * margin_x - gap * (n - 1)) / n if w >= h else w * 0.80
    has_icons = any(nd.get("icon") for nd in nodes)
    icon_sz = 150 * u if has_icons else 0.0
    node_h = (310 * u + (icon_sz + 10 * u if has_icons else 0)) if w >= h else (h - top_y - h * 0.10) / n - 30 * u
    node_h = min(node_h, h - top_y - h * 0.06)
    cy = top_y + (h - top_y - h * 0.08 - node_h) / 2.0

    # Active highlighted node cycles smoothly after entrance
    active_idx = int((progress * n * 1.4)) % n

    for idx, node in enumerate(nodes):
        start_p = _item_at(node, 0.10 + idx * (0.45 / max(1, n)))
        t_alpha = ease_out_cubic(sub_progress(progress, start_p, start_p + 0.16))
        t_pop = ease_out_back(sub_progress(progress, start_p, start_p + 0.18))

        if w >= h:
            x1 = margin_x + idx * (node_w + gap)
            y1 = cy + (1.0 - clamp(t_pop)) * 28 * u
        else:
            x1 = (w - node_w) / 2.0
            y1 = top_y + idx * (node_h + 30 * u)

        if has_icons:
            # narration-synced: the step being talked about is the highlighted one
            revealed = [j for j, nd in enumerate(nodes) if progress >= _item_at(nd, 0.10 + j * (0.45 / max(1, n)))]
            active_idx = revealed[-1] if revealed else -1
        is_active = idx == active_idx and (progress > 0.35 or has_icons)
        border = theme.accent_gold if is_active else theme.accent_primary
        draw_card(
            draw,
            [x1, y1, x1 + node_w, y1 + node_h],
            theme,
            alpha=t_alpha,
            border_color=border,
            border_width=4 if is_active else 2,
        )

        # Step circle badge
        cx_badge = x1 + node_w / 2.0
        cy_badge = y1 + 44 * u
        draw_glow_circle(draw, cx_badge, cy_badge, 22 * u, border, alpha_scale=t_alpha, rings=2 if is_active else 1)
        num_txt = f"0{idx + 1}"
        nb = draw.textbbox((0, 0), num_txt, font=f_num)
        draw.text(
            (cx_badge - (nb[2] - nb[0]) / 2.0, cy_badge - (nb[3] - nb[1]) / 2.0 - nb[1] * 0.4),
            num_txt,
            font=f_num,
            fill=(10, 15, 28, int(255 * t_alpha)),
        )

        if has_icons and t_alpha > 0.01:
            _icon(overlay, node, cx_badge, y1 + 84 * u + icon_sz / 2.0, icon_sz, t_alpha, clamp(t_pop), time_sec, theme, border)
        next_y = draw_wrapped_text(
            draw,
            str(node.get("title", "")),
            cx_badge,
            y1 + 92 * u + (icon_sz + 14 * u if has_icons else 0),
            node_w - 32 * u,
            f_title,
            theme.text_primary,
            alpha=t_alpha,
        )
        draw_wrapped_text(
            draw,
            str(node.get("desc", "")),
            cx_badge,
            next_y + 16 * u,
            node_w - 32 * u,
            f_desc,
            theme.text_muted,
            alpha=t_alpha,
        )

        if idx < n - 1 and w >= h:
            draw_animated_arrow(
                draw,
                (x1 + node_w + 6 * u, y1 + node_h / 2.0),
                (x1 + node_w + gap - 6 * u, y1 + node_h / 2.0),
                sub_progress(progress, start_p + 0.08, start_p + 0.24),
                theme.accent_primary,
                alpha=t_alpha,
                pulse_phase=time_sec * 1.6 - idx * 0.3,
            )


def render_grid_scene(
    overlay: Image.Image,
    visual: Dict[str, Any],
    progress: float,
    time_sec: float,
    theme: Theme,
) -> None:
    """2x2 or 4-card grid showing real-world impact domains with live indicators."""
    w, h = overlay.size
    u = _scale_unit(w, h)
    draw = ImageDraw.Draw(overlay)
    draw_ambient_particles(draw, w, h, time_sec, theme, count=18)

    top_y = _draw_scene_header(draw, w, h, visual, progress, theme)
    items: List[Dict[str, str]] = visual.get("items", [])
    if not items:
        return

    cols = 2 if (len(items) >= 3) else max(1, len(items))
    rows = math.ceil(len(items) / cols)
    margin_x = w * 0.08
    gap_x = 34 * u
    gap_y = 28 * u
    card_w = (w - 2 * margin_x - gap_x * (cols - 1)) / cols
    avail_h = h - top_y - h * 0.08
    card_h = min(260 * u, (avail_h - gap_y * (rows - 1)) / rows)

    f_tag = load_font(int(19 * u), "mono")
    f_title = load_font(int(30 * u), "rounded")
    f_desc = load_font(int(22 * u), "sans")
    accents = [theme.accent_primary, theme.accent_gold, theme.accent_success, theme.accent_secondary]

    for idx, item in enumerate(items):
        r = idx // cols
        c = idx % cols
        start_p = _item_at(item, 0.10 + idx * 0.11)
        t_alpha = ease_out_cubic(sub_progress(progress, start_p, start_p + 0.18))
        t_pop = ease_out_back(sub_progress(progress, start_p, start_p + 0.20))

        x1 = margin_x + c * (card_w + gap_x)
        y1 = top_y + r * (card_h + gap_y) + (1.0 - clamp(t_pop)) * 25 * u
        col = accents[idx % len(accents)]
        draw_card(draw, [x1, y1, x1 + card_w, y1 + card_h], theme, alpha=t_alpha, border_color=col)

        icon_sz = min(card_h * 0.66, 170 * u)
        has_icon = bool(item.get("icon"))
        if has_icon and t_alpha > 0.01:
            _icon(overlay, item, x1 + card_w - 30 * u - icon_sz / 2.0, y1 + card_h / 2.0, icon_sz, t_alpha,
                  clamp(t_pop), time_sec, theme, col)
        text_w = card_w - 68 * u - (icon_sz + 20 * u if has_icon else 0)
        # Animated mini indicator bar at top-right of card
        bar_x = x1 + card_w - 92 * u
        bar_y = y1 + 32 * u
        for b in (range(0) if has_icon else range(4)):
            bh = (10 + 18 * (0.5 + 0.5 * math.sin(time_sec * 4.0 + idx + b * 0.9))) * u
            draw.rounded_rectangle(
                [bar_x + b * 14 * u, bar_y + (28 * u - bh), bar_x + (b * 14 + 8) * u, bar_y + 28 * u],
                radius=int(3 * u),
                fill=rgba_with_alpha(col, t_alpha),
            )

        draw_badge(
            draw,
            str(item.get("tag", f"0{idx + 1}")),
            x1 + 34 * u,
            y1 + 42 * u,
            f_tag,
            col,
            alpha=t_alpha,
            pad_x=14,
            pad_y=6,
            align="left",
        )
        next_y = draw_wrapped_text(
            draw,
            str(item.get("title", "")),
            x1 + 34 * u,
            y1 + 88 * u,
            text_w,
            f_title,
            theme.text_primary,
            align="left",
            alpha=t_alpha,
        )
        draw_wrapped_text(
            draw,
            str(item.get("desc", "")),
            x1 + 34 * u,
            next_y + 12 * u,
            text_w,
            f_desc,
            theme.text_muted,
            align="left",
            alpha=t_alpha,
        )


def render_outro_scene(
    overlay: Image.Image,
    visual: Dict[str, Any],
    progress: float,
    time_sec: float,
    theme: Theme,
) -> None:
    """Clean closing summary and sign-off card."""
    w, h = overlay.size
    u = _scale_unit(w, h)
    draw = ImageDraw.Draw(overlay)
    draw_ambient_particles(draw, w, h, time_sec, theme, count=22)

    t_main = ease_out_cubic(sub_progress(progress, 0.05, 0.30))
    cx, cy = w / 2.0, h * 0.44

    card_w = min(w * 0.78, 1280 * u)
    card_h = min(h * 0.56, 540 * u)
    draw_card(
        draw,
        [cx - card_w / 2.0, cy - card_h / 2.0, cx + card_w / 2.0, cy + card_h / 2.0],
        theme,
        alpha=t_main,
        border_color=theme.accent_gold,
        border_width=3,
    )

    if visual.get("badge"):
        draw_badge(
            draw,
            str(visual["badge"]).upper(),
            cx,
            cy - card_h / 2.0 + 58 * u,
            load_font(int(22 * u), "sans"),
            theme.accent_gold,
            alpha=t_main,
        )

    f_title = load_font(int(56 * u), "rounded")
    next_y = draw_wrapped_text(
        draw,
        str(visual.get("title", "Xulosa")),
        cx,
        cy - card_h / 2.0 + 110 * u,
        card_w - 90 * u,
        f_title,
        theme.text_primary,
        alpha=t_main,
    )

    f_sub = load_font(int(28 * u), "sans")
    t_sub = ease_out_cubic(sub_progress(progress, 0.20, 0.48))
    draw_wrapped_text(
        draw,
        str(visual.get("subtitle", "")),
        cx,
        next_y + 24 * u,
        card_w - 110 * u,
        f_sub,
        theme.text_muted,
        alpha=t_sub,
    )

    takeaways: List[str] = visual.get("takeaways", [])
    if takeaways:
        f_chip = load_font(int(22 * u), "sans")
        chip_y = cy + card_h / 2.0 - 78 * u
        spacing = card_w / (len(takeaways) + 1)
        icons = visual.get("takeaway_icons") or []
        for i, label in enumerate(takeaways):
            t_chip = ease_out_cubic(sub_progress(progress, 0.18 + i * 0.08, 0.36 + i * 0.08))
            if i < len(icons) and icons[i]:
                isz = 150 * u
                _icon(overlay, {"icon": icons[i]}, (cx - card_w / 2.0) + spacing * (i + 1), chip_y - 40 * u - isz / 2.0,
                      isz, t_chip, ease_out_back(sub_progress(progress, 0.18 + i * 0.08, 0.40 + i * 0.08)), time_sec, theme,
                      theme.accent_primary)
            draw_badge(
                draw,
                str(label),
                (cx - card_w / 2.0) + spacing * (i + 1),
                chip_y,
                f_chip,
                theme.accent_primary,
                alpha=t_chip,
            )


def render_stat_chart_scene(
    overlay: Image.Image,
    visual: Dict[str, Any],
    progress: float,
    time_sec: float,
    theme: Theme,
) -> None:
    """Animated metrics + horizontal bar comparison chart."""
    w, h = overlay.size
    u = _scale_unit(w, h)
    draw = ImageDraw.Draw(overlay)
    draw_ambient_particles(draw, w, h, time_sec, theme, count=18)

    top_y = _draw_scene_header(draw, w, h, visual, progress, theme)
    bars: List[Dict[str, Any]] = visual.get("bars", [])
    if not bars:
        return

    max_val = max(1.0, max(float(b.get("max") or b.get("value", 1)) for b in bars))
    accents = [theme.accent_primary, theme.accent_gold, theme.accent_success, theme.accent_secondary]
    margin_x = w * 0.10
    card_w = w - 2 * margin_x
    row_h = min(110 * u, (h - top_y - h * 0.14) / max(1, len(bars)))

    f_lbl = load_font(int(26 * u), "rounded")
    f_val = load_font(int(26 * u), "mono")
    has_icons = any(b.get("icon") for b in bars)
    if has_icons:
        row_h = min(150 * u, (h - top_y - h * 0.08) / max(1, len(bars)))
    icon_col = (row_h * 0.86 + 24 * u) if has_icons else 0.0
    card_y2 = top_y + row_h * len(bars) + 28 * u
    draw_card(draw, [margin_x, top_y, margin_x + card_w, card_y2], theme, border_color=theme.accent_primary)

    for idx, bar in enumerate(bars):
        col = accents[idx % len(accents)]
        at = _item_at(bar, 0.08 + idx * 0.09)
        t_bar = ease_out_cubic(sub_progress(progress, at, at + (0.47 if bar.get("at") is None else 0.16)))
        val = float(bar.get("value", 0))
        ratio = clamp(val / max_val, 0.05, 1.0)
        suffix = str(bar.get("suffix", ""))
        ry = top_y + 24 * u + idx * row_h

        # narration-synced rows stay hidden until they are talked about
        t_row = ease_out_cubic(sub_progress(progress, at - 0.02, at + 0.06)) if bar.get("at") is not None else 1.0
        if t_row <= 0.01:
            continue
        if has_icons:
            _icon(overlay, bar, margin_x + 32 * u + row_h * 0.43, ry + row_h * 0.38, row_h * 0.80, t_row,
                  ease_out_back(sub_progress(progress, at, at + 0.12)), time_sec, theme, col)
        draw_wrapped_text(draw, str(bar.get("label", "")), margin_x + 32 * u + icon_col, ry, card_w * 0.65 - icon_col, f_lbl, theme.text_primary, align="left", alpha=t_row)
        disp = f"{val * t_bar:.1f}{suffix}" if not val.is_integer() else f"{int(round(val * t_bar))}{suffix}"
        draw_wrapped_text(draw, disp, margin_x + card_w - 32 * u, ry, card_w * 0.3, f_val, col, align="right", alpha=t_row)

        bar_x1 = margin_x + 32 * u + icon_col
        bar_x2 = margin_x + card_w - 32 * u
        bar_y1 = ry + 38 * u
        bar_y2 = bar_y1 + 22 * u
        # Track contrasts with the theme: dark slate on dark themes, soft grey on light ones
        light_bg = sum(theme.bg_top) / 3.0 > 160
        track = (*theme.text_muted, 70) if light_bg else (15, 23, 42, 220)
        draw.rounded_rectangle([bar_x1, bar_y1, bar_x2, bar_y2], radius=int(11 * u), fill=track)
        fill_w = max(24 * u, (bar_x2 - bar_x1) * ratio * t_bar)
        draw.rounded_rectangle([bar_x1, bar_y1, bar_x1 + fill_w, bar_y2], radius=int(11 * u), fill=rgba_with_alpha(col, 0.95))


def render_code_demo_scene(
    overlay: Image.Image,
    visual: Dict[str, Any],
    progress: float,
    time_sec: float,
    theme: Theme,
) -> None:
    """Clean code-terminal explainer card with progressive line reveal."""
    w, h = overlay.size
    u = _scale_unit(w, h)
    draw = ImageDraw.Draw(overlay)
    draw_ambient_particles(draw, w, h, time_sec, theme, count=14)

    top_y = _draw_scene_header(draw, w, h, visual, progress, theme)
    lines: List[Any] = visual.get("lines", [])
    card_w = min(w * 0.84, 1280 * u)
    card_x = (w - card_w) / 2.0
    card_h = min(h - top_y - h * 0.12, max(240 * u, (len(lines) + 2) * 52 * u))
    draw_card(draw, [card_x, top_y, card_x + card_w, top_y + card_h], theme, border_color=theme.accent_primary)

    f_head = load_font(int(20 * u), "mono")
    f_code = load_font(int(24 * u), "mono")
    draw_wrapped_text(draw, str(visual.get("filename", "algorithm.py")), card_x + 28 * u, top_y + 18 * u, card_w - 60 * u, f_head, theme.text_muted, align="left")

    cur_y = top_y + 64 * u
    for idx, raw in enumerate(lines):
        code_str = str(raw.get("code", "")) if isinstance(raw, dict) else str(raw)
        is_hl = isinstance(raw, dict) and bool(raw.get("highlight"))
        t_line = ease_out_cubic(sub_progress(progress, 0.08 + idx * 0.11, 0.24 + idx * 0.11))
        col = theme.accent_gold if is_hl else theme.text_primary
        cur_y = draw_wrapped_text(draw, f"{idx + 1}  {code_str}", card_x + 28 * u, cur_y, card_w - 56 * u, f_code, col, align="left", alpha=max(0.25, t_line)) + 8 * u

    output = visual.get("output")
    if output:
        t_out = ease_out_cubic(sub_progress(progress, 0.55, 0.78))
        draw_wrapped_text(draw, f"Natija: {output}", card_x + 28 * u, top_y + card_h - 48 * u, card_w - 56 * u, f_code, theme.accent_success, align="left", alpha=t_out)


SceneRenderer = Callable[[Image.Image, Dict[str, Any], float, float, Theme], None]

def render_illustrated_scene(
    overlay: Image.Image,
    visual: Dict[str, Any],
    progress: float,
    time_sec: float,
    theme: Theme,
) -> None:
    """Large animated illustration of what is being said + bullets that appear with the narration."""
    from src.animation.illustrations import paste_hero

    w, h = overlay.size
    u = _scale_unit(w, h)
    draw = ImageDraw.Draw(overlay)
    draw_ambient_particles(draw, w, h, time_sec, theme, count=12)
    top_y = _draw_scene_header(draw, w, h, visual, progress, theme)
    sub = visual.get("subheading")
    if sub:
        t_sub = ease_out_cubic(sub_progress(progress, 0.04, 0.20))
        top_y = draw_wrapped_text(draw, str(sub), w / 2.0, top_y - 10 * u, w * 0.80, load_font(int(28 * u), "sans"),
                                  theme.text_muted, alpha=t_sub) + 18 * u

    bullets: List[Dict[str, Any]] = visual.get("bullets", [])
    art = dict(visual.get("art") or {})
    name = str(art.pop("name", "anatomy"))
    bottom = h * 0.95
    art_x1, art_x2 = w * 0.05, (w * 0.50 if bullets else w * 0.95)
    t_art = ease_out_cubic(sub_progress(progress, 0.0, 0.14))
    draw_card(draw, [art_x1, top_y, art_x2, bottom], theme, alpha=t_art, border_color=theme.card_border)
    size = min(art_x2 - art_x1, bottom - top_y) - 30 * u
    paste_hero(overlay, name, (art_x1 + art_x2) / 2.0, (top_y + bottom) / 2.0, size, progress, time_sec, theme, art,
               alpha=t_art)

    if not bullets:
        return
    n = len(bullets)
    bx1, bx2 = w * 0.53, w * 0.95
    gap = 22 * u
    row_h = min(230 * u, (bottom - top_y - gap * (n - 1)) / n)
    y0 = top_y + (bottom - top_y - (row_h * n + gap * (n - 1))) / 2.0
    f_title = load_font(int(32 * u), "rounded")
    f_desc = load_font(int(23 * u), "sans")
    accents = [theme.accent_primary, theme.accent_gold, theme.accent_success, theme.accent_secondary]
    ats = [_item_at(b, 0.12 + i * (0.6 / max(1, n))) for i, b in enumerate(bullets)]
    active = max([i for i, a in enumerate(ats) if progress >= a] or [-1])
    for i, b in enumerate(bullets):
        at = ats[i]
        t_a = ease_out_cubic(sub_progress(progress, at, at + 0.07))
        if t_a <= 0.01:
            continue
        t_pop = ease_out_back(sub_progress(progress, at, at + 0.10))
        col = tuple(b.get("color") or accents[i % len(accents)])
        y1 = y0 + i * (row_h + gap)
        dx = (1.0 - t_a) * 40 * u
        draw_card(draw, [bx1 + dx, y1, bx2 + dx, y1 + row_h], theme, alpha=t_a,
                  border_color=col if i == active else theme.card_border, border_width=4 if i == active else 2)
        isz = row_h * 0.78
        has_icon = _icon(overlay, b, bx1 + dx + 20 * u + isz / 2.0, y1 + row_h / 2.0, isz, t_a, t_pop, time_sec, theme, col)
        tx = bx1 + dx + (isz + 44 * u if has_icon else 30 * u)
        tw = bx2 + dx - tx - 24 * u
        f_t = f_title
        title_h = draw.textbbox((0, 0), "Ag", font=f_t)[3]
        desc = str(b.get("desc", ""))
        block = title_h + (12 * u + 2 * f_desc.size * 1.25 if desc else 0)
        ty = y1 + (row_h - block) / 2.0
        ny = draw_wrapped_text(draw, str(b.get("title", "")), tx, ty, tw, f_t, theme.text_primary, align="left", alpha=t_a)
        if desc:
            draw_wrapped_text(draw, desc, tx, ny + 8 * u, tw, f_desc, theme.text_muted, align="left", alpha=t_a)


SCENE_RENDERERS: Dict[str, SceneRenderer] = {
    "illustrated": render_illustrated_scene,
    "title": render_title_scene,
    "etymology": render_etymology_scene,
    "timeline": render_timeline_scene,
    "comparison": render_comparison_scene,
    "flowchart": render_flowchart_scene,
    "grid": render_grid_scene,
    "stat_chart": render_stat_chart_scene,
    "code_demo": render_code_demo_scene,
    "outro": render_outro_scene,
}
