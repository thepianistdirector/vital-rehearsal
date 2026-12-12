import json
from pathlib import Path
import subprocess
import sys
import unittest

from _support import ROOT, temporary_directory
from vital_rehearsal.atlas import call
from vital_rehearsal.contracts import ContractError


class ExchangeTests(unittest.TestCase):
    def test_selective_export_and_constrained_proposals(self):
        kit = call('packet.prepare', {'select': [0]})
        packet, proposal = kit['packet'], kit['proposal']
        self.assertEqual(len(packet['evidence']['rows']), 1)
        self.assertNotIn('peak', packet['evidence'])
        self.assertNotIn('capacity', json.dumps(packet))
        for change in ({'unit': 'mmHg'}, {'base': 'outdated'}, {'status': 'verified'},
                       {'question': 'check-refusals'}, {'note': 'x' * 401}):
            with self.subTest(change=change), self.assertRaises(ContractError):
                call('packet.preview', {'packet': packet, 'proposal': {**proposal, **change}})
        for bad in ([True], [-1], [0, 0], [], [101]):
            with self.assertRaises(ContractError):
                call('packet.prepare', {'select': bad})
        other = call('packet.prepare', {'case': 'capacity', 'select': [1]})
        self.assertNotIn('pressure', json.dumps(other))
        self.assertEqual(other['packet']['evidence']['rows'][0]['preferred'], 'longer_hours')

    def test_cli_preview_approval_stale_and_recovery(self):
        with temporary_directory() as tmp:
            root = Path(tmp)
            def invoke(*args, status=0):
                p = subprocess.run([sys.executable, '-I', ROOT / 'vital-rehearsal', 'atlas', *args],
                                   cwd=root, text=True, capture_output=True, timeout=15)
                self.assertEqual(p.returncode, status, p.stdout + p.stderr)
                return json.loads(p.stdout)
            invoke('export', '--output', 'kit')
            invoke('export', '--output', 'kit', status=2)
            self.assertTrue((root / 'kit/README.md').is_file())
            self.assertTrue((root / 'kit/observations.csv').is_file())
            base, edit = root / 'kit/packet.json', root / 'kit/proposal.json'
            before = base.read_bytes()
            proposal = json.loads(edit.read_text())
            proposal['note'] = 'Check this row.'
            edit.write_text(json.dumps(proposal))
            args = ['review', '--packet', base, '--proposal', edit]
            preview = invoke(*args)
            self.assertEqual(preview['changes']['note']['after'], proposal['note'])
            self.assertFalse((root / 'v2.json').exists())
            save = ['--save-as', 'v2.json', '--approve', preview['approval']]
            edit.write_text(json.dumps({**proposal, 'note': 'Different'}))
            invoke(*args, *save, status=2)
            edit.write_text(json.dumps(proposal))
            invoke(*args, *save)
            invoke(*args, *save, status=2)
            saved = json.loads((root / 'v2.json').read_text())
            self.assertEqual(saved['review']['note'], proposal['note'])
            self.assertIn('stale', invoke('review', '--packet', 'v2.json',
                                          '--proposal', edit, status=2)['reason'].lower())
            self.assertEqual(base.read_bytes(), before)
            self.assertEqual(invoke(*args), preview)

    def test_real_observation_spelling_preserves_the_packet_revision(self):
        kit = call('packet.prepare', {'select': [0, 75]})
        expected = call('packet.preview', kit)
        copy = json.loads(json.dumps(kit))
        row = copy['packet']['evidence']['rows'][0]
        self.assertIs(type(row['time_s']), int)
        self.assertEqual(row['time_s'], 0)
        row['time_s'] = 0.0  # Rewrite just the real observation, without rehashing.
        self.assertEqual(call('packet.preview', copy), expected)
        for invalid in (False, 0.0):
            copy['packet']['select'][0] = invalid
            with self.assertRaises(ContractError):
                call('packet.preview', copy)

    def test_capacity_unit_belongs_to_the_question(self):
        kit = call('packet.prepare', {'case': 'capacity', 'select': [1]})
        self.assertEqual(kit['proposal']['unit'], 'jobs')
        for question, unit in [('check-refusals', 'jobs'), ('check-wait', 'h'),
                               ('check-staffing', 'staff-hours')]:
            proposal = dict(kit['proposal'], question=question, unit=unit)
            call('packet.preview', dict(packet=kit['packet'], proposal=proposal))
            with self.assertRaisesRegex(ContractError, 'Wrong unit'):
                call('packet.preview', dict(packet=kit['packet'],
                                            proposal=dict(proposal, unit='mmHg')))
        with self.assertRaises(ContractError):
            call('packet.prepare', {'select': None})
