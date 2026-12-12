"""Bounded, offline atlas operations. No user-supplied model code or records."""
import argparse
import inspect
import json
import math
from pathlib import Path

from . import exchange, replication
from .assistant import suggest
from .capacity import compare_capacity
from .challenge import challenge
from .contracts import ContractError, read_json
from .model_cards import card_for
from .research_model import MODEL


def scope(model=MODEL):
    """Read a pinned model card with its domain and omitted mechanisms."""
    if model not in (MODEL, 'synthetic-fcfs'):
        raise ContractError('Choose a built-in model. External models require separate admission.')
    return card_for(model)


def limitations(model=MODEL):
    """Report limits and review status independently of numerical agreement."""
    card = scope(model)
    categories = card['evidence_categories']
    return {
        'model': model, 'card_revision': card['card_revision'],
        'domain': card['supported_domain'], 'limitation': card['limitation'],
        'excluded': card['omitted_mechanisms'],
        'qualified_review': categories['qualified_interpretation']['status'],
        'empirical_validation': categories['empirical_validation']['status'],
    }


def compare(samples=101, duration_s=5, unit='mmHg/s'):
    """Compare the encoded P_L derivative to the analytic derivative of P_L."""
    if unit != 'mmHg/s':
        raise ContractError('Expected mmHg/s for a derivative. Pressure alone is incompatible.')
    if type(samples) is not int or not 2 <= samples <= 500:
        raise ContractError('samples must be an integer from 2 to 500.')
    if type(duration_s) not in (int, float) or not 0.01 <= duration_s <= 10:
        raise ContractError('duration_s must be between 0.01 and 10 seconds.')

    import numpy as np
    from . import bental_source as source

    card = scope()
    states, constants = source.initConsts()
    times = np.linspace(0, duration_s, samples)
    # The two prescribed expressions are independent of the state trajectory.
    # Supply the source initial state only to satisfy the generated function.
    pressure, encoded = source.computeAlgebraic(constants, states, times)[:2]
    omega, volume, elastance, resistance = (constants[i] for i in (1, 2, 3, 23))
    rows = []
    for i, t in enumerate(times.tolist()):
        analytic = (-resistance * omega**2 * volume / 2 * math.cos(omega * t)
                    - elastance * volume * omega / 2 * math.sin(omega * t))
        value = float(encoded[i])
        rows.append(dict(index=i, time_s=t, pressure_mmHg=float(pressure[i]),
                         encoded=value, analytic=analytic, difference=value - analytic))
    return {
        'schema': 'vital-comparison/1', 'case': 'bental-pressure-derivative',
        'inputs': {'samples': samples, 'duration_s': duration_s, 'unit': unit},
        'quantity': {'name': 'dP_L/dt', 'unit': unit, 'kind': 'pressure rate',
                     'frame': 'source P_L, unchanged'},
        'scope': limitations(), 'interpretation': 'OPEN',
        'source': {k: card[k] for k in ('revision', 'source_sha256', 'license', 'source_url')},
        'trace': {
            'encoded': 'bental_source.computeAlgebraic[1]',
            'pressure': 'bental_source.computeAlgebraic[0]',
            'analytic': '-R*w^2*V*cos(w*t)/2 - E*V*w*sin(w*t)/2',
            'constants': dict(R=resistance, w=omega, V=volume, E=elastance),
            'difference': 'encoded - analytic',
            'limits': 'Prescribed source expressions only. Peak is sampled, not a continuous bound.',
        },
        'rows': rows, 'peak': max(rows, key=lambda r: abs(r['difference'])),
    }


OPERATIONS = {
    'comparisons.challenge': challenge,
    'replication.check': replication.replicate,
    'assistant.suggest': suggest,
    'packet.prepare': exchange.prepare,
    'packet.preview': exchange.preview,
    'capacity.compare': compare_capacity,
    'model.scope': scope,
    'limitations.report': limitations,
    'comparisons.inspect': compare,
}


def call(operation, arguments):
    """Public Python API. Only registered operations accept JSON arguments."""
    if not isinstance(operation, str) or operation not in OPERATIONS:
        raise ContractError('Unknown atlas operation.')
    if not isinstance(arguments, dict):
        raise ContractError('Expected a JSON object.')
    function = OPERATIONS[operation]
    try:
        inspect.signature(function).bind(**arguments)
    except TypeError:
        raise ContractError('Unexpected or missing operation fields.') from None
    return function(**arguments)


def main(argv):
    if argv == ['mcp']:
        from .transport import serve
        return serve()
    parser = argparse.ArgumentParser(prog='vital-rehearsal atlas',
                                     epilog='Use atlas mcp to serve read-only tools over stdio.')
    parser.add_argument('operation', choices=[*OPERATIONS, 'export', 'review', 'replicate', 'explore'])
    parser.add_argument('--input', type=Path, help='Bounded JSON arguments')
    try:
        if argv and argv[0] == 'replicate':
            proof = replication.command(argv[1:])
            print(json.dumps(proof, indent=2))
            return 0 if proof['state'] == 'MATCH' else 1
        if argv and argv[0] == 'explore':
            from .explorer import command
            result = command(argv[1:])
        elif argv and argv[0] in ('export', 'review'):
            result = exchange.command(argv)
        else:
            args = parser.parse_args(argv)
            result = call(args.operation, read_json(args.input) if args.input else {})
        print(json.dumps(result, indent=2, allow_nan=False))
        return 0
    except (ContractError, OSError, ImportError) as error:
        print(json.dumps({'state': 'REJECTED', 'reason': str(error)}))
        return 2
