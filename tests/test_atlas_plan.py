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

    def test_publication_records_have_independent_dates_and_counts(self):
        export = json.loads((ROOT / 'plan/roadmap-export.json').read_text())
        historical = export['publication']
        self.assertEqual(historical['status'], 'NOT PUBLISHED')
        self.assertEqual(historical['lastVerifiedNativeTaskCount'], 0)
        self.assertIn('220', historical['scope'])
        self.assertEqual(historical['planDate'], '2026-09-08')
        snapshot = export['questBoardSnapshot']
        self.assertEqual(snapshot['asOf'], '2026-12-12')
        self.assertEqual(snapshot['publishedActive'], 47)
        self.assertEqual(snapshot['available'] + snapshot['waiting'], 47)
        self.assertEqual(snapshot['publishedWaveGroups'], 14)
        self.assertEqual(snapshot, json.loads((ROOT / 'plan/tasks.json').read_text())['questBoardSnapshot'])

    def test_long_term_checks_rejected_before_projection(self):
        import sys
        sys.path.insert(0, str(ROOT / 'tools'))
        self.addCleanup(sys.path.pop, 0)
        from validate_plan import check_horizons
        plan = json.loads((ROOT / 'plan/tasks.json').read_text())
        h = plan['vision']['horizons']
        h.pop('longTermChecks')
        for value in (None, [], [['one']], [[], ['ok']], [['ok'], 3],
                      [['a'], [' ']], [['a'], [False]], [['a'], ['b'], ['c']]):
            with self.subTest(value=value):
                if value is not None:
                    h['longTermChecks'] = value
                errors = []
                check_horizons(plan, errors)
                self.assertIn('longTermChecks', str(errors))
