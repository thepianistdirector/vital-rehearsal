"""Regression checks for GitHub Actions CI and cross-family review model allowlist."""

from __future__ import annotations

import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class CiConfigTests(unittest.TestCase):
    def test_review_models_allowlist_maps_required_families(self):
        path = ROOT / ".github" / "review-models.json"
        self.assertTrue(path.is_file(), f"missing {path}")
        data = json.loads(path.read_text(encoding="utf-8"))
        self.assertEqual(data.get("schemaVersion"), 1)
        models = data.get("models")
        self.assertIsInstance(models, dict)
        self.assertEqual(models.get("claude-opus-5-5"), "anthropic")
        self.assertEqual(models.get("gpt-6.3-astra"), "openai")
        self.assertEqual(models.get("gemini-4-neon"), "google")
        self.assertEqual(models.get("gemini-4-neon-high"), "google")
        self.assertEqual(models.get("gemini-4-neon-medium"), "google")
        self.assertTrue(set(models.values()) <= {"anthropic", "openai", "google"})

    def test_openai_identity_is_exact_and_has_no_same_family_reviewer(self):
        models = json.loads((ROOT / ".github/review-models.json").read_text())["models"]
        current = "gpt-6.3-astra"
        self.assertEqual([k for k, v in models.items() if v == "openai"], [current])
        for unknown in ("gpt-6.2-astra", "gpt", "GPT", "gpt-6.3", current + "-high"):
            self.assertNotIn(unknown, models)
        # This file supplies family identities only. The review service checks approvals.
        others = {key for key, family in models.items() if family != models[current]}
        self.assertNotIn(current, others)
        self.assertIn("claude-opus-5-5", others)
        self.assertIn("gemini-4-neon", others)

    def test_ci_workflow_runs_required_verification_gates_without_duplicate_main_push(self):
        path = ROOT / ".github" / "workflows" / "ci.yml"
        self.assertTrue(path.is_file(), f"missing {path}")
        text = path.read_text(encoding="utf-8")
        self.assertNotIn("\n  push:\n", text, "avoid duplicate main push trigger")
        for required in (
            "contents: read",
            "ready_for_review",
            "!github.event.pull_request.draft",
            "ubuntu-latest",
            'python-version: "3.12"',
            "requirements.txt",
            "unittest discover -s tests",
            "tools/validate_plan.py",
            "tools/render_plan.py --check",
            "tools/validate_quests.py",
            "tools/package_cli.py",
        ):
            self.assertIn(required, text, f"CI workflow missing required token: {required}")


if __name__ == "__main__":
    unittest.main()
