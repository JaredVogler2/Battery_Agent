"""Read-only, stepped partial-power interface model. Pack volts, amperes, Ah, Wh."""
from dataclasses import dataclass
from pathlib import Path
import csv
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "extension"))
from voltage_profile import GAUSS3, segments

FLOOR = 48.
LOW, NOM, HIGH = 4.84, 5., 5.16
BIAS, DROP, LEAD = .08, .24, .24
GATES = tuple(FLOOR + BIAS + DROP + LEAD - k * LOW for k in range(4))
ETA_LO, ETA_HI = .84, .91  # hypothesis for heavy load only
with (HERE / "curves.csv").open() as f:
    MAP = tuple(zip(*([float(x) / 100 for x in row[1:]] for row in list(csv.reader(f))[1:])))


def line_curve(v, report=False):
    if not 18 <= v <= 72:
        raise ValueError("outside measured line span")
    centre = MAP[3 if report else 1]
    endpoint, a = (MAP[0], (48-v)/30) if v < 48 else (MAP[2], (v-48)/24)
    return tuple((1-a)*c + a*e for c, e in zip(centre, endpoint))


def at_load(curve, j):
    if not 1.2 <= j <= 12:
        raise ValueError("outside measured load span")
    i = max(0, min(8, int(j / 1.2)-1))
    return curve[i] + (j / 1.2 - i - 1) * (curve[i+1] - curve[i])


def solve(v, current, n, report=False):
    """All inserted modules carry J. Return None for unmapped loads."""
    if not n:
        return current
    line = line_curve(v, report)

    def source(j):
        return j * (1 + n*NOM / (v*at_load(line, j)))

    a, b = 1.2, 12.
    if not source(a) <= current <= source(b):
        return None
    for _ in range(36):
        mid = (a + b) / 2
        if source(mid) > current:
            b = mid
        else:
            a = mid
    return (a+b)/2


def loss(v, n, eta, step=NOM, drop=0.):
    """Loss in Wh per source Ah, including an optional output-path drop."""
    b = step*n
    return v * ((1-eta)*b + eta*drop) / (eta*v+b)


def rating(v):
    """Fraction of nominal allowed by the 5 V input derating plot, 25 C."""
    if not 18 <= v <= 72:
        raise ValueError("module input out of range")
    return min(1., .8 + .2*(v-18)/18)


def first_count(i):
    """A lossless upper bound screens every allowed input up to 48.64 V."""
    v = GATES[0] + BIAS
    for n in range(1, 5):
        if i*v/(v + LOW*n) <= min(12., 60/HIGH):
            return n
    raise ValueError("outside design duty")


@dataclass
class Bin:
    n: int
    q: float = 0.
    energy: float = 0.
    lo: float = float("inf")
    hi: float = 0.

    def add(self, dq, a, b):
        self.q += dq
        self.energy += dq * (a+b) / 2
        self.lo = min(self.lo, a, b)
        self.hi = max(self.hi, a, b)

    def bounds(self, eta, step=NOM, drop=0.):
        """Lower and upper Wh lost given q, energy, min, max and stage count."""
        if not self.q:
            return 0., 0.
        fn = lambda v: loss(v, self.n, eta, step, drop)
        upper = self.q * fn(self.energy/self.q)
        if self.hi == self.lo:
            return upper, upper
        right = (self.energy-self.lo*self.q) / (self.hi-self.lo)
        return (self.q-right)*fn(self.lo) + right*fn(self.hi), upper


def pieces(profile, first, bias=0., extra=()):
    """First-passage engagement, retaining every module until discharge ends."""
    n = 0
    thresholds = [g-bias for g in GATES]
    for dq, a, b in segments(profile, [FLOOR, *thresholds, *extra]):
        v = (a+b)/2
        requested = sum(v < g for g in thresholds)
        n = max(n, first if requested else 0, requested)
        yield n, dq, a, b


def classify(profile, first, bias=0.):
    """Map source energy into per-count tail and above-floor bins."""
    bins = {}
    for n, dq, a, b in pieces(profile, first, bias):
        key = (n, (a+b)/2 < FLOOR)
        bins.setdefault(key, Bin(n)).add(dq, a, b)
    return bins


def select(bins, tail=False):
    return [s for (n, low), s in bins.items() if n and (low or not tail)]


def screen(profile, first, i):
    """Bound ratings even with time-varying trigger error and rebounds."""
    ranges = {}
    low_n = high_n = 0
    for dq, a, b in segments(profile, [g+d for g in GATES for d in (-BIAS-LEAD, BIAS)]):
        v = (a+b)/2
        lower = sum(v < g-BIAS-LEAD for g in GATES)
        upper = sum(v < g+BIAS for g in GATES)
        low_n = max(low_n, lower)
        high_n = max(high_n, upper, first if upper else 0)
        for n in range(max(low_n, first), high_n+1):
            ranges.setdefault(n, Bin(n)).add(dq, a, b)
    active = list(ranges.values())
    upper = lambda s: i*s.hi/(s.hi + LOW*s.n)
    return dict(max_bus_V=max(s.hi + HIGH*s.n for s in active),
                min_bus_V=min(s.lo + LOW*s.n - DROP for s in active),
                max_module_A=max(map(upper, active)),
                max_util_pct=100*max(upper(s)*HIGH/(60*rating(s.lo)) for s in active),
                max_stage_W=max(upper(s)*s.n*HIGH for s in active),
                min_load_pct=100*min(i*s.lo/(s.lo + HIGH*s.n/ETA_LO) for s in active)/12)


def integrated(profile, i, first, report=False, fixed_eta=None, quadrature=GAUSS3):
    tail = total = missing = peak = 0.
    for n, dq, a, b in pieces(profile, first):
        if not n:
            continue
        for x, weight in quadrature:
            v = (a+b + x*(b-a))/2
            if fixed_eta is None:
                j = solve(v, i, n, report)
                if j is None:
                    missing += weight*dq*v
                    continue
                l = v - (v+n*NOM)*j/i
            else:
                l = loss(v, n, fixed_eta)
            total += weight*dq*l
            if (a+b)/2 < FLOOR:
                tail += weight*dq*l
            peak = max(peak, l*i)
    return tail, total, missing, peak


def conditioned(profile, first, bias, eta, step, drop, which):
    bins = classify(profile, first, bias)
    spans = [s.bounds(eta, step, drop) for s in select(bins, True)]
    return sum(row[which] for row in spans), sum(hi-lo for lo, hi in spans)


def analyze(profile, i, first):
    bins = classify(profile, first)
    metrics = screen(profile, first, i)
    t = sum(s.energy for s in select(bins, True))
    hours = sum(s.q for s in bins.values())/i
    active = sum(s.q for s in select(bins))/i
    awake = sum((4-s.n)*s.q for s in bins.values())/i
    events = len(set(s.n for s in select(bins)))
    active_energy = sum(s.energy for s in select(bins))
    base = dict(first=first, tail_Wh=t, active_h=active, changes=events,
                **{f"tap{n}_Wh": bins.get((n, True), Bin(n)).energy for n in range(1, 5)},
                **metrics)
    tl, total, unknown, heat = integrated(profile, i, first)
    base["unmapped_active_Wh"] = unknown
    if unknown:
        base["min_load_pct"] = ""
        return base
    pct = lambda lost: 100*(1-lost/t)
    lo, width = conditioned(profile, first, -BIAS, ETA_LO, HIGH, DROP, 1)
    hi, _ = conditioned(profile, first, BIAS+LEAD, ETA_HI, LOW, 0, 0)
    cost = (.5 + .002*i*i)*hours + .8*active + .05*events/3600
    # Penalize all guard-region loss against even an ideal instantaneous bypass.
    parity = 1 - (total + cost/.98)/t
    advantage = (parity-.95)*t*.98
    return dict(**base, hours=hours, source_Wh=sum(s.energy for s in bins.values()),
                active_Wh=active_energy, curve_pct=pct(tl), report_pct=pct(integrated(profile, i, first, True)[0]),
                floor_pct=pct(lo), ceiling_pct=pct(hi), meter_span_mWh=1000*width,
                guard_loss_Wh=total-tl, sampled_heat_W=heat, overhead_Wh=cost,
                parity_pct=100*parity, vs95_Wh=advantage, vs98_Wh=advantage-.03*.98*t,
                max_idle_per_module_W=advantage/awake)
