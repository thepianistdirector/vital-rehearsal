"""Check the error contract at the CLI boundary and against its reference."""
import ast
import json
from pathlib import Path
import re
import subprocess
import sys
import unittest

from _support import ROOT, temporary_directory
from vital_rehearsal import research
from vital_rehearsal.contracts import ContractError


class ErrorTests(unittest.TestCase):
    def setUp(self):
        scratch = temporary_directory()
        self.addCleanup(scratch.cleanup)
        self.root = Path(scratch.name)

    def rejected(self, *args):
        proc = subprocess.run([sys.executable, "-I", ROOT / "vital-rehearsal", "research", *args],
                              cwd=self.root, capture_output=True, text=True, timeout=10)
        self.assertEqual(proc.returncode, 2, proc.stderr)
        data = json.loads(proc.stdout)
        self.assertEqual(data["state"], "REJECTED_OR_FAILED")
        self.assertTrue(data["reason"])
        self.assertFalse(proc.stderr)
        return data

    def test_wrong_units_schema_and_numeric_fields(self):
        for field, bad, code in [("time_unit", "minute", "VR-E005"),
                                 ("schema", "unsupported", "VR-E004"),
                                 ("servers", True, "VR-E013"),
                                 ("timeout_s", 10**400, "VR-E011"),
                                 ("service_delay_s", -1, "VR-E015")]:
            with self.subTest(field=field):
                spec = research.example("synthetic-fcfs")
                spec[field] = bad
                (self.root / "draft").write_text(json.dumps(spec))
                data = self.rejected("seal", "draft", "--output", "sealed")
                self.assertEqual(data["code"], code)
                self.assertIn(field, data["reason"])
                self.assertFalse((self.root / "sealed").exists())
                if field == "time_unit":
                    self.assertIn("second", data["reason"])

    def test_malformed_input_and_missing_file(self):
        self.assertEqual(self.rejected("validate", "absent")["code"], "VR-E029")
        (self.root / "bad").write_text('{"secret-sentinel":')
        data = self.rejected("validate", "bad")
        self.assertEqual(data["code"], "VR-E028")
        self.assertNotIn("sentinel", str(data))

    def test_bundle_integrity_and_study_integrity_have_distinct_codes(self):
        spec = research.example("synthetic-fcfs")
        spec["seal"] = research.sha(research.canonical_json(spec))
        directory, _ = research.run(spec, self.root)
        spec["servers"] = 2
        (directory / "study.json").write_text(json.dumps(spec))
        self.assertEqual(self.rejected("inspect", directory)["code"], "VR-E019")
        (directory / "manifest.json").write_text(json.dumps(research.manifest(directory)))
        self.assertEqual(self.rejected("inspect", directory)["code"], "VR-E020")

    def test_compatibility_and_complete_reference(self):
        self.assertIsNone(ContractError("old").code)
        codes = []
        for filename in ("research.py", "contracts.py"):
            source = (ROOT / "src/vital_rehearsal" / filename).read_text()
            codes += re.findall(r"VR-E\d{3}", source)
            if filename == "research.py":
                for fn in ast.parse(source).body:
                    if isinstance(fn, ast.FunctionDef) and fn.name in {"validate", "inspect", "number", "manifest"}:
                        for node in ast.walk(fn):
                            if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "ContractError":
                                self.assertIn("code", [kw.arg for kw in node.keywords])
        self.assertEqual(len(codes), len(set(codes)))
        doc = (ROOT / "docs/ERRORS.md").read_text()
        self.assertCountEqual(codes, re.findall(r"VR-E\d{3}", doc))
        self.assertCountEqual(codes, re.findall(r"^\| (VR-E\d{3}) \| [^|]+ \| [^|]+ \|$", doc, re.M))

    def test_json_limit_at_file_boundary(self):
        from vital_rehearsal.contracts import MAX_JSON_BYTES, read_json, read_regular
        path = self.root / "limit.json"
        path.write_bytes(b"{}".ljust(MAX_JSON_BYTES))
        self.assertEqual(read_json(path), {})
        with path.open("ab") as stream:
            stream.write(b" ")
        self.assertEqual(self.rejected("validate", path)["code"], "VR-E027")
        with self.assertRaises(ContractError) as error:
            read_regular(path)
        self.assertEqual(error.exception.code, "VR-E031")

    def test_cli_usage_errors_are_distinct_from_document_errors(self):
        for argv in (["seal", "draft.json"], ["example", "--model", "other", "--output", "x"]):
            proc = subprocess.run([sys.executable, "-I", ROOT / "vital-rehearsal", "research", *argv],
                                  cwd=self.root, capture_output=True, text=True)
            self.assertEqual(proc.returncode, 2)
            self.assertEqual(proc.stdout, "")
            self.assertIn("usage:", proc.stderr)

    def test_inspection_rejects_pairs_even_when_the_seal_reconstructs(self):
        spec = research.example("synthetic-fcfs")
        spec["seal"] = research.sha(research.canonical_json(spec))
        directory, _ = research.run(spec, self.root)
        (directory / "study.json").write_text(json.dumps(list(spec.items())))
        (directory / "manifest.json").write_text(json.dumps(research.manifest(directory)))
        self.assertEqual(self.rejected("inspect", directory)["code"], "VR-E001")

    def test_compact_input_must_fit_after_sealing(self):
        from vital_rehearsal.contracts import MAX_JSON_BYTES, canonical_json, read_json
        draft = research.example("synthetic-fcfs")
        jobs = [{"id": f"{i:040d}", "arrival_s": 0, "service_s": 1} for i in range(10000)]
        draft["jobs"] = jobs
        path = self.root / "draft"
        path.write_text(json.dumps(draft, separators=(",", ":")))
        self.assertLess(path.stat().st_size, MAX_JSON_BYTES)
        self.assertGreater(len(canonical_json(draft)), MAX_JSON_BYTES)
        self.assertEqual(self.rejected("seal", "draft", "--output", "sealed")["code"], "VR-E027")
        self.assertFalse((self.root / "sealed").exists())

        # A compact, correctly hashed input also needs to fit in a new bundle.
        study = dict(draft, seal=research.sha(canonical_json(draft)))
        path.write_text(json.dumps(study, separators=(",", ":")))
        self.assertLess(path.stat().st_size, MAX_JSON_BYTES)
        self.assertEqual(self.rejected("run", "draft", "--output", "runs")["code"], "VR-E027")
        self.assertFalse((self.root / "runs").exists())

        # Fill the last few bytes by extending IDs, without exceeding 64 characters.
        step = len(canonical_json(study)) - len(canonical_json(dict(study, jobs=jobs[:-1])))
        excess = len(canonical_json(study)) - MAX_JSON_BYTES
        del jobs[-((excess + step - 1) // step):]
        remaining = MAX_JSON_BYTES - len(canonical_json(study))
        for job in jobs:
            extra = min(24, remaining)
            job["id"] += "x" * extra
            remaining -= extra
            if not remaining:
                break
        path.write_text(json.dumps(draft, separators=(",", ":")))
        subprocess.run([sys.executable, "-I", ROOT / "vital-rehearsal", "research",
                        "seal", "draft", "--output", "sealed"], cwd=self.root,
                       check=True, capture_output=True, timeout=10)
        sealed = self.root / "sealed"
        self.assertEqual(sealed.stat().st_size, MAX_JSON_BYTES)
        self.assertEqual(research.validate(read_json(sealed)), draft)
        jobs[-1]["id"] += "x"
        path.write_text(json.dumps(draft, separators=(",", ":")))
        self.assertEqual(self.rejected("seal", "draft", "--output", "over")["code"], "VR-E027")
        self.assertFalse((self.root / "over").exists())
