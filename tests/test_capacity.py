import json
import subprocess
import sys
import unittest

from _support import ROOT
from vital_rehearsal.atlas import call
from vital_rehearsal.contracts import ContractError


class CapacityTests(unittest.TestCase):
    def test_same_load_reverses_the_preference(self):
        table = call('capacity.compare', {})
        self.assertEqual(table['coupling'], 'NONE')
        early, late = table['cases']
        self.assertEqual(early['preferred'], 'extra_site')
        self.assertEqual(late['preferred'], 'longer_hours')
        self.assertEqual(table['preference_changes'], 1)
        # Six simultaneous jobs, 2 h each. Three sites finish two batches.
        self.assertEqual(early['extra_site']['wait_total_h'], 6)
        self.assertEqual(early['longer_hours']['wait_total_h'], 12)
        self.assertEqual(early['extra_site']['staff_hours'], 24)
        self.assertEqual(early['longer_hours']['staff_hours'], 24)
        self.assertEqual(late['extra_site']['refused'], 6)
        self.assertIsNone(late['extra_site']['mean_wait_h'])
        for case in [early, late]:
            for key in ('baseline', 'extra_site', 'longer_hours'):
                row = case[key]
                self.assertEqual(row['served'] + row['refused'], 6)
                self.assertEqual(row['busy_hours'], 2 * row['served'])
                self.assertLessEqual(row['busy_hours'], row['staff_hours'])

    def test_finish_at_close_is_allowed_and_ties_stay_visible(self):
        case = call('capacity.compare', {'arrival_hours': [6, 6]})['cases'][0]
        self.assertEqual(case['preferred'], 'tie')
        self.assertEqual(case['baseline']['served'], 2)
        self.assertEqual(case['baseline']['wait_total_h'], 0)
        self.assertEqual(call('capacity.compare', {'arrival_hours': [11]})['cases'][0]['preferred'], 'tie')

    def test_closed_synthetic_input_and_cli_parity(self):
        for invalid in ([], [True], [1.5], [-1], [12], [1] * 97, ['record']):
            with self.assertRaises(ContractError):
                call('capacity.compare', {'arrival_hours': invalid})
        command = [sys.executable, '-I', ROOT / 'vital-rehearsal', 'atlas', 'capacity.compare']
        table = json.loads(subprocess.check_output(command, timeout=10))
        self.assertEqual(table, call('capacity.compare', {}))
        self.assertNotIn('jobs', table)

    def test_null_is_not_an_omitted_calendar(self):
        with self.assertRaises(ContractError):
            call('capacity.compare', {'arrival_hours': None})
