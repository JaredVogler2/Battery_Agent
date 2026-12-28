"""Discrete, equal-area and equal-positive-loading comparisons. Never extrapolate cycles."""
from itertools import accumulate
from core import LI, SILICIDE, read, tie

NP = ("16", "33", "67")
H = (0, 100, 150, 180, 200, 300, 500, 1000)
HEIGHTS = {"post": (37.4, 64.9, 121.4),
           "initial": (22.1, 50.2, 105.0),
           "response": (22.1, 50.2, 100.5)}


def series(k):
    return tuple(float(r[k]) for r in read("cycles.csv"))


def trajectories():
    yield ("arm", "qsum", "q100", "q100_over_1", "q100_over_2", "peak_after_1",
           "peak_cycle", "q100_over_later_peak", "sum_qin_minus_qout", "CE_gt_100_count")
    for arm in NP:
        q, ce = series("q" + arm), series("ce" + arm)
        peak = max(q[1:])
        lost = sum(v * (100 / c - 1) for v, c in zip(q, ce, strict=True))
        yield (arm, sum(q), q[-1], q[-1] / q[0], q[-1] / q[1], peak, q.index(peak) + 1,
               q[-1] / peak, lost, sum(c > 100 for c in ce))


def starts(q, h, other):
    current = ""
    changes = []
    for i, values in enumerate(zip(*(accumulate(t) for t in q), strict=True), 1):
        ratios = [v / (other + a) for v, a in zip(values, h)]
        best = NP[ratios.index(max(ratios))]
        if best != current:
            changes.append(f"{i}={best}")
            current = best
    return "|".join(changes)


def frontier():
    yield ("geometry", "formation_weight", "common_um", "tie_16_33", "tie_16_67", "tie_33_67",
           "winner_from_cycle", "Ah_L_cumulative_16", "Ah_L_cumulative_33", "Ah_L_cumulative_67",
           "ratio33_67", "mean_voltage_ratio_to_tie", "flip_q_fraction", "flip_h_um",
           "stress_min_ratio", "stress_max_ratio")
    for label, h in HEIGHTS.items():
        for first in (1, 0.5, 0):
            traj = [series("q" + arm) for arm in NP]
            q = [(s[0] * first, *s[1:]) for s in traj]
            v = [sum(s) for s in q]
            roots = [tie(v[i], v[j], h[i], h[j]) for i, j in ((0, 1), (0, 2), (1, 2))]
            for w in H:
                densities = [s * 0.020 * 1e4 / (w + t) for s, t in zip(v, h)]
                ratio = densities[1] / densities[2]
                dq = abs(ratio - 1) / (ratio + 1)
                dh = abs(v[1] * (w + h[2]) - v[2] * (w + h[1])) / (v[1] + v[2])
                stress = [(v[1] * (1 + 0.02 * d) * (w + h[2] + 3 * d)) /
                          (v[2] * (1 - 0.02 * d) * (w + h[1] - 3 * d)) for d in (-1, 1)]
                # When formation has zero weight, start at cycle 2.
                changes = starts([s[1:] if first == 0 else s for s in q], h, w)
                if first == 0:
                    changes = "|".join(str(int(p.split("=")[0]) + 1) + "=" + p.split("=")[1]
                                       for p in changes.split("|"))
                yield label, first, w, *roots, changes, *densities, ratio, 1 / ratio, dq, dh, *stress


def mass():
    yield ("case", "common_mg_tie", "ratio33_67_80mg_SSE_alone", "ratio_per_anode_Li",
           "common_Li_mg_tie", "SSE_Li_mg", "ratio_per_Li_incl_SSE", "min_area_cm2_at_3g_ml",
           "min_area_incl_90um_rest_at_3g_ml")
    a, b = (sum(series("q" + arm)) for arm in NP[1:])
    m = tie(a, b, 10, 20)
    h = tie(a, b, *HEIGHTS["post"][1:])
    w = 0.75 * 21 * LI / SILICIDE
    # Common Li held in SSE, formula weights for Li6PS5Cl and Li3InCl6.
    sse = (30 * 6 * LI / (6 * LI + 30.974 + 5 * 32.06 + 35.45)
           + 50 * 3 * LI / (3 * LI + 114.818 + 6 * 35.45))
    yield ("full", m, a * 100 / (b * 90), 2 * a / b, m * w, sse,
           a * (sse + 20 * w) / (b * (sse + 10 * w)), 800 / (h * 3), 800 / ((h - 90) * 3))


def lee_ratio():
    yield ("n", "geometry", "stress", "common_um", "SiO_sum", "Si_sum", "ratio")
    data = list(read("lee25.csv"))
    for n in (1, 10, 12):
        for s, a, b in [("pristine", 67.2, 60.5), ("after_10", 73.7, 77)]:
            for d in (-1, 0, 1):
                # Opposed ±3 px and ±1 zero, ±2 span on both series.
                A, B = [(sum((547 - float(r[k]) + 4 * f) * 200 / (157 - 2 * f) for r in data[:n]))
                        for k, f in [("SiO_y", d), ("Si_y", -d)]]
                for w in (0, 100, 200, 500):
                    yield (n, s, d, w, A, B, A / B * (w + b + 3 * d) / (w + a - 3 * d))
