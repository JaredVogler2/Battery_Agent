"""Prove an implication from amplitude intervals for every positive spectrum.

All proof inputs are rational, including the original normalized amplitudes.
Verifying a tree needs only the Python standard library.
"""
from collections import Counter
from csv import DictReader
from fractions import Fraction as Q
from functools import lru_cache
import json
from math import comb, lcm
from pathlib import Path


HERE = Path(__file__).resolve().parent
TABLE = HERE.parents[2]/'projects/charging/results/contact_band_amplitudes.csv'
L, H = Q('.001'), Q(10)
E = Q('.05')
RATIO = 20
DATA = tuple(tuple(map(Q, row.values())) for row in DictReader(TABLE.read_text().splitlines()))
# (arm 0 enhanced or 1 weak, frequency index in the input)
OBS = ((0, 4), (0, 6), (0, 9), (1, 0))
ROOT = tuple((Q(0), Q(1)) for _ in OBS)
FREQS = tuple(sorted({DATA[k][0] for arm, k in OBS} | {DATA[1][0], L, H}))


def check(ok, what):
    if not ok:
        raise ValueError(what)


def add_term(out, f, real, imag, arm=0):
    # A coefficient of Im F contributes both to the common spectrum and
    # to the series resistance. Use R_X >= 0, R_Y = 20 R_X + R_extra.
    n = FREQS.index(f)
    out[2*n] += real
    out[2*n+1] += imag
    out[-2] += (RATIO if arm else 1)*f*imag
    out[-1] += arm*f*imag


@lru_cache(maxsize=4096)
def row(label, interval, demand, limit, mode):
    """Generate one required nonnegative linear form.

    Last four columns are constant at all rates, extra at zero, and the
    coefficients of R_X and R_extra. Each frequency contributes (phi, psi).
    """
    out = [Q(0)]*(2*len(FREQS)+4)
    if label == 'ratio':
        add_term(out, L, demand, 0)
        add_term(out, H, -1, 0)
    elif label == 'mass':
        out[-4] = Q(-1)
        if mode == 'absolute':
            out[-3] = limit
        elif mode == 'normalized':
            add_term(out, L, limit, 0)
        else:
            raise ValueError(mode)
    else:
        idx, action = label.split('/', 1)
        arm, k = OBS[int(idx)]
        f = DATA[k][0]
        a, b = interval
        if action == 'lower':
            add_term(out, f, -2*a, 1-a*a, arm)
        elif action == 'upper':
            add_term(out, f, 2*b, b*b-1, arm)
        else:
            c = Q(action)
            check(0 <= c <= 1, 'reference angle')
            add_term(out, f, (1-a*b)/(1+a*b), (a+b)/(1+a*b), arm)
            q = (DATA[1][arm+1]-E)/(DATA[k][arm+1]+E)
            check(q > 0, 'amplitude ratio')
            add_term(out, DATA[1][0], -q*(1-c*c)/(1+c*c), -q*2*c/(1+c*c), arm)
    return tuple(out)


def vector(label, box, *args):
    bounds = (0, 0)
    if label not in ('mass', 'ratio'):
        k = int(label.split('/')[0])
        check(k in range(len(OBS)), 'angle index')
        bounds = box[k]
    return row(label, bounds, *args)


def poly(skip=None):
    out = [Q(1)]
    for f in FREQS:
        if f == skip:
            continue
        tmp = [Q(0)]*(len(out)+2)
        for k, v in enumerate(out):
            tmp[k] += v*f*f
            tmp[k+2] += v
        out = tmp
    return out


DEN = poly()
QUOTIENT = {f: poly(f) for f in FREQS}


def numerator(z):
    out = [z[-4]*d for d in DEN]
    for i, f in enumerate(FREQS):
        for k, v in enumerate(QUOTIENT[f]):
            out[k] += v*z[2*i]*f*f
            out[k+1] += v*z[2*i+1]*f
    return out


def sign_test(p, max_depth=80):
    """x=t/(1+t). Check Bernstein coefficients on [0,1] by subdivision."""
    deg = len(p)-1
    b = [v/comb(deg, i) for i, v in enumerate(p)]
    # Scale to integers, then use only sums and binary shifts.
    scale = lcm(*(v.denominator for v in b))
    stack = [([int(q*scale) for q in b], 0)]
    count = 0
    while stack:
        x, depth = stack.pop()
        if max(x) < 0:
            count += 1
            continue
        check(depth < max_depth and x[0] < 0 and x[-1] < 0, 'rate sign')
        a = [x[0] << deg]
        b = [x[-1] << deg]
        for k in range(deg-1, -1, -1):
            x = [u+v for u, v in zip(x, x[1:])]
            a.append(x[0] << k)
            b.append(x[-1] << k)
        stack.extend(((a, depth+1), (b[::-1], depth+1)))
    return count


def leaf(prices, box, *args):
    z = [Q(0)]*len(vector('mass', box, *args))
    for label, price in prices.items():
        w = Q(price)
        check(w > 0, 'positive multiplier')
        z = [x+w*y for x, y in zip(z, vector(label, box, *args), strict=True)]
    check(z[-1] <= 0 and z[-2] <= 0, 'resistance sign')
    check(z[-3]+z[-4]+sum(z[:-4:2]) < 0, 'blocking term')
    return sign_test(numerator(z))


def children(box, axis):
    check(type(axis) is int and axis in range(len(box)), 'axis')
    a, b = box[axis]
    m = (a+b)/2
    for interval in [(a, m), (m, b)]:
        yield (*box[:axis], interval, *box[axis+1:])


def verify(tree, *args):
    d, limit, mode = args
    check(d > 1 and limit > 1 and mode in ('absolute', 'normalized'), 'parameters')
    counts = Counter()
    stack = [(tree, ROOT, 0)]
    while stack:
        node, box, depth = stack.pop()
        if isinstance(node, dict):
            counts['pieces'] += leaf(node, box, *args)
            counts['leaves'] += 1
            counts['depth'] = max(counts['depth'], depth)
        else:
            split, left, right = node
            boxes = children(box, split)
            stack.extend((part, sub, depth+1) for part, sub in zip((left, right), boxes, strict=True))
    return dict(counts)


def witness(row):
    d, x, gx, gy, a, m, b, n = map(Q, row.values())
    check(min(x, gx, gy, a, m, b, n) > 0 and a < b, 'positive parameters')

    def values(f):
        real = 1+m*f*f/(a*a+f*f)+n*f*f/(b*b+f*f)
        tail = m*a/(a*a+f*f)+n*b/(b*b+f*f)
        return real, tail

    for f, ax, ay in DATA:
        j, g = values(f)
        for target, gain, r in ((ax, gx, x), (ay, gy, RATIO*x)):
            den = j*j+f*f*(r+g)**2
            check(max(0, target-E)**2*den < gain*gain < (target+E)**2*den, ('fit', f))
    low = values(L)[0]
    ratio = values(H)[0]/low
    check(ratio < d, 'observed ratio')
    return d, 1+m+n, (1+m+n)/low, ratio


def examples():
    return [witness(r) for r in DictReader((HERE/'examples.csv').read_text().splitlines())]


def read(path):
    record = json.loads(path.read_text())
    demand, bound = Q(record['d']), Q(record['bound'])
    mode = record['mode']
    result = verify(record['tree'], demand, bound, mode)
    check(result == record['stats'], 'statistics')
    return demand, bound, mode, result


CASES = {
    'four_absolute': (Q(4), Q('1519.46'), 'absolute'),
    'four_precise': (Q(4), Q('1519.469'), 'absolute'),
    'four_normalized': (Q(4), Q('1519'), 'normalized'),
    'meter_absolute': (Q(204, 49), Q('1402.57'), 'absolute'),
    'five_absolute': (Q(5), Q('1005.19'), 'absolute')
}


def main():
    check(len(DATA) == 16 and DATA[1][0] == Q('.02'), 'wrong input')
    upper = {}
    for d, strength, normalized, ratio in examples():
        upper[d] = strength, normalized
        print('Fit', d, 'P', float(strength), 'p', float(normalized), 'd', float(ratio))
    for name, target in CASES.items():
        d, bound, mode, counts = read(HERE/(name+'.json'))
        check((d, bound, mode) == target, 'wrong claim')
        cap = upper[d][mode == 'normalized']
        check(0 < cap-bound < Q('.5'), 'failed bracket')
        print(name, '>', bound, counts)


if __name__ == '__main__':
    main()
