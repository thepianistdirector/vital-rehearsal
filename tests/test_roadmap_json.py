"""Shape and sync checks for tanduna/roadmap.json, the roadmap uploaded to Tanduna."""

from __future__ import annotations

import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ROADMAP_JSON = ROOT / "tanduna" / "roadmap.json"

HORIZON_LABELS = ["5 years", "3 years", "12 months"]
QUARTERS = [
    ("Q1 · Dec 2026–Feb 2027", "now"),
    ("Q2 · Mar–May 2027", "next"),
    ("Q3 · Jun–Aug 2027", "later"),
    ("Q4 · Sep–Nov 2027", "later"),
]


def _text(test: unittest.TestCase, value, limit: int, where: str) -> None:
    test.assertIsInstance(value, str, where)
    test.assertTrue(value.strip(), f"{where} is empty")
    test.assertEqual(value, value.strip(), f"{where} has surrounding whitespace")
    test.assertLessEqual(len(value), limit, f"{where} is {len(value)} chars, limit {limit}")


def _goals(test: unittest.TestCase, goals, where: str) -> None:
    test.assertIsInstance(goals, list, where)
    test.assertGreaterEqual(len(goals), 1, f"{where} has no goals")
    test.assertLessEqual(len(goals), 8, f"{where} has more than 8 goals")
    for index, goal in enumerate(goals):
        _text(test, goal, 240, f"{where} goal {index}")


class RoadmapJsonTests(unittest.TestCase):
    def setUp(self) -> None:
        self.data = json.loads(ROADMAP_JSON.read_text(encoding="utf-8"))

    def test_top_level_shape(self):
        self.assertEqual(list(self.data), ["vision", "horizons", "quarters"])
        _text(self, self.data["vision"], 1200, "vision")

    def test_horizons_shape(self):
        horizons = self.data["horizons"]
        self.assertEqual([h["label"] for h in horizons], HORIZON_LABELS)
        for horizon in horizons:
            where = f"horizon {horizon['label']}"
            self.assertEqual(list(horizon), ["label", "summary", "goals"], where)
            _text(self, horizon["summary"], 800, f"{where} summary")
            _goals(self, horizon["goals"], where)

    def test_quarters_shape(self):
        quarters = self.data["quarters"]
        self.assertEqual([(q["label"], q["status"]) for q in quarters], QUARTERS)
        for quarter in quarters:
            where = f"quarter {quarter['label']}"
            self.assertEqual(list(quarter), ["label", "status", "theme", "summary", "goals"], where)
            _text(self, quarter["theme"], 120, f"{where} theme")
            _text(self, quarter["summary"], 800, f"{where} summary")
            _goals(self, quarter["goals"], where)

    def test_quarter_themes_match_roadmap_prose(self):
        prose = (ROOT / "ROADMAP.md").read_text(encoding="utf-8")
        plan = json.loads((ROOT / "plan/tasks.json").read_text(encoding="utf-8"))
        for index, (quarter, milestone) in enumerate(
                zip(self.data["quarters"], plan["vision"]["quarters"], strict=True), 1):
            identifier = f"Q{index}"
            self.assertEqual(milestone["id"], identifier)
            self.assertEqual(quarter["theme"], milestone["title"])
            self.assertEqual(quarter["summary"], milestone["userCapability"])
            self.assertTrue(quarter["label"].startswith(identifier + " · "))
            self.assertIn(f"### {identifier}: {quarter['theme']} (", prose)

    def test_current_quarter_lists_the_planned_waves_in_order(self):
        plan = json.loads((ROOT / "plan" / "tasks.json").read_text(encoding="utf-8"))
        planned = [
            wave["name"]
            for month in plan["vision"]["horizons"]["nextThreeMonths"]
            for wave in month["waves"]
        ]
        self.assertEqual(len(planned), 6)
        goals = self.data["quarters"][0]["goals"]
        self.assertEqual([goal.split(". ", 1)[0] for goal in goals], planned)

    def test_no_clinical_or_patient_data_promises(self):
        blob = json.dumps(self.data).lower()
        for phrase in ("clinical decision", "dosing advice", "real patient data is used", "diagnosis", "diagnose patients"):
            self.assertNotIn(phrase, blob)


if __name__ == "__main__":
    unittest.main()
