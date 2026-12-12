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

    def test_reject_malformed_quarters_before_rendering(self):
        import sys
        sys.path.insert(0, str(ROOT / 'tools'))
        self.addCleanup(sys.path.pop, 0)
        from validate_plan import check_horizons
        plan = json.loads((ROOT / 'plan/tasks.json').read_text())
        vision = plan['vision']
        quarters = vision.pop('quarters')

        def rejected():
            errors = []
            check_horizons(plan, errors)
            self.assertIn('vision.quarters', str(errors))

        rejected()
        for malformed in (None, {}, quarters[:3], quarters * 2, [None] * 4):
            with self.subTest(shape=type(malformed)):
                vision['quarters'] = malformed
                rejected()
        vision['quarters'] = quarters
        for key in ('id', 'title', 'waves', 'ships', 'userCapability', 'observableOutcomes'):
            saved = quarters[-1].pop(key)
            with self.subTest(key=key):
                rejected()
                for value in (None, ' ', [], ['ok', ' '], [False]):
                    quarters[-1][key] = value
                    rejected()
            quarters[-1][key] = saved
        errors = []
        check_horizons(plan, errors)
        self.assertEqual(errors, [])

    def test_swapped_quarters_cannot_relabel_either_roadmap(self):
        import subprocess
        import sys
        from pathlib import Path
        from _support import temporary_directory
        plan = json.loads((ROOT / 'plan/tasks.json').read_text())
        quarters = plan['vision']['quarters']
        quarters[1], quarters[2] = quarters[2], quarters[1]
        with temporary_directory() as scratch:
            root = Path(scratch)
            (root / 'plan').mkdir()
            (root / 'tanduna').mkdir()
            (root / 'plan/tasks.json').write_text(json.dumps(plan))
            views = [root / 'ROADMAP.md', root / 'tanduna/roadmap.json']
            for view in views:
                view.write_text('prior view')
            result = subprocess.run([sys.executable, ROOT / 'tools/render_plan.py',
                                     '--root', root], capture_output=True, text=True, timeout=10)
            self.assertEqual(result.returncode, 2, result.stderr)
            self.assertIn('vision.quarters[1].id', result.stderr)
            self.assertIn('Q2', result.stderr)
            self.assertNotIn('Traceback', result.stderr)
            for view in views:
                self.assertEqual(view.read_text(), 'prior view')

    def test_callable_projections_reject_a_misplaced_milestone(self):
        import sys
        sys.path.insert(0, str(ROOT / 'tools'))
        self.addCleanup(sys.path.pop, 0)
        from render_plan import public_roadmap, render
        plan = json.loads((ROOT / 'plan/tasks.json').read_text())
        quarters = plan['vision']['quarters']
        quarters[1], quarters[2] = quarters[2], quarters[1]
        for project, value in [(public_roadmap, plan['vision']), (render, plan)]:
            with self.subTest(projection=project.__name__):
                with self.assertRaisesRegex(ValueError, 'Q2'):
                    project(value)

    def test_imported_projection_matches_the_checked_public_view(self):
        import subprocess
        import sys
        script = """
import json
from pathlib import Path
from tools.render_plan import public_roadmap
plan = json.loads(Path('plan/tasks.json').read_text())
print(json.dumps(public_roadmap(plan['vision'])))
"""
        result = subprocess.run([sys.executable, '-c', script], cwd=ROOT, text=True,
                                capture_output=True, timeout=10)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout),
                         json.loads((ROOT / 'tanduna/roadmap.json').read_text()))
