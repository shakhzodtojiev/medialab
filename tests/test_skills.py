"""The skills in .claude/skills: each can be loaded, borrowed ones carry their licence, their source and how they are used
here, nothing in them reaches the network or draws with a library the renders cannot use, and every one of them has its
place in the "All skills in every video" table and in the guide, docs/SKILLS.md.
"""
import re
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parent.parent
SKILLS = ROOT / ".claude" / "skills"
OWN = {"docfilm", "medialab-video", "uzbek-writing"}
UNCHANGED = {"motion-design"}   # as its authors publish it: source and commit stand in the guide, our rules in medialab-video
GUIDE = ROOT / "docs" / "SKILLS.md"
ALL = sorted(p.name for p in SKILLS.iterdir() if p.is_dir())
BORROWED = [s for s in ALL if s not in OWN]
FREE = ("MIT License", "Apache License")
NETWORK = re.compile(r"^\s*(?:import|from)\s+(?:urllib\.request|requests|httpx|aiohttp|socket|http\.client|ftplib|smtplib)\b|\bcurl\s+-|\bnpx\s+-y\b|fetch\(\s*[\"'`]http",
                     re.M)


def _text(skill: str) -> str:
    return (SKILLS / skill / "SKILL.md").read_text(encoding="utf-8")


def _meta(skill: str) -> dict[str, str]:
    head = re.match(r"---\n(.*?)\n---\n", _text(skill), re.S)
    assert head, f"{skill}: SKILL.md has no frontmatter"
    return yaml.safe_load(head.group(1))   # a bare ": " inside a description makes the whole header unreadable


def test_the_borrowed_skills_are_here():
    assert {"motion-design", "ffmpeg-skill", "explainer-video", "chart-animation", "animated-infographic",
            "motion-art-direction", "animation-vocabulary", "apple-design", "scriptwriting", "long-form-youtube",
            "titles-and-thumbnails", "retention-audit", "voice-direction", "medical-fact-check"} <= set(BORROWED)


@pytest.mark.parametrize("skill", ALL)
def test_a_skill_can_be_loaded(skill):
    meta = _meta(skill)
    assert meta.get("name") == skill
    assert len(meta.get("description", "")) > 40


@pytest.mark.parametrize("skill", BORROWED)
def test_a_borrowed_skill_has_licence_source_and_a_note(skill):
    folder = SKILLS / skill
    assert (folder / "LICENSE").read_text(encoding="utf-8").lstrip().startswith(FREE), "public repo: only MIT or Apache"
    if skill in UNCHANGED:
        assert re.search(rf"^\| `{skill}` \| \[.+?\]\(https://github\.com/.+commit `[0-9a-f]{{7,40}}`", GUIDE.read_text(encoding="utf-8"), re.M)
        return
    source = (folder / "SOURCE.md").read_text(encoding="utf-8")
    assert re.search(r"https://github\.com/[\w.-]+/[\w.-]+", source)
    assert re.search(r"\b[0-9a-f]{40}\b", source), "the exact commit it was taken from"
    assert "**In medialab**" in _text(skill), "says how it is used here and which rules win"


@pytest.mark.parametrize("skill", ALL)
def test_links_and_files_named_in_a_skill_exist(skill):
    folder = SKILLS / skill
    text = _text(skill)
    named = re.findall(r"\]\((?!https?:|#|mailto:)([^)#\s]+)", text)
    if skill in BORROWED:
        named += re.findall(r"`((?:references|reference|scripts|patterns|director)/[\w./-]+\.\w+)`", text)
    missing = [n for n in named if not (folder / n).exists()]
    assert not missing
    commands = re.findall(r"python -m (src[\w.]+)", text)
    assert not [c for c in commands if not (ROOT / (c.replace(".", "/") + ".py")).exists()]


@pytest.mark.parametrize("skill", BORROWED)
def test_a_borrowed_skill_stays_on_this_machine(skill):
    for f in (SKILLS / skill).rglob("*"):
        assert not f.is_symlink(), f
        if f.suffix in {".py", ".sh", ".js", ".mjs", ".ts"}:
            assert not NETWORK.search(f.read_text(encoding="utf-8")), f"{f} reaches the network"
        assert f.suffix not in {".so", ".dylib", ".exe", ".bin", ".pyc"}, f


@pytest.mark.parametrize("skill", ALL)
def test_every_skill_has_its_place_in_every_video(skill):
    if skill != "medialab-video":
        assert f"`{skill}`" in _table()


def _table() -> str:
    return _text("medialab-video").split("## 0c.")[1].split("\n## 1.")[0]


@pytest.mark.parametrize("skill", ALL)
def test_the_guide_says_what_a_skill_is_for_and_where_it_is_used(skill):
    rows = [r.strip("|").split("|") for r in GUIDE.read_text(encoding="utf-8").splitlines() if r.startswith(f"| `{skill}` |")]
    assert any(len(r) == 3 and all(len(cell.strip()) > 10 for cell in r[1:]) for r in rows)


def test_the_guide_names_every_skill_the_table_uses():
    """The installed ones too (Remotion's, dataviz, superpowers …): the table is the work, the guide explains it."""
    second = [r.split("|")[2] for r in _table().splitlines() if r.startswith("| ") and not r.startswith("| step")]
    used = {n.split(":")[-1] for cell in second for n in re.findall(r"`([a-z][a-z:-]+)`", cell)}
    named = {n.split(":")[-1] for n in re.findall(r"`([a-z][a-z:-]+)`", GUIDE.read_text(encoding="utf-8"))}
    assert len(used) > 25 and not used - named
