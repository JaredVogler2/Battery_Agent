"""Rational endpoint checks for the five-origin lower bound in README.md.

No load-current or timing grid. A clock unit is 120 minutes. Run from
this directory with python3 -B certificate.py. Standard library only.
"""
from fractions import Fraction as F
from functools import lru_cache
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'lower'))
from chain import (a, b, d, j, rho, D, A, B, K, H, G42, FULL, FIRST_MAX,
                   P0, P1, P2, check, structural, X, Y, E, gate, high,
                   first, gap, family, oracle)


BOTTOM = F('.535')
LIMIT = F(225, 120)
EXTRA = {3: F('.00625'), 4: F('.00975')}


def latest_delay(p, w, y):
    """First query p. Stop with charges w and w+D and targets w,y."""
    return min(p+j+rho-y+w+D, A*w+2*j+rho)


def early_low(n, c):
    """Smallest limiting early child low for p in the top range."""
    f, g = H[n-1], FULL[n-2]
    return f.at_X().inverse(high(g, H[n](c)))


@lru_cache(None)
def price(n, c, total=True):
    """First gap or full span on a branch with U > H_n(c)."""
    if n == 2:
        return E(c)
    v = early_low(n, c)
    one = E(c)+EXTRA[n]+first(n-1, v)-high(FULL[n-2], H[n](c))
    return one + price(n-1, v) if total else one


def endpoint(n, c):
    """All inequalities here are affine in c or on segments over c.

    Each check applies also at one-sided limits. The leads p and pair
    lows w run between affine boundaries, so both ends suffice.
    """
    f, g = H[n-1], FULL[n-2]
    u = H[n](c)
    p0, z, pmax = f.at_X()(c), high(g, u), FULL[n-1].at_X()(c)
    check(BOTTOM <= c < u <= b)
    check(first(n, c) < p0 < z < pmax < X(c, u))
    check(g.at_X().m > 0 and g.at_Y().m > 0 and f.at_X().m > 0)
    check(price(n, c, False) >= gap(n, 1, c) > 0)

    # Low lead. The late child still requires n-1 separate rounds.
    t = f.inverse(u)
    check(c < t and f.at_Y()(t) >= p0)
    late = E(c)+first(n-1, t)-p0
    check(late >= price(n, c, False))
    if n > 2:
        check(late+price(n-1, t) >= price(n, c))

    # Intermediate lead. A stronger commitment gate on [cp,U].
    cp = g.at_X().inverse(p0)
    check(c <= cp < g.inverse(u))
    check(z < X(cp, u))
    check(cp < p0-j+(1-A)*(u-D))
    check(E(cp) >= price(n, c, False))
    if n > 2:
        check(E(cp)+price(n-1, c) >= price(n, c))

    # High lead. Prohibit a second commitment by two incompatible pairs.
    # The same deadline is available for the n-1 round early child.
    for p in (z, pmax):
        top = g.at_X().inverse(p)
        v = f.at_X().inverse(p)
        check(c < v <= top and f(v) < u and g(top) < u)
        check(g.at_Y()(top) >= g.at_X()(c))
        if n > 2:
            check(g.at_Y()(top) > g.at_X()(c))
            wait = E(c)+EXTRA[n]
            check(E(v) > wait)
            one = wait+first(n-1, v)-p
            check(one >= price(n, c, False))
            check(one+price(n-1, v) >= price(n, c))
        else:
            # p=z is in the intermediate case. For p>z strict separation
            # follows by positive slope. The higher pair requires lead Y.
            check(g.at_Y()(top) > g.at_X()(c) or p == z)
        for w in (c, top):
            y = g(w)
            check(y-w >= d and y < u and X(w, y) <= p)
            # At the common stop s the old upper curve allows w+D.
            check(u-p+j+A*w > w+D)
            delay = latest_delay(p, w, y)
            check(delay >= E(c))
            if n > 2:
                check(delay >= wait)
            else:
                check(delay + g.at_Y()(top)-p >= E(c))


def structure():
    structural()
    check(FIRST_MAX+j+LIMIT < K and A*D <= 2*j)
    for n in (2, 3, 4):
        hi = H[n].inverse(b)
        check(a < BOTTOM < hi < b-d)
        for c in (BOTTOM, hi):
            endpoint(n, c)
        for full in (True, False):
            check(price(n, hi, full) > price(n, BOTTOM, full))


def three_rounds(x):
    """P0 <= x < P1. Separate the possible initial batch sizes."""
    v, w = G42.inverse(b), H[3].inverse(b)
    h, wait = H[3].at_X().inverse(x), gate(x, x)
    y = Y(w, FULL[1](w))
    eps = y-first(1, v)
    check(P0 <= x <= P1 and a < h < v < w < b-d)
    check(wait < E(v) and x <= Y(v, b) and H[3](h) < b)
    check(0 < eps < E(h)-wait and eps < E(v))
    check(H[3](v) < b and FULL[2](w) < b)
    check(y < first(1, w) and FULL[1].at_Y().m > 0)
    # Three or four fixed actions in the first window fail outright.
    for k in (3, 4):
        g = oracle(4-k, 1)
        check(g(g.advance(v, k)) < b)
    # Two fixed actions followed by two simultaneous ones fail for
    # lows just below v. Two followed by one fail just below w.
    for low, g in ((v, H[2]), (w, FULL[1])):
        check(g(g.advance(low, 2)) <= b)
    # With one early launch, one of the three remaining origins must
    # be too old to use after the first window on [v,b].
    check(gap(3, 2, h) > E(v)+y-Y(v, b))
    return wait+2*E(v)+y-x


def prices(k, x):
    if k == 0:
        return family(x, k)
    if k == 1:
        return {'top': three_rounds(x)}
    old = family(x, k)  # Includes all original gates with no extension.
    c = H[4].at_X().inverse(x)
    z = P2 if k == 2 else high(H[3], H[3](H[3].at_X().inverse(x)))
    h = H[3].at_X().inverse(min(x, z))
    check(BOTTOM < c < H[4].inverse(b) and BOTTOM < h < H[3].inverse(b))
    return {
        'wasted': old['wasted'],
        'early': gate(x, z)+z-x+price(4, c, False)+price(3, h),
        'delayed': E(h)+z-x+price(4, c)}


def rows():
    structure()
    points = (F(0), P0, P1, P2, FIRST_MAX)
    for k, (left, right) in enumerate(zip(points, points[1:])):
        l, r = prices(k, left), prices(k, right)
        for name in l:
            yield k, name, 120*l[name], 120*r[name]


def lower():
    return min([120*LIMIT]+[min(l, r) for _, _, l, r in rows()])


if __name__ == '__main__':
    for k, name, l, r in rows():
        print(k, f'{name:8s}', f'{float(l):.9f}', f'{float(r):.9f}')
    ans = lower()
    print('Origin span in minutes >=', ans, '~', float(ans))
