"""Local, closed-set suggestion retrieval. Prompts never become commands or notes."""
from collections import Counter
from math import sqrt
import re

from .contracts import ContractError
from .exchange import OMITTED, QUESTIONS, prepare, review_unit, suggestion

# A small inspectable nearest-neighbor classifier over labelled example phrases.
EXAMPLES = {
    'check-expression': ('formula equation source derivative', 'sign discrepancy difference expression'),
    'check-grid': ('peak samples finer grid', 'time spacing sample interval'),
    'check-units': ('units unit mmhg seconds', 'quantity dimension pressure rate'),
    'check-refusals': ('refused refusals unserved', 'rejected closing close'),
    'check-wait': ('queue waiting wait delays', 'delay average mean'),
    'check-staffing': ('staff hours staffing workload', 'busy time utilization'),
}

GUIDANCE = {
    'check-expression': 'Recompute encoded minus analytic at the selected time. Keep both expressions.',
    'check-grid': 'Repeat on a finer grid. A sampled maximum may miss a larger value between rows.',
    'check-units': 'Compare derivatives in mmHg/s. A pressure in mmHg is a different quantity.',
    'check-refusals': 'Reconcile served plus refused with arrivals before comparing waiting times.',
    'check-wait': 'Compare waits alongside refusals. An undefined wait does not mean zero.',
    'check-staffing': 'Distinguish scheduled staff hours from busy hours before comparing alternatives.',
}


def _similarity(left, right):
    norm = sqrt(sum(v*v for v in left.values()) * sum(v*v for v in right.values()))
    return sum(left[k] * right[k] for k in left.keys() & right.keys()) / norm if norm else 0


def suggest(prompt, case='derivative', select=OMITTED):
    """Retrieve a bounded review question and ground it in the selected evidence."""
    if not isinstance(prompt, str) or not 1 <= len(prompt) <= 240 or not prompt.isprintable():
        raise ContractError('Use a short, printable question about a built-in example.')
    packet = prepare(case, select)['packet']
    query = Counter(re.findall('[a-z]+', prompt.lower()))
    ranked = sorted(
        (max(_similarity(query, Counter(phrase.split())) for phrase in phrases), label)
        for label, phrases in EXAMPLES.items()
    )
    score, label = ranked[-1]
    if score < 0.15 or score - ranked[-2][0] < 0.05 or label not in QUESTIONS[case]:
        return {'state': 'ABSTAIN', 'available': list(QUESTIONS[case])}

    rows = packet['evidence']['rows']
    row = max(rows, key=lambda r: abs(r['difference'])) if label == 'check-grid' else rows[0]
    if case == 'derivative':
        observation = {k: row[k] for k in ('index', 'time_s', 'encoded', 'analytic', 'difference')}
    else:
        field = {'check-refusals': 'refused', 'check-wait': 'mean_wait_h',
                 'check-staffing': 'staff_hours'}[label]
        observation = {k: row[k][field] for k in ('baseline', 'extra_site', 'longer_hours')}
        observation.update(field=field, index=packet['select'][0])
    observation['unit'] = review_unit(case, label)
    return {
        'state': 'PROPOSED', 'method': 'local phrase retrieval/1',
        'similarity': round(score, 4), 'observation': observation,
        'proposal': suggestion(packet, label, GUIDANCE[label]),
        'limits': 'Word similarity is not confidence. Check the evidence and edit before approval.',
    }
