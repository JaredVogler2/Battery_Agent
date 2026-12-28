"""Dry stack budgets referenced to 1 cm² of positive active face."""
from fractions import Fraction as F
from dataclasses import replace
from alloy import LOADINGS, RATIOS
from target import Target, frontier

FOILS = (F(15)*F("2.6989")/10, F(6)*F("8.96")/10)
CATHODE = LOADINGS["dry"][0]  # mg positive active per cm2
OVERHANG = F("10.2")*F("5.2")/50
AREAS = {"aligned": (F(1), F(1, 2)), "extended": (OVERHANG, F(23, 44))}
SHEETS = {"as_stated": F(65), "Cao_areal": F("7.9"),
          "LPSC_25": F("4.10"), "LPSC_20": F("3.28"), "LPSC_15": F("2.46")}


def stacks():
    # Scenario 1 is the patent mass accounting at 62.5% alloy. Others are targets.
    yield "Table_1_peak", RATIOS["dry"], F(".625"), F(245)
    yield "trial_dry", RATIOS["dry"], F(".545"), F(245)
    for name, z, y in (("upper", F(1), F(1)), ("derated", F(".9"), F(".95"))):
        t = Target(y=y)
        v = frontier(t, RATIOS["dry"], z)
        c = replace(t, q_lo=v.q_high_left-20, q_hi=v.q_high_left, output=v.output)
        r, f = c.smallest()
        yield name, r, f, v.output


def mass(r, geometry):
    """Count both composite electrodes and the metal foil shares, before separator."""
    area, repeat_cu = AREAS[geometry]
    negative = CATHODE * r * F("1.816") * area
    foil = FOILS[0]/2 + FOILS[1]*area*repeat_cu
    return negative, foil, 18 + negative + foil


def stack_rows():
    yield ("case r f D area_case negative_composite_mg foils_mg separator sep_mg "
           "total_mg discharge_mAh mean_voltage Wh_kg margin_mg_300 margin_mg_400")
    for key, r, f, d in stacks():
        for geometry, (area, _) in AREAS.items():
            n, foils, base = mass(r, geometry)
            for name, sheet in SHEETS.items():
                total = base + area*sheet
                for v in (F("3.2"), F("3.6"), F("4.8")):
                    q = d*CATHODE/1000
                    e = q*1000*v  # microWh. One microWh per mg = 1 Wh/kg.
                    yield (key, r, f, d, geometry, n, foils, name, area*sheet,
                           total, q, v, e/total, e/300-total, e/400-total)


def design_rows():
    yield ("case goal mean_voltage package_fraction area_case output "
           "max_sheet_mg_per_separator_cm2 max_thickness_at_1p64_um "
           "min_voltage_Cao min_voltage_20um min_voltage_15um")
    for key, r, f, d in stacks():
        for geometry, (area, _) in AREAS.items():
            base = mass(r, geometry)[-1]
            for goal in (F(300), F(400)):
                for v in (F("3.2"), F("3.6")):
                    for overhead in (F(0), F(".05"), F(".10")):
                        usable = (1-overhead)*CATHODE*d
                        sheet = (usable*v/goal-base)/area
                        floors = [goal*(base + area*SHEETS[label])/usable
                                  for label in ("Cao_areal", "LPSC_20", "LPSC_15")]
                        yield (key, goal, v, overhead, geometry, d, sheet,
                               sheet*10/F("1.64"), *floors)


def certificate(t, z, geometry):
    """Check that minimizing mass at maximum return solves the ratio problem.

    The affine mass lower bound also holds at lower output and any allowed
    position of the input band. A positive intercept including fixed layers
    then certifies the global ratio bound. No separator credit is required.
    """
    from alloy import INITIAL_POS, MAH_MOL, SI, K
    from coupled import Y0, C_POS

    if not 0 < z <= 1:
        raise ValueError("Invalid extraction")
    e = z * t.oxide * INITIAL_POS
    w = t.q_hi - t.q_lo
    lo = e - w
    if lo < 0:
        raise ValueError("No admissible band")
    extra = (t.y - Y0) * t.oxide * C_POS
    result = replace(t, q_lo=lo, q_hi=e, output=lo+extra)
    beta = t.budgets()[2]
    den = 1-2*beta*t.delta
    if den <= 0:
        raise ValueError("Negative electrode cannot start")
    b = SI / (t.usable * t.x * MAH_MOL)
    a = beta / (t.alpha*K*t.p_lo)
    slope = a/den
    intercept = (b*w + min(F(0), (b-a*t.eta)*lo))/den
    base = mass(F(0), geometry)[2]
    extra_per_ratio = mass(F(1), geometry)[0]
    fixed = base + extra_per_ratio*intercept
    optimum = result.smallest()
    if not optimum or optimum[0] != slope*result.output + intercept or fixed <= 0:
        raise ValueError("This certificate is inconclusive")
    return result, optimum, slope, intercept, fixed
