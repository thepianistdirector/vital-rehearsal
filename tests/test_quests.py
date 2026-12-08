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
    def _load(self) -> dict:
        return json.loads((ROOT / "tanduna" / "quests.json").read_text(encoding="utf-8"))

    def test_repo_quests_catalog_passes_validation(self):
        errors, _count = validate_quests.validate(ROOT)
        self.assertEqual(errors, [])

    def test_validator_rejects_missing_required_fields_and_invalid_difficulty(self):
        bad = copy.deepcopy(self._load())
        bad["quests"][0].pop("acceptance_criteria")
        bad["quests"][0]["difficulty"] = "impossible"
        errors = validate_quests.validate_data(bad, ROOT)
        self.assertTrue(any("acceptance_criteria" in e for e in errors), errors)
        self.assertTrue(any("difficulty" in e for e in errors), errors)

    def test_validator_rejects_missing_github_issue_and_unknown_roadmap_task(self):
        bad = copy.deepcopy(self._load())
        bad["quests"][0].pop("github_issue")
        bad["quests"][1]["roadmap_tasks"] = ["VR-W99-99"]
        bad["quests"][2]["github_issue"] = bad["quests"][2]["github_issue"] + "\n"
        errors = validate_quests.validate_data(bad, ROOT)
        self.assertTrue(any("github_issue" in e for e in errors), errors)
        self.assertTrue(any("unknown roadmap_tasks id" in e for e in errors), errors)
        self.assertTrue(any(bad["quests"][2]["id"] in e and "github_issue" in e for e in errors), errors)

    def test_validator_fails_closed_when_canonical_plan_is_unavailable(self):
        data = copy.deepcopy(self._load())
        errors = validate_quests.validate_data(data, ROOT / "tests")
        self.assertTrue(any("plan/tasks.json unavailable" in e for e in errors), errors)

    def test_validator_rejects_parent_escaping_scope_paths(self):
        bad = copy.deepcopy(self._load())
        bad["quests"][0]["scope_paths"] = ["../outside.py"]
        errors = validate_quests.validate_data(bad, ROOT)
        self.assertTrue(any("scope_paths" in e for e in errors), errors)


if __name__ == "__main__":
    unittest.main()
