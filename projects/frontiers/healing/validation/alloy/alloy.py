"""Exact finite comparisons of an alloy loading series. No device controls."""
from dataclasses import dataclass
import csv
from fractions import Fraction as F
from itertools import combinations
from pathlib import Path

HERE = Path(__file__).resolve().parent
LI, SI = F("6.94"), F("28.085")
FARADAY = F("96485.33212")
MAH_MOL = FARADAY / F("3.6")
K = MAH_MOL / LI  # mAh per g Li
CATHODE_MASS = (F(".7") * LI + F(".5") * F("54.938044") + F(".2") * F("58.6934")
                + F(".3") * F("58.933194") + F(2) * F("15.999"))
INITIAL_POS = F(".7") * MAH_MOL / CATHODE_MASS
FEED_LI, FEED_SI = F(".44"), F(".375")
X0 = F("3.75")


def li_fraction(x):
    if x <= 0:
        raise ValueError("Expected positive terminal Li/Si")
    return x * LI / (SI + x * LI)


def atoms_per_si(w):
    if not 0 <= w < 1:
        raise ValueError("Expected a Li mass fraction below one")
    return SI * w / (LI * (1 - w))


NAMED = li_fraction(X0)
RETAINED = FEED_LI / (FEED_LI + FEED_SI)
ASSAYS = {"named": NAMED, "retained": RETAINED, "pure_limit": F(1)}


def active_masses(pos_solvent=F(0), neg_solvent=F(0)):
    """Hypothetical remaining fractions of recipe solvent at mixture weighing."""
    if not (0 <= pos_solvent <= 1 and 0 <= neg_solvent <= 1):
        raise ValueError("Solvent fractions out of range")
    pos = 18 * F("1.5") / (F("1.762") + pos_solvent * F("0.8"))
    neg = F("5.4") / (F("1.816") + neg_solvent * F("1.7"))
    return pos, neg


LOADINGS = {"dry": active_masses(), "wet": active_masses(1, 1),
            "low": active_masses(0, 1), "high": active_masses(1, 0)}
RATIOS = {k: n / p for k, (p, n) in LOADINGS.items()}
RLO, RHI = RATIOS["low"], RATIOS["high"]


@dataclass(frozen=True)
class Reading:
    label: str
    f: F
    d: F

    def band(self, rounded=True):
        # A stated no-alloy control is exactly zero. All other f in Table 1
        # carry one decimal place in percent. Set independent half-unit bands.
        df = F(1, 2000) if self.f and rounded else F(0)
        dd = F(1, 2) if rounded else F(0)
        return Band(self.label, max(F(0), self.f - df), min(F(1), self.f + df),
                    max(F(0), self.d - dd), self.d + dd)


@dataclass(frozen=True)
class Band:
    label: str
    flo: F
    fhi: F
    dlo: F
    dhi: F

    def __post_init__(self):
        if not (0 <= self.flo <= self.fhi <= 1 and 0 <= self.dlo <= self.dhi):
            raise ValueError("Invalid composition or output interval")


def read():
    with (HERE / "table1.csv").open() as handle:
        return [Reading(row["label"], F(row["alloy_mass_pct"]) / 100,
                        F(row["discharge_mAh_g"])) for row in csv.DictReader(handle)]


def validate(bands, p, low, high):
    if not (0 < p <= 1 and 0 < low <= high and len(bands) >= 2):
        raise ValueError("Check composition, mass ratio and number of readings")
    if any(a.fhi > b.flo for a, b in zip(bands, bands[1:])):
        raise ValueError("Keep load series ordered and bands disjoint")


def pairs(bands, p, low, high):
    """Minimum required increase in D minus initial alloy Li, in mAh/g."""
    validate(bands, p, low, high)
    for a, b in combinations(bands, 2):
        excess = b.dlo - a.dhi - K * p * (high * b.fhi - low * a.flo)
        yield a, b, excess


def uncertainty(bands, p, low, high):
    """Extra uniform additive or independent fractional error needed for fit."""
    values = list(pairs(bands, p, low, high))
    a, b, gap = max(values, key=lambda item: item[2])
    relative = max((g / (v.dlo + u.dhi) for u,v,g in values if g > 0),
                   default=F(0))
    return max(F(0), gap / 2), relative, a.label, b.label


def closest_ratio(bands, p, low=RLO, high=RHI):
    """Largest admissible min(r)/max(r). None if even this whole box fails."""
    validate(bands, p, low, high)
    s = F(1)
    for a, b in combinations(bands, 2):
        y = b.fhi - (b.dlo - a.dhi) / (K * p * high)
        if y < 0:
            return None
        if a.flo:
            s = min(s, y / a.flo)
    return s if s * high >= low else None


@dataclass(frozen=True)
class Witness:
    label: str
    f: F
    d: F
    ratio: F
    stock: F
    residual: F


def witness(bands, p, low, high, additive=F(0), relative=F(0)):
    """Reconstruct raw values attaining nonincreasing D - stock, or reject."""
    validate(bands, p, low, high)
    if not (0 <= relative <= 1 and additive >= 0):
        raise ValueError("Check error limits")
    result = []
    for b in reversed(bands):
        dlow = max(F(0), b.dlo * (1 - relative) - additive)
        dhigh = b.dhi * (1 + relative) + additive
        lower = dlow - K * p * high * b.fhi
        upper = dhigh - K * p * low * b.flo
        residual = max(lower, result[-1].residual) if result else lower
        if residual > upper:
            raise ValueError("Unexplained improvement exceeds allowance")
        d = max(dlow, residual + K * p * low * b.flo)
        stock = d - residual
        prod = stock / (K * p)
        ratio = max(low, prod / b.fhi) if b.fhi else low
        f = prod / ratio
        if not (low <= ratio <= high and b.flo <= f <= b.fhi and dlow <= d <= dhigh):
            raise ArithmeticError("Invalid construction")
        result.append(Witness(b.label, f, d, ratio, stock, residual))
    return result[::-1]


@dataclass(frozen=True)
class Inventory:
    x_initial: F
    stock: F
    capacity: F
    room: F


def inventory(f, p, r, x=X0):
    """Complete equilibration across the binary negative. Return signed room."""
    if not (0 <= f <= 1 and 0 < p < 1 and r > 0 and x > 0):
        raise ValueError("Check inputs")
    w = f * p
    stock = r * w * K
    capacity = r * (1 - w) * x * MAH_MOL / SI
    return Inventory(atoms_per_si(w), stock, capacity, capacity - stock)


def window(r, p, x, incoming, output):
    """Blend interval for fixed incoming stored charge and minimum outgoing.

    Imposes only the two negative-side inventory conditions. It is the caller's
    responsibility to check a positive source and sink, efficiency and voltage.
    """
    if not (0 < p < 1 and r > 0 and x > 0 and incoming >= 0 and output >= 0):
        raise ValueError("Check inputs")
    bare = r * x * MAH_MOL / SI
    left = max(F(0), (output - incoming) / (r * p * K))
    right = min(F(1), (1 - incoming / bare) * li_fraction(x) / p)
    return (left, right) if left <= right else None


def robust_window(r_min, p_min, p_max, x, q_min, q_max, output):
    """All combinations of r>=r_min, p in [p_min,p_max], q in [q_min,q_max]."""
    if p_min > p_max or q_min > q_max:
        raise ValueError("Unordered box")
    a = window(r_min, p_min, x, q_min, output)
    b = window(r_min, p_max, x, q_max, output)
    if not a or not b or a[0] > b[1]:
        return None
    return a[0], b[1]
