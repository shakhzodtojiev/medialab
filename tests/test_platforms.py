import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))

from src import sdk as ml
from src.core.platforms import (
    FORMAT_CHOICES,
    PLATFORM_SPECS,
    detect_platform_from_dimensions,
    resolve_platform,
)


class TestYouTubeAndInstagramPlatforms(unittest.TestCase):
    def test_canonical_platform_specs_and_aliases(self):
        yt = resolve_platform("youtube")
        self.assertEqual((yt.width, yt.height), (1920, 1080))
        self.assertEqual(yt.scaled_dimensions("4k"), (3840, 2160))

        for alias in ("instagram", "reels", "shorts", "9:16", "ig"):
            ig = resolve_platform(alias)
            self.assertEqual(ig.id, "instagram")
            self.assertEqual((ig.width, ig.height), (1080, 1920))
            self.assertEqual(ig.scaled_dimensions("4k"), (2160, 3840))

        feed = resolve_platform("feed")
        self.assertEqual((feed.width, feed.height), (1080, 1350))

        sq = resolve_platform("square")
        self.assertEqual((sq.width, sq.height), (1080, 1080))

        self.assertIs(ml.PLATFORM_SPECS, PLATFORM_SPECS)
        self.assertIs(ml.resolve_platform, resolve_platform)

    def test_detect_platform_from_dimensions(self):
        self.assertEqual(detect_platform_from_dimensions(1920, 1080).id, "youtube")
        self.assertEqual(detect_platform_from_dimensions(3840, 2160).id, "youtube")
        self.assertEqual(detect_platform_from_dimensions(1080, 1920).id, "instagram")
        self.assertEqual(detect_platform_from_dimensions(720, 1280).id, "instagram")
        self.assertEqual(detect_platform_from_dimensions(1080, 1350).id, "feed")
        self.assertEqual(detect_platform_from_dimensions(1080, 1080).id, "square")


    def test_remotion_root_registers_the_viral_templates(self):
        root_tsx = (ROOT_DIR / "studio" / "src" / "Root.tsx").read_text(encoding="utf-8")
        for comp_id in ("DocFilm", "DocReel", "DocCover", "MedExplainer", "ClinicCard", "ViralVideo", "ViralCover"):
            self.assertIn(comp_id, root_tsx)
        styles = (ROOT_DIR / "studio" / "src" / "viral" / "styles.ts").read_text(encoding="utf-8")
        self.assertEqual(len(re.findall(r" cw: \d", styles)), 10)


    def test_cli_formats_command(self):
        proc = subprocess.run(
            [sys.executable, "-m", "src.cli", "formats"],
            cwd=str(ROOT_DIR),
            capture_output=True,
            text=True,
        )
        self.assertEqual(proc.returncode, 0, msg=proc.stderr)
        for token in ("youtube", "instagram", "feed", "square", "1920x1080", "1080x1920", "1080x1350", "1080x1080"):
            self.assertIn(token, proc.stdout)
        self.assertEqual(set(FORMAT_CHOICES), {"youtube", "instagram", "reels", "shorts", "feed", "square"})


if __name__ == "__main__":
    unittest.main()
