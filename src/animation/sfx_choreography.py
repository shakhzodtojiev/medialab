"""Animation-locked SFX choreography matching Remotion TSX motion formulas."""

from __future__ import annotations

from typing import Any, Dict, List, Mapping, Optional, Sequence

from src.animation.sfx import SFXCue, SFXGenerator

# Must stay strictly synchronized with `SLIDE_FRAMES` in studio/src/compositions/ViralExplainer.tsx.
SLIDE_TRANSITION_FRAMES = 12

# Acoustic envelope peak offsets (seconds after cue start) from SFXGenerator synthesizers.
RISER_CREST_OFFSET_SEC = 0.677   # 0.72s * 0.94
WHOOSH_PEAK_OFFSET_SEC = 0.185   # 0.42s * 0.44


def _clamp(val: float, lo: float, hi: float) -> float:
    return max(lo, min(hi, float(val)))


def _spread_pan(index: int, count: int, limit: float = 0.5) -> float:
    if count <= 1:
        return 0.0
    pos = (index / (count - 1)) * 2.0 - 1.0
    return round(pos * limit, 2)


def _add_cue(
    cues: List[SFXCue],
    *,
    kind: str,
    time_sec: float,
    total_dur: float,
    gain: float,
    pan: float = 0.0,
) -> None:
    if kind not in SFXGenerator.SUPPORTED_KINDS:
        raise ValueError(f"Unsupported SFX kind '{kind}'. Allowed: {SFXGenerator.SUPPORTED_KINDS}")
    # Keep cues within safe audio bounds so no synth tail clips hard at video end.
    max_t = max(0.02, total_dur - 0.14)
    clamped_t = round(_clamp(time_sec, 0.0, max_t), 4)
    cues.append(
        SFXCue(
            kind=kind,
            time_sec=clamped_t,
            gain=_clamp(gain, 0.05, 1.0),
            pan=_clamp(pan, -1.0, 1.0),
        )
    )


def _parse_explicit_events(
    events: Sequence[Mapping[str, Any]],
    *,
    start_sec: float,
    dur_sec: float,
    fps: int,
    total_dur: float,
) -> List[SFXCue]:
    cues: List[SFXCue] = []
    for ev in events:
        kind = str(ev.get("kind", "pop"))
        gain = float(ev.get("gain", 0.45))
        pan = float(ev.get("pan", 0.0))
        if "p" in ev:
            rel_t = float(ev["p"]) * dur_sec
        elif "frame" in ev:
            rel_t = float(ev["frame"]) / float(fps)
        else:
            rel_t = float(ev.get("offset", 0.0))
        _add_cue(cues, kind=kind, time_sec=start_sec + rel_t, total_dur=total_dur, gain=gain, pan=pan)
    return cues


def _choreograph_hook(
    t0: float, dur: float, fps: int, _scene_idx: int, _vis: Mapping[str, Any], total: float
) -> List[SFXCue]:
    cues: List[SFXCue] = []
    # Phone + left hero card entrance (`centerEnter` at frame 0, left cards at 6f & 14f).
    _add_cue(cues, kind="sub_drop", time_sec=t0 + 0.02, total_dur=total, gain=0.58, pan=0.0)
    _add_cue(cues, kind="pop", time_sec=t0 + 6.0 / fps + 0.02, total_dur=total, gain=0.38, pan=-0.45)
    _add_cue(cues, kind="pop", time_sec=t0 + 14.0 / fps + 0.02, total_dur=total, gain=0.38, pan=-0.45)
    _add_cue(cues, kind="tick", time_sec=t0 + (4.0 + 3.0 * 5.0) / fps, total_dur=total, gain=0.22, pan=0.0)
    # `heartFocus = smoothRamp(p, 0.34, 0.44)`
    _add_cue(cues, kind="chime", time_sec=t0 + 0.36 * dur, total_dur=total, gain=0.45, pan=0.0)
    # Golden dashed bridge path `lineDash = interpolate(p, [0.48, 0.78])`
    _add_cue(cues, kind="whoosh", time_sec=t0 + 0.48 * dur, total_dur=total, gain=0.48, pan=0.15)
    # `xorazmFocus = smoothRamp(p, 0.62, 0.78)` & 2026 -> 826-YIL year card reveal
    _add_cue(cues, kind="shimmer", time_sec=t0 + 0.68 * dur, total_dur=total, gain=0.52, pan=0.45)
    return cues


def _choreograph_title(
    t0: float, dur: float, fps: int, scene_idx: int, vis: Mapping[str, Any], total: float
) -> List[SFXCue]:
    cues: List[SFXCue] = []
    if scene_idx == 0:
        _add_cue(cues, kind="sub_drop", time_sec=t0 + 0.02, total_dur=total, gain=0.55, pan=0.0)
    _add_cue(cues, kind="shimmer", time_sec=t0 + (0.10 if scene_idx == 0 else 0.38), total_dur=total, gain=0.46, pan=0.0)
    metrics = vis.get("metrics") or []
    for idx, _ in enumerate(metrics):
        rel = (8.0 + idx * 8.0) / fps + 0.02
        if rel < dur - 0.35:
            _add_cue(
                cues,
                kind="pop",
                time_sec=t0 + rel,
                total_dur=total,
                gain=0.38,
                pan=_spread_pan(idx, len(metrics), 0.42),
            )
    return cues


def _choreograph_etymology(
    t0: float, dur: float, fps: int, scene_idx: int, vis: Mapping[str, Any], total: float
) -> List[SFXCue]:
    cues: List[SFXCue] = []
    steps = vis.get("steps") or []
    count = max(len(steps), 1)
    start_i = 0 if scene_idx == 0 else 1
    if scene_idx == 0:
        _add_cue(cues, kind="chime", time_sec=t0 + 0.04, total_dur=total, gain=0.46, pan=0.0)
    for idx in range(start_i, count):
        rel = (idx * 12.0) / fps + 0.02
        if rel < dur - 0.30:
            is_last = idx == count - 1
            _add_cue(
                cues,
                kind="shimmer" if is_last else "pop",
                time_sec=t0 + rel,
                total_dur=total,
                gain=0.52 if is_last else 0.42,
                pan=_spread_pan(idx, count, 0.48),
            )
    return cues


def _choreograph_comparison(
    t0: float, dur: float, fps: int, scene_idx: int, vis: Mapping[str, Any], total: float, *, is_numeral: bool
) -> List[SFXCue]:
    cues: List[SFXCue] = []
    if scene_idx == 0:
        _add_cue(cues, kind="pop", time_sec=t0 + 0.04, total_dur=total, gain=0.42, pan=-0.48)
    # Right card spring (`rEnter = spring(frame - 6)`)
    r_rel = 6.0 / fps + 0.02
    if r_rel < dur - 0.50:
        _add_cue(cues, kind="pop", time_sec=t0 + r_rel, total_dur=total, gain=0.44, pan=0.48)
    if is_numeral:
        # Red X cross slash `crossProgress = interpolate(p, [0.38, 0.56])`
        slash_start = max(0.32 * dur, 0.42 * dur - WHOOSH_PEAK_OFFSET_SEC)
        _add_cue(cues, kind="whoosh", time_sec=t0 + slash_start, total_dur=total, gain=0.52, pan=-0.45)
        _add_cue(cues, kind="impact", time_sec=t0 + 0.52 * dur, total_dur=total, gain=0.58, pan=-0.45)
    # Callout / `ax^2 + bx = c` formula reveal `algFocus = smoothRamp(p, 0.58, 0.72)`
    if is_numeral or vis.get("callout"):
        _add_cue(cues, kind="shimmer", time_sec=t0 + 0.62 * dur, total_dur=total, gain=0.50, pan=0.0)
        _add_cue(cues, kind="chime", time_sec=t0 + 0.67 * dur, total_dur=total, gain=0.40, pan=0.25)
    return cues


def _choreograph_route_timeline(
    t0: float, dur: float, _fps: int, scene_idx: int, vis: Mapping[str, Any], total: float, *, is_route: bool
) -> List[SFXCue]:
    cues: List[SFXCue] = []
    items = (vis.get("stops") if is_route else vis.get("milestones")) or vis.get("stops") or vis.get("milestones") or []
    count = max(len(items), 1)
    if is_route and count == 4:
        thresholds = [0.0, 0.42, 0.64, 0.78]
    elif count > 1:
        thresholds = [(i / (count - 1)) * 0.78 for i in range(count)]
    else:
        thresholds = [0.0]

    # Route trace whoosh during early path sweep
    if dur >= 3.0:
        whoosh_rel = max(0.25, 0.18 * dur - WHOOSH_PEAK_OFFSET_SEC)
        _add_cue(cues, kind="whoosh", time_sec=t0 + whoosh_rel, total_dur=total, gain=0.42, pan=-0.25)

    for idx, th in enumerate(thresholds):
        if idx == 0 and scene_idx > 0 and th < 0.15:
            continue
        is_last = idx == len(thresholds) - 1 and len(thresholds) > 1
        pan = _spread_pan(idx, len(thresholds), 0.55)
        if is_last:
            _add_cue(cues, kind="shimmer", time_sec=t0 + th * dur, total_dur=total, gain=0.54, pan=pan)
            _add_cue(cues, kind="chime", time_sec=t0 + (th + 0.03) * dur, total_dur=total, gain=0.40, pan=pan)
        else:
            _add_cue(cues, kind="pop", time_sec=t0 + th * dur, total_dur=total, gain=0.48, pan=pan)
    return cues


def _choreograph_turing_flowchart(
    t0: float, dur: float, fps: int, scene_idx: int, vis: Mapping[str, Any], total: float, *, is_turing: bool
) -> List[SFXCue]:
    cues: List[SFXCue] = []
    nodes = vis.get("nodes") or []
    node_count = max(len(nodes), 3 if is_turing else 1)
    start_i = 0 if scene_idx == 0 else 1
    for idx in range(start_i, node_count):
        rel = (idx * 10.0) / fps + 0.02
        if rel < dur - 0.35:
            _add_cue(
                cues,
                kind="pop",
                time_sec=t0 + rel,
                total_dur=total,
                gain=0.38,
                pan=_spread_pan(idx, node_count, 0.48),
            )
    if is_turing or vis.get("show_tape"):
        # Scrolling tape shift = frame * 2.2 px; each 76px bit crosses center head every `76 / (2.2 * fps)` s.
        cell_sec = 76.0 / (2.2 * float(fps))
        k = 1
        while True:
            rel = k * cell_sec
            if rel > dur - 0.68:
                break
            if rel >= 0.90:
                _add_cue(cues, kind="tick", time_sec=t0 + rel, total_dur=total, gain=0.22, pan=0.0)
            k += 1
    elif node_count >= 2:
        last_rel = ((node_count - 1) * 10.0) / fps + 0.14
        if last_rel < dur - 0.30:
            _add_cue(cues, kind="chime", time_sec=t0 + last_rel, total_dur=total, gain=0.40, pan=0.45)
    return cues


def _choreograph_modern_apps(
    t0: float, dur: float, _fps: int, _scene_idx: int, _vis: Mapping[str, Any], total: float
) -> List[SFXCue]:
    cues: List[SFXCue] = []
    # Panel 1 (Maps route p=0.04..0.44, left=-0.55)
    _add_cue(cues, kind="whoosh", time_sec=t0 + max(0.32, 0.08 * dur), total_dur=total, gain=0.42, pan=-0.50)
    _add_cue(cues, kind="pop", time_sec=t0 + 0.39 * dur, total_dur=total, gain=0.46, pan=-0.50)
    # Panel 2 (Search focus p=0.40..0.76 & typing p=0.42..0.68, center=0.0)
    _add_cue(cues, kind="pop", time_sec=t0 + 0.45 * dur, total_dur=total, gain=0.44, pan=0.0)
    for type_p in (0.50, 0.55, 0.60):
        _add_cue(cues, kind="tick", time_sec=t0 + type_p * dur, total_dur=total, gain=0.22, pan=0.0)
    _add_cue(cues, kind="chime", time_sec=t0 + 0.66 * dur, total_dur=total, gain=0.44, pan=0.0)
    # Panel 3 (AI neural mesh f2=0.66..1.0, right=+0.55)
    _add_cue(cues, kind="shimmer", time_sec=t0 + 0.72 * dur, total_dur=total, gain=0.55, pan=0.52)
    _add_cue(cues, kind="chime", time_sec=t0 + 0.76 * dur, total_dur=total, gain=0.40, pan=0.52)
    return cues


def _choreograph_grid(
    t0: float, dur: float, fps: int, scene_idx: int, vis: Mapping[str, Any], total: float
) -> List[SFXCue]:
    cues: List[SFXCue] = []
    items = vis.get("items") or []
    start_i = 0 if scene_idx == 0 else 1
    for idx in range(start_i, len(items)):
        rel = (idx * 8.0) / fps + 0.02
        if rel < dur - 0.30:
            _add_cue(
                cues,
                kind="pop",
                time_sec=t0 + rel,
                total_dur=total,
                gain=0.40,
                pan=_spread_pan(idx, len(items), 0.5),
            )
    return cues


def _choreograph_stat_chart(
    t0: float, dur: float, fps: int, scene_idx: int, vis: Mapping[str, Any], total: float
) -> List[SFXCue]:
    cues: List[SFXCue] = []
    metrics = vis.get("metrics") or []
    start_i = 0 if scene_idx == 0 else 1
    for idx in range(start_i, len(metrics)):
        rel = (idx * 8.0) / fps + 0.02
        if rel < dur - 0.45:
            _add_cue(
                cues,
                kind="pop",
                time_sec=t0 + rel,
                total_dur=total,
                gain=0.38,
                pan=_spread_pan(idx, len(metrics), 0.45),
            )
    bars = vis.get("bars") or []
    for idx, _ in enumerate(bars):
        # Bars fill over `p = 0.1 + idx * 0.08 -> 0.52 + idx * 0.08`.
        end_p = min(0.84, 0.50 + idx * 0.08)
        _add_cue(cues, kind="tick", time_sec=t0 + end_p * dur, total_dur=total, gain=0.26, pan=0.0)
    if vis.get("insight"):
        _add_cue(cues, kind="shimmer", time_sec=t0 + 0.58 * dur, total_dur=total, gain=0.48, pan=0.0)
    return cues


def _choreograph_code_demo(
    t0: float, dur: float, _fps: int, scene_idx: int, vis: Mapping[str, Any], total: float
) -> List[SFXCue]:
    cues: List[SFXCue] = []
    if scene_idx == 0:
        _add_cue(cues, kind="pop", time_sec=t0 + 0.04, total_dur=total, gain=0.40, pan=0.0)
    lines = vis.get("lines") or []
    for idx, _ in enumerate(lines):
        # Line fade start `startP = 0.08 + idx * 0.11`.
        line_t = (0.08 + idx * 0.11) * dur
        if scene_idx > 0 and line_t < 0.28:
            continue
        if line_t < dur - 0.35:
            _add_cue(cues, kind="tick", time_sec=t0 + line_t, total_dur=total, gain=0.26, pan=-0.15)
    if vis.get("output"):
        _add_cue(cues, kind="chime", time_sec=t0 + 0.60 * dur, total_dur=total, gain=0.48, pan=0.20)
        _add_cue(cues, kind="shimmer", time_sec=t0 + 0.64 * dur, total_dur=total, gain=0.36, pan=0.20)
    return cues


def _choreograph_concept(
    t0: float, dur: float, _fps: int, scene_idx: int, vis: Mapping[str, Any], total: float
) -> List[SFXCue]:
    from src.animation.semantic_objects import SEMANTIC_OBJECTS

    cues: List[SFXCue] = []
    obj_id = str(vis.get("object", "mind")).lower()
    spec = SEMANTIC_OBJECTS.get(obj_id, SEMANTIC_OBJECTS["mind"])
    for idx, (kind, p, gain, pan) in enumerate(spec.sfx_pattern):
        if scene_idx > 0 and idx == 0 and p < 0.14:
            p = 0.16
        rel = p * dur
        if rel < dur - 0.18:
            _add_cue(cues, kind=kind, time_sec=t0 + rel, total_dur=total, gain=gain, pan=pan)
    return cues


def _choreograph_broll(
    t0: float, dur: float, _fps: int, scene_idx: int, vis: Mapping[str, Any], total: float
) -> List[SFXCue]:
    cues: List[SFXCue] = []
    mode = str(vis.get("broll_mode", "fullscreen")).lower()
    _add_cue(
        cues,
        kind="whoosh" if mode == "fullscreen" else "pop",
        time_sec=t0 + (0.04 if scene_idx == 0 else 0.14),
        total_dur=total,
        gain=0.48,
        pan=0.25 if mode == "pip" else 0.0,
    )
    if vis.get("title") or vis.get("broll_label"):
        if dur >= 2.0:
            _add_cue(cues, kind="tick", time_sec=t0 + 0.35 * dur, total_dur=total, gain=0.25, pan=0.0)
    return cues


def _choreograph_outro(
    t0: float, dur: float, _fps: int, scene_idx: int, _vis: Mapping[str, Any], total: float
) -> List[SFXCue]:
    cues: List[SFXCue] = []
    _add_cue(
        cues,
        kind="chime",
        time_sec=t0 + (0.06 if scene_idx == 0 else 0.42),
        total_dur=total,
        gain=0.52,
        pan=0.0,
    )
    # `subReveal = smoothRamp(p, 0.56, 0.68)` (bridge tagline & takeaway chips lock in)
    _add_cue(cues, kind="shimmer", time_sec=t0 + 0.58 * dur, total_dur=total, gain=0.50, pan=0.0)
    return cues


_SCENE_CHOREOGRAPHERS = {
    "hook": _choreograph_hook,
    "title": _choreograph_title,
    "etymology": _choreograph_etymology,
    "numeral_clash": lambda t0, d, f, i, v, tot: _choreograph_comparison(t0, d, f, i, v, tot, is_numeral=True),
    "comparison": lambda t0, d, f, i, v, tot: _choreograph_comparison(t0, d, f, i, v, tot, is_numeral=False),
    "route_map": lambda t0, d, f, i, v, tot: _choreograph_route_timeline(t0, d, f, i, v, tot, is_route=True),
    "timeline": lambda t0, d, f, i, v, tot: _choreograph_route_timeline(t0, d, f, i, v, tot, is_route=False),
    "turing_binary": lambda t0, d, f, i, v, tot: _choreograph_turing_flowchart(t0, d, f, i, v, tot, is_turing=True),
    "flowchart": lambda t0, d, f, i, v, tot: _choreograph_turing_flowchart(t0, d, f, i, v, tot, is_turing=False),
    "modern_apps": _choreograph_modern_apps,
    "grid": _choreograph_grid,
    "stat_chart": _choreograph_stat_chart,
    "code_demo": _choreograph_code_demo,
    "concept": _choreograph_concept,
    "broll": _choreograph_broll,
    "outro": _choreograph_outro,
}


def choreograph_scene_sfx(
    scene_entry: Mapping[str, Any],
    *,
    scene_index: int,
    fps: int,
    total_duration_sec: float,
) -> List[SFXCue]:
    """Generate frame-accurate SFXCues for one quantized timeline scene entry."""
    start_sec = float(scene_entry["startFrame"]) / float(fps)
    dur_sec = float(scene_entry["durationFrames"]) / float(fps)
    scene_type = str(scene_entry.get("sceneType", ""))
    vis = dict(scene_entry.get("visual") or {})

    explicit_events = vis.get("sfx_events")
    sfx_mode = str(vis.get("sfx_mode", "")).strip().lower()
    explicit_cues: List[SFXCue] = []
    if isinstance(explicit_events, Sequence) and not isinstance(explicit_events, (str, bytes)):
        explicit_cues = _parse_explicit_events(
            explicit_events,
            start_sec=start_sec,
            dur_sec=dur_sec,
            fps=fps,
            total_dur=total_duration_sec,
        )
        if sfx_mode != "append":
            return explicit_cues

    choreographer = _SCENE_CHOREOGRAPHERS.get(scene_type)
    if choreographer is not None and sfx_mode != "legacy_offsets":
        auto_cues = choreographer(start_sec, dur_sec, fps, scene_index, vis, total_duration_sec)
        return auto_cues + explicit_cues

    # Fallback ONLY for unknown custom scene types (or explicit legacy opt-in).
    legacy_cues: List[SFXCue] = []
    for idx, off in enumerate(vis.get("sfx_offsets") or []):
        _add_cue(
            legacy_cues,
            kind="pop" if idx == 0 else "tick",
            time_sec=start_sec + float(off),
            total_dur=total_duration_sec,
            gain=0.40 if idx == 0 else 0.30,
            pan=_spread_pan(idx, max(2, len(vis.get("sfx_offsets") or [])), 0.35),
        )
    return legacy_cues + explicit_cues


def _jcut_anticipation_spec(scene_type: str) -> Optional[tuple]:
    """Return subtle J-Cut audio pre-roll `(kind, lead_sec, gain)` before scene visual cuts."""
    if scene_type in ("stat_chart", "timeline", "comparison", "route_map"):
        return ("page_flip", 0.26, 0.22)
    if scene_type in ("concept", "turing_binary", "title", "hook", "etymology"):
        return ("shimmer", 0.24, 0.20)
    if scene_type in ("broll", "code_demo", "modern_apps", "numeral_clash", "generic_grid"):
        return ("tick", 0.20, 0.20)
    return None


def choreograph_timeline_sfx(
    scene_entries: Sequence[Mapping[str, Any]],
    *,
    fps: int = 30,
    total_duration_sec: Optional[float] = None,
    sfx_preset: Optional[str] = None,
    design_name: Optional[str] = None,
) -> List[SFXCue]:
    """Build full video SFX score aligned to quantized scene frames and SLIDE_FRAMES cuts."""
    if not scene_entries:
        return []
    if total_duration_sec is None:
        last = scene_entries[-1]
        total_duration_sec = (float(last["startFrame"]) + float(last["durationFrames"])) / float(fps)

    raw_cues: List[SFXCue] = []
    slide_sec = float(SLIDE_TRANSITION_FRAMES) / float(fps)

    for idx, entry in enumerate(scene_entries):
        raw_cues.extend(
            choreograph_scene_sfx(
                entry,
                scene_index=idx,
                fps=fps,
                total_duration_sec=total_duration_sec,
            )
        )
        if idx > 0:
            prev_dur = float(scene_entries[idx - 1]["durationFrames"]) / float(fps)
            t_cut = float(entry["startFrame"]) / float(fps)
            # Peak riser right at the visual cut (`t_cut`).
            if prev_dur >= 1.8 and t_cut - RISER_CREST_OFFSET_SEC >= 0.15:
                _add_cue(
                    raw_cues,
                    kind="riser",
                    time_sec=t_cut - RISER_CREST_OFFSET_SEC,
                    total_dur=total_duration_sec,
                    gain=0.40,
                    pan=0.0,
                )
            # Peak slide whoosh at `SLIDE_FRAMES / 2` (`slide_sec * 0.5` after cut, fastest Easing.inOut velocity).
            _add_cue(
                raw_cues,
                kind="whoosh",
                time_sec=t_cut + (slide_sec * 0.5) - WHOOSH_PEAK_OFFSET_SEC,
                total_dur=total_duration_sec,
                gain=0.60,
                pan=0.0,
            )
            # Subtle J-Cut audio lead-in before incoming visual beat.
            jcut = _jcut_anticipation_spec(str(entry.get("sceneType", "")).lower())
            if jcut is not None and prev_dur >= 1.2:
                j_kind, j_lead, j_gain = jcut
                _add_cue(
                    raw_cues,
                    kind=j_kind,
                    time_sec=max(0.05, t_cut - j_lead),
                    total_dur=total_duration_sec,
                    gain=j_gain,
                    pan=-0.12 if (idx % 2 == 0) else 0.12,
                )

    # Sort deterministically and guard against duplicate same-kind stacking within 60ms.
    raw_cues.sort(key=lambda c: (c.time_sec, c.kind))
    deduped: List[SFXCue] = []
    last_by_kind: Dict[str, float] = {}
    for cue in raw_cues:
        prev_t = last_by_kind.get(cue.kind)
        if prev_t is not None and abs(cue.time_sec - prev_t) < 0.06:
            continue
        last_by_kind[cue.kind] = cue.time_sec
        deduped.append(cue)

    if sfx_preset is not None or design_name is not None:
        from src.animation.sfx_templates import apply_sfx_template, resolve_sfx_template

        tpl = resolve_sfx_template(sfx_preset=sfx_preset, design_name=design_name)
        if tpl is not None:
            return apply_sfx_template(deduped, tpl)
    return deduped
