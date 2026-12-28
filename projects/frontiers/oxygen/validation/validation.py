"""F19. Offline analysis of the public source pixel tables."""
import argparse
import csv
from io import StringIO
from itertools import product
from math import fsum
from pathlib import Path

from coating import area_plan, projected, shells

HERE = Path(__file__).resolve().parent


def encode(rows):
    out = StringIO()
    writer = csv.DictWriter(out, fieldnames=rows[0], lineterminator="\n")
    writer.writeheader()
    for row in rows:
        writer.writerow({k: f"{v:.8f}" if isinstance(v, float) else v for k, v in row.items()})
    return out.getvalue()


def check_or_write(tables, write=False):
    for name, rows in tables.items():
        path = HERE / name
        content = encode(rows)
        if write:
            path.write_text(content)
        elif path.read_text() != content:
            raise ValueError(f"Mismatch in {name}. Inspect the inputs before regenerating.")
        print(f"{name} {len(rows)} rows")


def read(name):
    with (HERE / name).open() as file:
        for row in csv.DictReader(file):
            yield {k: v if k in ("panel", "arm", "method") else float(v) if k == "discharge_mid" else int(v)
                   for k, v in row.items()}


# Chen et al., Fig. 3h and S10, supplied formulae and filling assumptions.
FARADAY = 96485.33212  # C / mol
NOMINAL_AH = 4.5
FILL_G_AH = 1.80
DENSITY_G_ML = 1.268
TOTAL_OXALATE_SALTS_M = 0.20
MASS_KG = 0.0575
MASS_MARGIN_KG = 0.00005
CUTOFF_V = 4.6


def salt_ah(electrons, fill=FILL_G_AH):
    """One-pass contribution from both 0.1 M salts at the assumed E/C denominator."""
    volume_l = NOMINAL_AH * fill / DENSITY_G_ML / 1000
    return volume_l * TOTAL_OXALATE_SALTS_M * electrons * FARADAY / 3600


def band(y, low_value, high_value, low_tick, high_tick, center_px=0, axis_px=0):
    """Center estimate then lower and upper corners. y grows downwards."""
    def convert(mark, low, high):
        return low_value + (high_value - low_value) * (low - mark) / (low - high)

    values = [convert(y + m * center_px, low_tick + a * axis_px, high_tick + b * axis_px)
              for m, a, b in product([-1, 1], repeat=3)]
    return convert(y, low_tick, high_tick), min(values), max(values)


def pouch_records(pixels, center_px=2, axis_px=1.5):
    for p in pixels:
        q, q_lo, q_hi = band((p["q_top"] + p["q_bottom"]) / 2, 0, 6, 1543.5, 1142.5, center_px, axis_px)
        e, e_lo, e_hi = band((p["ce_top"] + p["ce_bottom"]) / 2, 0, 1, 1543.5, 1179, center_px, axis_px)
        yield dict(cycle=p["cycle"], Q_Ah=q, Q_lo_Ah=q_lo, Q_hi_Ah=q_hi,
                   CE=e, CE_lo=e_lo, CE_hi=e_hi,
                   excess_if_dis_Ah=q * (1 / e - 1), excess_if_ch_Ah=q * (1 - e),
                   max_Wh_kg_if_dis=q_hi * CUTOFF_V / (MASS_KG - MASS_MARGIN_KG))


def imbalance(q, e, capacity):
    if capacity == "discharge":
        return q * (1 / e - 1)
    if capacity == "charge":
        return q * (1 - e)
    raise ValueError(capacity)


def delta(rows, capacity, side=0, ce_offset=0):
    """Total Qcharge-Qdischarge. Consider both capacity conventions and both signs."""
    def term(r):
        if not side:
            return imbalance(r["Q_Ah"], r["CE"] + ce_offset, capacity)
        e = (r["CE_hi"] if side < 0 else r["CE_lo"]) + ce_offset
        choices = [imbalance(q, e, capacity) for q in (r["Q_lo_Ah"], r["Q_hi_Ah"])]
        return (min if side < 0 else max)(choices)
    return fsum(term(r) for r in rows)


def lag_delta(previous, rows, side):
    """If CE_i = D_(i-1) / C_i and reported capacities are D_i."""
    vals = [(previous, rows[0]), *zip(rows[:-1], rows[1:])]
    e_key = {-1: "CE_hi", 0: "CE", 1: "CE_lo"}[side]
    end_key = {-1: "Q_hi_Ah", 0: "Q_Ah", 1: "Q_lo_Ah"}[side]
    total = -rows[-1][end_key]
    for j, (qrow, erow) in enumerate(vals):
        k = 1 / erow[e_key] - (1 if j else 0)
        if not side:
            total += k * qrow["Q_Ah"]
        else:
            total += (min if side < 0 else max)(k * qrow["Q_lo_Ah"], k * qrow["Q_hi_Ah"])
    return total


def windows(pixels):
    for center, axis in [(0, 0), (2, 1.5), (4, 2), (7, 2)]:
        all_rows = list(pouch_records(pixels, center, axis))
        for start, end in [(1, 10), (11, 20), (21, 30), (31, 40), (41, 50), (40, 49),
                           (4, 50), (1, 50)]:
            block = all_rows[start - 1:end]
            modes = ["discharge", "charge"]
            if start > 1:
                modes.append("discharge_previous")
            for capacity in modes:
                if capacity == "discharge_previous":
                    bounds = [lag_delta(all_rows[start - 2], block, side) for side in (0, -1, 1)]
                else:
                    bounds = [delta(block, capacity, side) for side in (0, -1, 1)]
                mid, low, high = bounds
                yield dict(start=start, end=end, capacity=capacity, center_px=center, axis_px=axis,
                           imbalance_Ah=mid, lower_Ah=low, upper_Ah=high,
                           lower_e_per_salt=low / salt_ah(1),
                           min_fill_g_if_carbon_only=max(0, low) / salt_ah(4) * NOMINAL_AH * FILL_G_AH)


def budget_limits(rows):
    """Capacity, correction to all CE, and fill level needed to cover a single window."""
    for capacity, e_count in product(["discharge", "charge"], (1, 4, 21)):
        allowance = salt_ah(e_count)
        for side in [0, -1]:
            observed = delta(rows, capacity, side)
            lo, hi = 0.0, 0.20
            for _ in range(60):
                mid = (lo + hi) / 2
                if delta(rows, capacity, side, mid) > allowance:
                    lo = mid
                else:
                    hi = mid
            yield dict(start=rows[0]["cycle"], end=rows[-1]["cycle"], capacity=capacity,
                       case="lower" if side < 0 else "central", electrons_per_salt=e_count,
                       allowance_Ah=allowance, imbalance_Ah=observed,
                       min_outside_Ah=max(0, observed - allowance),
                       required_EC_g_Ah=FILL_G_AH * observed / allowance,
                       CE_increase_percentage_points=100 * hi)


def trapezoid(y):
    """Unit horizontal spacing throughout."""
    return fsum(y) - (y[0] + y[-1]) / 2


def discharge_profile(trace):
    """S19. Riemann outer bounds for any decreasing curve in the illustrated bands."""
    left, right = trace[0]["x"], trace[-1]["x"]
    assert all(p["x"] == left + i for i, p in enumerate(trace))

    def voltage(y):
        return 1.5 + 3.5 * (1976.5 - y) / (1976.5 - 210)

    central = [voltage(p["discharge_mid"]) for p in trace]
    h, t = left - 540, 2513 - right
    area = trapezoid(central) + h * (4.5 + central[0]) / 2 + t * (central[-1] + 2.0) / 2
    mid_v = (central[1526 - left] + central[1527 - left]) / 2
    yield dict(extra_px=0, case="central", capacity_Ah=(2513 - 540) * 5 / (2735 - 540),
               mean_V=area / (2513 - 540), mid_V=mid_v, energy_Wh_kg=area * 5 / (2735 - 540) / MASS_KG)
    for pad in [2, 4, 8]:
        # Worst position of both y ticks for an interior voltage has the same sign.
        low = [voltage(p["bottom"] + pad + 4) for p in trace]
        high = [voltage(p["top"] - pad - 4) for p in trace]
        for i in range(1, len(low)):
            high[i] = min(high[i], high[i - 1])
            low[-1 - i] = max(low[-1 - i], low[-i])
        if any(a > b for a, b in zip(low, high)):
            raise ValueError("No decreasing discharge lies in this band")
        for side in [-1, 1]:
            cases = []
            for x0, x5, end in product([536, 544], [2731, 2739], [2506, 2520]):
                h, t = left - x0, end - right
                half = (x0 + end) // 2 - left
                # A right (left) sum bounds a decreasing integral below (above).
                if side < 0:
                    area = fsum(low[1:]) + h * low[0] + t * 2.0
                    half_v = low[half + 1]
                else:
                    area = fsum(high[:-1]) + h * CUTOFF_V + t * high[-1]
                    half_v = high[half]
                wh = area * 5 / (x5 - x0)
                cases.append(((end - x0) * 5 / (x5 - x0), area / (end - x0), half_v,
                              wh / (MASS_KG - side * MASS_MARGIN_KG)))
            cap, mean, mid_v, wh_kg = map(min if side < 0 else max, zip(*cases))
            yield dict(extra_px=pad, case="lower" if side < 0 else "upper", capacity_Ah=cap,
                       mean_V=mean, mid_V=mid_v, energy_Wh_kg=wh_kg)


def floating(rows):
    """S7 exposed stroke bounds, piecewise linear with sample positions from the raster."""
    for step in range(3):
        currents = {}
        for arm in ["control", "test"]:
            points = [p for p in rows if p["step"] == step and p["arm"] == arm]
            assert all(p["x"] == points[0]["x"] + i for i, p in enumerate(points))
            currents[arm] = []
            for case in ("mid", "low", "high"):
                samples = []
                for p in points:
                    y = {"mid": (p["top"] + p["bottom"]) / 2, "low": p["bottom"] + 6,
                         "high": p["top"] - 6}[case]
                    samples.append(100 * (1976.5 - y) / (1976.5 - 210))
                currents[arm].append(trapezoid(samples) / (len(points) - 1))
        c, c_lo, c_hi = currents["control"]
        a, a_lo, a_hi = currents["test"]
        yield dict(voltage_V=4.8 + step / 10, start_h=24 * step + 4, end_h=24 * step + 23,
                   control_uA=c, control_lo=c_lo, control_hi=c_hi, CBP_uA=a, CBP_lo=a_lo, CBP_hi=a_hi,
                   gap_uAh=19 * (c - a), gap_lo_uAh=19 * (c_lo - a_hi), gap_hi_uAh=19 * (c_hi - a_lo))



def interpolate(points, x):
    for (a, u), (b, v) in zip(points[:-1], points[1:]):
        if a <= x <= b:
            return u + (v - u) * (x - a) / (b - a)
    raise ValueError(f"Outside measured support at {x}")


def crossing(voltage, threshold):
    for (a, u), (b, v) in zip(voltage[:-1], voltage[1:]):
        if u < threshold <= v:
            return a + (b - a) * (threshold - u) / (v - u)
    raise ValueError(f"No upward crossing at {threshold}")


def integrate(points, start, end):
    """Piecewise-linear integral on a subinterval with interpolated endpoints."""
    interior = [(x, y) for x, y in points if start < x < end]
    p = [(start, interpolate(points, start)), *interior, (end, interpolate(points, end))]
    return fsum((b-a) * (u+v) / 2 for (a, u), (b, v) in zip(p[:-1], p[1:]))


def co2(rows):
    """Outlet signal in aligned activation windows. Never subtract a purported O2 yield."""
    for arm in ("control", "test"):
        if arm == "test":
            x0, x8, y5, y0, gas0 = 1490.5, 1902.5, 610.5, 1016.5, 990.5
        else:
            x0, x8, y5, y0, gas0 = 540, 2455, 210, 1976.5, 1866
        voltage, central, low, high, missing = [], [], [], [], []
        for p in (p for p in rows if p["arm"] == arm):
            t = 8 * (p["x"] - x0) / (x8 - x0)
            v = 5 * (y0 - (p["voltage_top"] + p["voltage_bottom"]) / 2) / (y0 - y5)
            voltage.append((t, v))
            top, bottom = p["co2_top"], p["co2_bottom"]
            if top < 0:
                # Central fit joins adjacent visible columns. Outer stress allows a hidden spike.
                low.append((t, 0))
                high.append((t, 15))
                missing.append(t)
            else:
                scale = 15 / (gas0 - y5)
                central.append((t, (gas0 - (top + bottom) / 2) * scale))
                low.append((t, max(0, (gas0 - bottom - 2) * scale - .5)))
                high.append((t, max(0, (gas0 - top + 2) * scale + .5)))
        for mode, a, b, pad in [("hours", 2.0, 3.5, .02), ("hours", 1.8, 3.7, .02),
                                ("volts", 4.49, 4.55, .01), ("volts", 4.49, 4.55, .02)]:
            def time(z):
                return z if mode == "hours" else crossing(voltage, z)
            start, end = time(a), time(b)
            yield dict(arm=arm, mode=mode, start=a, end=b, edge_allowance=pad, start_h=start,
                       end_h=end, start_V=interpolate(voltage, start), end_V=interpolate(voltage, end),
                       missing_columns=sum(start <= t <= end for t in missing),
                       CO2_nmol=60 * integrate(central, start, end),
                       CO2_low=60 * integrate(low, time(a + pad), time(b - pad)),
                       CO2_high=60 * integrate(high, time(a - pad), time(b + pad)))


def matched(rows):
    axes = {"Chen_2d": (0, 350, 1021.5, 611.5), "Chen_3g": (0, 400, 1543.5, 1142.5),
            "Li_9a": (100, 220, 460.5, 12.5), "Li_9b": (100, 220, 1035.5, 585.5)}
    bands = {}
    for p in rows:
        key = p["panel"], p["cycle"]
        center = (p["top"] + p["bottom"]) / 2
        width = (p["bottom"] - p["top"]) / 2 + 2
        bands.setdefault(key, {})[p["arm"]] = band(center, *axes[p["panel"]], width, 1)
    for (panel, n), pair in bands.items():
        q, q_lo, q_hi = pair["test"]
        c, c_lo, c_hi = pair["control"]
        lo_v, hi_v = (2.0, 4.8) if panel.startswith("Chen") else (2.75, 4.35)
        yield dict(panel=panel, cycle=n, test_mAh_g=q, test_lo=q_lo, test_hi=q_hi, control_mAh_g=c,
                   control_lo=c_lo, control_hi=c_hi, gap_mAh_g=q - c, gap_lo=q_lo - c_hi,
                   gap_hi=q_hi - c_lo, required_voltage_ratio=c_hi / q_lo,
                   min_voltage_to_win_V=hi_v*c_hi/q_lo, min_energy_gap_Wh_kg=lo_v*q_lo-hi_v*c_hi)


def retention(rows):
    for panel, end, reported in (("Li_9a", 400, [89.5, 80.9]), ("Li_9b", 300, [81.1, 70.1])):
        first, last = [row for row in rows if row["panel"] == panel and row["cycle"] in [1, end]]
        for arm, pct in zip(["test", "control"], reported):
            yield dict(panel=panel, arm=arm, end=end, reported_pct=pct,
                       ratio_pct=100 * last[arm + "_mAh_g"] / first[arm + "_mAh_g"],
                       ratio_lo=100 * last[arm + "_lo"] / first[arm + "_hi"],
                       ratio_hi=100 * last[arm + "_hi"] / first[arm + "_lo"],
                       implied_start_mAh_g=100 * last[arm + "_mAh_g"] / pct)


def doses():
    """P atom inventory by donor only. PF6 also supplies P. No reactivity equivalence."""
    alpo4_mass = 121.952
    for q in (0.185, 0.250, 0.2976):
        dfop = FILL_G_AH * q / DENSITY_G_ML * 100   # 0.10 M = 100 umol/mL
        yield dict(assumed_Ah_per_g_core=q, DFOP_umol_per_g=dfop, BOB_umol_per_g=dfop,
                   PF6_umol_per_g=10 * dfop, AlPO4_low_umol_per_g=0.0016e6 / alpo4_mass,
                   AlPO4_high_umol_per_g=0.0050e6 / alpo4_mass, AlPO4_eq_wt_pct=dfop * alpo4_mass / 1e4)


def tables():
    pixels = list(read("pouch_pixels.csv"))
    pouch = list(pouch_records(pixels))
    pairs = list(matched(read("matched_pixels.csv")))
    return {"chords.csv": list(projected(read("sem_pixels.csv"))),
            "shells.csv": list(shells()), "area_plan.csv": list(area_plan()),
            "co2.csv": list(co2(list(read("co2_pixels.csv")))), "pouch.csv": pouch, "windows.csv": list(windows(pixels)),
            "salt_budget.csv": list(budget_limits(pouch[40:])),
            "energy.csv": list(discharge_profile(list(read("profile_pixels.csv")))),
            "holds.csv": list(floating(list(read("hold_pixels.csv")))), "matched.csv": pairs,
            "retention.csv": list(retention(pairs)), "donors.csv": list(doses())}


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--write", action="store_true", help="regenerate derived tables")
    check_or_write(tables(), cli.parse_args().write)
