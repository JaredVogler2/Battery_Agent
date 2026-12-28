"""Conservation tests for a closed first cycle and matched elemental controls."""
from dataclasses import dataclass
from fractions import Fraction as F
from alloy import (INITIAL_POS, K, LI, MAH_MOL, RATIOS, SI, X0, atoms_per_si,
                   inventory, li_fraction)

Y0 = F(".7")
C_POS = INITIAL_POS / Y0  # per one unit of Li per positive formula
AVOGADRO = F("6.02214076e23")
RHO_SI = 8 * SI / (AVOGADRO * F("1e-24") * F("5.431")**3)
X17 = F("4.25")
CRYSTALS = {
    X0: (15, 4, 4, F("1220.5")),
    X17: (17, 4, 20, F("6576.3")),
}


def density(x):
    n, m, z, volume = CRYSTALS[x]
    return (n * LI + m * SI) * z / (AVOGADRO * F("1e-24") * volume)


def match(f, initial_x, other_x):
    """Alloys diluted by pure Si. Fractions on total negative active mass."""
    g = f * li_fraction(initial_x) / li_fraction(other_x)
    if not (0 <= f <= 1 and g <= 1):
        raise ValueError("Infeasible matched blend")
    return g


def solid(f, x):
    if not 0 <= f <= 1:
        raise ValueError("Invalid fraction")
    v = f / density(x)
    total = v + (1-f) / RHO_SI
    return total, v / total


def matches():
    for name, f, x in (("A", F(".118"), X0), ("B", F(".125"), X0),
                       ("C", match(F(".125"), X0, X17), X17),
                       ("D", match(F(".118"), X0, X17), X17)):
        w = f * li_fraction(x)
        yield (name, f, x, w, atoms_per_si(w), K * w * RATIOS["dry"],
               density(x), *solid(f, x))


@dataclass(frozen=True)
class Limits:
    stock: F
    room: F
    supply: F
    extra: F

    def __post_init__(self):
        if min(self.stock, self.room, self.supply, self.extra) < 0:
            raise ValueError("Starting inventories must fit")

    def ceiling(self, loss_cap=F(0)):
        """Largest first return, permitting up to loss_cap into an inactive sink."""
        if loss_cap < 0:
            raise ValueError("Invalid sink cap")
        return min(self.stock + self.room, self.stock + self.supply,
                   self.extra + self.supply, self.extra + self.room + loss_cap)

    def path(self, output, loss_cap=F(0)):
        """Minimum sink, then minimum active transfer. None if infeasible."""
        if min(output, loss_cap) < 0:
            raise ValueError("Invalid output or sink")
        lo = max(F(0), output - self.stock)
        hi = min(self.room, self.supply)
        needed = max(F(0), output - self.extra)
        if lo > hi or needed > self.supply:
            return None
        sink = max(F(0), needed - hi)
        if sink > loss_cap:
            return None
        active = max(lo, needed - sink)
        return active, sink

    def required(self, output):
        return self.path(output, self.supply)


def limits(f, p, r, x=X0, y=F(1), oxide=F(1), spectator=F(0)):
    """Spectator is Li initially counted in p, outside active Si, in mAh/g+."""
    if not (y >= Y0 and 0 < oxide <= 1 and spectator >= 0):
        raise ValueError("Check positive ceiling, fraction or spectator")
    a = inventory(f, p, r, x)
    return Limits(a.stock - spectator, a.room + spectator, oxide * INITIAL_POS,
                  oxide * (y - Y0) * C_POS)


def min_ratio(f, p, output, x=X0, y=F(1), oxide=F(1), loss_cap=F(0)):
    """Minimum active loading ratio permitting output. None if no ratio works."""
    if min(output, loss_cap) < 0:
        raise ValueError("Negative output or loss")
    u = limits(f, p, F(1), x, y, oxide)
    if output > u.supply + u.extra:
        return None
    floor = output / (u.stock + u.room)
    for numerator, denominator in ((output - u.supply, u.stock),
                                   (output - u.extra - loss_cap, u.room)):
        if numerator > 0:
            if not denominator:
                return None
            floor = max(floor, numerator / denominator)
    return floor


def min_endpoint(f, p, r, output, y=F(1), oxide=F(1), loss_cap=F(0)):
    """Smallest negative terminal Li/Si consistent with fixed positive and output."""
    if min(output, loss_cap) < 0 or y < Y0 or not 0 < oxide <= 1:
        raise ValueError("Check positive or budget")
    u = inventory(f, p, r)
    extra = (y - Y0) * C_POS * oxide
    if output > INITIAL_POS * oxide + min(extra, u.stock):
        return None
    capacity = max(output, u.stock, output - extra - loss_cap + u.stock)
    return capacity * SI / (r * (1 - f * p) * MAH_MOL)


def admissible_stock(f, r, output, x=X0, y=F(1), oxide=F(1), loss_cap=F(0)):
    """Feasible interval of alloy lithium fraction p in [0,1] for a given f."""
    if not (0 <= f <= 1 and r > 0 and x > 0 and y >= Y0 and 0 < oxide <= 1
            and output >= 0 and loss_cap >= 0):
        raise ValueError("Check inventories")
    extra = (y - Y0) * C_POS * oxide
    supply = INITIAL_POS * oxide
    if output > extra + supply:
        return None
    bare = x * MAH_MOL / SI
    # Lower/upper on the lithium mass w=f*p in the entire binary powder.
    low = max(F(0), (output - supply) / (r * K))
    high = min(f, 1 - output / (r * bare),
               (bare - max(F(0), output - extra - loss_cap) / r) / (bare + K))
    if high < low:
        return None
    return (low/f, high/f) if f else (F(0), F(1))
