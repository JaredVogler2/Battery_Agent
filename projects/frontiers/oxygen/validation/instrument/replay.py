"""Build and exercise the read-only meter. Author workbooks stay outside Git."""
import argparse
import csv
from io import StringIO
from itertools import pairwise
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
EXT = HERE.parent / "extension"
sys.path.insert(0, str(EXT))
import voltage_profile as reference

PJ_PER_WH = 3_600_000_000_000_000
UAS_PER_AH = 3_600_000_000
CFLAGS = ["-std=c99", "-Os", "-pedantic", "-Wall", "-Wextra", "-Wconversion", "-Werror"]


def build(folder, flags=()):
    binary = Path(folder) / "meter"
    subprocess.run([os.environ.get("CC", "cc"), *CFLAGS, *flags, "monitor.c", "stream.c",
                    "-o", str(binary)], cwd=HERE, check=True)
    return binary


def transmit(meter, records, mode="q", endpoint=2):
    content = "".join("%d,%d,%d,%d\n" % r for r in records)
    result = subprocess.run([meter, mode, str(endpoint), str(len(records))],
                            input=content, text=True, capture_output=True)
    if result.returncode:
        if result.stdout or not result.stderr.startswith("rejected "):
            raise RuntimeError(result)
        return result.stderr.split()[1], None
    row, = csv.DictReader(StringIO(result.stdout))
    return "ok", {k: int(v) for k, v in row.items()}


def synchronize(dis, ma):
    """Reconstruct elapsed time from Q and the reported current. No raw clock is supplied."""
    if dis[0][0] > 0:
        dis = [(0., dis[0][1]), *dis]
    records = []
    prev = -1
    for q, v in dis:
        charge = round(q * UAS_PER_AH)
        ms = max(prev+1, round(charge / ma))
        records.append((ms, ms, round(1e6 * v), charge))
        prev = ms
    return records


def perturb(records, case):
    if case.startswith("stride"):
        k = int(case[6:])
        return records[:-1:k] + records[-1:]
    if case == "current":
        return [records[0]] + [(b[0], b[1], b[2], round((b[3]-a[3])/(b[0]-a[0])))
                               for a, b in pairwise(records)]
    out = []
    for j, (t, vt, v, q) in enumerate(records):
        if case == "timestamp" and j:
            vt += 1
        elif case == "lag1" and 0 < j < len(records)-1:
            v = records[j-1][2]
        elif case == "saw5mV":
            v += 5000 if j % 2 else -5000
        elif case == "bias5mV":
            v += 5000
        elif case == "scaleQ1":
            q = round(q * 1.01)
        out.append((t, vt, v, q))
    return out


def stress(row, case, record_count, status, sample):
    out = {k: row[k] for k in ("study", "cycle", "protocol")}
    out.update(case=case, samples=record_count, status=status)
    for key, unit, multiplier in [
            ("energy_pJ", "energy_error_mWh", 1000/PJ_PER_WH),
            ("tail_pJ", "tail_error_mWh", 1000/PJ_PER_WH),
            ("moment_pJ", "moment_error_mWh", 1000/PJ_PER_WH),
            ("series_low_uWh", "series_lower_change_mWh", .001),
            ("boost_low_uWh", "boost_lower_change_mWh", .001),
            ("adv95_low_uWh", "guard_change_mWh", .001),
            ("crossings", "crossing_change", 1)]:
        out[unit] = (sample[key] - row[key]) * multiplier if sample else ""
    return out


def verify(row, dis):
    # Independent floating integration on original sample values, before encoding.
    r = reference.reduce_profile(dis)
    energy = reference.terminal(dis)
    series = .98 * (energy - .15 * r["stage_in"])
    boost = .98 * (energy - .05 * r["tail"])
    for name, expected in (("series", series), ("boost", boost)):
        if not row[name+"_low_uWh"] <= 1e6 * expected <= row[name+"_high_uWh"]:
            raise ValueError((name, row, expected))
    return {**{k: row[k] for k in ("study", "cycle", "protocol")},
            "E_error_nWh": 1e9 * (row["energy_pJ"]/PJ_PER_WH - energy),
            "T_error_nWh": 1e9 * (row["tail_pJ"]/PJ_PER_WH - r["tail"]),
            "M_error_nWh": 1e9 * (row["moment_pJ"]/PJ_PER_WH - r["deficit"]),
            "series_reference_Wh": series, "boost_reference_Wh": boost,
            "series_span_uWh": row["series_high_uWh"] - row["series_low_uWh"],
            "boost_span_uWh": row["boost_high_uWh"] - row["boost_low_uWh"]}


def public(meter, cache):
    import source
    source.sources(cache)
    rows, precision, stress_tests = [], [], []
    for study, cycle, mode, unit, _, dis, _ in source.profiles(cache):
        if unit != "Wh":
            continue  # no assumed electrode mass for mass-specific curves
        records = synchronize(dis, 11700 if study == "Song40" else 700)
        end = 3 if mode == "4330" else 2
        status, item = transmit(meter, records, endpoint=end)
        if status != "ok":
            raise ValueError((study, cycle, mode, status))
        row = dict(study=study, cycle=cycle, protocol=mode, **item)
        rows.append(row)
        precision.append(verify(row, dis))
        for case in ("current", "stride2", "stride4", "stride8", "stride16",
                     "timestamp", "lag1", "saw5mV", "bias5mV", "scaleQ1"):
            trace = perturb(records, case)
            status, item = transmit(meter, trace, "i" if case == "current" else "q", end)
            stress_tests.append(stress(row, case, len(trace), status, item))
    return {"replay.csv": rows, "precision.csv": precision, "stress.csv": stress_tests}


def overhead(rows):
    """Hypothetical matched 16S string. Extra losses are load-side equivalents."""
    for r in rows:
        if r["protocol"] == "4330":
            continue
        hours = r["elapsed_ms"] / 3.6e6
        active = r["tail_us"] / 3.6e9
        worst_active = r["possible_tail_ms"] / 3.6e6
        best_active = r["safe_tail_ms"] / 3.6e6
        i2_h = r["i2_mA2ms"] / 3.6e12
        extra_r = .002 * i2_h
        active_cost = .8 * active + extra_r + .05 * r["crossings"] / 3600
        r_error = .002 * r["samples"] / 3.6e12
        cost_error = r_error + .8 * r["crossings"] / 3.6e9
        worst_cost = .8 * worst_active + extra_r + r_error + .05 * r["possible_crossings"] / 3600
        best_cost = .8 * best_active + max(0, extra_r-r_error)
        loss = r["loss_high_uWh"] / 1e6
        least_loss = r["loss_low_uWh"] / 1e6
        t = r["tail_pJ"] / PJ_PER_WH
        advantage = 16 * (r["series_low_uWh"]-r["boost_high_uWh"]) / 1e6
        terr = (r["samples"] + 1500000 * r["crossings"]) / PJ_PER_WH
        guard = 16 * r["adv95_low_uWh"] / 1e6
        yield dict(study=r["study"], cycle=r["cycle"], protocol=r["protocol"],
                   hours=hours, active_hours=active, i2_A2h=i2_h,
                   extra_resistive_Wh=extra_r, advantage95_lower_Wh=advantage,
                   guard95_lower_Wh=guard, idle_W_limit95=(guard-worst_cost)/hours,
                   net95_lower_Wh=advantage-active_cost-cost_error-.5*hours,
                   guarded95_lower_Wh=guard-worst_cost-.5*hours,
                   guarded95_upper_Wh=16*r["adv95_high_uWh"]/1e6-best_cost-.5*hours,
                   off_only95_upper_Wh=16*r["adv95_high_uWh"]/1e6-best_cost-.5*best_active,
                   base20mW95_lower_Wh=guard-worst_cost-.02*hours,
                   nominal98_lower_Wh=16*.98*(.02*(t-terr)-loss)-active_cost-cost_error-.5*hours,
                   nominal98_upper_Wh=16*.98*(.02*(t+terr)-least_loss)-active_cost+cost_error-.5*hours,
                   boost_parity_pct=100*(1-(loss+(active_cost+.5*hours)/(16*.98))/t))


def stored():
    with (HERE / "replay.csv").open() as f:
        return [{k: v if k in ("study", "protocol") else int(v) for k, v in r.items()}
                for r in csv.DictReader(f)]


def encoded(rows):
    stream = StringIO()
    w = csv.DictWriter(stream, fieldnames=rows[0], lineterminator="\n")
    w.writeheader()
    for row in rows:
        w.writerow({k: f"{v:.6f}" if isinstance(v, float) else v for k, v in row.items()})
    return stream.getvalue()


def check(tables, write=False):
    for filename, rows in tables.items():
        if write:
            (HERE / filename).write_text(encoded(rows))
        elif (HERE / filename).read_text() != encoded(rows):
            raise ValueError(filename + " differs")
        print(filename, len(rows), "rows")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--source", type=Path, help="workbook cache prepared by ../extension/source.py")
    cli.add_argument("--write", action="store_true", help="replace the calculated tables")
    args = cli.parse_args()
    with TemporaryDirectory() as d:
        binary = build(d)
        for mode, name in (("q", "demo_charge.csv"), ("i", "demo_current.csv")):
            with (HERE / name).open() as demo:
                subprocess.run([binary, mode, "2", "5"], stdin=demo, check=True)
        outputs = public(binary, args.source) if args.source else {}
        raw = outputs["replay.csv"] if args.source else stored()
        outputs["overhead.csv"] = list(overhead(raw))
        check(outputs, args.write)
