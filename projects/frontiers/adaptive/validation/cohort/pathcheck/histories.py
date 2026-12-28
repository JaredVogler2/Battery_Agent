"""Path witnesses with continuous recovery curves. All ages are in hours."""
from dataclasses import dataclass
from grid import R, Window


def clip(x, lo, hi):
    return max(lo, min(hi, x))


@dataclass(frozen=True)
class Stop:
    start: R
    rate: R
    charge: R
    end: R
    report: R


@dataclass(frozen=True)
class Paths:
    """Reference and specimen histories for one pair at inner gap w.d."""
    w: Window
    band: object
    c: R
    v: R
    lag: R = R(0)

    def __post_init__(self):
        if self.lag < 0 or not self.w.a <= self.c <= self.v <= self.w.b-self.w.d:
            raise ValueError("Bad clipping targets or lag")
        if self.slack <= 0:
            raise ValueError("Use strict path slack for the constructive replay")
        if (self.band.speed, self.band.cap) != (self.w.g.L, self.w.g.cap):
            raise ValueError("Wrong prior")
        for i, z in enumerate((self.c, self.v-self.w.g.mismatch,
                               self.y+self.w.g.mismatch)):
            if self.reference(i, self.w.g.target) != z:
                raise ValueError("Prior clipped a target")

    @property
    def y(self):
        return self.v+self.w.d

    @property
    def cutoff(self):
        """Last end visible by the latest useful commitment."""
        return self.w.age(self.w.Y(self.v)+self.w.j)-self.lag

    @property
    def slack(self):
        return self.c+self.w.D-self.y+self.w.lead(self.cutoff)

    def specimen(self, i, h, r=None):
        """Value at h, or solve q=G(h+q/r) by distributing over min and max.

        Here 0 is the common path, 1 the lower and 2 the upper alternative.
        """
        L, T = self.w.g.L, self.w.g.target
        k = 1 if r is None else 1-L/r
        if i not in (0, 1, 2) or k <= 0 or h < 0:
            raise ValueError("Bad path, rate or start")
        base = self.c
        if i:
            rising = (self.y+L*(h-T))/k
            before = clip(rising, self.c, self.v)
            level = self.y if i == 2 else self.v
            base = min(self.y, max(before, (level+L*(h-T))/k))
        lower = max([R(0)]+[min(v, (v+L*(h-t))/k) for t, v in self.band.floors])
        upper = min([self.band.cap]+[max(v, (v+L*(h-t))/k) for t, v in self.band.roofs])
        return clip(base, lower, upper)

    def reference(self, i, t):
        f = self.band.limits(t)
        sign = (0, -1, 1)[i]
        return clip(self.specimen(i, t)+sign*self.w.g.mismatch, f.low, f.high)

    def old(self, data):
        """Reproduce every old interval with a clipped shift of its reference."""
        for i in (0, 1, 2):
            for row in data:
                q = clip(self.specimen(i, row.hours, row.rate), row.low, row.high)
                end = row.age(q)
                if (abs(q-self.reference(i, end)) > self.w.g.mismatch
                        or abs(q-row.observed) > row.error):
                    raise ArithmeticError("Old anchor violation")
                yield i, Stop(row.hours, row.rate, q, end, row.observed)

    def play(self, h):
        """Match a nominal start in the complement of the open useful interval."""
        m = self.w.g.meter
        x = self.w.lead(h)
        early, late = h-m.drift, h+m.drift
        if early < 0:
            raise ValueError("Start before the origin")
        base = self.specimen(0, late, m.slow)
        t0 = late+base/m.slow
        common = Stop(late, m.slow, base, t0, base+m.error)
        if x >= self.w.X(self.v):
            high = self.specimen(2, early, m.fast)
            fast = early+high/m.fast
            if t0 <= self.cutoff:
                mode, t = "visible", t0
            elif fast > self.cutoff:
                mode, t = "silent", fast
            else:
                mode = "bridge"
                t = min(t0, self.cutoff+self.slack/(2*self.w.g.L))
        elif x <= self.w.Y(self.v):
            low = self.specimen(1, late, m.slow)
            mode, t = "late", late+low/m.slow
        else:
            raise ValueError("This nominal age separates the pair")
        charges = [self.specimen(i, t) for i in (1, 2)]
        if t <= self.cutoff or common.end <= self.cutoff:
            if t != common.end:
                raise ArithmeticError("Base-path timing is distinguishable")
            z = common.report
        else:
            z = sum(charges)/2
        alternatives = []
        for i, q in enumerate(charges, 1):
            start = min(late, t-q/m.fast)
            rate = q/(t-start) if q else m.fast
            if (not early <= start <= late or not m.slow <= rate <= m.fast
                    or abs(q-z) > m.error or start+q/rate != t
                    or self.specimen(i, start, rate) != q
                    or abs(q-self.reference(i, t)) > self.w.g.mismatch):
                raise ArithmeticError("Invalid common observation")
            alternatives.append(Stop(start, rate, q, t, z))
        return mode, common, *alternatives
