"""F20. Exact grid restrictions for one silent cohort. Offline arithmetic.

Compute charges in Ah, times in h, advertised start spacing in s.
All numbers inside Window are rational. The derivations are in README.md.
"""
from dataclasses import dataclass
from fractions import Fraction as R
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "variation"))
from planner import Game, Meter
import lithium


@dataclass(frozen=True)
class Window:
    g: Game
    a: R                       # Trimmed lower endpoint
    b: R                       # Trimmed upper endpoint
    d: R                       # Goal before adding twice the specimen error

    def __post_init__(self):
        for key in ("a", "b", "d"):
            object.__setattr__(self, key, R(getattr(self, key)))
        if self.g.eta != 0 or not (0 <= self.a < self.b <= self.g.cap):
            raise ValueError("Need exact stop time and a nondegenerate interval")
        if not self.D <= self.d < self.b - self.a:
            raise ValueError("Use the common-meter or trivial case separately")

    @property
    def A(self):
        return self.g.L / self.g.meter.slow

    @property
    def B(self):
        return self.g.L / self.g.meter.fast

    @property
    def D(self):
        return 2 * self.g.meter.error

    @property
    def j(self):
        return self.g.L * self.g.meter.drift

    def base(self, lag=0):
        """Lowest shared constant for the latest, slow path."""
        if lag < 0:
            raise ValueError("Need nonnegative latency")
        return max(self.a, (1-self.A)*self.b + self.d - self.g.L*lag
                   - 2*self.j - (2-self.A)*self.D)

    def X(self, v):
        return self.B*v + self.d - self.j - (1-self.B)*self.D

    def Y(self, v):
        return self.A*v - (1-self.A)*(self.d-self.D) + self.j

    def lead(self, h):
        return self.g.L * (self.g.target - h)

    def age(self, x):
        return self.g.target - x / self.g.L

    def gap(self, seconds):
        if seconds <= 0:
            raise ValueError("Grid spacing must be positive")
        return self.g.L * R(seconds) / 3600

    def floor(self, seconds, phase=0):
        """Sharp inner diameter with arbitrary test budget and phase in seconds.

        Return width, adjacent smaller lead, and an inner low target that
        admits matching reports at all grid points.
        """
        A, B, D, j, a, b = self.A, self.B, self.D, self.j, self.a, self.b
        gap = self.gap(seconds)
        t = A+B-A*B
        p = gap-B*a+j+(1-B)*D
        q = A*b+j+(1-A)*D
        r = (A*gap+(A+B)*j+(A+B-2*A*B)*D)/t
        slope = (A-B)/t
        z = max((q-p)/2, (q-r)/(1+slope))
        x0 = z - (z-self.lead(R(phase)/3600)) % gap
        d, x = max((min(b-a, x+p, q-x, r+slope*x), x)
                   for x in (x0, x0+gap))
        # If drift rules out the previous tick, only the late inequality
        # matters above the largest admissible lead.
        cap = self.lead(self.g.meter.drift)
        first = cap-(cap-x0) % gap
        d, x = max((d, x), (min(b-a, q-first), first))
        if d <= D:
            return D, None, a
        v = max(a, (x+(1-A)*(d-D)-j)/A)
        return d, x, v

    def trace(self, seconds, phase=0, start=None):
        """Greedy hits in increasing lead order. None means no finite cover."""
        gap = self.gap(seconds)
        top = self.lead(self.g.meter.drift)
        origin = self.lead(R(phase)/3600)
        y0, x0, A, B = self.Y(0), self.X(0), self.A, self.B
        v = self.a if start is None else start
        points = []
        while v < self.b-self.d:
            allowed = min(top, B*v+x0)
            x = allowed-(allowed-origin) % gap
            end = (x-y0)/A
            if end <= v:
                return None
            points.append(x)
            v = end
        return tuple(points)

    def count(self, seconds, phase=0, start=None):
        trace = self.trace(seconds, phase, start)
        return None if trace is None else len(trace)

    def phases(self, seconds):
        """Min and max counts over real phase, and fraction of phases impossible.

        Parameterize phase by the first greedy hit. Interior threshold and
        terminal equalities are included as distinct cases. The implementation
        uses scaled integers so even hundreds of phase changes remain cheap.
        """
        from math import lcm
        gap, A, B = self.gap(seconds), self.A, self.B
        x0, y0 = self.X(0), self.Y(0)
        top = self.lead(self.g.meter.drift)
        initial = min(top, self.X(self.a))
        final = self.Y(self.b-self.d)
        low = initial-gap
        # Jump decisions at x use floor((bias-(A-B)x)/(A gap)).
        bias, H = A*x0-B*y0, A-B
        cuts = {initial, low, initial-(initial-final) % gap,
                initial-(initial-top) % gap}
        if H:
            left = max(1, (bias-H*final)//(A*gap))
            right = (bias-H*low)//(A*gap)
            for i in range(left, right+1):
                x = (bias-A*i*gap)/H
                if low < x < final:
                    cuts.add(initial-(initial-x) % gap)
        values = sorted(cuts)
        unit = 2*lcm(gap.denominator, top.denominator, final.denominator,
                     *(x.denominator for x in values))
        denom = lcm(bias.denominator, H.denominator, A.denominator)
        c, k = int(bias*denom)*unit, int(H*denom)
        delta, end = int(gap*unit), int(final*unit)
        div = int(A*denom)*delta

        def run(first):
            x = int(first*unit)
            if int(top*unit)-(int(top*unit)-x) % delta < end:
                return None
            n = 1
            while x < end:
                jumps = (c-k*x)//div
                if jumps < 1:
                    return None
                x += jumps*delta
                n += 1
            return n

        answers, fail = set(), R(0)
        for left, right in zip(values, values[1:]):
            n = run((left+right)/2)
            if n is None:
                fail += (right-left)/gap
            answers.update((n, run(right)))
        return (min(answers-{None}, default=None),
                None if None in answers else max(answers), fail)


def zhang(half_ma=R("6.8"), drift_s=60, error_mah=10):
    """Six retrospective marker intervals. All future settings are hypothetical."""
    u, T, r = R(".032"), R("5.5"), R(".68")
    data = lithium.data(R(".005"), R(".110"))
    band = lithium.prior(data, u)
    m = Meter(r-R(half_ma)/1000, r+R(half_ma)/1000,
              R(drift_s)/3600, R(error_mah)/1000)
    g = Game(lithium.L, lithium.Q, T, m, 0, u)
    v = band.limits(T)
    return Window(g, v.low+u, v.high-u, R(".100")-2*u), band, data
