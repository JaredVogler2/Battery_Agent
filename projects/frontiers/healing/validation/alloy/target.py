"""Inverse design for the first cycle. All rates of utilization are assumptions."""
from dataclasses import dataclass
from fractions import Fraction as F
from alloy import INITIAL_POS, X0, MAH_MOL, SI, K, NAMED, RETAINED, li_fraction
from coupled import Y0, C_POS


@dataclass(frozen=True)
class Target:
    output: F = F(245)
    q_lo: F = F(170)
    q_hi: F = F(190)
    p_lo: F = NAMED
    p_hi: F = RETAINED
    alpha: F = F(".50")  # returnable stock share, per amount initially present
    usable: F = F(".75")  # usable share of geometric chemical room
    eta: F = F(".90")  # returnable share of charge entering the negative
    x: F = X0
    y: F = F(1)
    oxide: F = F(".95")
    delta: F = F(".0005")  # absolute tolerance on alloy fraction

    def __post_init__(self):
        if not (0 <= self.q_lo <= self.q_hi and self.q_hi > 0 and self.output >= 0
                and 0 < self.p_lo <= self.p_hi < 1 and 0 < self.oxide <= 1
                and 0 < self.alpha <= 1 and 0 < self.usable <= 1 and 0 <= self.eta <= 1
                and self.y >= Y0 and self.x > 0 and 0 <= self.delta < F(".5")):
            raise ValueError("Invalid target")

    def budgets(self):
        a = max(F(0), self.output - self.eta * self.q_lo) / (K * self.alpha * self.p_lo)
        b = self.q_hi * SI / (self.usable * self.x * MAH_MOL)
        return a, b, self.p_hi / li_fraction(self.x)

    def rejection(self):
        if self.q_hi > self.oxide * INITIAL_POS:
            return "positive_supply"
        if self.output > self.q_lo + self.oxide * (self.y - Y0) * C_POS:
            return "positive_return"
        if 2 * self.delta * self.budgets()[2] >= 1:
            return "occupancy"
        return ""

    def interval(self, ratio):
        if ratio <= 0:
            raise ValueError("Nonpositive loading")
        if self.rejection():
            return None
        a, b, beta = self.budgets()
        low = self.delta + a / ratio
        high = min(F(1), (1 - b / ratio) / beta) - self.delta
        return (low, high) if low <= high else None

    def smallest(self):
        """Minimum ratio, then smallest nominal fraction meeting all corners."""
        if self.rejection():
            return None
        a, b, beta = self.budgets()
        r = max(a / (1 - 2 * self.delta), (b + beta*a)/(1 - 2*beta*self.delta))
        return r, self.delta + a/r

    def margins(self, ratio, f):
        """Independent worst slack for four tests, all in mAh/g positive."""
        if not (ratio > 0 and self.delta <= f <= 1-self.delta):
            raise ValueError("Invalid loading or target mass fraction")
        room = ratio * self.usable * self.x * MAH_MOL / SI
        inward = room * (1 - self.p_hi * (f + self.delta) / li_fraction(self.x))
        release = self.alpha * K * ratio * self.p_lo * (f - self.delta)
        return (self.oxide * INITIAL_POS - self.q_hi,
                self.q_lo + self.oxide * (self.y - Y0) * C_POS - self.output,
                release + self.eta * self.q_lo - self.output,
                inward - self.q_hi)


@dataclass(frozen=True)
class Frontier:
    output: F
    left: F
    right: F
    q_high_left: F
    positive_bound: F


def frontier(t, r, extractable=F(1)):
    """Largest target if the incoming range can move but its width is fixed.

    Return all optimal nominal fractions and the largest upper charge at the
    leftmost one. Hitting the charge interval requires an independent test.
    """
    if not (r > 0 and 0 < extractable <= 1):
        raise ValueError("Invalid mass or extraction fraction")
    # A line (a, b) takes the value a + b*f.
    cap = t.oxide * INITIAL_POS * extractable
    extra = t.oxide * (t.y-Y0) * C_POS
    spread = t.q_hi - t.q_lo
    rate = r * t.usable * t.x * MAH_MOL / SI
    reserve = r * t.alpha * K * t.p_lo
    beta = t.p_hi / li_fraction(t.x)
    lo = t.delta
    hi = min(F(1), (1 - spread / rate) / beta) - t.delta
    if lo > hi or cap < spread:
        return None

    lines = []
    for limit, slope in [(cap, F(0)), (rate*(1-beta*t.delta), -rate*beta)]:
        low = limit - spread
        lines.extend(((low+extra, slope), (t.eta*low-reserve*t.delta, t.eta*slope+reserve)))

    def score(f):
        return min(i+j*f for i, j in lines)

    points = {lo, hi}
    for i, j in lines:
        for a, b in lines:
            if j != b:
                x = (a-i) / (j-b)
                if lo <= x <= hi:
                    points.add(x)
    best = max(map(score, points))
    opt = [u for u in points if score(u) == best]
    q = min(cap, rate*(1-beta*(min(opt)+t.delta)))
    return Frontier(best, min(opt), max(opt), q, cap+extra-spread)
