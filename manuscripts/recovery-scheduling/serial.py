"""Whole-second minimax thresholds with as much time as needed between tests.

See the Supplementary Information. All decisions use Fraction or integer
arithmetic, even at jumps in the required incoming lower endpoint.
"""
from collections import deque
import csv
from fractions import Fraction as F
from io import StringIO
from math import ceil, floor
from pathlib import Path
from typing import NamedTuple

HERE = Path(__file__).resolve().parent
# Use seconds and 1/7200 Ah (7.2 per mAh).
UNIT = F(36, 5)
A, B = F(1250, 1683), F(1250, 1717)
J, D, STAMP, K = 60, 144, 30, 19800
LOW = F(3809773, 8500000)*7200
HIGH = F('0.968788')*7200


def need(ok, msg):
    if not ok:
        raise ValueError(msg)


def goal(mismatch):
    d = (100-2*F(mismatch))*UNIT
    need(D+2*STAMP < d < HIGH-LOW and A*D <= 2*J, 'outside proof conditions')
    return d


def left(m, y):
    return m + J - (1-A)*(y-D)


def right(m, y):
    return y - J - (1-B)*(m+D)


def common(d):
    """Greedy lead coverage working down from the highest unresolved pair."""
    v = HIGH-d
    need((1-A)*HIGH+d-(1-A)*D-2*J < LOW, 'common prefix too short')
    while v > LOW:
        q = ceil(left(v, v+d))
        need(0 < q <= min(right(v, v+d), K-J), 'uncoverable grid point')
        bottom = (q+J+(1-B)*D-d)/B
        need(bottom < v, 'no progress')
        yield q, max(LOW, bottom), v
        v = bottom


class Row(NamedTuple):
    lo: F                    # exclusive incoming upper-endpoint boundary
    hi: F                    # inclusive boundary
    required: F              # minimum incoming lower endpoint
    lead: int                # 0 if the test can be skipped


def terminal(d, tighter=False):
    """One remaining response. Active domain (LOW + d, HIGH]."""
    lo = LOW+d
    if tighter:
        need(left(LOW, lo) % 1, "partition boundary tie")
    q = floor(left(LOW, lo))+1
    while lo < HIGH:
        hi = min(HIGH, (q+d-J-(1-A)*D)/A)
        raw = (q+J+(1-B)*D-d)/B
        if tighter:
            need(raw != LOW and raw < lo-d, "one-step tie")
        m = max(LOW, raw)
        need(lo < hi and m <= lo-d and 0 < q <= K-J, 'one-step feasibility')
        yield Row(lo, hi, m, q)
        lo = hi
        q += 1
    if tighter and left(HIGH-d, HIGH) % 1 == 0:
        # A new final interval opens immediately to the right in mismatch.
        # Its left limit is HIGH and the incoming top never changes.
        raw = (q+J+(1-B)*D-d)/B
        need(LOW < raw < HIGH-d and q < K-J, 'top step')
        yield Row(HIGH, HIGH, raw, q)


def blocks(rows):
    """Unequal child actions with identical requirements share one constraint."""
    run = None
    for r in rows:
        if run and run.required == r.required:
            run = run._replace(hi=r.hi)
        else:
            if run:
                yield run
            run = r
    if run:
        yield run


def precede(child, tighter=False):
    """Keep the longest suffix of intervals with a common integer lead.

    The lower and upper envelope queues store undominated constraints in order.
    Their heads are the largest lower and the smallest upper integer.
    """
    lowers, uppers = deque(), deque()
    m = LOW
    for r in blocks(child):
        if r.required > LOW:
            lo, hi = left(r.required, r.lo), right(r.required, r.lo)
            # When d decreases infinitesimally, positive requirements rise
            # and step boundaries move down. Only exact ties need changing.
            l = floor(lo)+1 if tighter else ceil(lo)
            h = ceil(hi)-1 if tighter else floor(hi)
            need(0 < l and h <= K-J, 'lead outside start domain')
            while lowers and lowers[-1][0] <= l:
                lowers.pop()
            while uppers and uppers[-1][0] >= h:
                uppers.pop()
            lowers.append((l, r.required))
            uppers.append((h, r.required))
            while lowers and lowers[0][0] > uppers[0][0]:
                # The two extreme constraints conflict. Any feasible suffix
                # has to remove the earlier of the two and all its predecessors.
                m = min(lowers[0][1], uppers[0][1])
                for queue in (lowers, uppers):
                    if queue[0][1] == m:
                        queue.popleft()
        yield Row(r.lo, r.hi, m, lowers[0][0] if lowers else 0)


def layers(d, n=5, tighter=False):
    rows = tuple(terminal(d, tighter))
    for i in range(n):
        if i:
            rows = tuple(precede(rows, tighter))
        edge, m = LOW+d, LOW
        for r in rows:
            nonempty = r.lo < r.hi or (tighter and r.lo == r.hi == HIGH)
            need(edge == r.lo and nonempty and m <= r.required <= r.lo-d, 'bad partition')
            edge, m = r.hi, r.required
        need(edge == HIGH, 'incomplete domain')
        yield rows


def outcomes(mismatch, n=5):
    d = goal(mismatch)
    return len(list(common(d))), tuple(t[-1].required for t in layers(d, n))

# Exact candidates identified by locating changes in the integer constraints.
# Their verification uses no search accuracy or floating point.
LIMITS = {
    2: F(25495, 13464),
    3: F(235741, 10320),
    4: F(104859, 3440),
    5: F(113911, 3440),
    6: F(23139, 688),
}


def gap_pair():
    d = goal(LIMITS[6])
    v = (5042-J+(1-A)*(d-D))/A
    need(LOW < v < v+d < HIGH, 'pair outside the prior')
    need(left(v, v+d) == 5042 and right(v, v+d) == 5043, 'integer gap')
    return v, v+d


def frontier():
    yield ('budget', 'mismatch_mAh_fraction', 'mismatch_mAh', 'trim_width_units',
           'common_count', 'last_lead_s', 'first_lead_s', 'one_fewer_excess_mAh',
           'right_limit_excess_mAh', 'partition_sizes_last_to_first')
    for n, u in LIMITS.items():
        d = goal(u)
        rows = list(layers(d, n))
        need(rows[-1][-1].required == LOW < rows[-2][-1].required, 'sharp count')
        if n < 6:
            tighter = list(layers(d, n, True))
            extra = (tighter[-1][-1].required-LOW)/UNIT
            need(extra > 0, 'right limit must fail')
        else:
            gap_pair()
            extra = None
        yield (n, u, f'{float(u):.10f}', d, len(list(common(d))),
               rows[0][-1].lead, rows[-1][-1].lead, (rows[-2][-1].required-LOW)/UNIT,
               extra, ' '.join(str(len(t)) for t in rows))


def counts():
    yield ('mismatch_mAh', 'simultaneous_min', 'sequential_min')
    for s in ('0', '1.89', '1.90', '10', '22.84', '22.85', '30.48', '30.49',
              '31.97', '32', '32.03', '32.20', '33', '33.11', '33.12',
              '33.15', '33.60', '33.63'):
        u = F(s)
        n = min(k for k in LIMITS if u <= LIMITS[k])
        yield s, len(list(common(goal(u)))), n


def verify(write=False):
    for name, values in [('serial', frontier()), ('common', counts())]:
        dest = HERE/(name+'.csv')
        buf = StringIO()
        csv.writer(buf, lineterminator='\n').writerows(values)
        if write:
            dest.write_text(buf.getvalue())
        need(dest.read_text() == buf.getvalue(), 'stale '+name)
    need(next(layers(goal(0), 1))[-1].required > LOW, 'one probe insufficient')
    print('Whole-second sequential mismatch limits verified for 2 through 6 probes.')
    print('Persistent pair at the grid limit (mAh)', *(float(x/UNIT) for x in gap_pair()))


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write', action='store_true', help='regenerate both derived tables')
    verify(parser.parse_args().write)
