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
VERSION = 'vital-packet/2'
OMITTED = object()
CAPACITY_UNITS = {'check-refusals': 'jobs', 'check-wait': 'h', 'check-staffing': 'staff-hours'}


def _wire_row(row):
    # Only real-valued observations may lose a trailing .0 in a JSON client.
    # Keep counts, indices, booleans and all other fields type-sensitive.
    if not isinstance(row, dict):
        return row
    result = {}
    for key, value in row.items():
        if key in ('baseline', 'extra_site', 'longer_hours'):
            value = _wire_row(value)
        elif (key in ('time_s', 'pressure_mmHg', 'encoded', 'analytic', 'difference', 'mean_wait_h')
              and type(value) is float and value.is_integer() and abs(value) < 2**53):
            value = int(value)
        result[key] = value
    return result


def packet_body(packet):
    if not isinstance(packet, dict) or packet.get('schema') != VERSION:
        raise ContractError('Unsupported packet version. Export a fresh selection with this build.')
    body = {k: v for k, v in packet.items() if k != 'revision'}
    evidence = body.get('evidence')
    if isinstance(evidence, dict) and isinstance(evidence.get('rows'), list):
        body['evidence'] = {**evidence, 'rows': [_wire_row(row) for row in evidence['rows']]}
    return body


def check_review(case, review):
    if (not isinstance(review, dict) or set(review) != {'question', 'note'}
            or review['question'] not in ('open', *QUESTIONS[case])
            or not isinstance(review['note'], str) or len(review['note']) > 400
            or any(not c.isprintable() for c in review['note'])):
        raise ContractError('Use an allowed question and up to 400 printable characters.')


def check_metadata(body):
    parent = body['parent']
    if parent is not None and (not isinstance(parent, str) or len(parent) != 64
                               or any(c not in '0123456789abcdef' for c in parent)):
        raise ContractError('Expected a parent revision digest or null.')
    check_review(body['case'], body['review'])


def review_unit(case, question):
    if case == 'derivative':
        return 'mmHg/s'
    return CAPACITY_UNITS['check-refusals' if question == 'open' else question]



def prepare(case='derivative', select=OMITTED):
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
        unit = CAPACITY_UNITS.copy()
        context = {k: result[k] for k in ('assumptions', 'criterion', 'limitation', 'coupling')}
    else:
        raise ContractError('Choose derivative or capacity.')
    if select is OMITTED:
        select = [0]
    if (not isinstance(select, list) or not 1 <= len(select) <= 20
            or any(type(i) is not int or not 0 <= i < len(rows) for i in select)
            or len(set(select)) != len(select)):
        raise ContractError('Select 1 to 20 distinct, valid zero-based row indices.')
    body = {
        'schema': VERSION, 'case': case, 'unit': unit, 'select': select,
        'evidence': {**context, 'rows': [_wire_row(rows[i]) for i in select]},
        'review': {'question': 'open', 'note': ''}, 'parent': None,
    }
    packet = {**body, 'revision': digest(canonical_json(body))}
    return {'packet': packet, 'proposal': suggestion(packet, QUESTIONS[case][0])}


def suggestion(packet, question, note=''):
    return dict(base=packet['revision'], unit=review_unit(packet['case'], question),
                question=question, note=note)


def _revision(packet, proposal):
    body = packet_body(packet)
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
    check_metadata(body)
    review = body['review']
    next_review = {k: proposal[k] for k in ('question', 'note')}
    check_review(body['case'], next_review)
    expected_unit = review_unit(body['case'], proposal['question'])
    if proposal['unit'] != expected_unit:
        raise ContractError(f"Wrong unit. Expected {expected_unit}.")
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
Match the question to the unit. Use mmHg/s for derivatives, jobs for refusals,
h for mean wait and staff-hours for staffing. Add a short plain-text note
with no personal information. Keep the base unchanged. Return the proposal for a human to preview. A hash cannot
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
