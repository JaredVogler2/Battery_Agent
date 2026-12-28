"""Exactly project constant offset uncertainty through the 20-template gate.

Independent calculation from ../windows.csv. Times here are seconds,
voltages are mV. Nothing here calibrates an actual sensor or validates the
assumption that the latent cycle is present in the dictionary.
"""
from bisect import bisect_right
from fractions import Fraction as Q
import csv
from itertools import combinations
from pathlib import Path
from typing import NamedTuple


ROOT = Path(__file__).resolve().parent
T0, G, T1, T2 = 4470, 2055, 4650, 4800
E = 2
LEAD = 5460


class Edge(NamedTuple):
    value: Q  # lowest bias radius allowing a common observed record
    strict: bool  # True if equality does NOT suffice for the confusion


def overlap(x, y, e, branch=None, threshold=G):
    """Exact first bias level with indistinguishable records, or None.

    x, y are aligned ideal template readings. The first entries supply
    the compared readings for a gate 'ge' or 'lt'. No gate for fixed times.
    """
    if len(x) != len(y) or not x or e < 0 or branch not in (None,'ge','lt'):
        raise ValueError('comparison')
    s = -1 if branch == 'lt' else 1
    diff = [s*(a-b) for a,b in zip(x,y)]
    low, high = max(diff)-2*e, min(diff)+2*e
    if low > high:
        return None
    needed = max(Q(0), Q(low,2), Q(-high,2))
    if branch is None:
        return Edge(needed, False)
    a = s*(threshold-x[0])-e
    c = s*(threshold-y[0])-e
    gate = max(a, c, low+a, c-high)
    return Edge(max(needed,gate), branch == 'lt' and gate >= needed)


def load():
    curves = {}
    with (ROOT.parent/'windows.csv').open() as f:
        c = csv.reader(f)
        if next(c) != ['cycle','tick_100us','voltage_100uV']:
            raise ValueError('unexpected input units')
        for row in c:
            i,t,v = map(int,row)
            curves.setdefault(i, []).append((Q(t,10000),Q(v,10)))
    if sorted(curves)!=list(range(1,21)):
        raise ValueError('archive')
    return curves


def value(curve,t,clock):
    if clock == 'index':
        return curve[t//30][1]
    if clock != 'grid':
        raise ValueError(clock)
    k = bisect_right(curve,t,key=lambda z:z[0])
    if k == 0 or k >= len(curve):
        raise ValueError('clock outside profile')
    p, a = curve[k-1]
    q, b = curve[k]
    return (a*(q-t)+b*(t-p))/(q-p)


class Event(NamedTuple):
    edge: Edge
    i: int
    j: int
    branch: str
    error: Q


def observations(curves,clock):
    d = {i:s[-1][0] for i,s in curves.items()}
    slots = range(0,int(min(d.values())-LEAD)+1,30)
    samples = {i:{t:value(c,t,clock) for t in slots} for i,c in curves.items()}
    if clock=='index' and any(c[len(slots)-1][0] > min(d.values())-LEAD
            for c in curves.values()):
        raise ValueError('sample clock slips beyond deadline')
    return samples,d


def events(samples,d,extra=(),e=E):
    for i,j in combinations(samples,2):
        for branch,when in [('ge',T1),('lt',T2)]:
            times = (T0,0,when)+tuple(extra)
            edge = overlap([samples[i][t] for t in times],
                           [samples[j][t] for t in times],e,branch)
            if edge is not None:
                yield Event(edge,i,j,branch,abs(d[i]-d[j])/2)


def fixed(samples,d,times,e=E):
    for i,j in combinations(samples,2):
        edge = overlap([samples[i][t] for t in times],
                       [samples[j][t] for t in times],e)
        if edge is not None:
            yield Event(edge,i,j,'fixed',abs(d[i]-d[j])/2)


def first_failure(rows,goal=60):
    return min(r for r in rows if r.error > goal)


def radius(rows,b):
    """b=None denotes an unrestricted unknown constant."""
    return max((r.error for r in rows if b is None or r.edge<=Edge(b,False)),
               default=Q(0))



# A different error regime in which even arbitrary adaptive three-query
# policies fail. The constants are witnesses, not a claimed optimum frontier.
TEST_E, TEST_B = Q(5,4), Q(43,20)
FIXED = (0,3300,4470,4830)


def differences(curves,clock,i,j):
    a, z = curves[i], curves[j]
    last = min(a[-1][0],z[-1][0])-LEAD
    if clock == 'index':
        for c in (a,z):
            if not c[int(last//30)][0] <= last < c[int(last//30)+1][0]:
                raise ValueError('deadline near clock slip')
    return {t:value(a,t,clock)-value(z,t,clock)
            for t in range(0,int(last)+1,30)}


def spread(values):
    return max(values)-min(values)


def needed(values,b):
    """First independent noise yielding confusion, for finite or free bias."""
    z = spread(values)/4
    return z if b is None else max(z, max(map(abs,values))/2-b)


def response(samples,i,seen,t,e,b):
    """Closed interval of possible next measurements for one template."""
    residual = [v-samples[i][u] for u,v in seen.items()]
    low = max(-b,max(residual)-e)
    high = min(b,min(residual)+e)
    if low > high:
        raise ValueError('candidate invalid')
    return samples[i][t]+low-e,samples[i][t]+high+e


def check(ok):
    if not ok:
        raise ValueError('certificate failed')


def certificate(curves,clock):
    """Prove a worst-case query lower bound, including data-dependent times.

    The first two answers are always the pointwise average of profiles
    7 and 10 if the strategy begins at 0. Only a few third-time choices
    can separate these. Verify the other witnesses on exactly that path.
    """
    s,d = observations(curves,clock)
    e,b = TEST_E,TEST_B
    diff = differences(curves,clock,7,10)
    ceiling = needed(diff.values(),b)
    check(ceiling>e and abs(d[7]-d[10])>120)
    fixed_edge = min((needed([s[i][t]-s[j][t] for t in FIXED],None),i,j)
                     for i,j in combinations(s,2) if abs(d[i]-d[j])>120)
    check(fixed_edge==(ceiling,7,10))

    skipped = differences(curves,clock,3,5)
    del skipped[0]
    check(abs(d[3]-d[5])>120 and needed(skipped.values(),b)<=e)

    # The midpoint transcript on 7/10 meets the bias condition globally.
    check(max(map(abs,diff.values()))<=2*(b+e))
    base = diff[0]
    lo,hi = min(diff.values()),max(diff.values())
    # No second query can make a decision yet.
    check(max(base-lo,hi-base)<=4*e)
    missed = []
    for w,v in diff.items():
        if not w or max(hi-min(base,v),max(base,v)-lo)<=4*e:
            continue
        for t,u in diff.items():
            if t<=w or spread([base,v,u])<=4*e:
                continue
            # The possible exception times all precede the common deadline.
            seen = {k:(s[7][k]+s[10][k])/2 for k in (0,w)}
            i,j = (10,13) if w<300 else (2,4)
            check(abs(d[i]-d[j])>120)
            a,c = response(s,i,seen,t,e,b)
            f,g = response(s,j,seen,t,e,b)
            check(max(a,f)<=min(c,g))
            missed.append((w,t,i,j))
    return ceiling,missed


def rows():
    yield ['clock','quantity','exact_mV','approx_mV','pair','half_gap_s']
    curves = load()
    for clock in ('index','grid'):
        s,d = observations(curves,clock)
        fail = first_failure(events(s,d))
        check(fail==first_failure(events(s,d),Q('51.3414')) and not fail.edge.strict)
        full = differences(curves,clock,fail.i,fail.j)
        check(fail.edge==overlap(list(full.values()),[0]*len(full),E))
        check(radius(list(events(s,d)),0)==Q('51.3414'))
        yield [clock,'first_constant_bias_at_2mV',fail.edge.value,
               f'{float(fail.edge.value):.9f}',f'{fail.i}-{fail.j}',
               f'{float(fail.error):.4f}']
        edge, missed = certificate(curves,clock)
        check(len(missed)==6)
        yield [clock,'first_noise_at_bias_ge_2.15mV',edge,f'{float(edge):.9f}',
               '7-10',f'{float(abs(d[7]-d[10])/2):.4f}']


if __name__=='__main__':
    import sys
    csv.writer(sys.stdout,lineterminator='\n').writerows(rows())
