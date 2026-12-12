import math
import unittest

from _support import ROOT
from vital_rehearsal.atlas import call
from vital_rehearsal.contracts import ContractError


class ChallengeTests(unittest.TestCase):
    def test_common_grid_and_hand_differences(self):
        comparison = call('comparisons.challenge', {})
        levels = comparison['levels']
        self.assertEqual([l['samples'] for l in levels], [21, 41, 81])
        for level in levels:
            grid = call('comparisons.inspect', {'samples': level['samples']})['rows']
            self.assertEqual(len(level['points']), 19)
            self.assertEqual([p['time_s'] for p in level['points']], [i / 4 for i in range(1, 20)])
            for row in level['points']:
                i = row['index']
                slope = ((grid[i+1]['pressure_mmHg'] - grid[i-1]['pressure_mmHg']) /
                         (grid[i+1]['time_s'] - grid[i-1]['time_s']))
                self.assertAlmostEqual(row['slope'], slope)
            self.assertGreater(level['min_encoded_gap'], 5)
        for coarse, fine in zip(levels, levels[1:]):
            ratio = coarse['max_analytic_gap'] / fine['max_analytic_gap']
            self.assertTrue(3.8 < ratio < 4.2, ratio)
        self.assertEqual(comparison['interpretation'], 'OPEN')

    def test_sampling_bounds_and_unsupported_units(self):
        for args in ({'intervals': 1}, {'intervals': 125}, {'intervals': False},
                     {'duration_s': -1}, {'unit': 'mmHg'}):
            with self.assertRaises(ContractError):
                call('comparisons.challenge', args)
        data = call('comparisons.challenge', {'intervals': 124, 'duration_s': 0.01})
        self.assertTrue(math.isfinite(data['levels'][-1]['max_analytic_gap']))
