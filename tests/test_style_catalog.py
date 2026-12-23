"""Every video style has one unique name, and the catalogue, the Remotion code and the samples agree on it."""

import json
import re
import tempfile
import unittest
from pathlib import Path

from src.remotion.styles import CATALOG, ROOT, StyleError, get_style, load_styles, render_commands

VIRAL = ROOT / "studio" / "src" / "viral"


class StyleCatalogTest(unittest.TestCase):
    def setUp(self):
        self.styles = load_styles()
        self.viral = [s for s in self.styles if s["system"] == "viral"]

    def test_names_are_unique_lowercase_words(self):
        names = [s["name"] for s in self.styles]
        self.assertEqual(len(names), len(set(names)))
        for n in names:
            self.assertRegex(n, r"^[a-z]+$")
        legacy = [s["legacy_id"] for s in self.viral]
        self.assertFalse(set(names) & set(legacy), "a style name must not equal another style's old id")

    def test_golden_is_docfilm(self):
        st = get_style("golden")
        self.assertEqual(st["system"], "docfilm")
        self.assertEqual(st["compositions"]["film"], "DocFilm")

    def test_viral_names_match_styles_ts(self):
        ts = (VIRAL / "styles.ts").read_text(encoding="utf-8")
        pairs = dict(re.findall(r'id: "(\w+)", legacyId: "(\w+)"', ts))
        self.assertEqual(pairs, {s["name"]: s["legacy_id"] for s in self.viral})
        for s in self.viral:
            self.assertEqual(s["compositions"], {f: f"{s['name']}-{f}" for f in ("reel", "film", "cover", "reelcover")})

    def test_samples_choose_by_style_name(self):
        samples = (VIRAL / "samples.ts").read_text(encoding="utf-8")
        self.assertNotIn("template:", samples)
        self.assertEqual(sorted(re.findall(r'style: "(\w+)"', samples)), sorted(s["name"] for s in self.viral))

    def test_lookup_accepts_case_and_old_ids_and_suggests(self):
        self.assertEqual(get_style("Neon")["name"], "neon")
        self.assertEqual(get_style("top3")["name"], "neon")
        self.assertEqual(get_style("afsona")["name"], "paper")
        with self.assertRaises(StyleError) as ctx:
            get_style("nion")
        self.assertIn("Did you mean 'neon'", str(ctx.exception))

    def test_seven_viral_templates(self):
        self.assertEqual(sorted(s["name"] for s in self.viral),
                         ["arena", "confetti", "dusk", "hazard", "messenger", "neon", "paper"])

    def test_duplicate_name_is_rejected(self):
        data = json.loads(CATALOG.read_text(encoding="utf-8"))
        data["styles"].append(dict(data["styles"][1]))
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "styles.json"
            p.write_text(json.dumps(data), encoding="utf-8")
            with self.assertRaises(StyleError):
                load_styles(p)

    def test_render_commands_use_the_name(self):
        for name, spec, module in (("arena", "short.json", "src.films.viral_voice"), ("golden", "shots.json", "src.films.docfilm")):
            cmds = render_commands(get_style(name))
            self.assertIn(spec, cmds[0])
            self.assertIn(f'"style": "{name}"', cmds[0])
            self.assertTrue(all(module in c for c in cmds[1:]))

    def test_docfilm_styles_match_theme_ts(self):
        """The long-film looks: one entry per DocFilm style in styles.json and in studio/src/docfilm/theme.ts."""
        ts = (ROOT / "studio" / "src" / "docfilm" / "theme.ts").read_text(encoding="utf-8")
        in_ts = re.search(r"DOC_STYLES: DocStyle\[\] = \[([^\]]+)\]", ts).group(1)
        docfilm = [s["name"] for s in self.styles if s["system"] == "docfilm"]
        self.assertEqual(docfilm, re.findall(r'"(\w+)"', in_ts))
        self.assertEqual(docfilm, ["golden", "lumen", "notebook", "atlas", "editorial"])
        for s in self.styles:
            self.assertTrue(s.get("bestFor"), s["name"])

    def test_no_old_composition_ids_left(self):
        for path in [ROOT / "README.md", ROOT / "studio" / "package.json", VIRAL / "TEMPLATES.md",
                     ROOT / "studio" / "scripts" / "viral-preview.mjs", ROOT / "studio" / "src" / "Root.tsx"]:
            self.assertIsNone(re.search(r"V\d\d-\w+-(reel|film|cover)", path.read_text(encoding="utf-8")), path)


if __name__ == "__main__":
    unittest.main()
