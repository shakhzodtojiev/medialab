"""RULES.md is the one place for the owner's rules: loaded in every session, in English, nothing private in it."""

import re
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
RULES = (ROOT / "RULES.md").read_text(encoding="utf-8")


def test_every_session_loads_the_rules():
    lines = (ROOT / "CLAUDE.md").read_text(encoding="utf-8").splitlines()
    assert "@RULES.md" in lines and "@RULES.private.md" in lines


def test_the_private_rules_never_reach_the_public_repository():
    for path in ("RULES.private.md", "data/owner_notes/x.md"):
        assert subprocess.run(["git", "check-ignore", "-q", path], cwd=ROOT).returncode == 0, path


def test_sections_and_rules_are_numbered_without_gaps():
    sections = [int(n) for n in re.findall(r"^## (\d+)\. ", RULES, re.M)]
    assert sections == list(range(1, len(sections) + 1))
    for part in re.split(r"^## \d+\. ", RULES, flags=re.M)[1:]:
        numbers = [int(n) for n in re.findall(r"^(\d+)\. ", part, re.M)]
        assert numbers == list(range(1, len(numbers) + 1)), part.splitlines()[0]


@pytest.mark.parametrize("target", re.findall(r"\]\(([^)#]+)", RULES))
def test_what_the_rules_point_to_exists(target):
    assert (ROOT / target).exists()


def test_the_rules_stay_short_enough_to_be_read_whole():
    assert len(RULES.split()) < 3000 and not re.search(r"[\u0400-\u04FF]", RULES)
