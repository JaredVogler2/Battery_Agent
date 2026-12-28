"""Offline reductions of measured current medians (mA) to conductance (mS).

No device interface. All intervals conditional on the supplied assumptions.
"""
from itertools import product
from math import isfinite


def tail_ratio(reference, conductance, volts):
    """Ratio of missing current after reading two to the observed rise."""
    a, b = reference
    if not (volts > 0 and b > a):
        raise ValueError('need positive voltage and a rising current pair')
    return (volts*conductance - b)/(b-a)


def estimate(pair, h, volts):
    a, b = pair
    if not (volts > 0 and isfinite(h)):
        raise ValueError('invalid voltage or coefficient')
    return (b+h*(b-a))/volts


def range_of(values):
    v = list(values)
    if not v or not all(map(isfinite, v)):
        raise ValueError('undefined range')
    return min(v), max(v)


def tails(pair_options, current_error, voltage_range, known_g):
    """Sharp h range over a finite set of timing offsets, then independent boxes."""
    def corners():
        for (a, b), (da, db), v, g in product(
                pair_options, product((-current_error, current_error), repeat=2), voltage_range, known_g):
            if b-a <= 2*current_error:
                raise ValueError('uncertain reference denominator')
            yield tail_ratio((a+da, b+db), g, v)
    return range_of(corners())


def box(pair_options, current_error, voltage_range, h_range):
    """Bound a reading with arbitrary signs of h, a, b and b-a."""
    return range_of(estimate((a+da, b+db), h, v) for (a, b), (da, db), v, h in product(
        pair_options, product((-current_error, current_error), repeat=2), voltage_range, h_range))


def common_meter(pair, reference, g, volts, gain, offset):
    """One gain multiplier and one offset shared across all four current reads."""
    a, b = pair
    x, y = reference
    if not (gain > 0 and y > x and volts > 0):
        raise ValueError('invalid comparison')
    mu = (b-a)/(y-x)
    return mu*g + (gain*(b-mu*y)+(1-mu)*offset)/volts


def minimax(rows):
    """Retrospective best h on all supplied labels. rows=(a_mA,b_mA,g_mS,V)."""
    lines = []
    for a, b, g, v in rows:
        for s in (-1, 1):
            lines.append((s*(b-a)/v, s*(b/v-g)))
    candidates = {0.0}
    for m, c in lines:
        for n, d in lines:
            if m != n:
                candidates.add((d-c)/(m-n))
    return min((max(m*h+c for m, c in lines), h) for h in candidates)


def decay_bound(a, b, c):
    """Exact three-read lower bound for a nonnegative mixture of exponential deficits."""
    y, z = b-a, c-b
    if not 0 < z < y:
        raise ValueError('need strictly increasing, concave, equally spaced reads')
    return c + z*z/(y-z)


def two_modes(a, b, c, plateau, q0):
    """Construct witnesses yielding any prescribed plateau above the bound.

    Returns (initial deficit, survival factor per interval) for each mode.
    """
    if not plateau > decay_bound(a, b, c):
        raise ValueError('need plateau strictly above bound')
    m0, m1, m2 = plateau-a, plateau-b, plateau-c
    q1 = (m2-q0*m1)/(m1-q0*m0)
    if not 0 < q0 < m1/m0 < q1 < 1:
        raise ValueError('choose q0 closer to zero')
    w1 = (m1-q0*m0)/(q1-q0)
    return [(m0-w1, q0), (w1, q1)]


def hidden_stock(delta, tol, seconds):
    """Minimum added exponential deficit stock (mAh) indistinguishable within tol.

    The proof in METHODS.md applies to a *nested*, positive mixture rival for
    the full interval [0, seconds], not to arbitrary differences of two cells.
    """
    from math import exp, log
    if not (delta > tol > 0 and seconds > 0):
        raise ValueError('need 0 < tolerance < hidden current and positive duration')
    ratio = (delta-tol)/(delta+tol)
    if ratio < exp(-1):
        raise ValueError('outside sharp single-mode regime')
    tau = -seconds/log(ratio)
    return tau, (delta+tol)*tau/3600
