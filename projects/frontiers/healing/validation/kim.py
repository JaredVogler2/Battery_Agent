"""Recheck high-loading µSi cells, then compare a mass-matched design change."""
from itertools import product
from math import pi
from statistics import mean, median
from core import F, SI, read, tie
from transfer import energies


# Table 1 and Figs. 3a & 4a. Masses in mg/cm².
SOURCES = {
    25: (56.2, 2.8, 21.2, 0.828, 381.1, 107, 447, 12, 513),
    50: (63.3, 3.2, 19.4, 0.797, 400.7, 108, 464, 14, 520),
}


CE_ROUNDING = 0.0005       # percentage printed to one decimal
MASS_ROUNDING = 0.05       # mg/cm²
DISC_AREA = pi * 0.3**2    # cm², Kim Methods, 6 mm
K = 0.999 * F * 3.75 / (SI * 1000)   # mAh/mg negative composite


def efficiency_range(temp):
    """First charge and return have independent endpoints but one origin and scale."""
    _, _, _, _, _, zero, _, _, charge = SOURCES[temp]
    returned = [float(r["discharge_x"]) for r in read("kim.csv")
                if int(r["temp_C"]) == temp][-1]
    # Common scale cancels. At positive ordered endpoints, extrema occur at corners.
    ratios = [(returned + dy - zero - dz) / (charge + dx - zero - dz)
              for dy, dx, dz in product((-3, 3), (-3, 3), (-1, 1))]
    return min(ratios), (returned-zero)/(charge-zero), max(ratios)


def benchmark():
    """Each column is a marginal range. A row need not describe one realizable trace."""
    yield ("temperature_C", "stress", "mAh_cm2_in", "mAh_cm2_out", "ICE_shared_axis",
           "ICE_stated", "mWh_cm2", "Wh_kg_integral", "Wh_kg_stated",
           "Si_capacity_3p75", "net_over_input", "eq_x", "nonhost_fraction_3p75",
           "nonhost_mAh_cm2_3p75", "input_if_stated_ICE", "nonhost_if_stated_ICE")
    for temp, (pos, neg, electrolyte, ce, E, x0, scale, units, end) in SOURCES.items():
        for d, (out, e), ice in zip((-1, 0, 1), energies(temp, kim=True),
                                    efficiency_range(temp), strict=True):
            q_in = (end - x0 - 4 * d) * units / (scale + 2 * d)
            # Stress for the host limit includes ±0.05 mg/cm² rounding.
            cap = (neg + MASS_ROUNDING * d) * K
            inferred_input = out / (ce - CE_ROUNDING*d)
            # Inferred input increases with d, plotted input decreases with d.
            adverse_cap = (neg - MASS_ROUNDING * d) * K
            yield (temp, d, q_in, out, ice, ce, e, 1000 * e / (pos + neg + electrolyte),
                   E, cap, cap / q_in, 3.75 * q_in / cap, max(0, 1 - cap / q_in),
                   max(0, q_in - cap), inferred_input, max(0, inferred_input - adverse_cap))


def alternatives():
    """Separate branches for inconsistent readings, never intersect disjoint ranges."""
    all_rows = list(benchmark())[1:]
    for temp, (pos, neg, el, ce, *_) in SOURCES.items():
        low, center, high = [r for r in all_rows if r[0] == temp]
        nominal = {25: 45, 50: 50}[temp]
        yield dict(temperature_C=temp, shared_ICE_low=low[4], shared_ICE_high=high[4],
                   printed_ICE_low=ce-CE_ROUNDING, printed_ICE_high=ce+CE_ROUNDING,
                   overlaps=low[4] <= ce+CE_ROUNDING and high[4] >= ce-CE_ROUNDING,
                   input_direct_low=high[2], input_direct_high=low[2],
                   input_from_return_low=low[14], input_from_return_high=high[14],
                   return_direct_low=low[3], return_direct_high=high[3],
                   return_from_input_low=high[2]*(ce-CE_ROUNDING),
                   return_from_input_high=low[2]*(ce+CE_ROUNDING),
                   nominal_CAM_mg_cm2=nominal, implied_CAM_mg_cm2=pos*.80,
                   reported_material_mg_cm2=pos+neg+el,
                   Wh_kg_if_exact_CAM_at_80pct=1000*center[6]/(nominal/.80+neg+el))


def consistency():
    rows = list(alternatives())
    yield tuple(rows[0])
    for row in rows:
        yield tuple(row.values())


def discs():
    """How little extra error would consume a 5% input surplus on a 6 mm disc?"""
    yield ("temperature_C", "input_basis", "min_input_mAh_cm2", "max_neg_mg_cm2",
           "min_surplus_fraction", "area_cm2", "min_input_uAh", "max_neg_ug",
           "neg_ug_at_5pct", "extra_mass_to_5pct_ug", "input_drop_to_5pct_uAh",
           "margin_at_5pct_uAh", "margin_at_zero_uAh")
    for r in alternatives():
        t = r["temperature_C"]
        max_mass = SOURCES[t][1] + MASS_ROUNDING
        for label, q in [("plotted", r["input_direct_low"]),
                         ("return_over_ICE", r["input_from_return_low"])]:
            uah, ug = 1000*DISC_AREA*q, 1000*DISC_AREA*max_mass
            margin = .95*uah - K*ug
            yield (t, label, q, max_mass, 1-K*max_mass/q, DISC_AREA, uah, ug,
                   .95*uah/K, margin/K, margin/.95, margin, uah-K*ug)


def reserve():
    yield ("temperature_C", "input_rule", "input_mAh_cm2", "endpoint", "accessible",
           "requested_ratio", "original_neg_mg_cm2", "min_neg_mg_cm2", "extra_mg_cm2",
           "specific_energy_penalty_pct", "Wh_kg_if_output_unchanged", "extra_energy_fraction_to_tie")
    for row in alternatives():
        temp = row["temperature_C"]
        pos, neg, el, _, E, x0, span, unit, end = SOURCES[temp]
        direct = (end-x0)*unit/span
        worst = max(row["input_direct_high"], row["input_from_return_high"])
        for mode, q in [("central", direct), ("stress", worst)]:
            for nu in (3.75, 4.2, 4.4):
                for u in (1, 0.95, 0.85, 0.70):
                    for ratio in (1, 1.05, 1.1):
                        want = q * ratio * SI * 1000 / (nu * F * u * 0.999)
                        extra = max(want - neg, 0)
                        m = pos + neg + el
                        yield (temp, mode, q, nu, u, ratio, neg, want, extra,
                               extra * 100 / (m + extra), E * m / (m + extra), extra / m)


def rows(panel):
    return [(int(r["index_or_column"]), float(r["row"])) for r in read("kim_markers.csv")
            if r["panel"] == panel and r["row"]]


def operating():
    yield ("source", "stress", "index_range", "valid_columns_or_markers", "avg_mAh_cm2",
           "first12_median", "last12_median", "material_mg_cm2", "max_avg_Wh_kg_at_4p3V",
           "max_avg_over_first_Wh_kg")
    for panel, zero, span, units, total, E in [("2d", 896, 326, 2.5, None, None),
                                               ("3b", 428, 356, 6, 80.2, 381.1),
                                               ("4b", 397, 338, 14, 85.9, 400.7)]:
        for start, stop in {"2d": [(704, 934), (704, 1164)], "3b": [(663, 1168)],
                            "4b": [(1, 20), (20, 20)]}[panel]:
            for d in (-1, 0, 1):
                q = [(zero - y + d * 5) * units / (span - 2 * d)
                     for x, y in rows(panel) if start <= x <= stop]
                limit = 4.3 * mean(q) * 1000 / total if total else ""
                yield (panel, d, f"{start}-{stop}", len(q), mean(q), median(q[:12]), median(q[-12:]),
                       total, limit, limit / E if E else "")


def tradeoff():
    yield ("stress", "thin_mean", "thick_mean", "other_mg_cm2", "tie_mg_cm2", "ratio13_45",
           "two_faces_required_mAh_cm2_per_face", "rate02", "rate04", "rate06", "rate08",
           "rate10", "rate02_return", "two_faces_ratio_if_rate06")
    traces = list(operating())[1:]
    for d in (-1, 0, 1):
        thin = next(r[4] for r in traces if r[0] == "2d" and r[1] == d)
        thick = next(r[4] for r in traces if r[0] == "3b" and r[1] == -d)
        # Mass ratios inferred by scaling the 25 °C Table 1 positive and negative layers.
        wide = 56.2 + 2.8
        narrow = wide * 13.4 / 45
        rate = [(406 - y + d * 5) * 240 / (327 - 2 * d) * 0.0134 for i, y in rows("2b")]
        groups = [mean(rate[i:i + 5]) for i in range(0, 30, 5)]
        for H in (5, 10, 15, 21.2, 25, 30, 40):
            q_min = thick * (H + narrow) / (H + wide)
            yield (d, thin, thick, H, tie(thin, thick, narrow, wide), thin / q_min, q_min,
                   *groups, groups[2] / q_min)
