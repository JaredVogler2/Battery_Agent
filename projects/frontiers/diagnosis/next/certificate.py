"""F06. Exact checks on ambiguity from imperfectly reversed relaxation.

Only the standard library and the repository's C96 rational exp bounds
are needed for replay. Each numerical input in witnesses.json is a proposal.
"""
from fractions import Fraction as Q
from pathlib import Path
import argparse
import csv
import io
import json
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2]/'charging'/'scripts'))
from rest_certificate import enclose, stationary

RAD = Q('1e-23')
ERRORS = ('.2', '.1', '.05', '.04', '.025', '.01', '.005', '.001')


def norm(v):
    return sum(map(abs, v))


def points(a, b, roots):
    return [(a, a), *roots, (b, b)]


def residual_range(weights, rates, roots):
    """Enclose the range of t + sum(w exp(-kt)) on 0 <= t <= 1."""
    terms = list(zip(weights, [-k for k in rates], strict=True))
    deriv = [(Q(1), Q(0))] + [(-w*k, -k) for w, k in zip(weights, rates)]
    # A nonzero sum of n+1 distinct real exponentials has at most n zeros.
    # Bracket n sign changes. Endpoints and those boxes cover every extremum.
    if (any(k <= 0 for k in rates) or len(set(rates)) != len(rates)
            or len(roots) != len(rates)):
        raise ValueError('invalid rates or brackets')
    boxes = []
    for r in roots:
        a, b = r-RAD, r+RAD
        if a <= 0 or b >= 1 or (boxes and boxes[-1][1] >= a):
            raise ValueError('overlapping brackets')
        left = enclose(deriv, a, a)
        right = enclose(deriv, b, b)
        if not (left[0] > 0 > right[1] or left[1] < 0 < right[0]):
            raise ValueError('missing time extremum')
        boxes.append((a, b))
    values = []
    for a, b in points(Q(0), Q(1), boxes):
        l, u = enclose(terms, a, b)
        values.append((a+l, b+u))
    return max(u for l, u in values) - min(l for l, u in values)


def contrast(times, coeff, roots, error):
    """Lower bound valid for *all* rates, including arbitrary mixtures."""
    if times[-1] != 1 or times[0] < 0 or times != sorted(set(times)) or norm(coeff) == 0:
        raise ValueError('invalid observation times or weights')
    if sum(coeff):
        raise ValueError('a contrast must annihilate constants')
    terms = list(zip(coeff, [-x for x in times], strict=True))
    boxes = stationary(terms, roots, RAD)
    # g(0)=0. At infinity only a possible reading exactly at zero survives.
    G = abs(coeff[0]) if times[0] == 0 else Q(0)
    for a, b in boxes:
        G = max(G, *(abs(v) for v in enclose(terms, a, b)))
    signal = sum(x*y for x, y in zip(times, coeff))
    return (signal-2*error*norm(coeff))/G


def certify(raw, error):
    """Enclose the least spectral mismatch that can hide a unit drift."""
    t, rates, weights, coeff = [list(map(Q, row)) for row in raw]
    coeff[0] -= sum(coeff)  # retain exact offset invariance after rounding
    lo = contrast(t, coeff, rates, error)
    bound = residual_range(weights, rates, [v for v in t if 0 < v < 1])
    # Mix with t+exp(-Kt)/K, whose range is at most K/2, to absorb rounding.
    K = 4*error
    mix = (bound-K)/(bound-K/2) if bound > K else Q(0)
    hi = (1-mix)*norm(weights)+mix/K
    if not (0 <= mix < 1 and (1-mix)*bound+mix*K/2 <= K):
        raise ArithmeticError('ambiguous pair fails voltage tolerance')
    if not 0 < lo <= hi < lo+Q('1e-16') or hi >= 200:
        raise ArithmeticError('inconclusive continuous certificate')
    return lo, hi, mix, t


def two_times(error):
    """Numerically evaluate the optimal two-time and endpoint-only thresholds."""
    from math import exp, log
    # k(a) = -log(a)/(1-a). Increasing a strictly decreases k.
    left, right = 0., 1.-4*float(error)
    for _ in range(90):
        a = (left+right)/2
        k = -log(a)/(1-a)
        if (1-a)*(1-1/k) > 4*float(error):
            left = a
        else:
            right = a
    return a, exp(k*a)/k


def out(x, upper=False, places=10):
    scale = 10**places
    n = -((-x*scale)//1) if upper else (x*scale)//1
    return f'{n//scale}.{n%scale:0{places}d}'


def table():
    proposals = json.loads((HERE/'witnesses.json').read_text())
    stream = io.StringIO()
    writer = csv.writer(stream, lineterminator='\n')
    writer.writerow(['error_mV','endpoints_infimum_mV','two_times_best_start_fraction',
                     'two_times_infimum_mV','continuous_lower_mV','continuous_upper_mV',
                     'observations_per_trace','time_fractions_display_only'])
    for word in ERRORS:
        e = Q(word)
        lo, hi, _, times = certify(proposals[word], e)
        a, b = two_times(e)
        writer.writerow([float(e),float(1-4*e),f'{a:.9f}',f'{b:.9f}',out(lo),out(hi, True),
                         len(times),' '.join(f'{float(x):.9f}' for x in times)])
    return stream.getvalue()


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write', action='store_true')
    result = table()
    path = HERE/'thresholds.csv'
    if parser.parse_args().write:
        path.write_text(result)
    elif path.read_text() != result:
        raise ValueError('stale threshold table')
    print(result, end='')
