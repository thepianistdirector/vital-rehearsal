import re
import unittest

from _support import ROOT


class GlossaryTests(unittest.TestCase):
    def test_definitions_and_links(self):
        text = (ROOT / "docs/GLOSSARY.md").read_text()
        entries = dict(re.findall(r"^## (.+)\n\n([^\n]+)", text, re.M))
        for term in ("Study", "Seal", "Attempt", "Bundle", "Manifest", "Model card",
                     "Card revision", "Evidence category", "PARTIAL", "Synthetic",
                     "Qualified review", "Source archive"):
            with self.subTest(term=term):
                self.assertTrue(entries[term].strip())
                self.assertRegex(entries[term], r"`[^`]+`")
        for doc in ("README.md", "CONTRIBUTING.md"):
            self.assertIn("](docs/GLOSSARY.md)", (ROOT / doc).read_text())
