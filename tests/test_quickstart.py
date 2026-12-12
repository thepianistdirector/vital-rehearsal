import json
from pathlib import Path
import re
import subprocess
import sys
import unittest

from _support import ROOT, temporary_directory


class QuickstartTests(unittest.TestCase):
    def test_documented_commands(self):
        doc = (ROOT / "docs/QUICKSTART.md").read_text()
        block, = re.findall(r"<!-- quickstart-commands -->\n```sh\n(.*?)\n```", doc, re.S)
        setup, install, *commands = block.splitlines()
        self.assertEqual(setup, "python3.12 -m venv .venv")
        self.assertEqual(install, ".venv/bin/python -m pip install -r requirements.txt")
        self.assertEqual([c.split()[4] for c in commands], ["example", "seal", "run", "inspect"])
        with temporary_directory() as scratch:
            # The README lesson may already exist in this checkout.
            for name in ("draft.json", "study.json"):
                Path(scratch, name).write_text("keep")
            Path(scratch, "runs/lesson/prior").mkdir(parents=True)
            for cmd in commands:
                python, isolated, runner, namespace, *args = cmd.split()
                self.assertEqual([python, isolated, runner, namespace],
                                 [".venv/bin/python", "-I", "vital-rehearsal", "research"])
                if args[-1].endswith("/*"):
                    directory, = Path(scratch).glob(args[-1])
                    args[-1] = str(directory)
                result = subprocess.run([sys.executable, "-I", ROOT / runner, namespace, *args],
                                        cwd=scratch, capture_output=True, text=True, timeout=20)
                self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            verified = json.loads(result.stdout)
            self.assertEqual(verified["integrity"], "VERIFIED")
            self.assertEqual(verified["result"]["metrics"]["mean_wait_s"], 2.75)
