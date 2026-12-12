import io
import json
from contextlib import redirect_stdout
from pathlib import Path
import unittest
from unittest.mock import patch

from _support import temporary_directory
from vital_rehearsal import research


class DemoTests(unittest.TestCase):
    def setUp(self):
        temp = temporary_directory()
        self.addCleanup(temp.cleanup)
        self.path = Path(temp.name) / "lesson"

    def invoke(self, *args, status=0):
        with redirect_stdout(io.StringIO()) as out:
            code = research.main(["demo", "--output", str(self.path), *args])
        self.assertEqual(code, status, out.getvalue())
        return json.loads(out.getvalue())

    def test_default_reuses_validation_and_checks_the_artifacts(self):
        with patch.object(research, "validate", wraps=research.validate) as validate:
            data = self.invoke()
        self.assertGreaterEqual(validate.call_count, 2)
        self.assertEqual(data["inspection"]["integrity"], "VERIFIED")
        bundle = Path(data["bundle"])
        self.assertEqual(research.inspect(bundle)["metrics"]["mean_wait_s"], 2.75)
        self.assertEqual(Path(data["study"]).read_bytes(), (bundle / "study.json").read_bytes())
        self.assertEqual(Path(data["report"]), bundle / "report.html")
        self.assertTrue(Path(data["report"]).is_file())

    def test_named_published_example_in_empty_directory(self):
        self.path.mkdir()
        data = self.invoke("--model", research.MODEL)
        self.assertEqual(research.inspect(Path(data["bundle"]))["conclusion"],
                         "NUMERICAL_OUTPUT_WITH_SOURCE_WARNINGS")

    def test_keep_existing_files(self):
        self.path.mkdir()
        marker = self.path / ".keep"
        marker.write_text("original")
        self.assertIn("empty", self.invoke(status=2)["reason"])
        self.assertEqual(list(self.path.iterdir()), [marker])
        self.assertEqual(marker.read_text(), "original")

    def test_intact_failure_is_not_a_successful_demo(self):
        # The worker is a separate process. Simulate a failed launch at its boundary.
        with patch.object(research.subprocess, "Popen", side_effect=OSError("unavailable")):
            data = self.invoke(status=1)
        self.assertEqual(data["execution_state"], "FAILED")
        self.assertEqual(data["inspection"]["integrity"], "VERIFIED")
        self.assertTrue(Path(data["report"]).exists())

    def test_list_demo_destination_shows_actual_attempt(self):
        data = self.invoke()
        with redirect_stdout(io.StringIO()) as out:
            self.assertEqual(research.main(["list", "--output", str(self.path)]), 0)
        self.assertEqual(json.loads(out.getvalue())["attempts"],
                         [{"directory": data["bundle"], "state": "COMPLETED"}])

    def test_demo_never_writes_an_unreadable_sealed_queue(self):
        from vital_rehearsal.contracts import MAX_JSON_BYTES
        draft = research.example("synthetic-fcfs")
        draft["jobs"] = [{"id": f"{i:040d}", "arrival_s": 0, "service_s": 1}
                         for i in range(10000)]
        self.assertLess(len(json.dumps(draft, separators=(",", ":"))), MAX_JSON_BYTES)
        with patch.object(research, "example", return_value=draft):
            reply = self.invoke(status=2)
        self.assertIn("1 MiB", reply["reason"])
        self.assertFalse((self.path / "study.json").exists())
        self.assertFalse((self.path / "runs").exists())
