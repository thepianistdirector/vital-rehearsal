from copy import deepcopy
import json
from pathlib import Path
import subprocess
import sys
import unittest

from _support import ROOT, temporary_directory
from vital_rehearsal.atlas import call
from vital_rehearsal.contracts import ContractError, canonical_json, digest


def rehash(packet):
    packet['revision'] = digest(canonical_json({k: v for k, v in packet.items() if k != 'revision'}))


class ReplicationTests(unittest.TestCase):
    def setUp(self):
        self.packet = call('packet.prepare', {'select': [0, 75]})['packet']

    def check(self):
        return call('replication.check', {'packet': self.packet})

    def test_replication_localizes_differences_without_claiming_independence(self):
        before = deepcopy(self.packet)
        proof = self.check()
        self.assertEqual(proof['state'], 'MATCH')
        self.assertEqual(proof['rows_checked'], 2)
        self.assertFalse(proof['independence_established'])
        self.assertEqual(self.packet, before)
        self.packet['evidence']['rows'][1]['encoded'] += 0.25
        with self.assertRaisesRegex(ContractError, 'revision'):
            self.check()
        rehash(self.packet)
        proof = self.check()
        self.assertEqual(proof['state'], 'DIFFERS')
        self.assertEqual(len(proof['differences']), 1)
        self.assertEqual(proof['differences'][0]['field'], 'rows/75/encoded')
        self.assertAlmostEqual(proof['differences'][0]['absolute_error'], 0.25)

    def test_frame_or_revision_cannot_be_treated_as_a_numeric_match(self):
        self.packet['evidence']['quantity']['frame'] = 'unknown'
        rehash(self.packet)
        self.assertEqual(self.check()['state'], 'UNSUPPORTED')
        self.assertEqual(self.check()['rows_checked'], 0)

    def test_cli_preserves_disagreement_receipt_and_fails(self):
        with temporary_directory() as scratch:
            target = Path(scratch) / 'packet.json'
            self.packet = call('packet.prepare', {'case': 'capacity'})['packet']
            self.packet['evidence']['rows'][0]['baseline']['refused'] = False
            rehash(self.packet)
            target.write_bytes(canonical_json(self.packet))
            command = [sys.executable, '-I', ROOT / 'vital-rehearsal', 'atlas', 'replicate',
                       '--packet', target, '--output', 'receipt.json']
            proc = subprocess.run(command, cwd=scratch, capture_output=True, text=True)
            self.assertEqual(proc.returncode, 1, proc.stderr)
            receipt = Path(scratch, 'receipt.json')
            saved = receipt.read_bytes()
            self.assertEqual(json.loads(saved)['state'], 'DIFFERS')
            self.assertEqual(subprocess.run(command, cwd=scratch, capture_output=True).returncode, 2)
            self.assertEqual(saved, receipt.read_bytes())

    def test_invalid_annotation_or_parent_cannot_match(self):
        for field, value in [('review', 4), ('review', dict(note=1, question='open')),
                             ('review', dict(note='', question='unknown')), ('parent', []),
                             ('parent', 'z'*64)]:
            with self.subTest(field=field, value=value):
                self.packet = call('packet.prepare', {'select': [0, 75]})['packet']
                self.packet[field] = value
                rehash(self.packet)
                with self.assertRaises(ContractError):
                    self.check()

    def test_float_spelling_of_zero_keeps_the_original_revision(self):
        row = self.packet['evidence']['rows'][0]
        self.assertIs(type(row['time_s']), int)
        self.assertEqual(row['time_s'], 0)
        row['time_s'] = 0.0
        receipt = self.check()
        self.assertEqual(receipt['state'], 'MATCH')
        self.assertIn('version', receipt['runtime'])
