"""Recompute the cohort grid table and continuous-history witnesses."""
import csv
from dataclasses import replace
from io import StringIO
from grid import R, HERE, zhang
from histories import Paths


def clearance(w, n):
    """Inner continuous fixed width and margins in drift (s) and meter (mAh).

    Used only for the nontrivial Zhang parameter values. The common path
    must span the whole prior for the equality claim.
    """
    A, B = w.A, w.B
    k = B/A
    gain = sum(k**i for i in range(n))/A
    shift = 2*w.j+(2-A-B)*w.D
    cost = (w.b-k**n*w.a+gain*shift)/(1+(2-A)*gain)
    margin = (w.d-cost)*(1/gain+2-A)
    return cost, 3600*margin/(2*w.g.L), 1000*margin/(2*(2-A-B))


def pack(w, band, n):
    """n+1 disjoint open separating intervals at the n-assay price."""
    d = clearance(w, n)[0]
    w = replace(w, d=d)
    v = w.a
    for i in range(n+1):
        hmin, hmax = w.age(w.X(v)), w.age(w.Y(v))
        if hmin >= hmax or (i and previous != hmax):
            raise ArithmeticError("Open intervals should touch")
        pair = Paths(w, band, w.base(), v)
        yield pair, hmin, hmax
        previous = hmin
        if i < n:
            v = (w.X(v)-w.Y(0))/w.A
    if v+d != w.b:
        raise ArithmeticError("The last pair must end at the top")


def fmt(v):
    return f"{float(v):.9f}"


def count(n):
    return "impossible" if n is None else n


def tables():
    outputs = {}

    def table(key, header):
        out = StringIO()
        outputs[key+".csv"] = out
        writer = csv.writer(out, lineterminator="\n")
        writer.writerow(header.split())
        return writer.writerow

    grid = table("grid", "current_radius_mA nominal_tick_s zero_phase_n "
                 "zero_phase_floor_mAh best_phase_n worst_phase_n impossible_phase_fraction")
    for half in (R("6.8"), R(1), R(0)):
        w, _, _ = zhang(half)
        if w.base() != w.a:
            raise ArithmeticError("Causal lower bound may be smaller")
        for tick in map(R, (".1", ".15", ".2", 1, 2, 5, 10, 20, 30, 31, 32, 40, 60, 120)):
            floor = w.floor(tick)[0]
            n = w.count(tick)
            if (floor > w.d) != (n is None):
                raise ArithmeticError("Infinite and finite budget checks disagree")
            best, worst, fail = w.phases(tick)
            grid([float(half), float(tick), count(n), fmt(1000*(floor+2*w.g.mismatch)),
                  count(best), count(worst), str(fail)])

    packing = table("packing", "pair low_target_mAh high_target_mAh "
                    "open_start_min open_end_min commitment_cutoff_min "
                    "early_boundary_report_mAh late_boundary_report_mAh")
    w, band, data = zhang()
    u = w.g.mismatch
    for i, (p, h0, h1) in enumerate(pack(w, band, 48), 1):
        list(p.old(data))
        z0, z1 = (p.play(h)[2].report for h in (h0, h1))
        packing([i]+[fmt(v) for v in (1000*(p.v-u), 1000*(p.y+u), 60*h0,
                                      60*h1, 60*p.cutoff, 1000*z0, 1000*z1)])

    history = table("replay", "nominal_min role scenario start_min rate_mA "
                    "charge_mAh report_mAh end_min reference_target_mAh")
    d, x, v = w.floor(60)
    w = replace(w, d=d)
    pair = Paths(w, band, w.base(), v)
    if (w.Y(v), w.X(v)) != (x, x+w.gap(60)):
        raise ArithmeticError("Unexpected adjacent leads")

    def row(h, i, mode, state):
        history([fmt(60*h), ("base", "low", "high")[i], mode]+[fmt(t) for t in (
            60*state.start, 1000*state.rate, 1000*state.charge, 1000*state.report,
            60*state.end, 1000*pair.reference(i, w.g.target))])

    for i, state in pair.old(data):
        row(state.start, i, "old", state)
    for minute in (1, 120, 205, 206, 207, 208, 245, 246, 247, 248, 330):
        mode, *states = pair.play(R(minute, 60))
        for i, state in enumerate(states):
            row(R(minute, 60), i, mode, state)

    return {key: value.getvalue() for key, value in outputs.items()}


if __name__ == "__main__":
    import argparse
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    for filename, text in tables().items():
        path = HERE/filename
        if args.write:
            path.write_text(text)
        elif path.read_text() != text:
            raise ValueError(f"Stale table {filename}")
        print(filename, len(text.splitlines())-1, "rows")
