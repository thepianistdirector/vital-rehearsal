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
        self.assertEqual(models.get("gpt-6.2-astra"), "openai")
        self.assertEqual(models.get("gemini-4-neon"), "google")
        self.assertTrue(
            all(isinstance(k, str) and k and isinstance(v, str) and v for k, v in models.items())
        )

    def test_ci_workflow_runs_required_verification_gates(self):
        path = ROOT / ".github" / "workflows" / "ci.yml"
        self.assertTrue(path.is_file(), f"missing {path}")
        text = path.read_text(encoding="utf-8")
        for required in (
            "contents: read",
            "ubuntu-latest",
            'python-version: "3.12"',
            "requirements.txt",
            "unittest discover -s tests",
            "tools/validate_plan.py",
            "tools/render_plan.py --check",
            "tools/package_cli.py",
        ):
            self.assertIn(required, text, f"CI workflow missing required token: {required}")


if __name__ == "__main__":
    unittest.main()
