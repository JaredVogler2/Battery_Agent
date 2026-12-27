"""C39. Compare diffusion-length order at unequal diffusivities on C38 point masses."""
import argparse
from bisect import bisect_left
import csv
from fractions import Fraction
from itertools import accumulate
import io
import math
from pathlib import Path

import channel_order as ch

OUTPUT = ch.q.BASE / 'results/diffusivity_ratio.csv'
GRID = tuple(i/200 for i in range(20, 2001))
RATIO = .95
LOW = Fraction('0.95265564319')
HIGH = Fraction('0.95265564320')
SCALE = 1 << 176


def exponential(z):
    """Enclose SCALE*exp(-z) in integers by directed repeated squaring."""
    if z < 0:
        raise ValueError('negative decay')
    n, d = z.numerator, z.denominator << 76
    # 1-u <= exp(-u) <= 1/(1+u) for u = z / 2^76.
    lo = max(0, SCALE*(d-n)//d)
    hi = (SCALE*d+n+d-1)//(n+d)
    for _ in range(76):
        lo = lo*lo//SCALE
        hi = (hi*hi+SCALE-1)//SCALE
    return lo, hi


def enclosed(p, s):
    """Bounds for F(s) = sum w sum exp(-k*n^2*s)/n^2 and a finite tangent.

    Return truncated lower value, full upper value, and lower and upper
    magnitudes of the derivative of the SAME truncated sum. Units are SCALE.
    """
    if s <= 0:
        raise ValueError('positive time required')
    low = high = down = up = Fraction(0)
    for k, weight in p:
        q, Q = exponential(k*s)
        # x=q^(n^2), y=q^(2n+1), with rounding outwards at every product.
        x = X = y = Y = SCALE
        y, Y = q, Q
        n = a = b = c = d = 0
        while X > SCALE >> 84:
            n += 1
            x = x*y//SCALE
            X = (X*Y+SCALE-1)//SCALE
            y = y*q*q//(SCALE*SCALE)
            Y = (Y*Q*Q+SCALE*SCALE-1)//(SCALE*SCALE)
            a += x//(n*n)
            b += (X+n*n-1)//(n*n)
            c += x
            d += X
        low += weight*a
        high += weight*(b+X)  # remaining sum <= exp(-k*n^2*s)/n
        down += weight*k*c
        up += weight*k*d
    return low, high, down, up


def certify(ds, a, b, lower=LOW, upper=HIGH):
    """Prove an all-time threshold bracket for the reported point model."""
    def rates(weights, ratio):
        return [(ratio/Fraction(str(d))**2, w)
                for d, w in zip(ds, ch.normalized(weights)) if w]

    left = rates(a, Fraction(1))
    right = rates(b, upper)
    witness = Fraction('52.684')
    if enclosed(left, witness)[1] >= enclosed(rates(b, lower), witness)[0]:
        raise ArithmeticError('lower witness failed')
    # s=(2*pi*length)^2 <= 1/16 implies sqrt(pi)*length < 1/12.
    ma, mb = [sum(w/Fraction(str(d)) for d, w in zip(ds, ch.normalized(counts)))
              for counts in (a, b)]
    second = sum(k*w for k, w in right)
    if upper*mb**2 <= (ma+second/12)**2:
        raise ArithmeticError('early-time check failed')
    k0, w0 = left[-1]
    if min(k for k, w in right) <= k0 or 2*sum(
            w*exponential((k-k0)*16384)[1] for k, w in right) >= w0*SCALE:
        raise ArithmeticError('late-time check failed')
    # Convexity gives a lower tangent for A and an upper secant for B.
    def visit(l, h, at_l, at_h, depth):
        mid = (l+h)/2
        f, _, down, up = enclosed(left, mid)
        if f+(mid-l)*down > at_l and f-(h-mid)*up > at_h:
            return 1
        if depth >= 48:
            raise ArithmeticError('interval unresolved')
        at_mid = enclosed(right, mid)[1]
        return (visit(l, mid, at_l, at_mid, depth+1)
                + visit(mid, h, at_mid, at_h, depth+1))

    l, h = Fraction(1, 16), Fraction(16384)
    return visit(l, h, enclosed(right, l)[1], enclosed(right, h)[1], 0)


def population(ds, counts):
    if len(ds) != len(counts) or not counts or min(counts) < 0 or sum(counts) <= 0:
        raise ValueError('one nonnegative weight per label and positive total required')
    if not all(0 < d < math.inf for d in ds) or any(a >= b for a, b in zip(ds, ds[1:])):
        raise ValueError('expected increasing positive diameter labels')
    return [(d, float(w)) for d, w in zip(ds, ch.normalized(counts)) if w]


def order_tests(ds, a, b):
    """Exact probability sweep, increasing in reciprocal diameter."""
    for weights in (a, b):
        population(ds, weights)
    ca, cb = [list(accumulate(ch.normalized(w[::-1]))) for w in (a, b)]
    inv = [1/Fraction(str(d)) for d in ds[::-1]]
    old = ma = mb = aa = bb = point = integrated = Fraction(0)
    # Each right endpoint is included and coincident mass boundaries merge.
    for p in sorted(set(ca+cb)-{Fraction(0)}):
        x, y = inv[bisect_left(ca, p)], inv[bisect_left(cb, p)]
        if not old:
            late = (x/y)**2
        ma += (p-old)*x
        mb += (p-old)*y
        aa += (p-old)*x*x
        bb += (p-old)*y*y
        point = max(point, (x/y)**2)
        integrated = max(integrated, (ma/mb)**2)
        old = p
    early = (ma/mb)**2
    return dict(short_limit=early, short_quadratic=12*(aa-early*bb),
                long_limit=late, concave_sufficient=integrated, fosd_sufficient=point)


def deficit(x):
    """One minus uptake. Keep the small exponential tail before subtracting."""
    if x < .15:
        return 1-ch.q.response(x)[0]
    t = (math.pi*x)**2
    return (6/math.pi**2)*math.fsum(math.exp(-t*n*n)/(n*n)
                                    for n in range(1, 17) if t*n*n < 80)


def remaining(pop, length):
    return math.fsum(w*deficit(2*length/d) for d, w in pop)


def gap(a, b, length, ratio):
    """B uptake minus A uptake at fixed elapsed time, length = sqrt(D_A*T)."""
    return remaining(a, length) - remaining(b, length*math.sqrt(ratio))


def crossover(a, b, length):
    if not 0 < length < math.inf:
        raise ValueError('positive finite length required')
    target = remaining(a, length)
    if not 0 < target < 1:
        raise ArithmeticError('unresolved uptake in A')
    lo, hi = 0., 1.
    while remaining(b, length*math.sqrt(hi)) > target:
        hi *= 2
    for _ in range(56):
        mid = (lo+hi)/2
        if remaining(b, length*math.sqrt(mid)) > target:
            lo = mid
        else:
            hi = mid
    return (lo+hi)/2


def reversal(a, b, left, right):
    """Bisection locates a sign-changing root, without assuming uniqueness."""
    start = gap(a, b, left, RATIO)
    if start*gap(a, b, right, RATIO) >= 0:
        raise ValueError('expected opposite signs')
    for _ in range(50):
        mid = (left+right)/2
        if start*gap(a, b, mid, RATIO) > 0:
            left = mid
        else:
            right = mid
    return (left+right)/2


def grid_maxima(a, b, grid=GRID):
    # A negative gap at the current highest threshold certifies a larger
    # threshold here. Only then does the sweep need another bisection.
    best_length, best_gap = None, -math.inf
    critical_length, critical = None, 0.
    for length in grid:
        equal = gap(a, b, length, 1.)
        if equal > best_gap:
            best_length, best_gap = length, equal
        if critical_length is None or gap(a, b, length, critical) < 0:
            critical_length, critical = length, crossover(a, b, length)
    return best_length, critical_length


def analyze(ds, counts_a, counts_b):
    a, b = population(ds, counts_a), population(ds, counts_b)
    tests = order_tests(ds, counts_a, counts_b)
    intervals = certify(ds, counts_a, counts_b)
    largest, strictest = grid_maxima(a, b)
    roots = [reversal(a, b, lo, hi) for lo, hi in ((.5, 1.), (1., 2.))]
    # Independent C38 direct 2,000-mode series. Test both sides of every
    # crossover as well as the magnitudes of the two reported gaps.
    for length in sorted(set(ch.q.LENGTHS) | {largest, strictest}):
        r = crossover(a, b, length)
        ref = 1/ch.direct(ds, counts_a, length)

        def direct(ratio):
            return 1/ch.direct(ds, counts_b, length*math.sqrt(ratio))-ref

        same, slower = (gap(a, b, length, k) for k in (1., RATIO))
        if max(abs(direct(1.)-same), abs(direct(RATIO)-slower)) > 2e-14:
            raise ArithmeticError('direct series gap mismatch')
        if not direct(r-1e-9) < 0 < direct(r+1e-9):
            raise ArithmeticError('unresolved critical ratio')
        yield dict(length_um=length, gap_equal=same, gap_ratio_095=slower, critical_ratio=r,
                   max_grid_gap=int(length==largest), max_grid_ratio=int(length==strictest),
                   reversal_1_um=roots[0], reversal_2_um=roots[1],
                   all_time_lower=float(LOW), all_time_upper=float(HIGH), intervals=intervals,
                   **{k:float(v) for k, v in tests.items()})


def encode(rows):
    rows = list(rows)
    buf = io.StringIO()
    writer = csv.writer(buf, lineterminator='\n')
    writer.writerow(rows[0])
    for row in rows:
        writer.writerow(format(v,'.11g') for v in row.values())
    return buf.getvalue().encode()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--workbook', required=True, type=Path)
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args()
    data = encode(analyze(*ch.source(args.workbook)))
    if args.write:
        OUTPUT.write_bytes(data)
    elif data != OUTPUT.read_bytes():
        raise SystemExit('C39 results changed')
    print('Checked C39 thresholds and signs on', len(GRID), 'grid lengths.')
