import sys
import unittest
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))

import medialab as ml
from src.animation import (
    SEMANTIC_OBJECTS,
    StoryboardBuilder,
    STUDIO_SCENE_TYPES,
    choreograph_scene_sfx,
    detect_semantic_object,
    get_semantic_object,
    list_semantic_objects,
    validate_storyboard,
)
from src.animation.video_overlay import TranscriptMotionAnalyzer


class TestSemanticObjects(unittest.TestCase):
    EXPECTED_OBJECTS = (
        "mind",
        "idea",
        "money",
        "growth",
        "strategy",
        "audience",
        "time",
        "problem",
        "success",
        "camera_media",
        "security",
        "rocket_launch",
    )

    def test_all_12_semantic_objects_registered_in_python_and_tsx(self):
        self.assertEqual(set(SEMANTIC_OBJECTS.keys()), set(self.EXPECTED_OBJECTS))
        self.assertEqual(len(list_semantic_objects()), 12)
        self.assertIn("concept", STUDIO_SCENE_TYPES)
        self.assertIs(ml.SEMANTIC_OBJECTS, SEMANTIC_OBJECTS)
        self.assertIs(ml.detect_semantic_object, detect_semantic_object)

        svg_tsx = (ROOT_DIR / "studio" / "src" / "components" / "SemanticObjectSvg.tsx").read_text(encoding="utf-8")
        explainer_tsx = (ROOT_DIR / "studio" / "src" / "compositions" / "ViralExplainer.tsx").read_text(encoding="utf-8")
        for oid in self.EXPECTED_OBJECTS:
            self.assertIn(f'"{oid}"', svg_tsx)
        self.assertIn('case "concept":', explainer_tsx)

    def test_uzbek_and_english_phrase_detection(self):
        self.assertEqual(detect_semantic_object("Inson aqli cheksiz imkoniyatga ega").id, "mind")
        self.assertEqual(detect_semantic_object("Miyamiz kuniga minglab fikrlarni qayta ishlaydi").id, "mind")
        self.assertEqual(detect_semantic_object("Yangi g'oya va ijodiy yechim kerak").id, "idea")
        self.assertEqual(detect_semantic_object("Daromad va foydani ko'paytirish yo'li").id, "money")
        self.assertEqual(detect_semantic_object("Aniq strategiya va maqsad qo'yish").id, "strategy")
        self.assertEqual(detect_semantic_object("Auditoriya bilan jonli aloqa").id, "audience")
        self.assertEqual(detect_semantic_object("Bu xato va katta muammo keltiradi").id, "problem")
        self.assertIsNone(detect_semantic_object("Salom hammaga"))

    def test_overlay_classifier_assigns_concept_objects_and_sfx(self):
        mode, scene_type, vis = TranscriptMotionAnalyzer.classify_beat(
            "Inson aqli va tafakkuri har qanday tizimdan kuchliroq.",
            index=1,
            total_beats=4,
            project_title="Test",
        )
        self.assertEqual(scene_type, "concept")
        self.assertEqual(mode, "split")
        self.assertEqual(vis["object"], "mind")

        cues = choreograph_scene_sfx(
            {
                "id": "beat_mind",
                "sceneType": "concept",
                "startFrame": 0,
                "durationFrames": 120,
                "visual": vis,
            },
            scene_index=1,
            fps=30,
            total_duration_sec=8.0,
        )
        self.assertGreaterEqual(len(cues), 3)
        self.assertIn("shimmer", {c.kind for c in cues})

    def test_storyboard_builder_add_concept_validates_cleanly(self):
        sb = StoryboardBuilder(name="test_concepts", title="Inson Aqli", theme="crimson_collage")
        sb.add_concept(
            scene_id="s_mind",
            narration="Inson aqli doimo yangi yo'llarni izlaydi.",
            concept_object="mind",
            title="Inson Aqli Quvvati",
            subtitle="Neyron tarmoq va ijodiy fikrlash",
            bullets=["Tafakkur", "Diqqat", "G'oya"],
        )
        proj = sb.build()
        self.assertEqual(validate_storyboard(proj), [])
        self.assertEqual(get_semantic_object("mind").id, "mind")


if __name__ == "__main__":
    unittest.main()
