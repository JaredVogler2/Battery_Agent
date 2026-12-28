"""Exact finite certificate for a conditional history-transfer problem.

Run as a script to check separation and confusion bounds using rational
arithmetic on the published-curve reductions. No LP package needed.
"""
from fractions import Fraction as F
import json
from pathlib import Path

BASE = Path(__file__).resolve().parent
S = json.loads((BASE/'sazhin.json').read_text(), parse_float=F)['fig6_mA']
K = ('555', '990', '3227', 'open')
TIME = range(240, 601)
D = F(4190, 3227)
R = {k: {t: y-(F(4190, int(k)) if k != 'open' else 0)
         for t, y in zip(TIME, S[k]['sliding_240_to_600'])} for k in K}
if not all(len(R[k]) == len(TIME) for k in K):
    raise ValueError('missing medians')


def evaluate(w, keys=K):
    """For weights summing to one, return error radius, offset and nuisance width."""
    if sum(w.values()) != 1:
        raise ValueError('contrast must preserve constant current')
    values = [sum(c*R[k][t] for t, c in w.items()) for k in keys]
    width = max(values)-min(values)
    return (D-width)/(2*sum(map(abs, w.values()))), (max(values)+min(values))/2, width


def solve(a, b, c, d, e, f):
    """Solve ax+by=c and dx+ey=f."""
    return (c*e-f*b)/(a*e-b*d), (a*f-d*c)/(a*e-b*d)


def certificate():
    """Derive and verify both sides for the retrospectively identified active set."""
    i, j, k = 240, 588, 600
    m = {t: R['open'][t]-R['990'][t] for t in TIME}
    n = {t: R['3227'][t]-R['555'][t] for t in TIME}
    y = {t: D+R['990'][t]-R['3227'][t] for t in TIME}
    # Equalize each active pair of projected histories.
    p, q = solve(m[i]-m[k], m[j]-m[k], -m[k], n[i]-n[k], n[j]-n[k], -n[k])
    weights = {i: p, j: q, k: 1-p-q}
    lower, _, _ = evaluate(weights)
    # Construct two histories whose weak-vs-blank difference is equal and
    # opposite at i and j, and at i and k. Verify every other time separately.
    a, b = solve(m[i]+m[j], n[i]+n[j], -y[i]-y[j], m[i]+m[k], n[i]+n[k], -y[i]-y[k])
    if not (0 <= a <= 1 and 0 <= b <= 1):
        raise ValueError('invalid mixing fractions')
    delta = {t: y[t]+a*m[t]+b*n[t] for t in TIME}
    upper = max(map(abs, delta.values()))/2
    if upper != lower or upper <= 0:
        raise ValueError('matching exact bounds failed')
    return weights, a, b, delta, upper


def strongest_single(keys):
    return max((evaluate({t: F(1)}, keys)[0], t) for t in TIME)


def hull():
    w, a, b, diff, optimum = certificate()
    for label, keys, weights in [
            ('one', K, {strongest_single(K)[1]: F(1)}),
            ('one_loaded_histories', K[:-1], {strongest_single(K[:-1])[1]: F(1)}),
            ('all_exact', K, w),
            ('third', K, {240: F(-1, 3), 600: F(4, 3)}),
            ('half', K, {300: F(-1, 2), 600: F(3, 2)})]:
        radius, center, width = evaluate(weights, keys)
        yield dict(contrast=label, seconds=' '.join(map(str, weights)),
                   weights=' '.join(f'{float(x):.10f}' for x in weights.values()),
                   width_mA=float(width), center_mA=float(center), signed_radius_mA=float(radius),
                   open_mix_if_weak=float(a) if weights == w else '',
                   mix555_if_blank=float(b) if weights == w else '')


if __name__ == '__main__':
    solution, frac1, frac0, d, radius = certificate()
    print('Rational certificate passed for', len(d), 'window ends')
    print('Error radius (mA)', radius, float(radius))
    print('Active seconds and weights', solution)
    print('Open fraction under load and 555 fraction under blank', frac1, frac0)
