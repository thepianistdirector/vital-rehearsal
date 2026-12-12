"""A second calculation based on sampled pressures, without fitting or source edits."""
from .contracts import ContractError


def challenge(intervals=20, duration_s=5, unit='mmHg/s'):
    """Estimate slopes on three nested grids and compare at shared interior times."""
    from .atlas import compare

    if type(intervals) is not int or not 4 <= intervals <= 124:
        raise ContractError('Use 4 to 124 intervals on the coarsest grid.')
    levels = []
    for factor in (1, 2, 4):
        count = intervals * factor
        case = compare(count + 1, duration_s, unit)
        grid = case['rows']
        points = []
        for i in range(factor, count, factor):
            left, current, right = grid[i - 1:i + 2]
            elapsed = right['time_s'] - left['time_s']
            slope = (right['pressure_mmHg'] - left['pressure_mmHg']) / elapsed
            points.append({
                'index': i, 'time_s': current['time_s'], 'slope': slope,
                'left_mmHg': left['pressure_mmHg'], 'right_mmHg': right['pressure_mmHg'],
                'elapsed_s': elapsed, 'encoded': current['encoded'], 'analytic': current['analytic'],
                'encoded_gap': abs(slope - current['encoded']),
                'analytic_gap': abs(slope - current['analytic']),
            })
        levels.append({
            'samples': count + 1, 'step_s': duration_s / count, 'points': points,
            'max_analytic_gap': max(p['analytic_gap'] for p in points),
            'min_encoded_gap': min(p['encoded_gap'] for p in points),
        })
    return {
        'schema': 'vital-grid-check/1', 'source': case['source'], 'quantity': case['quantity'],
        'question': 'Does refining the grid bring the estimated slope close to either expression?',
        'method': 'Subtract adjacent pressures on either side of t and divide by elapsed seconds.',
        'limits': 'Shared source, common interior times only. Truncation and subtraction error '
                  'can affect differences. No continuous bound or empirical validation.',
        'interpretation': 'OPEN', 'levels': levels,
    }
