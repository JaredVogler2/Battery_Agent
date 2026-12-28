"""Compare one fixed recipe with choosing it by a lot-specific Li mass assay."""
from dataclasses import dataclass
from fractions import Fraction as F

from alloy import K, SI, MAH_MOL, li_fraction
from stack import CATHODE, OVERHANG, SHEETS, certificate, mass
from target import Target


@dataclass(frozen=True)
class Choice:
    ratio_floor: F
    setpoint: F
    f_min: F
    f_max: F
    lowest_w: F
    highest_w: F


def costs(t):
    # Grams Li needed per gram positive, negative ratio with no preload,
    # occupancy mass fraction, error contribution from weighing.
    return (max(F(0), t.output - t.eta*t.q_lo) / (K*t.alpha),
            t.q_hi * SI / (t.usable*t.x*MAH_MOL), li_fraction(t.x), t.delta*t.p_hi)


def by_assay(t, error):
    """Command f = setpoint / (estimated Li mass fraction in the alloy).

    The instrument reads p_hat = p*(1+epsilon). No clipping of p_hat.
    Returns None if the weighing or positive constraints prohibit the design.
    """
    if not 0 <= error < 1:
        raise ValueError("Invalid relative assay error")
    if t.rejection():
        return None
    a, b, s, d = costs(t)
    theta = (1+error)/(1-error)
    den = s - (1+theta)*d
    if den <= 0:
        return None
    r = (b*s+theta*a)/den
    # Cap f in [0,1] even at the smallest reported p. This condition
    # also yields a lower bound on r through the minimum setpoint.
    max_w = t.p_lo*(1-error)*(1-t.delta)/(1+error)-d
    if max_w < 0 or (not max_w and a):
        return None
    if max_w:
        r = max(r, a/max_w)
    target = (1+error)*(a/r+d)
    return Choice(r, target, target/((1+error)*t.p_hi)-t.delta,
                  target/((1-error)*t.p_lo)+t.delta, target/(1+error)-d,
                  target/(1-error)+d)


def allowable(t, limit):
    """Largest error for a given ceiling on the required minimum ratio."""
    if limit <= 0 or t.rejection():
        return None
    a, b, s, d = costs(t)
    low = a/limit+d
    high = min((1-b/limit)*s-d, t.p_lo*(1-t.delta))
    if high < low or not low:
        return None
    return (high-low)/(high+low)


def ratio_limit(t, goal, mean_v, sheet, overhead, mass_error):
    """Worst case at the heavy end of a symmetric loading tolerance."""
    if not (0 <= overhead < 1 and 0 <= mass_error < 1 and goal > 0 and mean_v > 0 and sheet >= 0):
        raise ValueError("Check target mass tolerances")
    base = mass(F(0), "extended")[2] + OVERHANG*sheet
    allowed = (1-overhead)*CATHODE*t.output*mean_v/goal - base
    return allowed/mass(F(1), "extended")[0] * (1-mass_error)/(1+mass_error)


def adapted_cases():
    yield ("assay_relative_error r_light w_setpoint f_min f_max w_min w_max "
           "mass_relative_error sheet package_fraction r_nominal r_heavy Wh_kg_at_3p6V")
    t = certificate(Target(y=F(".95")), F(".9"), "extended")[0]
    for err in map(F, ("0", ".005", ".01", ".015", ".02", ".05")):
        c = by_assay(t, err)
        for m in map(F, ("0", ".005", ".01", ".02", ".05")):
            nominal = c.ratio_floor / (1-m)
            high = nominal*(1+m)
            for label, overhead in [("LPSC_15", F(0)), ("LPSC_20", F(".1")),
                                    ("Cao_areal", F(".1"))]:
                total = mass(high, "extended")[2] + OVERHANG*SHEETS[label]
                yield (err, c.ratio_floor, c.setpoint, c.f_min, c.f_max,
                       c.lowest_w, c.highest_w, m, label, overhead, nominal, high,
                       (1-overhead)*CATHODE*t.output*F("3.6")/total)


def tolerances():
    yield ("sheet goal package_fraction mass_relative_error max_r_light "
           "one_recipe_pass max_assay_error_relative")
    t = certificate(Target(y=F(".95")), F(".9"), "extended")[0]
    for name, goal, h in [("Cao_areal", 300, F(".1")), ("LPSC_20", 400, F(0)),
                          ("LPSC_15", 400, F(0)), ("LPSC_15", 400, F(".05"))]:
        for m in map(F, ("0", ".0025", ".005", ".0075", ".01", ".02", ".05")):
            limit = ratio_limit(t, goal, F("3.6"), SHEETS[name], h, m)
            yield name, goal, h, m, limit, t.smallest()[0] <= limit, allowable(t, limit)
