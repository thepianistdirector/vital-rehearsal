import json
import math
import subprocess
import sys
import unittest

from _support import ROOT
from vital_rehearsal import atlas
from vital_rehearsal.contracts import ContractError


class AtlasTests(unittest.TestCase):
    def test_published_counterexample_and_domain(self):
        case = atlas.call("comparisons.inspect", {})
        self.assertEqual(case["quantity"]["unit"], "mmHg/s")
        self.assertEqual(len(case["rows"]), 101)
        # At zero, both cosine terms cancel in the subtraction. Only -2.5 * E remains.
        self.assertAlmostEqual(case["rows"][0]["difference"], -6.25)
        self.assertEqual(case["interpretation"], "OPEN")
        self.assertEqual(case["scope"]["qualified_review"], "PENDING")
        for row in case["rows"]:
            self.assertAlmostEqual(row["encoded"] - row["analytic"], row["difference"])
        self.assertEqual(case["peak"], max(case["rows"], key=lambda r: abs(r["difference"])))
        self.assertTrue(math.isfinite(case["peak"]["time_s"]))
        self.assertEqual(case, atlas.call("comparisons.inspect", {}))

    def test_reject_incompatible_or_unreviewed_inputs(self):
        for args in ({"unit": "mmHg"}, {"samples": True}, {"samples": 501},
                     {"duration_s": 11}, {"duration_s": float("nan")}, {"free_text": "x"}):
            with self.subTest(args=args), self.assertRaises(ContractError):
                atlas.call("comparisons.inspect", args)
        with self.assertRaises(ContractError):
            atlas.call("model.scope", {"model": "unknown"})

    def test_cli_matches_api_and_preserves_the_source_limit(self):
        command = [sys.executable, "-I", ROOT / "vital-rehearsal", "atlas"]
        raw = subprocess.check_output([*command, "comparisons.inspect"], timeout=10)
        self.assertEqual(json.loads(raw), atlas.call("comparisons.inspect", {}))
        scope = atlas.call("limitations.report", {})
        self.assertIn("derivative", scope["limitation"])
        self.assertEqual(scope["empirical_validation"], "NOT_ESTABLISHED")
        self.assertEqual(atlas.call("model.scope", {"model": "synthetic-fcfs"})["coupling"], "NONE")
