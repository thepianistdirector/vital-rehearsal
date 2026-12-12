"""Selective offline review. Only the explicit CLI save path writes a revision."""
import argparse
import csv
import json
from pathlib import Path

from .contracts import ContractError, canonical_json, digest, read_json

QUESTIONS = {
    'derivative': ('check-expression', 'check-grid', 'check-units'),
    'capacity': ('check-refusals', 'check-wait', 'check-staffing'),
}
VERSION = 'vital-packet/1'


def prepare(case='derivative', select=None):
    """Prepare only the selected rows from a fixed educational example."""
    from .atlas import compare
    from .capacity import compare_capacity

    if case == 'derivative':
        result = compare()
        rows = result['rows']
        unit = 'mmHg/s'
        context = {k: result[k] for k in ('inputs', 'source', 'quantity', 'trace', 'scope')}
    elif case == 'capacity':
        result = compare_capacity()
        rows = result.pop('cases')
        unit = 'h'
        context = {k: result[k] for k in ('assumptions', 'criterion', 'limitation', 'coupling')}
    else:
        raise ContractError('Choose derivative or capacity.')
    if select is None:
        select = [0]
    if (not isinstance(select, list) or not 1 <= len(select) <= 20
            or any(type(i) is not int or not 0 <= i < len(rows) for i in select)
            or len(set(select)) != len(select)):
        raise ContractError('Select 1 to 20 distinct, valid zero-based row indices.')
    body = {
        'schema': VERSION, 'case': case, 'unit': unit, 'select': select,
        'evidence': {**context, 'rows': [rows[i] for i in select]},
        'review': {'question': 'open', 'note': ''}, 'parent': None,
    }
    packet = {**body, 'revision': digest(canonical_json(body))}
    return {'packet': packet, 'proposal': suggestion(packet, QUESTIONS[case][0])}


def suggestion(packet, question, note=''):
    return dict(base=packet['revision'], unit=packet['unit'], question=question, note=note)


def _revision(packet, proposal):
    if not isinstance(packet, dict) or packet.get('schema') != VERSION:
        raise ContractError('Unsupported review packet.')
    body = {k: v for k, v in packet.items() if k != 'revision'}
    revision = digest(canonical_json(body))
    if packet.get('revision') != revision:
        raise ContractError('Changed packet. Recover the prior file and edit a proposal instead.')
    if not isinstance(proposal, dict) or set(proposal) != {'base', 'unit', 'question', 'note'}:
        raise ContractError('Proposals can only change a question and a note.')
    if proposal['base'] != revision:
        raise ContractError('Stale proposal. Review the current revision before proposing again.')
    if not isinstance(body.get('select'), list):
        raise ContractError('Missing row selection.')
    expected = prepare(body.get('case'), body['select'])['packet']
    if set(expected) != set(packet) or any(canonical_json(body[k]) != canonical_json(expected[k])
                                           for k in ('evidence', 'unit')):
        raise ContractError('Evidence differs from the pinned example. Keep both copies for review.')
    if proposal['unit'] != expected['unit']:
        raise ContractError(f"Wrong unit. Expected {expected['unit']}.")
    review = body.get('review')
    if not isinstance(review, dict) or set(review) != {'question', 'note'}:
        raise ContractError('Missing current review.')
    next_review = {k: proposal[k] for k in ('question', 'note')}
    for item in (review, next_review):
        if (item['question'] not in ('open', *QUESTIONS[body['case']])
                or not isinstance(item['note'], str) or len(item['note']) > 400
                or any(not c.isprintable() for c in item['note'])):
            raise ContractError('Use an allowed question and up to 400 printable characters.')
    if review == next_review:
        raise ContractError('Proposal contains no changes.')
    updated = {**body, 'review': next_review, 'parent': revision}
    return {**updated, 'revision': digest(canonical_json(updated))}


def preview(packet, proposal):
    """Show a proposed annotation diff. Never modify the evidence or save a file."""
    updated = _revision(packet, proposal)
    changes = {k: {'before': packet['review'][k], 'after': v}
               for k, v in updated['review'].items() if packet['review'][k] != v}
    return {'base': updated['parent'], 'changes': changes, 'approval': updated['revision']}


def _write(path, value):
    with path.open('xb') as output:
        output.write(canonical_json(value))


def export(output, case, selection):
    kit = prepare(case, selection)
    packet = kit['packet']
    output.mkdir(parents=True, exist_ok=False)
    for key in ('packet', 'proposal'):
        _write(output / (key + '.json'), kit[key])
    with (output / 'observations.csv').open('x', newline='') as stream:
        rows = packet['evidence']['rows']
        if case == 'derivative':
            writer = csv.writer(stream)
            writer.writerow(['row', 'time_s', 'pressure_mmHg', 'encoded_mmHg_per_s',
                             'analytic_mmHg_per_s', 'difference_mmHg_per_s'])
            for row in rows:
                writer.writerow([row[k] for k in ('index', 'time_s', 'pressure_mmHg',
                                                  'encoded', 'analytic', 'difference')])
        else:
            writer = csv.writer(stream)
            writer.writerow(['row', 'option', 'served', 'refused', 'mean_wait_h', 'staff_hours'])
            for index, row in zip(packet['select'], rows, strict=True):
                for name in ('baseline', 'extra_site', 'longer_hours'):
                    entry = row[name]
                    writer.writerow([index, name, entry['served'], entry['refused'],
                                     entry['mean_wait_h'], entry['staff_hours']])
    with (output / 'README.md').open('x') as stream:
        stream.write(f"""# {case.title()} · Offline review

Read packet.json for assumptions and observations.csv for selected rows.
The packet is authoritative. Check its revision with the sender separately.
Only edit proposal.json. Choose a question from {', '.join(QUESTIONS[case])}.
Add a short plain-text note with no personal information. Keep the unit and
base unchanged. Return the proposal for a human to preview. A hash cannot
authenticate the sender. This exercise provides no clinical evidence.
""")
    if case == 'derivative':
        from importlib.resources import files
        with (output / 'BENTAL_NOTICE.txt').open('xb') as stream:
            stream.write(files('vital_rehearsal').joinpath('BENTAL_NOTICE.txt').read_bytes())
    return {'directory': str(output), 'revision': packet['revision']}


def command(argv):
    parser = argparse.ArgumentParser(prog='vital-rehearsal atlas ' + argv[0])
    if argv[0] == 'export':
        parser.add_argument('--case', choices=QUESTIONS, default='derivative')
        parser.add_argument('--select', type=int, nargs='+', default=[0])
        parser.add_argument('--output', type=Path, required=True)
        args = parser.parse_args(argv[1:])
        return export(args.output, args.case, args.select)
    parser.add_argument('--packet', required=True, type=Path)
    parser.add_argument('--proposal', required=True, type=Path)
    parser.add_argument('--approve')
    parser.add_argument('--save-as', type=Path)
    args = parser.parse_args(argv[1:])
    packet, proposal = read_json(args.packet), read_json(args.proposal)
    if args.approve is None and args.save_as is None:
        return preview(packet, proposal)
    updated = _revision(packet, proposal)
    if not args.save_as or args.approve != updated['revision']:
        raise ContractError('Preview the current diff and supply its approval with a fresh --save-as.')
    _write(args.save_as, updated)
    return {'saved': str(args.save_as), 'revision': updated['revision'], 'parent': updated['parent']}
