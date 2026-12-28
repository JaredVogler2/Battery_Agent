"""Write or verify the numerical record. Calculations use rational arithmetic."""
import argparse
import csv
from dataclasses import replace
from fractions import Fraction as F
from io import StringIO
from itertools import product

from alloy import (ASSAYS, FEED_LI, FEED_SI, HERE, K, LI, LOADINGS, NAMED, RATIOS,
                   RETAINED, RHI, RLO, SI, X0, atoms_per_si, closest_ratio,
                   inventory, li_fraction, pairs, read, robust_window, uncertainty, witness)
from coupled import (C_POS, X17, Y0, admissible_stock, limits, matches, match,
                     min_endpoint, min_ratio)
from target import Target, frontier
from stack import stack_rows, design_rows
from assay import adapted_cases, tolerances
from sorter import choices, trial_bins

DRY = RATIOS["dry"]
X44 = F("4.4")
POINTS = read()
BANDS = [row.band() for row in POINTS]
REAL = ("named", "retained")


def basics():
    yield "parameter value unit"
    yield "Li_charge", K, "mAh/g_Li"
    yield "Li_per_Si_feed", atoms_per_si(RETAINED), "atom_ratio"
    yield "Li_per_Si_min_round", atoms_per_si(F(".435")/(F(".435")+F(".3755"))), "atom_ratio"
    yield "Li_unassigned_at_3.75", FEED_LI - FEED_SI * X0 * LI / SI, "g_per_batch"
    yield "Li_unassigned_at_4.4", FEED_LI - FEED_SI * X44 * LI / SI, "g_per_batch"
    yield "positive_initial", Y0 * C_POS, "mAh/g_oxide"
    yield "positive_additional_to_1", (1-Y0) * C_POS, "mAh/g_oxide"
    for name in REAL:
        p = ASSAYS[name]
        yield name + "_Li", p, "mass_fraction_in_alloy"
        yield name + "_max_f_3.75", NAMED / p, "mass_fraction_in_active"
    for label, (m, n) in LOADINGS.items():
        yield label + "_pos", m, "mg"
        yield label + "_neg", n, "mg"
        yield label + "_r", n/m, "g_neg/g_pos"
    for x in (X17, F("4.20")):
        f = match(F(".125"), X0, x)
        yield f"match_B_x{float(x):.2f}", f, "mass_fraction_in_active"
        yield f"at_11.8_minus_B_x{float(x):.2f}", K*DRY*li_fraction(x)*(F(".118")-f), "mAh/g_pos"
    yield "Iwamura_1219_minus_1007_scale_C", 212*DRY*match(F(".125"), X0, X17), "mAh/g_pos"


def differences():
    yield "basis stock start end min_D_increase max_extra_Li min_other_increase"
    for (key, r), (name, p) in product(RATIOS.items(), ASSAYS.items()):
        for a, b, gap in pairs(BANDS, p, r, r):
            d = b.dlo - a.dhi
            yield key, name, a.label, b.label, d, d-gap, gap


def slacks():
    yield ("basis stock additive_each fractional_each binding_additive_start "
           "binding_additive_end min_ratio_spread_if_r_can_fall_to_low")
    for (key, r), (name, p) in product(RATIOS.items(), ASSAYS.items()):
        s = closest_ratio(BANDS, p, RLO, r)
        yield key, name, *uncertainty(BANDS, p, r, r), 1/s if s else None


def paths():
    yield "change stock row f D ratio S D_minus_S"
    for name, p in ASSAYS.items():
        s = closest_ratio(BANDS, p)
        q, u, _, _ = uncertainty(BANDS, p, RHI, RHI)
        for why, low, a, b in [("ratios", RHI*s, 0, 0), ("D_absolute", RHI, q, 0),
                               ("D_relative", RHI, 0, u)]:
            for w in witness(BANDS, p, low, RHI, a, b):
                yield why, name, w.label, w.f, w.d, w.ratio, w.stock, w.residual


def stocks():
    yield ("basis stock x_max row f D x_initial S N G positive_supply extra_to_1 "
           "max_no_sink max_open_sink min_q_at_min_sink min_sink min_ratio_no_sink "
           "min_x_no_sink min_y_no_sink")
    for (key, r), name, x, row in product(RATIOS.items(), REAL, (X0, X44), POINTS):
        p, d, f = ASSAYS[name], row.d, row.f
        inv = inventory(f, p, r, x)
        t = limits(f, p, r, x)
        y = Y0 + max(F(0), d - min(t.supply, inv.room)) / C_POS
        if d > min(inv.capacity, inv.stock + t.supply):
            y = None
        yield (key, name, x, row.label, f, d, inv.x_initial, inv.stock, inv.capacity,
               inv.room, t.supply, t.extra, t.ceiling(), t.ceiling(t.supply),
               *(t.required(d) or (None, None)), min_ratio(f, p, d, x),
               min_endpoint(f, p, r, d), y)


def fits():
    yield "basis x_max oxide_fraction loss_budget min_p max_p compatible_named compatible_feed"
    for (k, r), x, oxide, budget in product(RATIOS.items(), (X0, X44),
                                             (F(1), F(".95")), (F(0), F(20), F(40))):
        regions = [admissible_stock(i.f, r, i.d, x, oxide=oxide, loss_cap=budget)
                   for i in POINTS]
        both = [None, None, False, False]
        if all(regions):
            lo, hi = max(i[0] for i in regions), min(i[1] for i in regions)
            if lo <= hi:
                both = [lo, hi, lo <= NAMED <= hi, lo <= RETAINED <= hi]
        yield k, x, oxide, budget, *both


def paired():
    yield "blend f alloy_x Li_mass_share Li_per_Si S_dry rho_alloy_g_cm3 volume_cm3_g alloy_volume_share"
    yield from matches()


def stress():
    yield ("assumed_relative_error low_pair_min_gain low_pair_max_change_stock "
           "low_pair_min_drop_withheld high_f_highest_room high_f_min_diverted "
           "match_BC_max_abs_elemental_charge_mismatch match_BC_net_threshold")
    a, b, hi = BANDS[1], BANDS[2], BANDS[5]
    for pct in range(6):
        h = F(pct, 100)
        rhi, rlo = DRY*(1+h), DRY*(1-h)
        gain = b.dlo-a.dhi-4  # independent 2 mAh/g on top of display rounding
        shift = K * (b.fhi*rhi*RETAINED - a.flo*rlo*NAMED)
        u = limits(hi.flo, RETAINED*(1-h), rhi, x=F("3.8"), y=F("1.01"))
        needed = hi.dlo-2-u.room-u.extra
        # Weighing within 0.0005 of target, assays and loading within h relative.
        base = [row for row in matches() if row[0] in ("B", "C")]
        low = [K*rlo*(v[1]-F(".0005"))*li_fraction(v[2])*(1-h) for v in base]
        high = [K*rhi*(v[1]+F(".0005"))*li_fraction(v[2])*(1+h) for v in base]
        bound = max(high[0]-low[1], high[1]-low[0])
        yield (h, gain, shift, gain-shift-2, u.room, max(F(0), needed),
               bound, bound+4+2)


def screening():
    yield ("basis x_max negative_only_min_f negative_only_max_f "
           "positive_return_at_q149 positive_feasible_at_q149")
    for (key, r), x in product(RATIOS.items(), (X0, X44)):
        w = robust_window(r, NAMED, RETAINED, x, F(149), F(200), F(245))
        pos = 149 + C_POS * (1-Y0)
        yield key, x, *(w or (None, None)), pos, pos >= 245


def targets():
    yield ("case a b beta min_ratio first_f_at_min_ratio dry_min_f dry_max_f "
           "wet_min_f wet_max_f reject_reason")
    t = Target()
    cases = [("trial", t), ("wide_input", replace(t, q_lo=F(149), q_hi=F(200), oxide=F(1))),
             ("less_oxide", replace(t, oxide=F(".94"))),
             ("lower_return", replace(t, eta=F(".8"))),
             ("assayed_named", replace(t, p_hi=NAMED)),
             ("assayed_retained", replace(t, p_lo=RETAINED)),
             ("3.5_Li_per_Si", replace(t, x=F("3.5"))),
             ("4.4_Li_per_Si", replace(t, x=X44)),
             ("release_40", replace(t, alpha=F(".40"))),
             ("usable_60", replace(t, usable=F(".60"))),
             ("release_60_usable_80", replace(t, alpha=F(".6"), usable=F(".8"))),
             ("complete", replace(t, alpha=F(1), usable=F(1), eta=F(1)))]
    for name, case in cases:
        yield (name, *case.budgets(), *(case.smallest() or (None, None)),
               *(case.interval(DRY) or (None, None)),
               *(case.interval(RATIOS["wet"]) or (None, None)), case.rejection())


def margins():
    yield ("ratio_relative_floor f positive_supply positive_return "
           "negative_return negative_room minimum_release minimum_usable")
    t = Target()
    for u, f in product(map(F, ("1", ".99", ".95", ".93")),
                        map(F, (".50", ".545", ".625"))):
        r = u * DRY
        a, b, beta = t.budgets()
        yield (u, f, *t.margins(r, f), t.alpha*a/(r*(f-t.delta)),
               t.usable*b/(r*(1-beta*(f+t.delta))))


def bounds():
    yield ("basis oxide_fraction extractable y_max spread positive_ceiling best_output "
           "nominal_f_lo nominal_f_hi q_high_at_left")
    for key, oxide, e, y, width in product(("dry", "wet"), (F(".95"), F(1)),
                                          map(F, ("1", ".95", ".90", ".80")),
                                          map(F, ("1", ".95", ".90")), (0, 20, 40)):
        t = Target(oxide=oxide, y=y, q_lo=F(190-width))
        a = frontier(t, RATIOS[key], e)
        yield (key, oxide, e, y, width, a.positive_bound, a.output,
               a.left, a.right, a.q_high_left)


TABLES = (basics, differences, slacks, paths, stocks, fits, paired, stress, screening, targets, margins, bounds, stack_rows, design_rows, adapted_cases, tolerances, choices, trial_bins)


def table(gen):
    def field(x):
        if x is None:
            return ""
        return "%.9f" % x if isinstance(x, F) else x

    reader = gen()
    names = next(reader).split()
    sink = StringIO()
    out = csv.writer(sink, lineterminator="\n")
    out.writerow(names)
    for row in reader:
        if len(row) != len(names):
            raise ValueError(row)
        out.writerow([field(x) for x in row])
    return sink.getvalue()


def run(write=False):
    for gen in TABLES:
        path = HERE / (gen.__name__ + ".csv")
        content = table(gen)
        if write:
            path.write_text(content)
        elif path.read_text() != content:
            raise ValueError("different result " + path.name)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--write", action="store_true")
    run(parser.parse_args().write)
    print("Recomputed", len(TABLES), "tables.")
