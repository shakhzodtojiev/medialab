"""RULES.md is the one place for the owner's rules: loaded in every session, in English, nothing private in it."""

import json
import re
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
RULES = (ROOT / "RULES.md").read_text(encoding="utf-8")
PROJECTS = sorted(p.parent for p in (ROOT / "projects").glob("*/project.json"))
FILES = [ROOT / "RULES.md", ROOT / "projects" / "CLINIC_RULES.md", *(p / "RULES.md" for p in PROJECTS)]


def test_every_session_loads_the_rules():
    lines = (ROOT / "CLAUDE.md").read_text(encoding="utf-8").splitlines()
    assert "@RULES.md" in lines and "@RULES.private.md" in lines
    for file in FILES[1:]:
        assert f"@{file.relative_to(ROOT)}" in lines, file


def test_every_project_has_its_own_rules_and_the_common_ones_name_them():
    for project in PROJECTS:
        text = (project / "RULES.md").read_text(encoding="utf-8")
        assert f"projects/{project.name}/RULES.md" in RULES and "../../RULES.md" in text, project.name
        clinic = json.loads((project / "project.json").read_text(encoding="utf-8"))["clinic"]
        assert ("../CLINIC_RULES.md" in text) == clinic, project.name


def test_the_private_rules_never_reach_the_public_repository():
    for path in ("RULES.private.md", "projects/prostataadenomasi/RULES.private.md", "data/owner_notes/x.md"):
        assert subprocess.run(["git", "check-ignore", "-q", path], cwd=ROOT).returncode == 0, path


@pytest.mark.parametrize("file", FILES, ids=lambda f: str(f.relative_to(ROOT)))
def test_sections_and_rules_are_numbered_without_gaps(file):
    rules = file.read_text(encoding="utf-8")
    sections = [int(n) for n in re.findall(r"^## (\d+)\. ", rules, re.M)]
    assert sections == list(range(1, len(sections) + 1))
    for part in re.split(r"^## \d+\. ", rules, flags=re.M)[1:]:
        numbers = [int(n) for n in re.findall(r"^(\d+)\. ", part, re.M)]
        assert numbers == list(range(1, len(numbers) + 1)), part.splitlines()[0]


@pytest.mark.parametrize("file, target", [(f, t) for f in FILES for t in re.findall(r"\]\(([^)#]+)", f.read_text(encoding="utf-8"))],
                         ids=lambda v: v if isinstance(v, str) else v.parent.name)
def test_what_the_rules_point_to_exists(file, target):
    assert (file.parent / target).exists()


def test_the_rules_stay_short_enough_to_be_read_whole():
    assert len(RULES.split()) < 3000 and not re.search(r"[\u0400-\u04FF]", RULES)
