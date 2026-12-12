"""Replay trusted built-ins locally, never code or equations supplied in a packet."""
import argparse
from importlib.metadata import version
from pathlib import Path
import platform

from .contracts import ContractError, canonical_json, digest, read_json
from .exchange import VERSION, prepare

# A fixed roundoff allowance for the direct (non-integrated) expression values.
# No tolerance applies to times, counts, inputs, version IDs or capacity scores.
ABSOLUTE = 1e-10
MEASUREMENTS = {'pressure_mmHg', 'encoded', 'analytic', 'difference'}


def _compare(field, supplied, local, changes):
    if type(local) is dict and type(supplied) is dict and supplied.keys() == local.keys():
        for key, value in local.items():
            _compare(f'{field}/{key}', supplied[key], value, changes)
    elif type(local) is list and type(supplied) is list and len(supplied) == len(local):
        for i, value in enumerate(local):
            _compare(f'{field}/{i}', supplied[i], value, changes)
    elif (field.split('/')[-1] in MEASUREMENTS and type(supplied) in (float, int)
          and -1e10 < supplied < 1e10):
        delta = abs(supplied - local)
        if delta > ABSOLUTE:
            changes.append({'field': field, 'absolute_error': delta,
                            'local': local, 'supplied': supplied})
    elif canonical_json(supplied) != canonical_json(local):
        changes.append({'field': field, 'reason': 'Exact value or shape differs.'})


def replicate(packet):
    """Recompute a selected packet and record discrepancies without human attestations."""
    if not isinstance(packet, dict) or packet.get('schema') != VERSION:
        raise ContractError('Expected a versioned atlas packet.')
    body = {k: v for k, v in packet.items() if k != 'revision'}
    if digest(canonical_json(body)) != packet.get('revision'):
        raise ContractError('Packet revision mismatch. Preserve the file and check the original.')
    if not isinstance(body.get('select'), list):
        raise ContractError('Missing row selection.')
    local = prepare(body.get('case'), body['select'])['packet']
    supplied = body.get('evidence')
    if not isinstance(supplied, dict) or set(packet) != set(local):
        raise ContractError('Unexpected packet shape.')
    context = {k: v for k, v in supplied.items() if k != 'rows'}
    expected = {k: v for k, v in local['evidence'].items() if k != 'rows'}
    proof = {
        'schema': 'vital-receipt/1', 'case': local['case'], 'unit': local['unit'],
        'packet_revision': packet['revision'], 'selection': local['select'],
        'local_evidence_sha256': digest(canonical_json(local['evidence'])),
        'runtime': {'python': platform.python_version(), 'platform': platform.system(),
                    'machine': platform.machine(), 'numpy': version('numpy')},
        'rule': 'Absolute tolerance 1e-10 in native units for expression values only. '
                'All other values and types must match exactly.',
        'rows_checked': 0, 'differences': [], 'independence_established': False,
        'limits': 'Local built-in replay only. Notes, authorship and interpretation are not verified.',
    }
    if packet['unit'] != local['unit'] or canonical_json(expected) != canonical_json(context):
        return {**proof, 'state': 'UNSUPPORTED', 'reason': 'Units, source or assumptions differ.'}
    rows = supplied.get('rows')
    if not isinstance(rows, list) or len(rows) != len(local['select']):
        return {**proof, 'state': 'DIFFERS', 'differences': [{'field': 'rows', 'reason': 'Row count differs.'}]}
    for index, value, reference in zip(local['select'], rows, local['evidence']['rows'], strict=True):
        _compare(f'rows/{index}', value, reference, proof['differences'])
        proof['rows_checked'] += 1
    proof['state'] = 'DIFFERS' if proof['differences'] else 'MATCH'
    return proof


def command(argv):
    parser = argparse.ArgumentParser(prog='vital-rehearsal atlas replicate')
    parser.add_argument('--packet', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args(argv)
    proof = replicate(read_json(args.packet))
    with args.output.open('xb') as stream:
        stream.write(canonical_json(proof))
    return proof
