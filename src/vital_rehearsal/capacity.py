"""A fictional pooled queue with fixed service and explicit closing times."""
import heapq

from .contracts import ContractError


def _schedule(arrivals, sites, close):
    available = [(0, site) for site in range(sites)]
    waits = []
    for hour in sorted(arrivals):
        free, site = available[0]
        start = max(free, hour)
        if start + 2 > close:
            continue
        waits.append(start - hour)
        heapq.heapreplace(available, (start + 2, site))
    return {
        'sites': sites, 'closes_h': close, 'staff_hours': sites * close,
        'served': len(waits), 'refused': len(arrivals) - len(waits),
        'busy_hours': 2 * len(waits), 'wait_total_h': sum(waits),
        'mean_wait_h': sum(waits) / len(waits) if waits else None,
    }


def _case(arrivals):
    extra = _schedule(arrivals, 3, 8)
    longer = _schedule(arrivals, 2, 12)

    def score(option):
        return option['refused'], option['wait_total_h']

    preferred = 'tie'
    if score(extra) != score(longer):
        preferred = 'extra_site' if score(extra) < score(longer) else 'longer_hours'
    return {
        'arrivals_by_hour': [arrivals.count(hour) for hour in range(12)],
        'baseline': _schedule(arrivals, 2, 8), 'extra_site': extra,
        'longer_hours': longer, 'preferred': preferred,
    }


_DEFAULT = object()


def compare_capacity(arrival_hours=_DEFAULT):
    """Contrast an extra site and longer hours on the same fictional demand."""
    if arrival_hours is _DEFAULT:
        cases = [_case([0] * 6), _case([8] * 6)]
    else:
        if (not isinstance(arrival_hours, list) or not 1 <= len(arrival_hours) <= 96
                or any(type(h) is not int or not 0 <= h < 12 for h in arrival_hours)):
            raise ContractError('Supply 1 to 96 fictional arrival hours as integers from 0 through 11.')
        cases = [_case(arrival_hours)]
    return {
        'schema': 'vital-capacity/1', 'coupling': 'NONE',
        'assumptions': 'Pooled FCFS. One staffed station per site from hour 0. '
                       'Two hours per job. Refuse if completion would be after close.',
        'criterion': 'Among the two alternatives, minimize refusals, then total served wait.',
        'limitation': 'Fictional demand only. No travel, costs, real staffing or investment advice.',
        'cases': cases,
        'preference_changes': sum(a['preferred'] != b['preferred'] for a, b in zip(cases, cases[1:])),
        'transitions': len(cases) - 1,
    }
