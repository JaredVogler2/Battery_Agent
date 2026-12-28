"""Cross-check the accounting against Ham et al. figures."""
from core import AREA, ENDPOINTS, F, SI, LI, read


def energies(m, ncm=False, kim=False):
    """Step envelopes for constant axis calibration errors.

    Discharge voltage decreases with charge. Moving any step to later
    capacity increases its integral. Move all steps together to each extreme.
    """
    name, key, x0, span, unit, y0, height = (
        ("ncm.csv", "preload_x", 69, 298, 250, 839, 241) if ncm
        else ("s11.csv", "active_LCO_mg", 124, 451, 12, 430, 370))
    if kim:
        name, key = "kim.csv", "temp_C"
        x0, span, unit, y0, height = {25: (107, 447, 12, 408, 325),
                                     50: (108, 464, 14, 392, 356)}[m]
    points = [(float(row["discharge_x"]), float(row["discharge_y"]))
              for row in read(name) if int(row[key]) == m]
    if (len(points) < 2 or points[0][0] != x0 or points[-1][1] != y0 or
            any(a[0] >= b[0] or a[1] > b[1] for a, b in zip(points, points[1:]))):
        raise ValueError("Non-monotone or missing discharge data")
    for d in (-1, 0, 1):
        # ±2 (Kim ±3) px measured x, ±4 px measured y, axis origin ±1
        # & span ±2. First point fixed at zero charge.
        dx = 4 if kim else 3
        q = [0.0] + [max(0, (u - x0 + dx * d) * unit / (span - d * 2)) for u, v in points[1:]]
        volts = [2 + max(0, y0 - v + 5 * d) * 2.5 / (height - d * 2) for u, v in points]
        volts[-1] = 2.0
        if d == 1:
            # Include any untraced initial part up to the axis ceiling.
            volts[0] = 4.5
        energy = sum((b - a) * ((v + w) / 2 if d == 0 else w if d < 0 else v)
                     for a, b, v, w in zip(q, q[1:], volts, volts[1:]))
        yield q[-1], energy


def transfer():
    yield ("figure", "positive", "x", "mg_active", "axis", "nu", "q_in_axis",
           "q_out_axis", "read_ice", "q_in_mAh", "empty_mAh", "net_mAh", "net_over_in",
           "net_over_in_low", "net_over_in_high", "net_over_design", "max_CAM_mg_for_net")
    for row in read("ham.csv"):
        x = float(row["Li_per_Si"])
        w = float(row["loading_mg"] or 0)
        design = float(row["design_mAh_cm2"] or 0)
        a = row["axis"]

        def measure(col, d=0):
            return ((float(row[col + "_x"]) - float(row["origin_x"]) + 4 * d) *
                    float(row["span_units"]) / (float(row["span_px"]) - 2 * d))

        mult = {"area": AREA, "mass": w / 1000, "normalized": 0}[a]
        qi = measure("charge")
        qo = measure("discharge")
        for v in ENDPOINTS:
            # Ham specifies 5 mg of Si, excluding the Li additive.
            f = 0.005 * F / SI
            cap = (v - x) * f
            rat = [cap / mult / measure("charge", d) if mult else "" for d in (0, 1, -1)]
            yield (row["source"], row["cathode"], x, w or "", a, v, qi, qo, qo / qi,
                   qi * mult if mult else "", v * f, cap, *rat,
                   cap / (design * AREA) if design else "", cap * 1000 / qi if a == "mass" else "")


def integrated():
    yield ("LCO_mg", "stress", "mAh_cm2_out", "mWh_cm2", "mWh_cell", "Wh_kg_CAM",
           "budget_mg_for_236", "budget_um_for_947", "Wh_kg_max_with_75mg_separator")
    for m in (22, 42, 57):
        for status, (q, e) in zip(("low", "center", "high"), energies(m), strict=True):
            cell = e * AREA
            yield (m, status, q, e, cell, 1000 * cell / m, 1000 * cell / 236, 10000 * e / 947,
                   1000 * cell / (m + 75 + 5 * (1 + LI / SI)))
