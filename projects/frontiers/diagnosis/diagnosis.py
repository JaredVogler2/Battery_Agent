"""What can a voltage decline diagnose? Search candidates, then verify with integers."""
import argparse
import csv
from decimal import Decimal
from functools import lru_cache
from hashlib import sha256
from pathlib import Path
from math import exp, log1p

ROOT = Path(__file__).resolve().parent
DATA = ROOT.parents[1] / 'charging' / 'results'
HASHES = {
    'compatibility_cases': 'a9eebe4f782c606be893c2700852d9be7595d822fb6cc75ed5caac204b76cbf0',
    'ambiguity_samples': '47f98bcae669347d2916b1ee2f8a482fadc0138192c4fd6fa981c79d6d93196f',
    'timing_samples': 'b2328f01e9ce825325416b9992b82afcfa04ca25bcbf187bfffd12fd85d7ef61',
}
HR = 36_000_000  # ticks of 0.0001 s
U = HR*10  # exact voltage units per mV
P = 10**18  # survival per tick and power enclosure
W = 10**10  # mass units per mV
CAP = 200
RATES = (0, 1, 5, 10, 20, 50)  # tenths of mV/h
ERRORS = (50, 100, 250)  # microvolts per reading


def integer(text, scale):
    x = Decimal(text)*scale
    if int(x) != x:
        raise ValueError('precision loss')
    return int(x)


def load(name):
    path = DATA/(name+'.csv')
    if name in HASHES and sha256(path.read_bytes()).hexdigest() != HASHES[name]:
        raise ValueError('input changed')
    with path.open() as stream:
        return list(csv.DictReader(stream))


def traces():
    for idx, (a, b) in enumerate(zip(load('ambiguity_samples'), load('timing_samples'), strict=True)):
        t = [integer(a['s'+str(i)], 10000) for i in range(5)]
        y = [integer(a['y'+str(i)], U) for i in range(5)]
        for i in range(6, 31):
            dt = b['dt'+str(i)]
            val = a['observed'] if i == 30 else b['v'+str(i)]
            if not dt and not val:
                continue
            t.append(i*1200000+integer(dt, 10))
            y.append(integer(val, U))
        if int(b['id']) != idx or len(t) < 28 or not 0 < min(t) or sorted(set(t)) != t:
            raise ValueError('sample mismatch')
        yield idx, a['series']+a['channel'], t, y


def search(t, y, free=False):
    """Use SciPy solely for proposing rational modes and contrasts."""
    import numpy as np
    from scipy.optimize import linprog
    y = np.array(y)/U
    n = len(t)
    grid = np.geomspace(.0005, 12, 211)
    for step in (.005, .0005, 0.):
        K = np.exp(-np.outer(np.array(t)/1200000, grid))
        if free:
            K = np.column_stack((K, -np.array(t)/HR))
        A = np.column_stack((np.r_[K, -K], np.r_[np.ones(n), -np.ones(n)], -np.ones(2*n)))
        obj = np.r_[np.zeros(K.shape[1]+1), 1.]
        sol = linprog(obj, np.vstack([A, np.r_[np.ones(len(grid)), np.zeros(2+int(free))]]),
                      np.r_[y, -y, CAP], bounds=[(0, None)]*K.shape[1]+[(None, None), (0, None)],
                      options={'primal_feasibility_tolerance': 1e-9, 'dual_feasibility_tolerance': 1e-9})
        if not sol.success:
            raise ArithmeticError(sol.message)
        if not step or min(abs(sol.fun-e/1000) for e in ERRORS) > .004:
            break
        active = grid[sol.x[:len(grid)] > 1e-8]
        grid = np.unique(np.r_[grid, np.outer(active, 1+step*np.arange(-7, 8)).ravel()])
    terms = [(int(round(exp(-k/1200000)*P)), int(m*W))
             for k, m in zip(grid, sol.x[:len(grid)]) if m*W >= 1]
    while sum(m for _, m in terms) > CAP*W:
        q, m = terms.pop()
        if m > 1:
            terms.append((q, m-1))
    w = sol.ineqlin.marginals
    c = [int(round(W*x)) for x in w[:n]-w[n:2*n]]
    c[0] -= sum(c)
    if free:
        # Rounded dual of a free drift may have a tiny negative first moment.
        boost = max(0, -sum(n*v for n, v in zip(t, c)))
        adj = (boost+t[-1]-t[0]-1)//(t[-1]-t[0])
        c[-1] += adj
        c[0] -= adj
        return sol.x[-3], sol.fun, c
    return terms, c


@lru_cache(maxsize=80000)
def power(q, n):
    """Enclose P*(q/P)**n by fixed-point repeated squaring."""
    if n < 0 or not 0 <= q <= P:
        raise ValueError('invalid power bound')
    low = high = P
    a = b = q
    while n:
        if n & 1:
            low = (low*a)//P
            high = (high*b+P-1)//P
        n >>= 1
        a, b = (a*a)//P, (b*b+P-1)//P
    return low, high


def feasible(t, y, terms, error):
    """Intercept is free. Intersect its intervals after bounding mode sums."""
    if any(not 0 < q < P or m <= 0 for q, m in terms) or sum(m for _, m in terms) > CAP*W:
        raise ValueError('bad mass or survival')
    low, high = [], []
    for n, z in zip(t, y, strict=True):
        boxes = [(m, power(q, n)) for q, m in terms]
        low.append(z*P*W - U*sum(m*b for m, (a, b) in boxes))
        high.append(z*P*W - U*sum(m*a for m, (a, b) in boxes))
    return (max(high)-min(low))*1000 <= 2*error*U*P*W


def excluded(t, y, c, error):
    """Does a contrast exclude *every* rate distribution at this tolerance?"""
    if sum(c) or len(c) != len(t):
        raise ValueError('invalid contrast')
    rhs = 1000*sum(z*w for z, w in zip(y, c))-error*U*sum(map(abs, c))
    if rhs <= 0:
        return False
    # For each interval bound h(q)=sum c_i*q**t_i from above. Compare
    # P*h with floor(P*rhs/(1000*U*CAP)); strict separation is required.
    denom = 1000*U*CAP
    limit = (P*rhs)//denom
    pairs = [(w, n) for n, w in zip(t, c) if w]
    def endpoint(x):
        return sum(w*power(x, n)[w > 0] for w, n in pairs)
    stack = [(0, P, 0, 0)]
    visits = 0
    while stack:
        l, r, fl, fr = stack.pop()
        visits += 1
        bound = sum(w*power(r if w > 0 else l, n)[w > 0] for w, n in pairs)
        if bound < limit:
            continue
        curvature = sum(-w*n*(n-1)*power(r, n-2)[1] for w, n in pairs if w < 0)
        if curvature*(r-l)**2 < (limit-max(fl, fr))*8*P*P:
            continue
        mid = (l+r)//2
        if mid == l or visits > 2000:
            return False
        f = endpoint(mid)
        if f >= limit:
            return False
        stack.extend(((l, mid, fl, f), (mid, r, f, fr)))
    return True


def judge(t, y, terms, c):
    return tuple('fit' if feasible(t, y, terms, e) else
                 'out' if excluded(t, y, c, e) else '?' for e in ERRORS)


def search_all():
    import json
    with (ROOT/'witnesses.jsonl').open('w') as out:
        for idx, name, t, y in traces():
            for d in RATES:
                z = [v+d*n for v, n in zip(y, t)]
                terms, c = search(t, z)
                out.write(json.dumps([idx, d, terms, c], separators=(',', ':'))+'\n')
            if idx % 50 == 0:
                print('proposed through', idx, flush=True)


def evaluate():
    import json
    with (ROOT/'witnesses.jsonl').open() as source:
        for idx, name, t, y in traces():
            decisions = {}
            for d in RATES:
                i, rate, terms, c = json.loads(next(source))
                if i != idx or rate != d or not all(type(v) is int for v in
                                                    c+[u for pair in terms for u in pair]):
                    raise ValueError('witness format')
                z = [v+d*n for v, n in zip(y, t)]
                for e, status in zip(ERRORS, judge(t, z, terms, c)):
                    decisions[e, d] = status
            yield idx, name, decisions
        if source.read():
            raise ValueError('trailing witnesses')


def bend(drop, cap):
    """Best-case nonlinearity relative to a line, in the small-drop regime."""
    if cap <= 0 or not 0 < drop <= cap*(1-exp(-1)):
        raise ValueError('drop outside the proved range')
    u = drop/cap
    k = -log1p(-u)
    t = log1p((k-u)/u)/k
    return cap*(1-exp(-k*t)-u*t)


def crossover(cap, error):
    lo, hi = 0., cap*(1-exp(-1))
    if error < 0 or bend(hi, cap) < 4*error:
        raise ValueError('error outside the proved range')
    for _ in range(65):
        x = (lo+hi)/2
        if bend(x, cap) > 4*error:
            hi = x
        else:
            lo = x
    return (lo+hi)/2


def outputs():
    data = list(evaluate())
    if len(data) != 248:
        raise ValueError('rest count')
    rows = [['id', 'file', 'error_uV', *[f'drift_{r/10:g}_mV_h' for r in RATES]]]
    for i, file, d in data:
        for e in ERRORS:
            rows.append([i, file, e, *[d[e, r] for r in RATES]])
    groups = [['file', 'error_uV', 'drift_mV_h', 'n', 'both', 'only_zero', 'only_drift', 'neither', 'unresolved']]
    for name in ['all']+sorted({k for _, k, _ in data}):
        records = [d for _, k, d in data if name in ('all', k)]
        for e in ERRORS:
            for r in RATES[1:]:
                pairs = [(d[e, 0], d[e, r]) for d in records]
                counts = [pairs.count(p) for p in [('fit', 'fit'), ('fit', 'out'), ('out', 'fit'), ('out', 'out')]]
                groups.append([name, e, r/10, len(pairs), *counts, len(pairs)-sum(counts)])
    return {'cases.csv': rows, 'counts.csv': groups}


def main():
    import io
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--search', action='store_true', help='replace LP witnesses using NumPy and SciPy')
    parser.add_argument('--write', action='store_true', help='replace the summary files')
    args = parser.parse_args()
    if args.search:
        search_all()
    for name, rows in outputs().items():
        f = io.StringIO()
        csv.writer(f, lineterminator='\n').writerows(rows)
        file = ROOT/name
        if args.write:
            file.write_text(f.getvalue())
        elif file.read_text() != f.getvalue():
            raise ValueError('stale '+name)
        print(name, len(rows)-1, 'rows')
    for e in ERRORS:
        print(f'{e} µV per reading: line and relaxation can agree up to {crossover(CAP, e/1000):.6f} mV drop')


if __name__ == '__main__':
    main()
