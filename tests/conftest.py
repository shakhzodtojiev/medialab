"""Tests never write into the owner's Downloads: finished files go to a temp folder (src/core/config.py OUTPUT_DIR).

Set at import, before any test module imports src, because OUTPUT_DIR is read once."""
import os
import tempfile

os.environ["MEDIALAB_OUTPUT_DIR"] = tempfile.mkdtemp(prefix="medialab-output-")

