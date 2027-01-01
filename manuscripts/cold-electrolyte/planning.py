"""Cold-only acceptance probability for the proposed three-arm experiment.

This calculation conditions on no low readings for the candidate B. It makes
no estimate from the archival data. Block outcomes are independent and identically
distributed in these illustrative scenarios. Warm criteria can only reduce success.
"""
import argparse
from collections import defaultdict
from fractions import Fraction as Q
from math import comb, lcm
from pathlib import Path

from audit import display, encode, require

N = 36
GOAL = 8


def tail(p, n=N, needed=GOAL):
    require(0 <= p <= 1 and 1 <= needed <= n, 'Invalid binomial model')
    return sum(comb(n, i)*p**i*(1-p)**(n-i) for i in range(needed, n+1))


def chance(t, a, c, r, n=N, needed=GOAL):
    """Probability of zero lows in B and enough lows in both A and C.

    The unconditional masses t, a, c and r are respectively the events B good,
    B good with A low, B good with C low, and B good with both references low.
    Paths with any B low carry zero weight. Saturate counts at the target.
    Convert decimal inputs to integer coefficients with a common denominator.
    """
    t, a, c, r = (Q(str(x)) for x in (t, a, c, r))
    require(1 <= needed <= n and 0 <= t <= 1, 'Invalid target or t')
    probs = {(0, 0): t-a-c+r, (1, 0): a-r, (0, 1): c-r, (1, 1): r}
    require(min(probs.values()) >= 0, 'Invalid joint probabilities')
    den = lcm(*(v.denominator for v in probs.values()))
    steps = [(u, v, int(mass*den)) for (u, v), mass in probs.items() if mass]
    dist = {(0, 0): 1}
    for _ in range(n):
        new = defaultdict(int)
        for (i, j), count in dist.items():
            for u, v, w in steps:
                new[min(needed, i+u), min(needed, j+v)] += count*w
        dist = new
    return Q(dist.get((needed, needed), 0), den**n)


def limits(risk_b, a, c):
    risk_b, a, c = (Q(str(x)) for x in (risk_b, a, c))
    t = 1-risk_b
    rlo, rhi = max(Q(0), a+c-t), min(a, c)
    low, high = (chance(t, a, c, r) for r in (rlo, rhi))
    require(0 <= low <= high <= t**N, 'Ordering')
    if t:
        require(high == t**N*tail(min(a, c)/t), 'Nested-event check')
    return dict(blocks=N, B_low=risk_b, A_low_B_good=a, C_low_B_good=c,
                min_overlap=rlo, max_overlap=rhi, zero_B=t**N, lower=low, upper=high)


def grid():
    for a, c in [(35, 35), (35, 25), (35, 10), (65, 60)]:
        for b in [0, 0.5, 1, 2, 3, 4, 5, 7.5, 10]:
            yield limits(Q(str(b))/100, Q(a, 100), Q(c, 100))


def necessary(target=.80):
    """Return max B risk and min per-comparator joint-win rate, separately."""
    require(0 < target < 1, 'Probability in (0,1) required')
    lo, hi = 0., 1.
    for _ in range(60):
        mid = (lo+hi)/2
        if tail(mid) < target:
            lo = mid
        else:
            hi = mid
    return 1-target**(1/N), hi


def verify(write=False):
    raw = encode(display(grid())).encode('ascii')
    path = Path(__file__).with_suffix('.csv')
    if write:
        path.write_bytes(raw)
    require(path.read_bytes() == raw, 'Stale planning grid')
    print('Checked 36 fixed-risk scenarios.')
    print('Necessary conditions for 80%% acceptance. B risk at most %.6f, '
          'each joint win probability at least %.6f.' % necessary())


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write', action='store_true')
    verify(parser.parse_args().write)
