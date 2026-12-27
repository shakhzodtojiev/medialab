"""The owner's four projects (YouTube channels) decide a video's script, its clinic branding and its Downloads folder."""
import json
from pathlib import Path

import pytest

from src.core.projects import get_project, load_projects


def test_the_four_projects_and_what_each_decides():
    rules = {p.name: (p.script, p.clinic) for p in load_projects().values()}
    assert rules == {"yangizamonurologiya": ("latin", True), "prostataadenomasi": ("cyrillic", True),
                     "shakhzodtojiev": ("latin", False), "tizimmuhandisi": ("latin", False)}


def test_films_and_shorts_live_inside_the_project_folder():
    """Owner, 2026-12-24: every Short in the project's own `shorts` folder, a film beside it in a folder of its title."""
    p = get_project("yangizamonurologiya")
    out = Path("/downloads")
    assert p.film_dir("Buyrak toshi", out) == out / "yangizamonurologiya" / "Buyrak toshi"
    assert p.short_dir("Tosh o'zi tushadimi?", out) == out / "yangizamonurologiya" / "shorts" / "Tosh o'zi tushadimi?"
    assert p.input_dir(out) == out / "yangizamonurologiya" / "input"  # the owner's own videos to work on


@pytest.mark.parametrize("name", [None, "", "yangizamon"])
def test_a_video_without_a_known_project_stops_and_names_the_choices(name):
    with pytest.raises(SystemExit, match="shots.json.*prostataadenomasi, shakhzodtojiev, tizimmuhandisi, yangizamonurologiya"):
        get_project(name, "shots.json")


@pytest.mark.parametrize("settings", [{"script": "arabic", "clinic": True}, {"script": "latin"}, {"script": "latin", "clinic": "no"}])
def test_broken_project_settings_stop(tmp_path, settings):
    (tmp_path / "x").mkdir()
    (tmp_path / "x" / "project.json").write_text(json.dumps(settings), encoding="utf-8")
    with pytest.raises(SystemExit, match="project.json"):
        load_projects(tmp_path)
