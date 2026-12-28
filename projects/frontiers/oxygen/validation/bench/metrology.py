"""Pretest discrimination limits at displayed nominal readings. No device I/O."""
import argparse
import csv
from bench import HERE
from replay_bench import table


def control_min():
    """50 V trim, 1% tolerance, full ripple and allowed wiring drop."""
    return 50*.99 - .15 - .24


def control_rating(v):
    """SD-1000L chart knots, conservative horizontal reading between ticks."""
    if not 19 <= v <= 72:
        raise ValueError("input outside range")
    return 1008 * (.7 if v < 24 else .8 if v < 36 else .9 if v < 48 else 1.)


def source_limit(energy, hours, amps, direction):
    """9115/B readback extrema, assuming the nominal constant amps is displayed."""
    d = direction
    return ((energy/amps+d*.03*hours)/(1-d*.0002) *
            (amps+d*.06)/(1-d*.001))


def load_limit(energy, hours, direction):
    """8614/B power readback extrema. No averaging away absolute error."""
    d = direction
    return (energy + d*3*hours)/(1-d*.002)


def interval(row, reference, active, normalize):
    """Difference in reserve-adjusted output Wh, treating overhead as known."""
    ein = row["active_Wh" if active else "source_Wh"]
    h = row["active_h" if active else "hours"]
    i = row["source_A"]
    tail = row["tail_Wh"]
    stepped = ein - row["guard_loss_Wh"] - tail*(1-row["curve_pct"]/100)
    peer = ein - tail*(1-reference)

    def delivered(e, d):
        y = load_limit(e, h, d)
        return y*ein/source_limit(ein, h, i, -d) if normalize else y

    return tuple(.98*(delivered(stepped, d) - delivered(peer, -d)) - row["overhead_Wh"]
                 for d in (-1, 1))


def comparisons():
    with (HERE/"results.csv").open() as f:
        for raw in csv.DictReader(f):
            if raw["first"] == "4" or not raw["curve_pct"]:
                continue
            r = {k: float(x) for k,x in raw.items() if k not in ("study", "arm")}
            for ref in (95, 98):
                delta = r[f"vs{ref}_Wh"]
                row = dict(cycle=raw["cycle"], A=r["source_A"], peer_pct=ref, delta_Wh=delta,
                           active_budget_W=abs(delta)/(2*.98*r["active_h"]))
                for key, active, norm in (("full", False, False), ("active", True, False),
                                          ("normalized", True, True)):
                    row[key+"_lo_Wh"], row[key+"_hi_Wh"] = interval(r, ref/100, active, norm)
                yield row


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    content = table(list(comparisons()))
    path = HERE / "readback.csv"
    if parser.parse_args().write:
        path.write_text(content)
    elif path.read_text() != content:
        raise ValueError("table mismatch")
    print("Readback study verified.")
