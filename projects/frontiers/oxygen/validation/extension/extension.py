"""Offline energy, conversion and sensitivity checks on independent published full cells."""
import argparse
import csv
from io import StringIO
from pathlib import Path

from voltage_profile import ETA, peak_watts

HERE = Path(__file__).resolve().parent


def encoded(rows):
    buf = StringIO()
    out = csv.DictWriter(buf, fieldnames=rows[0], lineterminator="\n")
    out.writeheader()
    for r in rows:
        out.writerow({k: f"{v:.9f}" if isinstance(v, float) else v for k, v in r.items()})
    return buf.getvalue()


def check(name, rows, write=False):
    path, content = HERE / name, encoded(rows)
    if write:
        path.write_text(content)
    elif path.read_text() != content:
        raise ValueError(f"{name} needs review")
    print(name, len(rows), "rows")


def read(name="measurements.csv"):
    with (HERE / name).open() as f:
        return [{k: v if k in ("study", "protocol", "unit") or not v
                 else int(v) if k in ("cycle", "discharge_n", "cycles") else float(v)
                 for k, v in row.items()} for row in csv.DictReader(f)]


def stage_bounds(r, eta):
    """Sharp lower (chord) and upper (Jensen) bounds for constant stage efficiency."""
    if not 0 < eta <= 1:
        raise ValueError("invalid stage efficiency")
    tail, m = r["tail"], r["deficit"]
    if not tail:
        return 0., 0.
    zm = 1 - max(r["vmin"], r["discard_below_V"]) / r["bus_V"]
    if not 0 <= m <= tail * zm + 1.e-7:
        raise ValueError("infeasible deficit")
    return m / (eta + (1 - eta) * zm), m / (eta + (1 - eta) * m / tail)


def usable(r, eta=ETA, reserve=.02, bound="model"):
    """Wh delivered by high path and series-injected tail after overhead."""
    if bound == "model":
        if eta != ETA:
            raise ValueError("stage integral was measured only at the primary eta")
        stage = r["stage_in"]
    elif bound in ("lower", "upper"):
        low, high = stage_bounds(r, eta)
        stage = high if bound == "lower" else low
    else:
        raise ValueError(bound)
    return (1 - reserve) * (r["high"] + r["tail"] - stage * (1 - eta))


def primary(r):
    return r["bus_V"] == 3 and not r["discard_below_V"]


def comparisons(rows):
    baselines = {(r["study"], r["cycle"]): r for r in rows if r["protocol"] == "4330"}
    for d in rows:
        if d["protocol"] != "4320" or not primary(d):
            continue
        s = baselines[d["study"], d["cycle"]]
        scale = s["implied_mass_g"] / d["implied_mass_g"] if d["implied_mass_g"] else 1
        yield dict(study=d["study"], cycle=d["cycle"], unit=d["unit"],
                   deep=d["discharge"], shallow=s["discharge"],
                   deep_high=d["high"], shallow_high=s["high"],
                   full_gap=d["discharge"] - s["discharge"], high_gap=d["high"] - s["high"],
                   high_gap_pct=100 * (d["high"] / s["high"] - 1),
                   rescaled_high_gap_pct=100 * (scale * d["high"] / s["high"] - 1) if d["implied_mass_g"] else "",
                   extra_tail=d["tail"] - s["tail"],
                   deep_out_in=d["discharge"] / d["charge"] if d["charge"] else "",
                   shallow_out_in=s["discharge"] / s["charge"] if s["charge"] else "")


def converters(rows):
    for r in rows:
        if r["study"] == "SongRHT" or r["protocol"] == "4330":
            continue
        full, tail = r["discharge"], r["tail"]
        lo = usable(r, bound="lower")
        hi = usable(r, bound="upper")
        model = usable(r)
        boost = .98 * (r["high"] + .95 * tail)
        # Reserve applied to both paths here. Compare also against lossless direct bypass.
        yield dict(study=r["study"], cycle=r["cycle"], protocol=r["protocol"], unit=r["unit"],
                   bus_V=r["bus_V"], discard_below_V=r["discard_below_V"], tail_pct=100 * tail/full,
                   processed_pct=100 * r["stage_in"] / full,
                   usable=model, low=lo, high=hi, band_pct=100 * (hi - lo) / full,
                   usable_fraction=model/full, boost95=boost, saving=model - boost,
                   full_break_even_pct=100 * (1 - (1 - ETA) * r["stage_in"] / tail),
                   extra_loss_limit_pct=100 * (model - boost) / full,
                   margin_vs_no_overhead_boost_pct=100 * (model / (boost / .98) - 1),
                   tail_minutes_at_11p7A=60*r["tail_capacity"]/11.7 if r["study"] == "Song40" else "")


def sensitivity(rows):
    baselines = {(r["study"], r["cycle"]): r for r in rows if r["protocol"] == "4330"}
    for d in rows:
        if d["study"] not in ("Song40", "Song1p5") or d["protocol"] != "4320":
            continue
        s = baselines[d["study"], d["cycle"]]
        shallow = s["discharge"]
        scale = s["implied_mass_g"] / d["implied_mass_g"] if d["implied_mass_g"] else 1
        for eta, reserve in ((.85, .02), (.70, .04), (.60, .08)):
            low = usable(d, eta, reserve, "lower")
            high = usable(d, eta, reserve, "upper")
            # Low considers an optional relative perturbation of each energy scale.
            margin = low / shallow
            delivered_power_ratio = margin * s["end_capacity"] / d["end_capacity"]
            full_boost = (1 - reserve) * (d["high"] + .95 * d["tail"])
            yield dict(study=d["study"], cycle=d["cycle"], bus_V=d["bus_V"],
                       discard_below_V=d["discard_below_V"], eta=eta, reserve=reserve,
                       lower_gain_pct=100 * (margin - 1), upper_gain_pct=100 * (high/shallow - 1),
                       gain_scaled_pct=100 * (scale * margin - 1) if d["implied_mass_g"] else "",
                       avg_discharge_power_gain_pct=100 * (delivered_power_ratio - 1),
                       conventional_boost95_gain_pct=100 * (full_boost / shallow - 1),
                       gain_1pct_errors=100 * (margin * .99/1.01 - 1),
                       gain_2pct_errors=100 * (margin * .98/1.02 - 1),
                       extra_output_per_extra_input=(low - shallow)/(d["charge"] - s["charge"]),
                       out_over_in=low / d["charge"], comparison_out_over_in=shallow / s["charge"],
                       opposing_scale_error_to_5pct=(margin - 1.05)/(margin + 1.05))


def hardware():
    for bus, floor in [(3., 2.), (3., 2.5), (3.1, 2.)]:
        for eta in (.85, .70):
            active = 16 * peak_watts(floor, bus, 11.7, eta)
            whole = 16 * bus * 11.7
            z = 1 - floor/bus
            out = .98 * 16 * 11.7 * floor / (1 + (1/eta - 1) * z)
            yield dict(series=16, bus_V=16*bus, floor_V=16*floor, eta=eta,
                       stage_input_peak_W=active, conventional_input_peak_W=whole,
                       fraction_of_full_stage=active/whole, output_at_floor_W=out,
                       battery_A_for_550W_at_floor=550*11.7/out)


def cumulative(throughput):
    """Worst case at minimum voltage. No assumed tail fraction on unobserved cycles."""
    for t in throughput:
        total = t["positive_kWh_per_kg"]
        ref = t["shallow_kWh_per_kg"]
        for eta, reserve in ((.85, .02), (.70, .04)):
            lower = total * (1-reserve) * eta / (1 - (1-eta) * (2/3))
            conventional = total * (1-reserve) * .95
            yield dict(**t, eta=eta, reserve=reserve, lower_kWh_per_kg=lower,
                       upper_kWh_per_kg=total * (1-reserve), boost95_lower_kWh_per_kg=conventional,
                       lower_gain_pct=100*(lower/ref-1) if ref else "",
                       opposing_scale_error_to_5pct=(lower-1.05*ref)/(lower+1.05*ref) if ref else "",
                       gain_3pct_errors=100*(lower*.97/(ref*1.03)-1) if ref else "")


def tables(rows):
    return {"comparisons.csv": list(comparisons(rows)), "conversion.csv": list(converters(rows)),
            "sensitivity.csv": list(sensitivity(rows)), "hardware.csv": list(hardware()),
            "cumulative.csv": list(cumulative(read("throughput.csv")))}


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--write", action="store_true", help="overwrite derived tables")
    args = cli.parse_args()
    for name, result in tables(read()).items():
        check(name, result, args.write)
