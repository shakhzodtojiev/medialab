"""Tests never write into the owner's Downloads: finished files go to a temp folder (src/core/config.py OUTPUT_DIR).

Set at import, before any test module imports src, because OUTPUT_DIR is read once."""
import os
import shutil
import tempfile
from pathlib import Path

import pytest

_output = tempfile.TemporaryDirectory(prefix="medialab-output-")  # deleted when the test run ends
os.environ["MEDIALAB_OUTPUT_DIR"] = _output.name


@pytest.fixture(autouse=True)
def no_finished_videos():
    """Every test starts with an empty output folder: a video left by another test would name the next one "(new)"."""
    yield
    for made in Path(_output.name).iterdir():
        shutil.rmtree(made) if made.is_dir() else made.unlink()
