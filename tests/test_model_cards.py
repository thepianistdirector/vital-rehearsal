"""Tests for Wave 106 versioned model applicability cards (VR-W06-01..03)."""

from __future__ import annotations

import copy
import html
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from vital_rehearsal import model_cards  # noqa: E402
from vital_rehearsal.contracts import ContractError, canonical_json  # noqa: E402
from vital_rehearsal.research import MODEL, example, inspect, run, sha, validate  # noqa: E402


class ModelCardVersioningTests(unittest.TestCase):
    def setUp(self):
        (ROOT / ".cache").mkdir(exist_ok=True)
        self.temp = tempfile.TemporaryDirectory(dir=ROOT / ".cache")
        self.root = Path(self.temp.name)

    def tearDown(self):
        self.temp.cleanup()

    def test_cards_have_immutable_revision_compatibility_and_sha(self):
        for model_id in (MODEL, "synthetic-fcfs"):
            card = model_cards.card_for(model_id)
            self.assertEqual(card["card_schema_version"], "vital-model-card/1")
            self.assertEqual(card["id"], model_id)
            self.assertTrue(card["card_revision"].startswith(f"{model_id}@"))
            self.assertIsInstance(card["compatibility_consequence"], str)
            self.assertTrue(card["compatibility_consequence"].strip())
            self.assertEqual(len(card["card_sha256"]), 64)
            # Recomputing card_sha256 matches deterministic canonical digest.
            body = copy.deepcopy(card)
            digest = body.pop("card_sha256")
            self.assertEqual(digest, sha(canonical_json(body)))

    def test_changing_card_content_without_new_revision_is_rejected(self):
        from vital_rehearsal import research_model

        enriched = {"card_schema_version", "card_revision", "compatibility_consequence", "represented_mechanisms",
                    "omitted_mechanisms", "evidence_categories", "supported_transitions", "card_sha256"}
        base = {k: v for k, v in model_cards.card_for(MODEL).items() if k not in enriched}
        self.assertEqual(model_cards.bental_card(base), research_model.card())
        widened = dict(base, supported_domain=base["supported_domain"].replace("0..10 seconds", "0..60 seconds"))
        with self.assertRaisesRegex(ContractError, "card_revision"):
            model_cards.bental_card(widened)

    def test_cards_distinguish_represented_and_omitted_mechanisms(self):
        bental = model_cards.card_for(MODEL)
        self.assertTrue(bental["represented_mechanisms"])
        self.assertTrue(bental["omitted_mechanisms"])
        self.assertTrue(all(isinstance(x, str) and x.strip() for x in bental["represented_mechanisms"]))
        self.assertTrue(all(isinstance(x, str) and x.strip() for x in bental["omitted_mechanisms"]))
        self.assertTrue(any("whole-body" in x.lower() for x in bental["omitted_mechanisms"]))

        sched = model_cards.card_for("synthetic-fcfs")
        self.assertTrue(sched["represented_mechanisms"])
        self.assertTrue(sched["omitted_mechanisms"])
        self.assertTrue(any("physiology" in x.lower() for x in sched["omitted_mechanisms"]))

    def test_cards_separate_four_evidence_categories(self):
        required = {
            "code_verification",
            "reference_agreement",
            "empirical_validation",
            "qualified_interpretation",
        }
        for model_id in (MODEL, "synthetic-fcfs"):
            cats = model_cards.card_for(model_id)["evidence_categories"]
            self.assertEqual(set(cats.keys()), required)
            for name, entry in cats.items():
                self.assertIn("status", entry, name)
                self.assertIn("source", entry, name)
                self.assertIn("summary", entry, name)
            self.assertEqual(cats["empirical_validation"]["status"], "NOT_ESTABLISHED")
            self.assertEqual(cats["qualified_interpretation"]["status"], "PENDING")

    def test_study_seal_binds_card_revision_and_rejects_mismatch(self):
        for model_id in (MODEL, "synthetic-fcfs"):
            draft = example(model_id)
            self.assertEqual(draft["card_revision"], model_cards.card_for(model_id)["card_revision"])
            sealed = dict(draft)
            sealed["seal"] = sha(canonical_json(draft))
            validate(sealed)

            wrong = dict(draft)
            wrong["card_revision"] = f"{model_id}@999"
            wrong["seal"] = sha(canonical_json(wrong))
            with self.assertRaises(ContractError):
                validate(wrong)

            missing = dict(draft)
            missing.pop("card_revision")
            missing["seal"] = sha(canonical_json(missing))
            with self.assertRaises(ContractError):
                validate(missing)

    def test_bundle_persists_versioned_card_and_report_renders_evidence_categories(self):
        draft = example("synthetic-fcfs")
        draft["seal"] = sha(canonical_json(draft))
        bundle, result = run(draft, self.root)
        self.assertEqual(result["execution_state"], "COMPLETED")
        persisted = json.loads((bundle / "model-card.json").read_text(encoding="utf-8"))
        self.assertEqual(persisted["card_revision"], model_cards.card_for("synthetic-fcfs")["card_revision"])
        self.assertIn("evidence_categories", persisted)
        self.assertIn("represented_mechanisms", persisted)
        self.assertIn("omitted_mechanisms", persisted)
        report_html = (bundle / "report.html").read_text(encoding="utf-8")
        self.assertIn(persisted["card_revision"], report_html)
        self.assertIn("empirical_validation", report_html)
        self.assertIn("qualified_interpretation", report_html)
        for name, entry in persisted["evidence_categories"].items():
            row = report_html.split(f'<th scope="row">{name}</th>', 1)[1].split("</tr>", 1)[0]
            self.assertIn(html.escape(entry["source"]), row, name)

    def test_legacy_v1_study_gets_actionable_replay_diagnostic(self):
        legacy = example("synthetic-fcfs")
        legacy.pop("card_revision")
        legacy["schema"] = "vital-research/1"
        legacy["seal"] = sha(canonical_json(legacy))
        with self.assertRaisesRegex(ContractError, "source.pyz"):
            validate(legacy)

    def test_bental_card_assigns_pleural_forcing_to_p_l_not_z(self):
        # Source equations: P_L (algebraic[0]) is prescribed forcing; z (state 6) couples only to p_c.
        represented = model_cards.card_for(MODEL)["represented_mechanisms"]
        pleural = [m for m in represented if "pleural" in m.lower()]
        self.assertEqual(len(pleural), 1)
        self.assertIn("P_L", pleural[0])
        self.assertNotIn("(z", pleural[0])
        self.assertTrue(any("(z)" in m and "p_c" in m for m in represented))


if __name__ == "__main__":
    unittest.main()
