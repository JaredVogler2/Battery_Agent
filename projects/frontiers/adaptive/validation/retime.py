"""Exact offline experimental design for a fast destructive readout.

All quantities are rational. The set membership model, clock convention,
error budgets and limitations are described in design.md. No hardware I/O.
"""
from dataclasses import dataclass
from fractions import Fraction as R
from itertools import combinations
from inverse import Incompatible, Limit, at, num


def plus(x):
    return max(R(0), x)


def validate(obj, *keys):
    for key in keys:
        object.__setattr__(obj, key, num(getattr(obj, key)))
        if getattr(obj, key) < 0:
            raise ValueError(f"Negative {key}")


@dataclass(frozen=True)
class Meter:
    """Unknown actual rate in [slow,fast], independent clock and meter error."""
    slow: R
    fast: R
    drift: R = 0
    error: R = 0

    def __post_init__(self):
        validate(self, "slow", "fast", "drift", "error")
        if not 0 < self.slow <= self.fast:
            raise ValueError("Inverted rate band or zero demand")

    @classmethod
    def fixed(cls, rate, drift=0, error=0):
        return cls(rate, rate, drift, error)


@dataclass(frozen=True)
class Trial:
    start: R
    meter: Meter

    def __post_init__(self):
        validate(self, "start")
        if self.start < self.meter.drift:
            raise ValueError("A permissible time precedes the experiment")


@dataclass(frozen=True)
class Band:
    """All nondecreasing curves of slope <= speed obeying the point anchors."""
    speed: R
    cap: R = 100
    floors: tuple = ()
    roofs: tuple = ()

    def __post_init__(self):
        validate(self, "speed", "cap")
        for key in ("floors", "roofs"):
            rows = tuple((num(s), num(y)) for s, y in getattr(self, key))
            if any(s < 0 or not 0 <= y <= self.cap for s, y in rows):
                raise ValueError("Bad anchor")
            object.__setattr__(self, key, rows)
        for s, y in self.floors:
            for u, z in self.roofs:
                if y > at(u, z, s, self.speed):
                    raise Incompatible(f"F({s}) >= {y} conflicts with F({u}) <= {z}")

    def limits(self, t):
        t = num(t)
        if t < 0:
            raise ValueError("Negative target")
        lo = max([R(0)] + [y - self.speed * plus(s - t) for s, y in self.floors])
        hi = min([self.cap] + [at(s, y, t, self.speed) for s, y in self.roofs])
        return Limit(lo, hi)

    def exact(self, t, y):
        extra = ((t, y),)
        return Band(self.speed, self.cap, self.floors + extra, self.roofs + extra)

    def check(self, meter):
        if meter.slow <= self.speed:
            raise ValueError("Demand must exceed the slope limit throughout")

    def observe(self, trial, report):
        """Condition on a report. Reject impossible metadata or observations."""
        m, h, z = trial.meter, trial.start, num(report)
        self.check(m)
        l, u = max(R(0), z - m.error), min(self.cap, z + m.error)
        if l > u:
            raise Incompatible("Observation outside meter range")
        lt = h + m.drift + l / m.slow
        ut = h - m.drift + u / m.fast
        return Band(self.speed, self.cap, self.floors + ((lt, l),), self.roofs + ((ut, u),))

    def stops(self, trial):
        """Smallest and largest true stops given the prior and instrument."""
        m, h, L = trial.meter, trial.start, self.speed
        self.check(m)
        a, b = h - m.drift, h + m.drift
        lo = max([R(0)] + [y - L * plus(s - a - y / m.fast) / (1 - L / m.fast)
                           for s, y in self.floors])
        hi = min([self.cap] + [y + L * plus(b + y / m.slow - s) / (1 - L / m.slow)
                               for s, y in self.roofs])
        return Limit(lo, hi)


@dataclass(frozen=True)
class Challenge:
    """Two target values consistent with one adversarial report."""
    low: R
    high: R
    report: R

    @property
    def width(self):
        return self.high - self.low


def extremes(band, t, trial):
    """Attain the worst remaining width. See design.md for the proof."""
    m, s, L = trial.meter, num(t) - trial.start, band.speed
    band.check(m)
    prior = band.limits(t)
    a, b = prior.low, prior.high
    A, B, D = L / m.slow, L / m.fast, 2 * m.error
    # g(q) = q - (Aq-L(s-delta))_+, k(q) = q + (L(s+delta)-Bq)_+.
    low_edge = a + plus(A * a - L * (s - m.drift)) / (1 - A)
    high_edge = b - plus(L * (s + m.drift) - B * b) / (1 - B)
    v, u = low_edge + D, high_edge - D
    high = min(b, v + plus(L * (s + m.drift) - B * v))
    low = max(a, u - plus(A * u - L * (s - m.drift)))
    lo, hi = (a, high) if high - a >= b - low else (low, b)
    x = band.exact(t, lo).stops(trial).high
    y = band.exact(t, hi).stops(trial).low
    if y - x > D:
        raise ArithmeticError("No common report")
    # Intersecting stop intervals can use y on both. Otherwise center the gap.
    return Challenge(lo, hi, y if x >= y else (x + y) / 2)


def lines(band, t, meter):
    """Affine pieces m*s+b for the unclipped worst width as a function of T-start."""
    band.check(meter)
    lim = band.limits(t)
    a, b, L = lim.low, lim.high, band.speed
    A, B = L / meter.slow, L / meter.fast
    D, j = meter.error * 2, meter.drift * L
    # k(g^-1(a)+D) - a. Expand the two increasing maxima.
    for m, v in ((R(0), a + D), (-L / (1 - A), (a + j) / (1 - A) + D)):
        yield m, v - a
        yield (1 - B) * m + L, (1 - B) * v + j - a
    # b - g(k^-1(b)-D). Expand the two increasing minima.
    for m, v in ((R(0), b - D), (-L / (1 - B), (b - j) / (1 - B) - D)):
        yield -m, b - v
        yield -(1 - A) * m - L, b - (1 - A) * v + j


def best_trial(band, t, meter):
    """Minimax nominal start, including rate uncertainty and the start constraint."""
    t = num(t)
    lim = band.limits(t)
    band.check(meter)
    limit = t - meter.drift
    center = min(limit, (lim.low + lim.high) / (meter.slow + meter.fast))
    if meter.slow == meter.fast:
        return Trial(t - center, meter)
    pieces = set(lines(band, t, meter))
    choices = {center, limit}
    for (m, v), (n, w) in combinations(pieces, 2):
        if m != n:
            x = (w - v) / (m - n)
            if x <= limit:
                choices.add(x)

    def cost(x):
        return min(lim.width, max(m * x + v for m, v in pieces)), abs(x - center), x

    return Trial(t - min(choices, key=cost), meter)


def width_at(band, t, trial):
    """Closed form with a known delivery rate."""
    m = trial.meter
    band.check(m)
    if m.slow != m.fast:
        raise ValueError("Use extremes() with uncertain demand")
    r, D, d = m.slow, 2 * m.error, m.drift * m.slow
    lim = band.limits(t)
    p = r * (num(t) - trial.start)
    Rmax = max(p - lim.low, lim.high - p)
    return min(lim.width, D + band.speed / r * max(0, Rmax + d - D, 2 * d - D))


def choose_rate(band, t, window):
    """Selectable, exactly known rate. Full midpoint access may be time constrained."""
    t = num(t)
    band.check(window)
    lo, hi = window.slow, window.fast
    delta, D = window.drift, 2 * window.error
    lim = band.limits(t)
    # Affine in inverse rate. Include the early-start term.
    pieces = {(R(0), R(0)), (lim.width / 2 - D, delta),
              (-D, 2 * delta), (lim.high - D, 2 * delta - t)}
    choices = {lo, hi}
    for (m, v), (n, w) in combinations(pieces, 2):
        if v != w:
            r = (n - m) / (v - w)
            if lo <= r <= hi:
                choices.add(r)
    trials = (best_trial(band, t, Meter.fixed(r, delta, window.error)) for r in choices)
    return min(trials, key=lambda x: (width_at(band, t, x), -x.meter.slow))
