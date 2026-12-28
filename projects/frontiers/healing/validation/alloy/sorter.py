"""Minimax manufacturing screen with a finite number of preset alloy fractions."""
from fractions import Fraction as F
from dataclasses import dataclass
from assay import costs
from stack import CATHODE, OVERHANG, SHEETS, certificate, mass
from target import Target

DERATED = certificate(Target(y=F(".95")), F(".9"), "extended")[0]


def interval(t, reading, error):
    """True stock fraction compatible with the assay and prior bounds."""
    if not 0 <= error < 1:
        raise ValueError("Invalid error")
    lo, hi = max(t.p_lo, reading/(1+error)), min(t.p_hi, reading/(1-error))
    if lo > hi:
        raise ValueError("Assay outside bounded model")
    return lo, hi


def continuous(t, error):
    """Sharp minimum loading if any nominal f can be chosen after one assay."""
    if not 0 <= error < 1:
        raise ValueError("Invalid error")
    if t.rejection():
        return None
    a, b, s, d = costs(t)
    factor = min(t.p_hi/t.p_lo, (1+error)/(1-error))
    return max(a/(t.p_lo*(1-2*t.delta)), (s*b + factor*a)/(s - 2*d))


@dataclass(frozen=True)
class Bin:
    start: F
    end: F
    f: F
    min_p: F
    max_p: F


def cover(t, r, error, count, step=F(0)):
    """Farthest coverage after each recipe. None if insufficient.

    Both recipes are guaranteed at each shared cut.
    """
    if r <= 0 or not 0 <= error < 1 or count < 1 or not 0 <= step <= 1:
        raise ValueError("Invalid manufacturing control")
    if t.rejection():
        return None
    a, b, s, _ = costs(t)
    left = t.p_lo*(1-error)
    end = t.p_hi*(1+error)
    bins = []
    for _ in range(count):
        low = interval(t, left, error)[0]
        f = t.delta + a/(r*low)
        if step:
            f = -(-f//step)*step
        if f > 1-t.delta or r < b:
            return None
        high = s*(1-b/r)/(f+t.delta) if f+t.delta else t.p_hi
        right = end if high >= t.p_hi else high*(1-error)
        if right < left or (right == left and right != end):
            return None
        bins.append(Bin(left, right, f, low, interval(t, right, error)[1]))
        if right == end:
            return bins
        left = right
    return None


def bracket(t, error, count, step=F(0), digits=12):
    """Adjacent decimal-grid values, infeasible below and feasible above."""
    if digits < 1:
        raise ValueError("Precision")
    if t.rejection():
        return None
    low, high, scale = 0, 10**digits, 10**digits
    for _ in range(32):
        if cover(t, F(high, scale), error, count, step):
            break
        high *= 2
    else:
        raise ValueError("Could not bracket a feasible ratio")
    while high-low > 1:
        mid = (low+high)//2
        if cover(t, F(mid, scale), error, count, step):
            high = mid
        else:
            low = mid
    return F(low, scale), F(high, scale)


def energy(t, r, m=F(".01"), sheet=SHEETS["Cao_areal"], v=F("3.6"), h=F(".1")):
    """Stack at the heaviest admitted loading. r is its light-side floor."""
    if not (r > 0 and 0 <= m < 1 and 0 <= h < 1 and sheet >= 0 and v > 0):
        raise ValueError("Invalid mass or voltage")
    high = r*(1+m)/(1-m)
    total = mass(high, "extended")[2] + OVERHANG*sheet
    return (1-h)*CATHODE*t.output*v/total


def choices():
    yield ("error recipe_grid max_recipes used r_infeasible r_feasible "
           "continuous_min_ratio Wh_kg_3p6 mean_V_needed_300")
    for e in map(F, ("0", ".01", ".03", ".06")):
        c = continuous(DERATED, e)
        for step in map(F, ("0", ".005", ".01")):
            for n in (1, 2, 3, 4, 8):
                low, high = bracket(DERATED, e, n, step, digits=8)
                bins = cover(DERATED, high, e, n, step)
                net = energy(DERATED, high)
                yield e, step, n, len(bins), low, high, c, net, 300*F("3.6")/net


def trial_bins():
    yield ("start_reading end_reading f worst_p_low worst_p_high "
           "stock_slack_mAh_g room_slack_mAh_g")
    from dataclasses import replace
    t = DERATED
    e, r = F(".01"), F(".160")
    boundary = F(".510")
    for l, h, f in [(t.p_lo*(1-e), boundary, F(".560")),
                    (boundary, t.p_hi*(1+e), F(".535"))]:
        u = replace(t, p_lo=interval(t, l, e)[0], p_hi=interval(t, h, e)[1])
        yield l, h, f, u.p_lo, u.p_hi, *u.margins(r, f)[2:]
