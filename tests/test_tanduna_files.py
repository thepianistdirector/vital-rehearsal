"""Shape checks for tanduna/quarter-plan.json and docs/assets/tanduna/images.json."""

from __future__ import annotations

import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
QUEST_KEY = re.compile(r"^VR-Q\d{2}$")
TASK_ID = re.compile(r"^tsk_[0-9a-f]{32}$")


class QuarterPlanTests(unittest.TestCase):
    def setUp(self) -> None:
        self.plan = json.loads((ROOT / "tanduna" / "quarter-plan.json").read_text(encoding="utf-8"))

    def test_six_named_waves_with_dates(self):
        waves = self.plan["waves"]
        self.assertEqual(len(waves), 6)
        for number, wave in enumerate(waves, start=1):
            self.assertEqual(list(wave), ["name", "start", "end", "quests"])
            self.assertTrue(wave["name"].startswith(f"Wave {number} · "), wave["name"])
            self.assertLessEqual(len(wave["name"]), 80)
            self.assertRegex(wave["start"], r"^\d{4}-\d{2}-\d{2}$")
            self.assertLess(wave["start"], wave["end"])
        for earlier, later in zip(waves, waves[1:]):
            self.assertLess(earlier["end"], later["start"])

    def test_quests_are_unique_and_ordered_references(self):
        seen_keys, seen_ids = set(), set()
        for wave in self.plan["waves"]:
            self.assertGreaterEqual(len(wave["quests"]), 1)
            for quest in wave["quests"]:
                self.assertEqual(list(quest), ["key", "taskId"])
                self.assertRegex(quest["key"], QUEST_KEY)
                self.assertRegex(quest["taskId"], TASK_ID)
                self.assertNotIn(quest["key"], seen_keys)
                self.assertNotIn(quest["taskId"], seen_ids)
                seen_keys.add(quest["key"])
                seen_ids.add(quest["taskId"])
        self.assertEqual(seen_keys, {f"VR-Q{number}" for number in range(11, 65)})

    def test_dependencies_point_inside_the_plan_and_backwards(self):
        order = {}
        for index, wave in enumerate(self.plan["waves"]):
            for position, quest in enumerate(wave["quests"]):
                order[quest["key"]] = (index, position)
        for quest, needs in self.plan["dependencies"].items():
            self.assertIn(quest, order)
            for need in needs:
                self.assertIn(need, order)
                self.assertLess(order[need], order[quest], f"{quest} must come after {need}")


class ImageManifestTests(unittest.TestCase):
    def test_images_exist_are_small_and_have_alt_text(self):
        folder = ROOT / "docs" / "assets" / "tanduna"
        images = json.loads((folder / "images.json").read_text(encoding="utf-8"))
        self.assertTrue(1 <= len(images) <= 6)
        self.assertTrue(images[0].get("cover"), "the first image is the cover")
        self.assertEqual(sum(1 for image in images if image.get("cover")), 1)
        total = 0
        for image in images:
            self.assertLessEqual(set(image), {"file", "altText", "caption", "cover"})
            path = folder / image["file"]
            self.assertTrue(path.is_file(), image["file"])
            self.assertIn(path.suffix, {".png", ".jpg", ".jpeg", ".webp"})
            size = path.stat().st_size
            self.assertLessEqual(size, 3 * 1024 * 1024, image["file"])
            total += size
            self.assertTrue(0 < len(image["altText"]) <= 300, image["file"])
            self.assertLessEqual(len(image.get("caption", "")), 500, image["file"])
        self.assertLessEqual(total, 8 * 1024 * 1024)


if __name__ == "__main__":
    unittest.main()
