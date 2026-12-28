"""Worst-case ambiguity under repeated use of one instrument with a hidden rate."""
import csv
from fractions import Fraction as Q
from io import StringIO

from horizon import T, K, CAP, SLOW, FAST


def limit(speed, cap, meter):
    """Sharp asymptotic diameter for a fully accessible target and no prior anchors."""
    cap, speed = Q(cap), Q(speed)
    s, f, d, e = map(Q, meter)
    if not (0 <= speed < s <= f and min(cap, d, e) >= 0):
        raise ValueError('Outside assumptions')
    B, H, D = speed/f, speed/s-speed/f, 2*e
    return min(cap, max(D, (H*cap + 2*speed*d + (1-B)*D)/(1+H)))


def indistinguishable(target, speed, cap, meter):
    """Two worlds (curve, rate, clock offset) and common report for every start."""
    cap, speed = Q(cap), Q(speed)
    s, f, d, e = map(Q, meter)
    B, H, D = speed/f, speed/s-speed/f, 2*e
    w = limit(speed, cap, meter)

    def clip(x):
        return min(max(Q(0), x), cap)

    if w <= D:
        return (lambda t: Q(0), s, d), (lambda t: w, f, -d), lambda h: w/2

    def high(t):
        return clip(cap + speed*(t-target))

    def low(t):
        return clip((cap + speed*(t-target-2*d) - (1-B)*D)/(1+H))

    def report(h):
        q = (cap + speed*(h-target-d))/(1-B)
        return (clip(q) + clip(q-D))/2

    return (low, s, d), (high, f, -d), report


def comparison(target, speed, cap, meter, lower, upper):
    """Analytical binary split. The two returned intervals are conservative."""
    s, _, d, e = map(Q, meter)
    w = limit(speed, cap, meter)
    if target < 2*d + cap/s or upper-lower < w:
        raise ValueError('Need an accessible target and width at least the limit')
    u = (lower+upper-w)/2
    return target - d - u/s, u+e, (lower, u+w), (u, upper)


def results():
    out = StringIO()
    writer = csv.writer(out, lineterminator='\n')
    writer.writerow(('drift_h', 'error_pp', 'diameter_floor_pp', 'n', 'binary_bound_pp'))
    for d, e in ((Q(0), Q(0)), (Q(1, 60), Q(1, 4))):
        w = limit(K, CAP, (SLOW, FAST, d, e))
        for n in (0, 1, 2, 6, 10, 20):
            writer.writerow((d, e, w, n, w+(CAP-w)/2**n))
    return out.getvalue()


if __name__ == '__main__':
    print(results(), end='')
