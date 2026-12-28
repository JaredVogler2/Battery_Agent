"""Allow a monotone bounded rate penalty, separately from time recovery.

A point (t,r,y) records accessible charge y for current r at time t.
Each trial's rate must be known. Extrapolating rates requires
a valid slope bound over the full range of times and rates.
"""
from dataclasses import dataclass
from fractions import Fraction as R

from inverse import Incompatible, num
from retime import Band, Challenge, Trial, plus, validate


@dataclass(frozen=True)
class Surface:
    speed: R
    penalty: R
    cap: R = 100
    floors: tuple = ()
    roofs: tuple = ()

    def __post_init__(self):
        validate(self, "speed", "penalty", "cap")
        for key in ("floors", "roofs"):
            rows = tuple((num(t), num(r), num(y)) for t, r, y in getattr(self, key))
            if any(t < 0 or r <= 0 or not 0 <= y <= self.cap for t, r, y in rows):
                raise ValueError("Bad time, rate or anchor")
            object.__setattr__(self, key, rows)
        for t, r, y in self.floors:
            for s, k, z in self.roofs:
                if y > z + self.speed * plus(t - s) + self.penalty * plus(k - r):
                    raise Incompatible(f"F({t},{r}) >= {y} conflicts with F({s},{k}) <= {z}")

    def section(self, rate):
        r = num(rate)
        if r <= 0:
            raise ValueError("Nonpositive target rate")
        return Band(self.speed, self.cap,
                    tuple((t, plus(y - self.penalty * plus(r - k))) for t, k, y in self.floors),
                    tuple((t, min(self.cap, y + self.penalty * plus(k - r))) for t, k, y in self.roofs))

    def limits(self, t, rate):
        return self.section(rate).limits(t)

    def exact(self, t, rate, y):
        extra = ((t, rate, y),)
        return Surface(self.speed, self.penalty, self.cap, self.floors + extra, self.roofs + extra)

    def check(self, meter):
        if meter.slow != meter.fast or meter.slow <= self.speed:
            raise ValueError("The rate must be known and must exceed the recovery speed")
        return meter.slow

    def observe(self, trial, report):
        m, h, z = trial.meter, trial.start, num(report)
        r = self.check(m)
        l, u = max(R(0), z - m.error), min(self.cap, z + m.error)
        if l > u:
            raise Incompatible("Observation outside meter range")
        x = (h + m.drift + l / r, r, l)
        y = (h - m.drift + u / r, r, u)
        return Surface(self.speed, self.penalty, self.cap, self.floors + (x,), self.roofs + (y,))

    def effective(self, t, rate, meter):
        """Target endpoints shifted into the trial rate's scale. Can overlap."""
        r, rate = self.check(meter), num(rate)
        prior = self.limits(t, rate)
        a = prior.low + self.penalty * plus(rate - r)
        b = prior.high - self.penalty * plus(r - rate)
        return prior, a, b

    def width(self, t, rate, trial):
        m = trial.meter
        prior, a, b = self.effective(t, rate, m)
        r, D, d = m.slow, 2 * m.error, m.slow * m.drift
        p = r * (num(t) - trial.start)
        extra = self.penalty * abs(r - num(rate))
        return min(prior.width, D + extra + self.speed / r * max(
            0, max(p - a, b - p) + d - D, 2 * d - D))

    def challenge(self, t, rate, trial):
        m = trial.meter
        prior, a, b = self.effective(t, rate, m)
        r, L = m.slow, self.speed
        s, c, D = num(t) - trial.start, L / r, 2 * m.error
        v = a + plus(c * a - L * (s - m.drift)) / (1 - c) + D
        u = b - plus(L * (s + m.drift) - c * b) / (1 - c) - D
        high = min(prior.high, v + plus(L * (s + m.drift) - c * v) + (prior.high - b))
        low = max(prior.low, u - plus(c * u - L * (s - m.drift)) - (a - prior.low))
        a1, b1 = prior.low, prior.high
        lo, hi = (a1, high) if high - a1 >= b1 - low else (low, b1)
        x = self.exact(t, rate, lo).section(r).stops(trial).high
        y = self.exact(t, rate, hi).section(r).stops(trial).low
        if y - x > D:
            raise ArithmeticError("Gap too wide")
        return Challenge(lo, hi, y if x >= y else (x + y) / 2)

    def select(self, t, rate, meters):
        """Minimax start and rate from a finite instrument list."""
        t = num(t)
        choices = []
        for m in meters:
            _, a, b = self.effective(t, rate, m)
            h = max(m.drift, t - (a + b) / (2 * m.slow))
            trial = Trial(h, m)
            choices.append((self.width(t, rate, trial), abs(num(rate) - m.slow), -m.slow, h, trial))
        if not choices:
            raise ValueError("No permissible rate")
        return min(choices, key=lambda x: x[:-1])[-1]
