"""Energy certificates for arbitrary proportions of three measured positive profiles."""
from itertools import product
from dataclasses import dataclass
from math import isfinite

from materials import DIRECTIONS, exact_pair, level
from limits import truncate
from pair import raw, shape, MASS, AREA, K, FOILS, FORMULATION, HOSTS

NAMES = tuple(HOSTS.values())


def tail(curve, level):
    """Last quantity at or above the level and the integral of positive excess."""
    if not curve.is_ordered(-1):
        raise ValueError("Expected a decreasing profile")
    lo, hi = 0, len(curve.x)
    while lo < hi:
        mid = (lo+hi)//2
        if curve.y[mid] >= level:
            lo = mid+1
        else:
            hi = mid
    if not lo:
        return 0., 0.
    if lo == len(curve.x):
        q = curve.total
    else:
        left, right = curve.y[lo-1:lo+1]
        q = curve.x[lo-1]+(curve.x[lo]-curve.x[lo-1])*(left-level)/(left-right)
    return q, curve.sample(q)[1]-level*q


def supporting(cutoff=2., use_mean=True):
    """Upper bound at each input vertex. The convex combination is also bounded.

    The cutoff refinement assumes a common nonincreasing positive potential.
    Specific charge uses mAh/g, mass uses mg/cm² and energy uses mWh/cm².
    """
    pos, inputs = raw()
    t, m = exact_pair("pre","Al",cutoff=cutoff)
    trial = t.run(m)
    r = truncate(t,m,trial,trial.charge_mAh)
    x = r.return_mAh
    if x <= 0:
        raise ValueError("No reference discharge")
    I = r.charge_mAh
    price = pos["Al"].sample(x*1000/m)[0]
    cost = shape("pre").sample(x)[0]
    for name in NAMES:
        adj = level(name,use_mean)
        _, b = tail(pos[name],price-adj)
        available = tail(pos[name],cutoff+cost-adj-1e-12)[0]
        loading = 1000*I/inputs[name]
        # For q>x the charge above cutoff plus cost must accommodate q.
        # If x=I there is no charge available above x.
        bonus = 0. if x == I else max(0., available*loading/1000-x)
        upper = (b*loading/1000 + price*x - r.n_mWh + (price-cost)*bonus)
        mass = t.mass(m) + FORMULATION[name]*(loading-m)/(1-t.hardware)
        yield (cutoff, "shifted" if use_mean else "digitized", name, x, price, cost,
               loading, b, available, bonus, mass, upper, upper*1000/mass, r.Wh_kg)


def certificate():
    yield ("V_min O2_case vertex base_mAh_cm2 price_V negative_V positive_mg_cm2 "
           "positive_excess_Wh_kg available_mAh_g bonus_mAh_cm2 total_mg_cm2 "
           "net_upper_mWh_cm2 vertex_upper_Wh_kg Al_achieved_Wh_kg")
    for c, adj in product((2.,2.4,3.),(True,False)):
        yield from supporting(c,adj)


@dataclass(frozen=True)
class Errors:
    """Deterministic, independent, optimistic perturbations to the inputs."""
    pos_axis: float        # mAh/g, shift to right
    pos_input: float       # mAh/g, two-sided
    pos_V: float           # upward V
    neg_axis: float        # mAh/cm², shift to right
    neg_V: float           # downward V
    input_low: float       # mAh/cm²
    input_high: float


NOMINAL = DIRECTIONS["pre"][1]
ERRORS = {
    "printed": Errors(0,0,0,0,0,NOMINAL,NOMINAL),
    "small": Errors(1,1,.015,.05,.020,8*91/195,8*95/195),
    "larger": Errors(2,2,.025,.10,.025,8*89/195,8*97/195),
    "wide": Errors(3,3,.040,.20,.050,8*87/195,8*99/195),
}


def negative_min(n, q, e):
    """Clamp the left extension to the starting potential, then shift down."""
    base = min(q, e.neg_axis)*n.y[0]
    return base+n.sample(max(0.,q-e.neg_axis))[1]-e.neg_V*q


def vertices(e, price, fraction, area, sheet, metal, hardware):
    """Rigorous direction of rounding except ordinary floating point arithmetic."""
    if not (0 < fraction <= 1 and area >= 1 and sheet >= 0 and metal >= 0 and
            0 <= hardware < 1 and 0 < e.input_low <= e.input_high <= 6 and
            min(e.pos_axis,e.pos_input,e.pos_V,e.neg_axis,e.neg_V) >= 0):
        raise ValueError("Invalid mass or profile interval")
    curves, inputs = raw()
    n = shape("pre")
    # Use the tangent to the cheapest allowed negative trajectory at input_high.
    q = e.input_high
    slope = n.sample(max(0.,q-e.neg_axis))[0]-e.neg_V
    if not price >= slope:
        raise ValueError("Price must cover marginal negative potential")
    debit = negative_min(n,q,e)-slope*q
    fixed = (MASS["pre"]+1000*4/K+sheet)*area+metal
    for host in NAMES:
        p = curves[host]
        b = tail(p,price-e.pos_V)[1]+e.pos_axis*max(0.,p.y[0]+e.pos_V-price)
        for I, a in product((e.input_low,e.input_high),
                            (inputs[host]-e.pos_input,inputs[host]+e.pos_input)):
            if not a > 0:
                raise ValueError("Positive input")
            mass = fixed + 1000*(I/a)/fraction
            upper = b*(I/a)+(price-slope)*I-debit
            yield 1000*upper*(1-hardware)/mass, host, I, a


def envelope(e, fraction, area=1., sheet=0., metal=0., hardware=0.):
    """Tighten by trying prices. Each individual price is a valid upper bound."""
    if not isfinite(fraction):
        raise ValueError("Invalid fraction")
    return min((max(vertices(e,j/100,fraction,area,sheet,metal,hardware)),j/100)
               for j in range(240,362))


def optimistic():
    yield ("error case active_fraction upper_Wh_kg price_V worst_host "
           "electrical_mAh_cm2 positive_charge_mAh_g")
    for name,e in ERRORS.items():
        for case, extra in (("bare",()),("stack",(AREA,3.28,FOILS,.10))):
            for phi in (.5,.6,.7,.75,.80,1.5/1.762,1.):
                (high,h,I,c), price = envelope(e,phi,*extra)
                yield name,case,phi,high,price,h,I,c
