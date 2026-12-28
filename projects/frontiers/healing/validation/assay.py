"""One-sided certificates for a proposed bulk assay. No phase fraction is inferred."""
import math
from core import F, SI, ENDPOINTS
from kim import SOURCES, MASS_ROUNDING, alternatives, benchmark


def amount(mg_si, nu, quiet, f):
    """Maximum mAh attributed to Si. f is an atomic fraction of the original Si."""
    if not (0 <= f <= 1 and mg_si > 0 and 0 <= quiet < nu
            and all(math.isfinite(x) for x in (mg_si, nu, quiet, f))):
        raise ValueError("Invalid host bounds")
    return (mg_si * F / (1000 * SI)) * (nu - (nu - quiet) * f)


def threshold(mg_si, nu, quiet, discharge, other=0):
    if not (math.isfinite(discharge) and math.isfinite(other) and discharge >= 0 and other >= 0):
        raise ValueError("Invalid discharge or interference")
    full = amount(mg_si, nu, quiet, 0)
    limited = amount(mg_si, nu, quiet, 1)
    # Strictly exceed this signed threshold, even if it lies outside [0,1].
    return (full - discharge + other) / (full - limited)


def witness():
    yield ("temperature_C", "mode", "max_Si_mg_cm2", "min_discharge_mAh_cm2", "nu",
           "quiet", "other_mAh_cm2", "critical_fraction", "min_reading_if_err_0p03",
           "bound_at_20pct_lower", "bound_at_30pct_lower", "bound_at_40pct_lower")
    results = list(benchmark())[1:]
    for checks in alternatives():
        temp = checks["temperature_C"]
        neg = SOURCES[temp][1]
        central = next(r[3] for r in results if r[:2] == (temp, 0))
        direct, implied = checks["return_direct_low"], checks["return_from_input_low"]
        for mode, m, q in (("central", neg * 0.999, central),
                           ("stress", neg + MASS_ROUNDING, direct),
                           ("from_input", neg + MASS_ROUNDING, implied),
                           ("either", neg + MASS_ROUNDING, min(direct, implied))):
            for nu in ENDPOINTS:
                for quiet in (0, 0.25):
                    for other in (0, 0.25, 0.5):
                        crit = threshold(m, nu, quiet, q, other)
                        yield (temp, mode, m, q, nu, quiet, other, crit, crit + 0.03,
                               *(max(q - other - amount(m, nu, quiet, f), 0) for f in (0.2, 0.3, 0.4)))


def graf():
    """Use first-cycle factual measurements only. See Kim discussion for source locators."""
    yield ("scheduled_mV", "limit_mAh_gSi", "q_return", "table_percent", "table_error_pp",
           "recomputed_percent", "box_high_percent", "graphite_mAh_gC", "endpoint",
           "needed_amorphous_pct", "central_excess", "excess_after_table_error",
           "excess_after_scale_errors")
    # Graf Table I. Cycle 0 and 1 Si wt%, refinement errors and derived
    # amorphous fraction ± reported propagation. The XRD state is delithiated.
    for mv, limit, q, s0, e0, s1, e1, a, da in [
        (170, 600, 526, 16.05, .3, 14.48, .3, 11.42, 2.3),
        (140, 600, 526, 17.24, .4, 15.23, .5, 13.77, 3.1),
        (170, 1500, 1370, 15.68, .4, 10.88, 1.1, 34.39, 7.9),
        (140, 1500, 1370, 14.79, .4, 10.09, .6, 35.38, 4.3)]:

        def inferred(before, after):
            return 100 * (1 - after * (100 - before) / (before * (100 - after)))

        center, high = inferred(s0, s1), inferred(s0 + e0, s1 - e1)
        for carbon in (105, 372):
            for nu in (3.5, 3.75, 4.4):
                adj = q - carbon * 25 / 70
                yield (mv, limit, q, a, da, center, high, carbon, nu, 100 * adj * SI / F / nu,
                       *(max(0, adj - x / 100 * F / SI * nu) for x in (a, a + da, high)))
