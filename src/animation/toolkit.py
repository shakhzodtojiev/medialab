"""
High-level Storyboard & Motion-Graphics Builder Toolkit for Medialab.
Enables programmatic construction, validation, emotion pacing, and rapid scaffolding
of multi-scene 2D documentary explainer storyboards in Uzbek.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Sequence

from src.animation.engine import AnimationProject, AnimationScene
from src.animation.sfx import SFXGenerator
from src.config import DEFAULT_SPEAKER

SUPPORTED_THEMES = (
    "midnight",
    "obsidian",
    "emerald",
    "crimson",
    "tech_neon",
    "editorial_gold",
    "corporate_clean",
    "viral_kinetic",
    "apple_keynote",
    "emerald_heritage",
    "editorial_white",
    "brand_story",
    "crimson_collage",
)
STUDIO_SCENE_TYPES = (
    "title",
    "hook",
    "etymology",
    "numeral_clash",
    "comparison",
    "route_map",
    "timeline",
    "turing_binary",
    "flowchart",
    "modern_apps",
    "grid",
    "stat_chart",
    "code_demo",
    "concept",
    "broll",
    "outro",
)


def validate_storyboard(project: AnimationProject) -> List[str]:
    """Validates an AnimationProject storyboard and returns a list of error strings (empty = valid)."""
    errors: List[str] = []
    if not project.name or not project.name.strip():
        errors.append("Project name must be non-empty.")
    if project.theme not in SUPPORTED_THEMES:
        errors.append(f"Unsupported theme {project.theme!r}. Expected one of {SUPPORTED_THEMES}.")
    if not project.scenes:
        errors.append("Storyboard must contain at least one scene.")
        return errors

    seen_ids: set[str] = set()
    for idx, sc in enumerate(project.scenes):
        if not sc.id or not sc.id.strip():
            errors.append(f"Scene #{idx} is missing an id.")
        elif sc.id in seen_ids:
            errors.append(f"Duplicate scene id: {sc.id!r}.")
        seen_ids.add(sc.id)

        if sc.scene_type not in STUDIO_SCENE_TYPES:
            errors.append(
                f"Scene '{sc.id}' has unsupported scene_type {sc.scene_type!r}. "
                f"Supported: {STUDIO_SCENE_TYPES}."
            )
        if not sc.narration or not sc.narration.strip():
            errors.append(f"Scene '{sc.id}' has empty Uzbek narration.")
        if sc.speed <= 0:
            errors.append(f"Scene '{sc.id}' speed must be > 0 (got {sc.speed}).")

        sfx_events = sc.visual.get("sfx_events")
        if sfx_events is not None:
            if not isinstance(sfx_events, list):
                errors.append(f"Scene '{sc.id}' sfx_events must be a list of cue objects.")
            else:
                for ev_idx, ev in enumerate(sfx_events):
                    if not isinstance(ev, dict):
                        errors.append(f"Scene '{sc.id}' sfx_events[{ev_idx}] must be a dict.")
                        continue
                    kind = ev.get("kind", "pop")
                    if kind not in SFXGenerator.SUPPORTED_KINDS:
                        errors.append(
                            f"Scene '{sc.id}' sfx_events[{ev_idx}] has unsupported kind {kind!r}. "
                            f"Allowed: {SFXGenerator.SUPPORTED_KINDS}."
                        )
                    if "p" in ev:
                        try:
                            p_val = float(ev["p"])
                            if not (0.0 <= p_val <= 1.0):
                                errors.append(f"Scene '{sc.id}' sfx_events[{ev_idx}].p must be in [0.0, 1.0] (got {p_val}).")
                        except (TypeError, ValueError):
                            errors.append(f"Scene '{sc.id}' sfx_events[{ev_idx}].p must be numeric.")
    return errors


class StoryboardBuilder:
    """Fluent Python builder for rich, audio-synced 2D explainer storyboards."""

    def __init__(
        self,
        name: str,
        title: str,
        speaker: str = DEFAULT_SPEAKER,
        theme: str = "midnight",
        design: Optional[str] = None,
        fps: int = 30,
        resolution: str = "1080p",
    ) -> None:
        self._name = name
        self._title = title
        self._speaker = speaker
        chosen = (design or theme or "midnight").strip().lower()
        self._theme = chosen if chosen in SUPPORTED_THEMES else "midnight"
        self._fps = int(fps)
        self._resolution = resolution
        self._scenes: List[AnimationScene] = []

    def _add(
        self,
        scene_id: str,
        scene_type: str,
        narration: str,
        visual: Dict[str, Any],
        emotion: str = "warm",
        speed: float = 1.0,
        seed: int = 1986,
        pause_after: float = 0.35,
        min_duration: float = 4.0,
    ) -> "StoryboardBuilder":
        self._scenes.append(
            AnimationScene(
                id=scene_id,
                scene_type=scene_type,
                narration=narration.strip(),
                visual=visual,
                emotion=emotion,
                speed=float(speed),
                seed=int(seed),
                pause_after=float(pause_after),
                min_duration=float(min_duration),
            )
        )
        return self

    def add_title(
        self,
        scene_id: str,
        narration: str,
        title: str,
        subtitle: str = "",
        badge: str = "KIRISH",
        metrics: Optional[Sequence[Dict[str, str]]] = None,
        emotion: str = "curious",
        min_duration: float = 4.0,
    ) -> "StoryboardBuilder":
        return self._add(
            scene_id,
            "title",
            narration,
            {"badge": badge, "title": title, "subtitle": subtitle, "metrics": list(metrics or [])},
            emotion=emotion,
            min_duration=min_duration,
        )

    def add_comparison(
        self,
        scene_id: str,
        narration: str,
        heading: str,
        left: Dict[str, Any],
        right: Dict[str, Any],
        badge: str = "TAQQOSLASH",
        callout: Optional[Dict[str, str]] = None,
        emotion: str = "excited",
        min_duration: float = 4.5,
    ) -> "StoryboardBuilder":
        vis: Dict[str, Any] = {"badge": badge, "heading": heading, "left": left, "right": right}
        if callout:
            vis["callout"] = callout
        return self._add(scene_id, "comparison", narration, vis, emotion=emotion, min_duration=min_duration)

    def add_timeline(
        self,
        scene_id: str,
        narration: str,
        heading: str,
        milestones: Sequence[Dict[str, str]],
        badge: str = "XRONOLOGIYA",
        emotion: str = "warm",
        min_duration: float = 4.5,
    ) -> "StoryboardBuilder":
        stops = list(milestones)
        return self._add(
            scene_id,
            "timeline",
            narration,
            {"badge": badge, "heading": heading, "milestones": stops},
            emotion=emotion,
            min_duration=min_duration,
        )

    def add_flowchart(
        self,
        scene_id: str,
        narration: str,
        heading: str,
        nodes: Sequence[Dict[str, str]],
        badge: str = "JARAYON",
        emotion: str = "calm",
        min_duration: float = 4.5,
    ) -> "StoryboardBuilder":
        node_list = list(nodes)
        return self._add(
            scene_id,
            "flowchart",
            narration,
            {"badge": badge, "heading": heading, "nodes": node_list},
            emotion=emotion,
            min_duration=min_duration,
        )

    def add_grid(
        self,
        scene_id: str,
        narration: str,
        heading: str,
        items: Sequence[Dict[str, str]],
        badge: str = "QO'LLANILISHI",
        emotion: str = "excited",
        min_duration: float = 4.5,
    ) -> "StoryboardBuilder":
        item_list = list(items)
        return self._add(
            scene_id,
            "grid",
            narration,
            {"badge": badge, "heading": heading, "items": item_list},
            emotion=emotion,
            min_duration=min_duration,
        )

    def add_stat_chart(
        self,
        scene_id: str,
        narration: str,
        heading: str,
        bars: Sequence[Dict[str, Any]],
        metrics: Optional[Sequence[Dict[str, Any]]] = None,
        insight: str = "",
        badge: str = "STATISTIKA",
        emotion: str = "excited",
        min_duration: float = 4.5,
    ) -> "StoryboardBuilder":
        bar_list = list(bars)
        return self._add(
            scene_id,
            "stat_chart",
            narration,
            {
                "badge": badge,
                "heading": heading,
                "metrics": list(metrics or []),
                "bars": bar_list,
                "insight": insight,
            },
            emotion=emotion,
            min_duration=min_duration,
        )

    def add_concept(
        self,
        scene_id: str,
        narration: str,
        concept_object: str,
        title: str,
        subtitle: str = "",
        bullets: Sequence[str] = (),
        badge: Optional[str] = None,
        emotion: str = "excited",
        min_duration: float = 4.0,
    ) -> "StoryboardBuilder":
        """Add an animated semantic vector object scene (e.g. 'mind', 'idea', 'money', 'growth')."""
        from src.animation.semantic_objects import get_semantic_object

        spec = get_semantic_object(concept_object)
        vis: Dict[str, Any] = {
            "object": spec.id,
            "badge": badge or spec.badge,
            "title": title,
            "subtitle": subtitle,
            "bullets": list(bullets),
        }
        return self._add(scene_id, "concept", narration, vis, emotion=emotion, min_duration=min_duration)

    def add_broll(
        self,
        scene_id: str,
        narration: str,
        broll_video: str,
        title: str = "",
        mode: str = "fullscreen",  # "fullscreen" | "pip" | "split"
        label: str = "B-ROLL",
        emotion: str = "warm",
        min_duration: float = 3.5,
    ) -> "StoryboardBuilder":
        """Insert synchronized B-Roll video footage alongside narration and SFX."""
        if mode not in ("fullscreen", "pip", "split"):
            raise ValueError(f"Unsupported B-Roll mode {mode!r}; choose 'fullscreen', 'pip', or 'split'.")
        vis: Dict[str, Any] = {
            "broll_video": str(broll_video),
            "broll_mode": mode,
            "broll_label": label,
            "badge": label,
            "title": title,
        }
        return self._add(scene_id, "broll", narration, vis, emotion=emotion, min_duration=min_duration)

    def add_code_demo(
        self,
        scene_id: str,
        narration: str,
        heading: str,
        lines: Sequence[Any],
        filename: str = "algorithm.py",
        output: str = "",
        takeaways: Optional[Iterable[str]] = None,
        badge: str = "ALGORITM VA KOD",
        emotion: str = "calm",
        min_duration: float = 4.5,
    ) -> "StoryboardBuilder":
        line_list = list(lines)
        return self._add(
            scene_id,
            "code_demo",
            narration,
            {
                "badge": badge,
                "heading": heading,
                "filename": filename,
                "lines": line_list,
                "output": output,
                "takeaways": list(takeaways or []),
            },
            emotion=emotion,
            min_duration=min_duration,
        )

    def add_outro(
        self,
        scene_id: str,
        narration: str,
        title: str,
        subtitle: str = "",
        takeaways: Optional[Iterable[str]] = None,
        cta: str = "",
        badge: str = "XULOSA",
        show_bridge: bool = False,
        emotion: str = "warm",
        pause_after: float = 0.75,
        min_duration: float = 4.2,
    ) -> "StoryboardBuilder":
        """Append closing summary scene (omits subscribe/bell CTA filler by default)."""
        visual: Dict[str, Any] = {
            "badge": badge,
            "title": title,
            "subtitle": subtitle,
            "takeaways": list(takeaways or []),
            "show_bridge": show_bridge,
        }
        if cta and cta.strip():
            visual["cta"] = cta.strip()
        return self._add(
            scene_id,
            "outro",
            narration,
            visual,
            emotion=emotion,
            pause_after=pause_after,
            min_duration=min_duration,
        )

    def build(self) -> AnimationProject:
        proj = AnimationProject(
            name=self._name,
            title=self._title,
            speaker=self._speaker,
            theme=self._theme,
            fps=self._fps,
            resolution=self._resolution,
            scenes=list(self._scenes),
        )
        errors = validate_storyboard(proj)
        if errors:
            raise ValueError("Invalid storyboard:\n- " + "\n- ".join(errors))
        return proj

    def save(self, output_path: str | Path) -> Path:
        return self.build().save(output_path)
