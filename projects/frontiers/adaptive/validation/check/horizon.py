"""Two sequential observations with independent hidden rates. Exact offline check."""
import csv
from fractions import Fraction as Q
from io import StringIO
from itertools import product
from math import inf

from enumerate_lp import basis, interval
from grid import adversaries, coverage, regions

T, K, CAP = Q(27, 20), 65, 100
SLOW, FAST = Q(147), Q(153)
A, B = K/SLOW, K/FAST


def bound(first, second, meter):
    """Upper envelope for a piecewise-affine policy, relaxing trajectory sharing."""
    # The two worlds agree on both reports but may differ in target by gap.
    one, gap, lo, z, w = basis(5)
    e = meter[-1]
    u, v = second
    next_start = one*u + (z-one*e)*((v-u)/(CAP-2*e))
    constraints = [(gap, False), (z-one*e, False), (one*(CAP-e)-z, False)]
    eligible = list(regions(T, K, CAP, meter))
    cases = []
    for pattern in product(eligible, repeat=4):
        rows = constraints.copy()
        for j, choice in enumerate(pattern):
            h, report = (one*first, z) if j < 2 else (next_start, w)
            y = lo if j % 2 == 0 else lo + gap
            for (c, a, b, d), strict in choice:
                rows.append((one*c + h*a + report*b + y*d, strict))
        section = interval(rows)
        if section is not None:
            cases.append(section[1])
    return max(cases)


def check(drift, e, two_stage):
    meter = (SLOW, FAST, drift, e)
    D, j = 2*e, K*drift
    # Balance either the first widths or the next adversarial widths.
    if two_stage:
        p = (A*CAP - B*(1-A)*CAP + (B-A)*(D+j))/(A+B)
    else:
        p = (A*CAP - (A-B)*D)/2
    h = T - p/K
    endpoints = [(0, p+j+(1-B)*D), ((1-A)*(CAP-D)+p-j, CAP)]
    starts = [T - (A*b+B*a-(A-B)*D)/(2*K) for a, b in endpoints]
    gaps = [(A*b-B*a+2*j+(2-A-B)*D)/2 for a, b in endpoints]
    if min(h, *starts) < drift or two_stage and gaps[0] != gaps[1]:
        raise ArithmeticError('Inapplicable candidate')
    # For each extreme report retain a sufficient single trajectory constraint.
    # Prove that *all* possible next starts admit this much ambiguity.
    conditions = [dict(roofs=((h-drift+D/FAST, D),)),
                  dict(floors=((h+drift+(CAP-D)/SLOW, CAP-D),))]
    for event, width in zip(conditions, gaps):
        polygons = list(adversaries(T, K, CAP, meter, **event))
        if coverage(polygons, width) != (drift, inf):
            raise ArithmeticError('Missing lower certificate')
    top = bound(h, starts, meter)
    if top != max(gaps):
        raise ArithmeticError('Upper and lower certificates disagree')
    return h, *starts, *gaps, top


def results():
    f = StringIO()
    w = csv.writer(f, lineterminator='\n')
    w.writerow(['drift_h', 'error_pp', 'policy', 'first_h', 'next_low_h', 'next_high_h',
                'low_branch_floor_pp', 'high_branch_floor_pp', 'two_report_width_pp'])
    for drift, e in ((Q(0), Q(0)), (Q(1, 60), Q(1, 4))):
        for policy in ('greedy_first', 'two_stage'):
            w.writerow([drift, e, policy, *check(drift, e, policy == 'two_stage')])
    return f.getvalue()


if __name__ == '__main__':
    print(results(), end='')
