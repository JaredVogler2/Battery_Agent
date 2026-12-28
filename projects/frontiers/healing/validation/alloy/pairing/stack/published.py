"""Aggregate fresh checks of Dong Ju Lee et al. and Fangzheng Liu et al.

Offline analysis uses saved summaries. To repeat extraction run
python3 -B published.py /path/to/workbooks [--write]. See sources.md.
"""
import argparse
import csv
import hashlib
from io import StringIO
from pathlib import Path
from statistics import mean

HERE = Path(__file__).resolve().parent
LEE = ("12055973_6.xlsx", "3339c77c4944b4b8998362287cad8cb146659da09bf920ab72bd296b6ef5366b")
LIU = ("12753644_7.xlsx", "5f27fbfed9f292d5683c1c59447f4c263c78a3bf243287cbe6786060d3d83f9f")
S19 = ("12753644_1.pdf", "c0a004a27630ddb775a23a2d62db06218a52e5bc23da198adfb5cad81a11b5b9")
KIM = ("Kim.pdf", "d0712400ae80dc6b5a08138d30a58a8a32b64af0693fb9ef8dbd65018ae95733")


def source(folder, item):
    name, sha = item
    path = folder/name
    if hashlib.sha256(path.read_bytes()).hexdigest() != sha:
        raise ValueError(f"Digest mismatch {name}")
    return path


def table(rows):
    f = StringIO()
    wr = csv.writer(f, lineterminator="\n")
    for row in rows:
        wr.writerow(f"{v:.10f}" if isinstance(v, float) else v for v in row)
    return f.getvalue()


def check(outputs, write):
    for name, rows in outputs.items():
        path = HERE/(name+".csv")
        data = table(rows)
        if write:
            path.write_text(data)
        elif path.read_text() != data:
            raise ValueError(f"Table changed {name}")
        print(name, data.count("\n")-1)


def window(points, floor, energy_axis=False):
    """Integrate a monotone discharge. Permit zero-width verticals.

    Numeric step bounds bracket first passage if no intersample rebound.
    If abscissa is energy, recover charge via dQ=dE/V.
    """
    total = partial = q = q_window = low = high = 0.
    if not points[0][1] > floor >= points[-1][1]:
        raise ValueError("Terminal voltage absent")
    for (p, u), (s, v) in zip(points, points[1:]):
        if p > s or u < v or v <= 0:
            raise ValueError("Nonmonotone branch")
        width = s-p
        t = 0 if u <= floor else 1 if v >= floor else (u-floor)/(u-v)
        k = u+(v-u)*t
        total += width*(1 if energy_axis else (u+v)/2)
        q += width*(2/(u+v) if energy_axis else 1)
        partial += width*t*(1 if energy_axis else (u+k)/2)
        q_window += width*t*(2/(u+k) if energy_axis else 1)
        low += width*(1 if energy_axis else v) if v > floor else 0
        high += width*(1 if energy_axis else u) if u > floor else 0
    return total, q, q_window, partial, low, high


def lee(wb):
    cycle = list(wb["Figure S32a"].values)[2:]
    absolute = list(wb["Figure 6e"].values)[2:]
    if ([r[0] for r in cycle] != list(range(31))
            or [r[0] for r in absolute] != list(range(1, 31))
            or [r[0] for r in cycle if r[5] is None] != [14]
            or [r[0] for r in absolute if r[2] is None] != [14]):
        raise ValueError("S32/6e misalignment")
    # Interval intersection for equal CAM masses under displayed rounding.
    def span(n):
        lo, hi = [], []
        for i in range(n):
            a, b = absolute[i][1], cycle[i+1][1]
            lo.append((a-.00005)/(b+.005)*1000)
            hi.append((a+.00005)/(b-.005)*1000)
        return max(lo), min(hi)
    first = span(29)
    if first[0] > first[1] or span(30)[0] <= span(30)[1]:
        raise ValueError("Revisit mass consistency")
    last = 1000*absolute[-1][1]/cycle[-1][1]
    yield ("arm", "cycle", "terminal_V", "points", "mAh_g_CAM", "window_mAh_g_CAM",
           "Wh_kg_CAM", "window_Wh_kg_CAM", "low_step", "high_step",
           "reported_full_Wh_kg_stack", "CAM_fraction_by_energy",
           "first29_CAM_mg_low", "first29_CAM_mg_high", "last_CAM_mg")
    for j, panel in enumerate(("b", "c")):
        data = list(wb["Figure S32"+panel].values)
        for i, k in enumerate((1, 3, 5, 10, 30, 0)):
            if k == 0:
                if j:
                    continue
                coords = list(wb["Figure S33"].values)[1:]
            else:
                if not data[0][2*i].startswith(str(k)):
                    raise ValueError("Cycle header")
                raw = [r[2*i:2*i+2] for r in data[2:] if r[2*i] is not None]
                reset, = [h for h in range(1, len(raw)) if raw[h][0] < raw[h-1][0]]
                coords = raw[reset:]
                if abs(coords[-1][0]-cycle[k][j+1]) > .001:
                    raise ValueError("S32 capacity discrepancy")
            for floor in (2., 3., 3.2):
                E, Q, wQ, wE, el, eh = window(coords, floor, k == 0)
                if abs(Q-cycle[k][j+1]) > .02:
                    raise ValueError("Integral capacity mismatch")
                stack = cycle[k][3+j]
                yield (("co", "free")[j], k, floor, len(coords), Q, wQ, E, wE, el, eh,
                       stack, stack/E, *(first+(last,) if not j else ("",)*3))


def weighted_min(candidate, baseline, lower, upper):
    """Sharp ratio under arbitrary per-cycle common baseline voltages.

    High voltages apply to a sorted prefix of the least favorable ratios.
    """
    if not 0 < lower <= upper or not candidate or len(candidate) != len(baseline):
        raise ValueError("Invalid voltage or charge arrays")
    pairs = sorted(zip(candidate, baseline), key=lambda r: r[0]/r[1])
    a, b = lower*sum(candidate), lower*sum(baseline)
    best = a/b
    for x, y in pairs:
        a += (upper-lower)*x
        b += (upper-lower)*y
        best = min(best, a/b)
    return best


def gel(wb):
    yield ("panel", "unit_mAh_g", "cycles", "baseline", "paired", "baseline_Ah",
           "Upy_Ah", "first_ratio", "sum_ratio", "last_ratio", "last_nonwinning_cycle",
           "last_nonwinning_prefix", "min_weighted_ratio", "min_weighted_99_98",
           "min_weighted_99_98_mass_ratio", "Upy_last_Ah")
    # The Fig. 3b capacity headers differ from Fig. 3a. Never use CE headers.
    for panel, unit, n, idx, lo, hi in (("5c", 900, 400, (1, 2, 3), 2.5, 4.30),
                                        ("3b", 600, 600, (1, 3, 5), 2.5, 4.30),
                                        ("3a", 450, 1000, (7, 3, 5), 2.75, 4.25)):
        rows = list(wb["Figure "+panel].values)
        names = [rows[2][i].strip() for i in idx]
        if ("pressure" not in names[0] or "without" in names[0]
                or names[1:] != ["QSE", "Upy-QSE"]):
            raise ValueError("Unexpected pressure labels")
        rows = rows[3:3+n]
        if [r[0] for r in rows] != list(range(1, n+1)):
            raise ValueError("Nonsequential cycles")
        for i, base in enumerate(("LE_pressure", "QSE")):
            paired = [(r[0], r[idx[2]], r[idx[i]]) for r in rows
                      if all(isinstance(r[t], (float, int)) for t in (idx[2], idx[i]))]
            omitted = set(range(1, n+1))-{r[0] for r in paired}
            if omitted != (({508}, {508, 525})[i] if unit == 450 else set()):
                raise ValueError("Unexpected missing data")
            cycle, x, y = zip(*paired)
            if min(x) <= 0 or min(y) <= 0:
                raise ValueError("Unexpected zero")
            joint = single = 0
            residual = 0.
            for k, a, b in paired:
                residual += a-b
                if a <= b:
                    single = k
                if residual <= 0:
                    joint = k
            bound = weighted_min(x, y, lo, hi)
            stress = weighted_min(x, y, lo/.98, hi)*.99/1.01*.98
            yield (panel, unit, n, base, len(x), sum(y)/1000, sum(x)/1000,
                   x[0]/y[0], sum(x)/sum(y), x[-1]/y[-1], single, joint, bound, stress,
                   1/stress, x[-1]/1000)


def time_check(wb):
    """Liu Fig 4a. Five first discharges, using gaps to split segments."""
    data = list(wb["Figure 4a"].values)
    yield ("electrolyte", "complete_used", "mean_h", "conditional_Ah_at_320mA",
           "conditional_Wh_at_320mA", "mean_V", "window3_fraction", "window32_fraction",
           "V_eff_3", "max_thickness_change_um", "last_thickness_um",
           "current_A_for_1600mAh")
    for j in (0, 5, 10):
        pts = [(r[j+1], r[j], r[j+2]) for r in data[2:] if isinstance(r[j], (float, int))]
        chunks = []
        last = 0
        for i in range(1, len(pts)):
            gap = (pts[i][0]-pts[i-1][0]).total_seconds()
            if gap > 300:
                chunks.append(pts[last:i])
                last = i
            elif gap < 0 or gap > 60:
                raise ValueError("Unexpected time spacing")
        curves = chunks[1:10:2]
        if len(curves) != 5:
            raise ValueError("Five discharges expected")
        steps = [v for _, _, v in pts if isinstance(v, (int, float))]
        q, e, e3, e32 = [], [], [], []
        for c in curves:
            if c[0][1] < 4.1 or c[-1][1] != 2.5:
                raise ValueError("Check discharge segment")
            # Small rises are retained. Stop at first crossing only.
            def area(f):
                E = 0.
                for (a, u, _), (b, v, _) in zip(c, c[1:]):
                    t = 1 if v >= f else (u-f)/(u-v)
                    E += (b-a).total_seconds()/3600*t*(2*u+t*(v-u))/2
                    if v <= f:
                        return E
                raise ValueError("Missing terminal voltage")
            q.append((c[-1][0]-c[0][0]).total_seconds()/3600)
            e.append(area(2.5))
            e3.append(area(3.))
            e32.append(area(3.2))
        yield (data[0][j].strip(), len(q), mean(q), .320*mean(q), .320*mean(e),
               sum(e)/sum(q), sum(e3)/sum(e), sum(e32)/sum(e), sum(e3)/sum(q),
               max(steps), steps[-1], 1.60/mean(q))


def raw(folder):
    import openpyxl
    for info, views in ((LEE, {"pouch": lee}), (LIU, {"gel": gel, "timing": time_check})):
        src = source(folder, info)
        wb = openpyxl.load_workbook(src, read_only=True, data_only=True)
        try:
            for name, function in views.items():
                yield name, list(function(wb))
        finally:
            wb.close()


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("folder", type=Path)
    ap.add_argument("--write", action="store_true")
    args = ap.parse_args()
    check(dict(raw(args.folder)), args.write)
