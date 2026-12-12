"""Test the checkout instructions and both public projections offline."""
import json
import re
import subprocess
import sys
import unittest
from pathlib import Path

from _support import ROOT, temporary_directory


class LearningPathTests(unittest.TestCase):
    def test_queue_walkthrough(self):
        commands = (ROOT / "README.md").read_text().split("<!-- queue-walkthrough -->\n```sh\n")[1].split("```")[0]
        with temporary_directory() as scratch:
            # Only run the documented CLI and the local JSON parser, without a shell.
            for line in commands.splitlines():
                prefix = ".venv/bin/python -I vital-rehearsal research "
                self.assertTrue(line.startswith(prefix))
                args = line.removeprefix(prefix).split()
                if args == ["inspect", "runs/lesson/*"]:
                    bundle, = Path(scratch, "runs/lesson").iterdir()
                    args[-1] = str(bundle)
                result = subprocess.run([sys.executable, "-I", ROOT / "vital-rehearsal", "research", *args],
                                        cwd=scratch, capture_output=True, text=True, timeout=20)
                self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertEqual(args[0], "inspect")
            data = json.loads(result.stdout)
            self.assertEqual(data["integrity"], "VERIFIED")
            self.assertEqual(data["result"]["metrics"]["mean_wait_s"], 2.75)

    def test_public_views(self):
        sys.path.insert(0, str(ROOT / "tools"))
        import render_plan
        views = render_plan.render(json.loads((ROOT / "plan/tasks.json").read_text()))
        self.assertEqual(views["tanduna/roadmap.json"], (ROOT / "tanduna/roadmap.json").read_text())
        graph = (ROOT / "docs/QUESTS.md").read_text()
        rows = re.findall(r"^\| \[(VR-Q\d+)\].*?/(tsk_[0-9a-f]{32})\) \| ([^|]+) \|", graph, re.M)
        seen = set()
        self.assertEqual(len(set(row[1] for row in rows)), 47)
        for key, _, needs in rows:
            self.assertNotIn(key, seen)
            self.assertTrue(set(re.findall(r"VR-Q\d+", needs)) <= seen, key)
            seen.add(key)
        self.assertEqual(len(seen), 47)
