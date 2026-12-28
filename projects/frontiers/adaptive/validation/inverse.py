"""Exact recovery limits for constant-rate first-stop tests.

Time in hours, inventory in percentage points, slopes in points/hour.
Pass decimal strings or Fractions for exact arithmetic.
"""
from dataclasses import dataclass
from fractions import Fraction as R


def num(x):
    if type(x) not in (R, int, str):
        raise TypeError("Supply integers, rational numbers or decimal strings")
    return R(x)


class Incompatible(ValueError):
    """No common recovery curve satisfies the data and the specified model."""


@dataclass(frozen=True)
class Reading:
    h: R
    rate: R
    low: R
    high: R | None

    def __post_init__(self):
        for k in ("h", "rate", "low", "high"):
            if k != "high" or self.high is not None:
                object.__setattr__(self, k, num(getattr(self, k)))
        if (self.h < 0 or self.rate <= 0 or self.low < 0 or
                self.high is not None and self.high < self.low):
            raise ValueError("Bad time, rate or read interval")

    def demand(self, t):
        return self.rate * (t - self.h)

    def end(self):
        return self.h + self.low / self.rate

    def floor(self, t, speed):
        return self.low - min(speed, self.rate) * max(0, self.end() - t)

    def permits(self, t, y, speed):
        """Can an upper anchor F(t) <= y coexist with this trial's prefix?"""
        a = self.floor(t, speed)
        return y > a if t < self.end() and self.rate <= speed else y >= a


@dataclass(frozen=True)
class Interval:
    left: R
    right: R
    lc: bool = True
    rc: bool = True

    def __bool__(self):
        return self.left < self.right or (self.left == self.right and self.lc and self.rc)

    def intersect(self, m, b, strict):
        """Intersect with m*t+b >= 0 or > 0. Callers discard empty intervals."""
        if not m:
            return self if b > 0 or b == 0 and not strict else Interval(1, 0)
        x = -b / m
        if m > 0 and x >= self.left:
            return Interval(x, self.right, not strict and (x > self.left or self.lc), self.rc)
        if m < 0 and x <= self.right:
            return Interval(self.left, x, self.lc, not strict and (x < self.right or self.rc))
        return self

    def point(self):
        if not self:
            raise Incompatible("Empty stop interval")
        return (self.left + self.right) / 2

    def __str__(self):
        return f"{'[' if self.lc else '('}{self.left},{self.right}{']' if self.rc else ')'}"


def parts(row, data, speed, cap):
    """Allowed instants for a stop no later than the upper reading."""
    first, last = row.end(), row.h + min(cap, row.high) / row.rate
    cuts = sorted({first, last} | {v.end() for v in data if first < v.end() < last})
    for i, a in enumerate(cuts):
        if all(v.permits(a, row.demand(a), speed) for v in data):
            yield Interval(a, a)
        if i + 1 == len(cuts):
            break
        p = Interval(a, cuts[i + 1], False, False)
        for v in data:
            early = a < v.end()
            slope = min(speed, v.rate) if early else R(0)
            m = row.rate - slope
            b = slope * v.end() - row.rate * row.h - v.low
            p = p.intersect(m, b, early and v.rate <= speed)
            if not p:
                break
        if p:
            yield p


def at(t, y, s, speed):
    return y + speed * max(0, s - t)


@dataclass(frozen=True)
class Limit:
    low: R
    high: R
    closed_low: bool = True
    closed_high: bool = True

    @property
    def width(self):
        return self.high - self.low


class Family:
    def __init__(self, data, speed, cap=100):
        self.data = tuple(data)
        self.speed, self.cap = num(speed), num(cap)
        if self.speed < 0 or self.cap < 0:
            raise ValueError("Nonnegative speed and inventory cap required")
        if any(r.low > self.cap for r in self.data):
            raise Incompatible("Reading exceeds the inventory cap")
        self.stops = []
        for i, r in enumerate(self.data):
            if r.high is None:
                continue
            feasible = tuple(parts(r, self.data, self.speed, self.cap))
            if not feasible:
                raise Incompatible(f"No stop for row {i + 1} compatible with the successful prefixes")
            self.stops.append((r, feasible))

    def limits(self, t):
        t = num(t)
        if t < 0:
            raise ValueError("Negative time")
        L = self.speed
        low = max([R(0)] + [v.floor(t, L) for v in self.data])
        lc = all(v.permits(t, low, L) for v in self.data)
        high, rc = self.cap, True
        for r, pieces in self.stops:
            choices = []
            for p in pieces:
                # Maximum of a convex piecewise-linear function lies at
                # an endpoint. Include midpoint to detect a flat open piece.
                for x, ok in ((p.left, p.lc), (p.right, p.rc), (p.point(), True)):
                    choices.append((at(x, r.demand(x), t, L), ok))
            top, attained = max(choices)
            if top < high:
                high, rc = top, attained
            elif top == high:
                rc &= attained
        if low > high or low == high and not (lc and rc):
            raise ArithmeticError("Inconsistent bounds")
        return Limit(low, high, lc, rc)

    def witness(self, t, y):
        """Return a realizing curve as (time, ordinate) upper anchors."""
        t, y = num(t), num(y)
        lim = self.limits(t)
        if not (lim.low <= y <= lim.high):
            raise Incompatible("Outside achievable range")
        if (y == lim.low and not lim.closed_low) or (y == lim.high and not lim.closed_high):
            raise Incompatible("Excluded endpoint")
        anchors = [(t, y)]
        for row, pieces in self.stops:
            # y <= demand(s)+L*max(t-s,0) holds if either linear inequality holds.
            for p in pieces:
                left = p.intersect(row.rate - self.speed,
                                   -row.rate * row.h + self.speed * t - y, False)
                right = p.intersect(row.rate, -row.rate * row.h - y, False)
                if left or right:
                    s = (left or right).point()
                    anchors.append((s, row.demand(s)))
                    break
            else:
                raise ArithmeticError("Missing stop anchor")
        return tuple(anchors)

    def value(self, anchors, t):
        return min([self.cap] + [at(x, y, num(t), self.speed) for x, y in anchors])

    def simulate(self, anchors, row):
        """First hit against the cap and every rising upper cone, independently."""
        candidate = self.cap
        for s, y in anchors:
            t = row.h + y / row.rate
            if t <= s:
                candidate = min(candidate, y)
            elif row.rate > self.speed:
                crossing = (row.rate * row.h + y - self.speed * s) / (row.rate - self.speed)
                candidate = min(candidate, row.demand(crossing))
        return candidate
