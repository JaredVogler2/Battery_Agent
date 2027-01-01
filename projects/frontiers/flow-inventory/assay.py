"""Review simultaneous pre-discharge measurements for the F22 common fill.

Assay centers and absolute error radii are in percentage points. All charge
numbers are in mAh. No discharge, control hardware or networking is invoked.
"""
import argparse
from math import isfinite
from pathlib import Path
import json

from fixture import A, Q
from reversal import DESIGNS, DRIFT, FILL, T, ceiling

HERE = Path(__file__).resolve().parent


def bounds(volume, working, counter, error_working=1., error_counter=1.):
    """Maximize possible charge under the conservative two-assay relaxation."""
    specs = dict(DESIGNS)
    if volume not in specs or not all(isfinite(x) and 0 <= x <= 100 for x in
                                     (working, counter, error_working, error_counter)):
        raise ValueError('Use 52.5 or 55 mL and percentages from 0 through 100')
    s = specs[volume]
    a_min, a_max = A*(1-s.inventory_error), A*(1+s.inventory_error)
    c_min, c_max = Q*volume*(1-s.inventory_error), Q*volume*(1+s.inventory_error)
    f = FILL - s.fraction_error
    x0, x1 = (working-error_working)/100, (working+error_working)/100
    y0, y1 = (counter-error_counter)/100, (counter+error_counter)/100
    crosses = min(x0, y0) < s.low or max(x1, y1) > s.high
    if max(x0, y0) > s.high or min(x1, y1) < s.low:
        return dict(decision='inconsistent', reason='guard', crosses_guard=True)
    x1, y0, y1 = min(x1, s.high), max(y0, s.low), min(y1, s.high)

    # Favourable total inventory requires C*(y1-f) >= w. Among feasible
    # counter capacities choose the largest. See ASSAY.md for monotonicity.
    w = min(a_min*(f-x1), a_max*(f-x1))-DRIFT
    cap = c_max
    if y1 < f:
        cap = min(cap, w/(y1-f))
    if cap < c_min-1e-10 or cap*(y1-f) < w-1e-10:
        return dict(decision='inconsistent', reason='inventory', crosses_guard=crosses)
    cap = max(c_min, cap)
    y_best = max(y0, f+w/cap)
    upper = max(0., cap*(s.high-y_best))
    return dict(decision='excluded' if upper < T-1.e-8 else 'open',
                reason='charge', crosses_guard=crosses,
                counter_inventory=cap, favorable_counter_pct=100*y_best,
                gradient_only=ceiling(volume, s, min(s.high-s.low, max(0., x1-y0))),
                counter_only=c_max*(s.high-y0), upper_mAh=upper)


def examples():
    for volume in (55., 52.5):
        for x, y, e in ((50, 24.75, 1), (50, 24.75, 2), (58, 40, 1),
                        (60, 25, 1), (40, 15, 1), (25, 98, 1)):
            yield dict(volume=volume, working=x, counter=y, error_working=e, error_counter=e,
                       **bounds(volume, x, y, e, e))


def render():
    return json.dumps(list(examples()), indent=2, allow_nan=False)+'\n'


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--volume', type=float, default=55, choices=(52.5, 55))
    p.add_argument('--working', type=float, required=True)
    p.add_argument('--counter', type=float, required=True)
    p.add_argument('--error-working', type=float, required=True)
    p.add_argument('--error-counter', type=float, required=True)
    args = p.parse_args()
    print(json.dumps(bounds(**vars(args)), indent=2, allow_nan=False))
