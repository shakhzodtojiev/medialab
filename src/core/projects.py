"""The owner's four projects (YouTube channels). Every video belongs to one, and the project decides its script, whether
it carries the clinic's branding, and where its finished files go.

    projects/<project>/project.json                        {"script": "latin" | "cyrillic", "clinic": true | false}

    ~/Downloads/medialab/<project>/<film title>/           the film, its cover and its text
    ~/Downloads/medialab/<project>/shorts/<Short title>/   every Short of the project, cut from a film or not
    ~/Downloads/medialab/<project>/input/                  the owner's own videos to work on: the folder names the project
"""
from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

from src.core.config import OUTPUT_DIR, ROOT_DIR

PROJECTS_DIR = ROOT_DIR / "projects"
SCRIPTS = ("latin", "cyrillic")
SHORTS = "shorts"
INPUT = "input"


@dataclass(frozen=True)
class Project:
    name: str
    script: str
    clinic: bool  # the clinic's logo, end card, contact text and default voice

    @property
    def latin(self) -> bool:
        return self.script == "latin"

    def folder(self, output: Path = OUTPUT_DIR) -> Path:
        return Path(output) / self.name

    def film_dir(self, title: str, output: Path = OUTPUT_DIR) -> Path:
        return self.folder(output) / title

    def short_dir(self, title: str, output: Path = OUTPUT_DIR) -> Path:
        return self.folder(output) / SHORTS / title

    def input_dir(self, output: Path = OUTPUT_DIR) -> Path:
        return self.folder(output) / INPUT


def load_projects(root: Path = PROJECTS_DIR) -> dict[str, Project]:
    """Every projects/<name>/project.json, by name; broken settings stop here, not in the middle of a render."""
    found = {}
    for f in sorted(Path(root).glob("*/project.json")):
        d = json.loads(f.read_text(encoding="utf-8"))
        if d.get("script") not in SCRIPTS or not isinstance(d.get("clinic"), bool):
            raise SystemExit(f'[project] {f}: needs "script" ({" or ".join(SCRIPTS)}) and "clinic" (true or false)')
        found[f.parent.name] = Project(f.parent.name, d["script"], d["clinic"])
    return found


def get_project(name: str | None, where: object = "the spec") -> Project:
    """The project a video names; `where` (its spec) goes into the message when the name is missing or unknown."""
    projects = load_projects()
    if name not in projects:
        raise SystemExit(f'[project] {where}: "project" is {name!r}, it must be one of {", ".join(projects)}')
    return projects[name]
