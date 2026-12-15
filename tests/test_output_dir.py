"""Finished videos go straight to ~/Downloads/medialab (owner, 2026-12-16); tests use a temp folder."""
from pathlib import Path


def test_tests_never_write_into_downloads():
    from src.core.config import OUTPUT_DIR

    assert Path.home() / "Downloads" not in [OUTPUT_DIR, *OUTPUT_DIR.parents]


def test_default_output_is_the_downloads_folder(monkeypatch):
    import importlib

    from src.core import config

    monkeypatch.delenv("MEDIALAB_OUTPUT_DIR")
    try:
        assert importlib.reload(config).OUTPUT_DIR == Path.home() / "Downloads" / "medialab"
    finally:
        monkeypatch.undo()
        importlib.reload(config)


def test_shown_paths():
    from src.core.config import ROOT_DIR, shown

    assert shown(ROOT_DIR / "data" / "jobs") == "data/jobs"
    assert shown(Path.home() / "Downloads" / "medialab" / "a.mp4") == "~/Downloads/medialab/a.mp4"
