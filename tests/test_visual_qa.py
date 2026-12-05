"""Regression tests for full-frame foreign-text leak QA (PROJECT_RULES Rule 13)."""

import numpy as np

from src.visual_qa import detect_perimeter_leaks_on_frames, summarize_leaks

H, W = 270, 480
BLUE = (33, 80, 159)


def _white(n=1):
    return np.full((n, H, W, 3), 255, dtype=np.uint8)


def test_full_frame_catches_edge_letters_outside_narrow_ring():
    # Bounce pushed an "H" to the far left edge; mask only covers the center.
    fr = _white()
    fr[0, 215:235, 5:20] = BLUE
    mask = [(100, 210, 380, 270)]
    ring = detect_perimeter_leaks_on_frames(fr, "s", 0.0, 25, mask, border_px=40, ignore_top_y=27)
    full = detect_perimeter_leaks_on_frames(fr, "s", 0.0, 25, mask, border_px=None, ignore_top_y=27)
    assert ring == []  # old ring-only audit was blind to it
    assert len(full) == 1 and full[0].side == "left"


def test_text_ink_inside_diagram_ignore_box_next_to_mask_is_flagged():
    # Clipped "L" sliver hides inside a diagram zone right next to the mask edge.
    fr = _white()
    fr[0, 80:120, 240:246] = BLUE
    mask = [(246, 60, 480, 200)]
    ignore = [(0, 30, 246, 270)]
    blind = detect_perimeter_leaks_on_frames(
        fr, "s", 0.0, 25, mask, border_px=None, ignore_top_y=27, ignore_boxes=ignore
    )
    guarded = detect_perimeter_leaks_on_frames(
        fr, "s", 0.0, 25, mask, border_px=None, ignore_top_y=27, ignore_boxes=ignore, text_colors=(BLUE,)
    )
    assert blind == []
    assert guarded and "text-ink" in guarded[0].detail


def test_diagram_ink_far_from_mask_and_exempt_boxes_pass():
    fr = _white()
    fr[0, 150:200, 20:60] = BLUE  # blue diagram part far from the mask
    fr[0, 80:120, 240:246] = BLUE  # verified non-text part near the mask
    out = detect_perimeter_leaks_on_frames(
        fr, "s", 0.0, 25, [(246, 60, 480, 200)], border_px=None, ignore_top_y=27,
        ignore_boxes=[(0, 30, 246, 270)], text_colors=(BLUE,), ink_exempt_boxes=[(230, 70, 246, 130)],
    )
    assert out == []


def test_timed_mask_covers_only_its_frames():
    frames = _white(3)
    frames[:, 215:235, 5:20] = BLUE
    out = detect_perimeter_leaks_on_frames(
        frames, "s", 1.0, 25, [(100, 210, 380, 270)], border_px=None, ignore_top_y=27,
        timed_mask_boxes=[(1.0, 1.04, (0, 200, 100, 270))],
    )
    assert [f.frame_idx for f in out] == [2]
    assert len(summarize_leaks(out)) == 1
