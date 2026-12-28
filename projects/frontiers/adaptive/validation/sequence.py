"""Exact sequential design for unobserved rate, clock and charge errors.

See sequence.md. These are destructive readouts on fresh samples.
No connection to any cell or instrument.
"""
from dataclasses import dataclass
from fractions import Fraction as R
from functools import lru_cache
from itertools import product
from retime import Band, Meter, Trial, best_trial
from inverse import num


def clip(poly, p, s, c):
    """Clip a convex polygon in (lower target, desired width) by p*z+s*w+c>=0."""
    if not poly:
        return []
    x0, y0 = poly[-1]
    old = p * x0 + s * y0 + c
    out = []
    for x, y in poly:
        new = p * x + s * y + c
        if new * old < 0:
            out.append(((x * old - x0 * new) / (old - new), (y * old - y0 * new) / (old - new)))
        if new >= 0:
            out.append((x, y))
        x0, y0, old = x, y, new
    return out


def line_hull(raw, H, j, B, D):
    """Pre-filter the lower envelope. Full polygon clipping follows."""
    if not H:
        return raw
    origin = (B * D - 2 * j) / H
    active = []
    for p, s, c in sorted(raw, key=lambda item: (-item[0], item[1])):
        if c != (1 - p) * origin + (1 - s) * D:
            raise ArithmeticError("Broken common-intersection invariant")
        if active and active[-1][1][0] == p:
            continue
        start = None
        while active:
            before, (r, v, _) = active[-1]
            start = (s - v) / (r - p)
            if before is None or start > before:
                break
            active.pop()
        active.append((start, (p, s, c)))
    return sorted(line for _, line in active)


def prune(raw, cap, H, j, B, D, stamped):
    """Keep any affine piece that could be minimal on a relevant subproblem."""
    domain = [(R(0), R(0)), (cap, R(0)), (R(0), cap)]
    domain = clip(domain, 0, 1, -D)
    if stamped:
        A = B + H
        domain = clip(domain, -H, 2 - A, -2 * j - (2 - A - B) * D)
    else:
        domain = clip(domain, -H, 1, -2 * j - (1 - B) * D)
    for term in raw:
        p, s, c = term
        poly = clip(domain, -p, -s, cap - c)
        for a, b, g in raw:
            if not poly:
                break
            if (a, b, g) != term:
                poly = clip(poly, a - p, b - s, g - c)
        # Equality-only contacts add no constraint by continuity. Leaving
        # all ties at (0,0) can create thousands of superfluous forms.
        if len(poly) >= 3 and sum(x * y1 - x1 * y for (x, y), (x1, y1)
                                  in zip(poly, poly[1:] + poly[:1])) != 0:
            yield term


@dataclass(frozen=True)
class Sequence:
    speed: R
    cap: R
    meter: Meter
    stamped: bool = False

    def __post_init__(self):
        object.__setattr__(self, "speed", num(self.speed))
        object.__setattr__(self, "cap", num(self.cap))
        Band(self.speed, self.cap).check(self.meter)
        if self.stamped and self.meter.error > self.meter.fast * self.meter.drift:
            raise ValueError("Exact end clock may resolve charge error. Outside the stamped theorem.")
        if not self.speed:
            raise ValueError("Sequence needs positive recovery speed. Use retime.py for a constant.")

    @property
    def params(self):
        m = self.meter
        A, B = self.speed / m.slow, self.speed / m.fast
        return A, B, A - B, self.speed * m.drift, 2 * m.error

    def floor(self, b):
        """Irreducible diameter before clipping at the prior width."""
        A, B, H, j, D = self.params
        if self.stamped:
            return max(D, (H * num(b) + 2 * j + (2 - A - B) * D) / (2 - B))
        return max(D, (H * num(b) + 2 * j + (1 - B) * D) / (1 + H))

    def xpieces(self, forms):
        A, B, H, j, D = self.params
        for p, s, c in forms:
            if p > 1 - B:
                yield p - 1 + B, s, c - j - (1 - B) * D

    def ypieces(self, forms):
        A, B, H, j, D = self.params
        for p, s, c in forms:
            yield 1 / p - 1 + A, -s / p, -c / p + (1 - A) * D + j
            if H and not self.stamped:
                yield (((1 - B) / p - (1 - A)) / H,
                       -(1 - B) * s / p / H,
                       (-(1 - B) * c / p + (2 - A - B) * j + (1 - A) * (1 - B) * D) / H)

    @lru_cache(maxsize=512)
    def forms(self, n):
        if type(n) is not int or n < 0:
            raise ValueError("Need a nonnegative integer horizon")
        if not n:
            return ((R(1), R(1), R(0)),)
        A, B, H, j, D = self.params
        prev = self.forms(n - 1)
        raw = sorted({(p / a, (s - b) / a, (c - g) / a)
                      for (p, s, c), (a, b, g) in product(self.xpieces(prev), self.ypieces(prev))})
        hull = line_hull(raw, H, j, B, D)
        return tuple(prune(hull, self.cap, H, j, B, D, self.stamped))

    def value(self, a, b, n):
        a, b = num(a), num(b)
        if not 0 <= a <= b <= self.cap:
            raise ValueError("Bad interval")
        pieces = self.forms(n)
        return min(b - a, max([self.floor(b)] + [(b - p * a - c) / s for p, s, c in pieces]))

    def trial(self, band, t, n):
        t = num(t)
        m = self.meter
        if band.speed != self.speed or band.cap != self.cap:
            raise ValueError("Different inventory model")
        if t < 2 * m.drift + self.cap / m.slow:
            raise ValueError("Target too early for the full-access theorem")
        if type(n) is not int or n <= 0:
            raise ValueError("At least one test required")
        lim = band.limits(t)
        a, b = lim.low, lim.high
        goal = self.value(a, b, n)
        # Surplus trials can be skipped. Use the shortest optimal policy.
        while n and self.value(a, b, n - 1) <= goal:
            n -= 1
        if not n:
            return best_trial(band, t, m)
        forms = self.forms(n - 1)
        x = max(u * b + v * goal + g for u, v, g in self.ypieces(forms))
        # Within a flat optimum prefer the closest point to the one-step
        # balance of the early and late ambiguity intervals.
        A, B, H, j, D = self.params
        edge = max((b - v * goal - g) / u for u, v, g in forms)
        upper = min(a0 - (1 - B) * z - j - (1 - B) * D for z, a0 in (
            (a, min(p * a + s * goal + c for p, s, c in forms)), (edge, b)))
        upper = min(upper, self.speed * (t - m.drift))
        if x > upper:
            raise ArithmeticError("Empty schedule at the claimed optimum")
        nominal = (A * b + B * a - H * D) / 2
        x = min(upper, max(x, nominal))
        return Trial(t - x / self.speed, m)
