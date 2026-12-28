"""Pair published half-cell curves at a specified formation dose and loading."""
from bisect import bisect_right
from dataclasses import dataclass
from functools import lru_cache
import csv
import heapq
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
K = 96485.33212/(3.6*6.94)  # mAh/g Li
BASE = 18*1.5/1.762
AREA = 10.2*5.2/50
FOILS = 15*2.6989/20 + (23/44)*6*8.96*AREA/10
SI_MG = 1.656/(math.pi/4)
KITABA = ("Si", "sulfide", "FG")
HOSTS = {5: "Al", 6: "Mo", 7: "O2"}
WANG = 2.3/.999
MASS = {"pre": WANG, "plain": WANG, "Si": SI_MG, "sulfide": 2.76/(math.pi/4), "FG": 3/(math.pi/4)}
FORMULATION = {name: 1.762/1.5 for name in HOSTS.values()}
FORMULATION["NMC"] = 1/.75


class Curve:
    """Piecewise linear potential with exact segment integrals (double precision)."""
    def __init__(self, pts):
        self.x, self.y = zip(*pts)
        self.total = self.x[-1]
        if self.x[0] != 0 or len(self.x) < 2 or not all(map(math.isfinite, self.x + self.y)):
            raise ValueError("Invalid curve")
        self.integral = [0.]
        for x, z, a, b in zip(self.x, self.x[1:], self.y, self.y[1:]):
            if z <= x:
                raise ValueError("Axis must increase")
            self.integral.append(self.integral[-1]+(z-x)*(a+b)/2)

    def sample(self, q):
        if not 0 <= q <= self.total + 1e-10:
            raise ValueError("No extrapolation")
        if q >= self.total:
            return self.y[-1], self.integral[-1]
        i = bisect_right(self.x, q)-1
        d = q-self.x[i]
        v = self.y[i]+(self.y[i+1]-self.y[i])*d/(self.x[i+1]-self.x[i])
        return v, self.integral[i]+d*(v+self.y[i])/2

    def is_ordered(self, sign):
        return all(sign*(b-a) >= 0 for a, b in zip(self.y, self.y[1:]))


@lru_cache(maxsize=None)
def raw():
    out = {"O2": []}
    for path in [HERE/"lines.csv", HERE/"art"/"wang.csv"]:
        with path.open() as handle:
            for v in csv.DictReader(handle):
                out.setdefault(v["line"], []).append((float(v["axis_charge"]), float(v["V"])))
    with (HERE.parent/"positive"/"profile.csv").open() as handle:
        for v in csv.DictReader(handle):
            out["O2"].append((float(v["discharge_mAh_g"]), float(v["positive_V_vs_Li"])))
            charge = float(v["charge_mAh_g"])
    sys.path.insert(0, str(HERE.parent/"positive"))
    try:
        from positive import calibration, samples
        inputs = {"O2": charge, "NMC": 195.9}
        for c in calibration():
            if c.fig != 7:
                name = HOSTS[c.fig]
                out[name] = samples(c)
                inputs[name] = c.c
    finally:
        sys.path.pop(0)
    return {k: Curve(pts) for k, pts in out.items()}, inputs


@lru_cache(maxsize=None)
def shape(name, mode="middle"):
    original = raw()[0][name]
    if mode == "raw":
        return original
    if mode not in ("lower","middle","upper"):
        raise ValueError("Unknown trace")
    hi, lo = [], []
    for y in original.y:
        hi.append(max(hi[-1], y) if hi else y)
    for y in original.y[::-1]:
        lo.append(min(lo[-1], y) if lo else y)
    lo.reverse()
    y = {"lower": lo, "upper": hi, "middle": [(a+b)/2 for a,b in zip(lo,hi)]}[mode]
    return Curve(zip(original.x, y))


def tab_offset():
    p = raw()[0]["O2"]
    return 3.56 - p.integral[-1]/p.total


@dataclass(frozen=True)
class Run:
    mass_mg: float
    preload_mAh: float
    charge_mAh: float
    return_mAh: float
    p_mWh: float
    n_mWh: float
    net_mWh: float
    mean_V: float
    Wh_kg: float
    stop: str


@dataclass(frozen=True)
class Model:
    negative: str
    positive: str = "O2"
    sheet: float = 3.28     # mg/cm² on actual separator area
    hardware: float = .10   # share of final mass
    cutoff: float = 2.
    delta_pos: float = 0.
    delta_neg: float = 0.
    added_drop: float = 0.
    stretch: float = 1.     # horizontal scale on the negative trace
    initial: float = 6.     # mAh/cm² total first lithiation
    unit_input: float = 0.  # 0 selects the positive's published charge
    mode: str = "middle"
    precursor: float = 1.   # retained g per stoichiometric g of dose

    def __post_init__(self):
        if not (self.negative in MASS and self.positive in FORMULATION and self.sheet >= 0
                and 0 <= self.hardware < 1 and self.cutoff > 0 and self.stretch > 0
                and self.initial > 0 and self.unit_input >= 0 and self.precursor > 0
                and self.added_drop >= 0):
            raise ValueError("Check loading model")
        if not raw()[0][self.positive].is_ordered(-1) or not shape(self.negative, self.mode).is_ordered(1):
            raise ValueError("Monotone traces required for stop search")

    @property
    def input(self):
        return self.unit_input or raw()[1][self.positive]

    @property
    def max_loading(self):
        return 1000*self.initial/self.input

    def mass(self, m):
        dose = self.initial - self.input*m/1000
        if not 0 <= m <= self.max_loading+1e-10:
            raise ValueError("Loading cannot complete the constant-dose design")
        stack = (FORMULATION[self.positive]*m + FOILS +
                 AREA*(MASS[self.negative]+self.sheet+self.precursor*1000*max(0,dose)/K))
        return stack/(1-self.hardware)

    def run(self, m):
        total = self.mass(m)
        if m <= 0:
            raise ValueError("Positive loading required")
        w = m/1000
        p = raw()[0][self.positive]
        n = shape(self.negative, self.mode)
        hp, hn = w*p.total, n.total*self.stretch
        hi = min(hp, hn)
        def voltage(q):
            return (p.sample(q/w)[0]+self.delta_pos - n.sample(q/self.stretch)[0]
                    - self.delta_neg-self.added_drop)
        cause = "positive" if hp <= hn else "negative"
        if voltage(0) <= self.cutoff:
            hi, cause = 0., "start"
        elif voltage(hi) <= self.cutoff:
            lo, cause = 0., "voltage"
            for _ in range(47):
                mid = (lo+hi)/2
                if voltage(mid) > self.cutoff:
                    lo = mid
                else:
                    hi = mid
        ep = w*p.sample(hi/w)[1] + hi*self.delta_pos
        en = self.stretch*n.sample(hi/self.stretch)[1] + hi*self.delta_neg
        net = ep-en-self.added_drop*hi
        return Run(total, max(0., self.initial-w*self.input), w*self.input,
                   hi, ep, en, net, net/hi if hi else 0., 1000*net/total, cause)

    def optimize(self, tolerance=.05, min_m=0., max_m=None):
        """Global ratio bound over all feasible positive loadings, up to numerical roundoff."""
        hi = self.max_loading if max_m is None else min(self.max_loading,max_m)
        if min_m < 0 or hi <= min_m or tolerance <= 0:
            raise ValueError("Empty search or nonpositive tolerance")
        increasing = self.mass(hi) >= self.mass(min_m)
        trial = self.run(hi)
        best, where, count = trial.Wh_kg, hi, 1
        heap = [(-1000*trial.net_mWh/min(self.mass(min_m),self.mass(hi)), min_m, hi, trial.net_mWh)]
        while -heap[0][0] > best+tolerance:
            _, left, right, e = heapq.heappop(heap)
            mid = (left+right)/2
            if mid in (left, right) or count >= 50000:
                raise ArithmeticError("Unresolved optimum")
            x = self.run(mid)
            count += 1
            if x.Wh_kg > best:
                best, where = x.Wh_kg, mid
            for i, j, high in [(left, mid, x.net_mWh), (mid, right, e)]:
                upper = 1000*high/self.mass(i if increasing else j)
                heapq.heappush(heap, (-upper,i,j,high))
        return where, self.run(where), -heap[0][0], count
