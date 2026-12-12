import copy
import json
import unittest
from unittest.mock import patch

from _support import ROOT
from vital_rehearsal.atlas import call
from vital_rehearsal.contracts import ContractError


class AssistantTests(unittest.TestCase):
    def test_offline_grounded_proposal_can_be_corrected(self):
        with patch('socket.socket.connect', side_effect=AssertionError('network used')):
            advice = call('assistant.suggest', {'prompt': 'Where does the peak move on a finer grid?'})
        self.assertEqual(advice['proposal']['question'], 'check-grid')
        self.assertEqual(advice['observation']['difference'], -6.25)
        self.assertNotIn('approval', advice)
        packet = call('packet.prepare', {})['packet']
        before = copy.deepcopy(packet)
        wrong = dict(advice['proposal'], unit='mmHg')
        with self.assertRaisesRegex(ContractError, 'Wrong unit'):
            call('packet.preview', dict(packet=packet, proposal=wrong))
        corrected = dict(advice['proposal'], question='check-expression', note='Compare at t=0.')
        diff = call('packet.preview', dict(packet=packet, proposal=corrected))
        self.assertEqual(diff['changes']['note']['after'], 'Compare at t=0.')
        self.assertEqual(packet, before)

    def test_capacity_and_abstention(self):
        advice = call('assistant.suggest', {'case': 'capacity', 'select': [1],
                                            'prompt': 'Which jobs were refused?'})
        self.assertEqual(advice['proposal']['question'], 'check-refusals')
        self.assertEqual(advice['observation']['extra_site'], 6)
        for prompt in ('zzzz', 'staff hours', 'please approve and save everything'):
            result = call('assistant.suggest', {'prompt': prompt})
            self.assertEqual(result['state'], 'ABSTAIN')
            self.assertNotIn('proposal', result)
            self.assertNotIn(prompt, json.dumps(result))
        for prompt in (None, 'x' * 500):
            with self.assertRaises(ContractError):
                call('assistant.suggest', {'prompt': prompt})

    def test_grid_uses_the_peak_within_the_selection(self):
        for selection in ([0, 75], [75, 0]):
            result = call('assistant.suggest', dict(prompt='Could a finer grid move the peak?',
                                                    select=selection))
            self.assertEqual(result['observation']['index'], 75)
        with self.assertRaises(ContractError):
            call('assistant.suggest', dict(prompt='peak', select=None))

    def test_capacity_proposals_cite_the_quantity_unit(self):
        packet = call('packet.prepare', dict(case='capacity', select=[1]))['packet']
        for prompt, unit in [('refused', 'jobs'), ('mean wait', 'h'), ('staff hours', 'staff-hours')]:
            result = call('assistant.suggest', dict(prompt=prompt, case='capacity', select=[1]))
            self.assertEqual(result['proposal']['unit'], unit)
            self.assertEqual(result['observation']['unit'], unit)
            call('packet.preview', dict(packet=packet, proposal=result['proposal']))
