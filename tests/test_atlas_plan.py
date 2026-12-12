"""Keep the public timetable and the scientific scope in the same plan."""
import json
import unittest

from _support import ROOT


class AtlasPlanTests(unittest.TestCase):
    def test_destination_and_first_six_demonstrations(self):
        roadmap = json.loads((ROOT / 'tanduna/roadmap.json').read_text())
        for word in ('2036', 'atlas', 'capacity'):
            self.assertIn(word, roadmap['vision'])
        year = roadmap['horizons'][-1]['summary']
        for word in ('November 2027', 'three', 'independent', 'unsupported', 'units'):
            self.assertIn(word, year)
        guide = (ROOT / 'docs/QUESTS.md').read_text()
        for demo in roadmap['quarters'][0]['goals']:
            self.assertIn('## ' + demo.split('. ', 1)[0] + '\n', guide)
        for quarter in roadmap['quarters']:
            self.assertTrue(any('agent' in goal.lower() for goal in quarter['goals']))
