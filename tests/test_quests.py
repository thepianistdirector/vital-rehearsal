"""Regression tests for Tanduna contributor quests catalog and validator."""

from __future__ import annotations

import copy
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import validate_quests  # noqa: E402


class QuestCatalogTests(unittest.TestCase):
    def test_repo_quests_catalog_passes_validation(self):
        errors, count = validate_quests.validate(ROOT)
        self.assertEqual(errors, [])
        self.assertGreaterEqual(count, 6)
        self.assertLessEqual(count, 12)

    def test_catalog_contains_good_first_issues_and_valid_schema(self):
        data = json.loads((ROOT / "tanduna" / "quests.json").read_text(encoding="utf-8"))
        self.assertEqual(data.get("project"), "vital-rehearsal")
        quests = data["quests"]
        self.assertTrue(any(q.get("good_first_issue") for q in quests))
        self.assertEqual(len({q["id"] for q in quests}), len(quests))

    def test_validator_rejects_missing_required_fields_and_invalid_difficulty(self):
        data = json.loads((ROOT / "tanduna" / "quests.json").read_text(encoding="utf-8"))
        bad = copy.deepcopy(data)
        bad["quests"][0].pop("acceptance_criteria")
        bad["quests"][0]["difficulty"] = "impossible"
        errors = validate_quests.validate_data(bad, ROOT)
        self.assertTrue(any("acceptance_criteria" in e for e in errors), errors)
        self.assertTrue(any("difficulty" in e for e in errors), errors)

    def test_validator_rejects_parent_escaping_scope_paths(self):
        data = json.loads((ROOT / "tanduna" / "quests.json").read_text(encoding="utf-8"))
        bad = copy.deepcopy(data)
        bad["quests"][0]["scope_paths"] = ["../outside.py"]
        errors = validate_quests.validate_data(bad, ROOT)
        self.assertTrue(any("scope_paths" in e for e in errors), errors)


if __name__ == "__main__":
    unittest.main()
