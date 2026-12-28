"""C67–68. Only static optical fractions, Qt and SEM calibration from Niu et al."""
from argparse import ArgumentParser
from csv import DictWriter
from hashlib import sha256
from io import StringIO
from math import inf, pi, sqrt
from pathlib import Path
from statistics import mean, median, quantiles

HASH = "65f06b9412c54ffc7e993bdbff192d108916930e77ce82456a140f11ca445e6b"
OUT = Path(__file__).resolve().parents[1] / "results"
CELL = 1.02  # nm
MATCH = .05  # intensity units


def load(path):
    data = Path(path).read_bytes()
    if sha256(data).hexdigest() != HASH:
        raise ValueError("Expected Niu et al. source data, PMC9051208 version 1")
    import xlrd
    w = xlrd.open_workbook(file_contents=data, on_demand=True)
    g, h, c = [w.sheet_by_name(n) for n in ("Figure3g", "Figure3h", "Supplementary Figure20")]
    if (g.nrows, h.nrows, c.nrows) != (30, 30, 13) or g.col_values(1) != h.col_values(1):
        raise ValueError("Unexpected particle rows")
    if (c.col_values(2) != c.col_values(6) or g.cell_value(0, 2) != "Optical Qt (I.U.)"
            or h.cell_value(0, 2).strip() != "Qs/Qt" or c.cell_value(0, 5) != "Radius3(nm3)"):
        raise ValueError("Unexpected units or pairing")
    points = sorted((g.cell_value(i, 1), g.cell_value(i, 2), h.cell_value(i, 2))
                    for i in range(1, g.nrows))
    cal = sorted((c.cell_value(i, 2), c.cell_value(i, 1), c.cell_value(i, 5)**(1/3))
                 for i in range(1, c.nrows))
    if (not all(x > 0 and q > 0 and 0 < f < 1 for x, q, f in points)
            or not all(min(row) > 0 for row in cal)
            or any(b[0]-a[0] <= 2*MATCH for rows in (points, cal) for a, b in zip(rows, rows[1:]))):
        raise ValueError("Invalid or ambiguous matches")
    return points, cal


def shell(z, model="six"):
    """Surface volume fraction at thickness / square edge z."""
    if model == "thin":
        return min(1., 6*z)
    return 1 - max(0., 1-2*z)**2 * max(0., 1-(1 if model == "five" else 2)*z)


def depth(f, model="six"):
    if model == "six":
        return .5*(1-(1-f)**(1/3))
    if model == "thin":
        return f/6
    lo, hi = 0., .5
    for _ in range(60):
        mid = (lo+hi)/2
        if shell(mid, model) < f:
            lo = mid
        else:
            hi = mid
    return hi


def fit(pairs, affine=False):
    x, y = zip(*pairs)
    a, b = (mean(x), mean(y)) if affine else (0, 0)
    slope = sum((u-a)*(v-b) for u, v in pairs) / sum((u-a)**2 for u in x)
    return slope, b-slope*a


def radius(x, line):
    k, b = line
    if k <= 0 or x <= b:
        raise ValueError("Calibration has no positive inverse")
    return ((x-b)/k)**(1/3)


def error(xs):
    return mean(map(abs, xs)), max(map(abs, xs))


def audit(points, cal):
    q = [(x, y) for x, y, _ in points]
    dif = [(b-a, (b/a)**3-1) for _, a, b in cal if abs(b-a) > 1e-5]
    row = dict(particles=len(points), calibrators=len(cal), mismatches=len(dif),
               min_shift_nm=min(d[0] for d in dif), max_shift_nm=max(d[0] for d in dif),
               max_cube_shift_pct=100*max(d[1] for d in dif),
               within_calibration=sum(cal[0][0]-MATCH <= x <= cal[-1][0]+MATCH for x, _ in q),
               likely_matches=sum(any(abs(x-y) <= MATCH for y, *_ in cal) for x, _ in q),
               min_fraction_pct=100*min(p[2] for p in points),
               max_fraction_pct=100*max(p[2] for p in points),
               qt_over_I_min=min(y/x for x,y in q), qt_over_I_max=max(y/x for x,y in q))
    for method in ("origin", "affine", "constant"):
        errors = []
        for i, (x, y) in enumerate(q):
            train = q[:i]+q[i+1:]
            k, b = (0, mean(v for _,v in train)) if method == "constant" else fit(train, method == "affine")
            errors.append(y-k*x-b)
        row[method+"_qt_mae_iu"], row[method+"_qt_peak_iu"] = error(errors)
    row.update(example())
    return [row]


def example():
    """Niu Supplement §9, nominal 7.2%, sides 215, 215, 200 nm."""
    a, b, f = 215., 200., .072
    lo, hi = 0., b/2
    for _ in range(60):
        t = (lo+hi)/2
        if 1-(1-2*t/a)**2*(1-2*t/b) < f:
            lo = t
        else:
            hi = t
    return dict(printed_thin_cells=f*a*a*b/(4*a*a+2*a*b)/CELL,
                cuboid_thin_cells=f*a*a*b/(2*a*a+4*a*b)/CELL, cuboid_exact_cells=hi/CELL)


def parametric(points, cal):
    """Line in radius cubed, then invert. Withhold matched calibrators per particle."""
    results = []
    for pos, name in ((1, "20g"), (2, "20h")):
        pairs = [(r[pos]**3, r[0]) for r in cal]
        for affine in (False, True):
            line = fit(pairs, affine)
            err = []
            for i, r in enumerate(cal):
                reg = fit(pairs[:i]+pairs[i+1:], affine)
                if reg[1] < r[0]:
                    err.append(100*(radius(r[0], reg)/r[pos]-1))
            failures = sum(x <= line[1] for x, _, _ in points)
            mae, peak = error(err) if len(err) == len(cal) else ("", "")
            meta = dict(calibration=name, regression="affine" if affine else "origin",
                        slope_iu_per_nm3=line[0], intercept_iu=line[1],
                        invalid_particles=failures, invalid_loo_calibrators=len(cal)-len(err),
                        loo_radius_mape_pct=mae, loo_radius_peak_pct=peak)
            if failures or len(err) < len(cal):
                results.append(dict(meta, shell="invalid"))
                continue
            for model in ("six", "thin", "five"):
                def cells(x, f, reg):
                    return depth(f, model)*sqrt(pi)*radius(x, reg)/CELL
                ts = [cells(x, f, line) for x, _, f in points]
                edges = [sqrt(pi)*radius(x, line) for x, _, _ in points]
                partial = [f/shell(max(ts)*CELL/d, model) for d, (_, _, f) in zip(edges, points)]
                q1, _, q3 = quantiles(ts, n=4, method="inclusive")
                row = dict(meta, shell=model, min_edge_nm=min(edges), max_edge_nm=max(edges),
                           min_participation_at_max_depth=min(partial),
                           min_cells=min(ts), q1_cells=q1, median_cells=median(ts), q3_cells=q3,
                           max_cells=max(ts), within_half_cell=sum(1.5 <= t <= 2.5 for t in ts))
                errors = {key: [] for key in ("one", "two", "three", "median_depth", "constant")}
                supported = []
                for x, _, f in points:
                    train = [(y, p) for y, _, p in points if y != x]
                    subcal = [(u, y) for u, y in pairs if abs(y-x) > MATCH]
                    supported.append(subcal[0][1] <= x <= subcal[-1][1])
                    reg = fit(subcal, affine)
                    typical = median(cells(y, p, reg) for y, p in train)
                    d = sqrt(pi)*radius(x, reg)
                    for key, t in (("one", 1), ("two", 2), ("three", 3), ("median_depth", typical)):
                        errors[key].append(100*(shell(t*CELL/d, model)-f))
                    errors["constant"].append(100*(median(p for y, p in train)-f))
                row["within_train_calibration"] = sum(supported)
                for key, e in errors.items():
                    row[key+"_within_mae_pp"] = mean(abs(v) for v, ok in zip(e, supported) if ok)
                    row[key+"_mae_pp"], row[key+"_peak_pp"] = error(e)
                results.append(row)
    return results


def anchors(cal, points, source, snap=True):
    out = []
    for x, g, h in cal:
        if snap:
            x = next((z for z, *_ in points if abs(z-x) <= MATCH), x)
        a, b = {"20g": (g,g), "20h": (h,h), "union_box": (min(g,h),max(g,h))}[source]
        out.append((x, sqrt(pi)*a, sqrt(pi)*b))
    return out


def scale_floor(cal):
    """Smallest independent fractional radius allowance for ordered calibrators."""
    return max([0.] + [(a-b)/(a+b) for x, a, _ in cal for y, _, b in cal if x <= y])


def reversal(obs):
    return .5*max(b-a for x, a in obs for y, b in obs if x <= y)


def bounds(obs, cal, scale):
    """Envelope of size constraints from calibrators only, at each observation."""
    if scale < scale_floor(cal):
        raise ValueError("Calibration alone violates monotonicity")
    return [(f, (1-scale)*max((a for y,a,_ in cal if y <= x), default=0),
             (1+scale)*min((b for y,_,b in cal if y >= x), default=inf)) for x,f in obs]


def interval(boxes, eps):
    """Feasible depth in nm conditional on eps >= reversal and compatible calibration."""
    lo = max(a*depth(max(0, f-eps)) for f, a, _ in boxes)
    hi = min((b*depth(f+eps) for f, _, b in boxes if f+eps < 1), default=inf)
    return lo, hi


def spread(obs, boxes, eps):
    """Sharp largest/smallest thickness ratio even allowing individual depths."""
    ratio = max((depth(max(0, b-eps))/depth(a+eps)
                 for x, a in obs for y, b in obs if x <= y and a+eps < 1), default=1.)
    lo, hi = interval(boxes, eps)
    return max(1., ratio, lo/hi)


def tolerance(boxes, rev, t):
    """For fixed thickness t (nm), maximum over all order and anchor conflicts."""
    return max(rev, max(f-(shell(t/a) if a else 1) for f,a,_ in boxes),
               max(shell(t/b)-f for f,_,b in boxes))


def optimum(boxes, rev):
    """Minimum feasible fraction tolerance by bisection of nested intervals."""
    lo, hi = rev, 1.
    for _ in range(60):
        mid = (lo+hi)/2
        a, b = interval(boxes, mid)
        if a <= b:
            hi = mid
        else:
            lo = mid
    return hi


def witness(obs, cal, scale, eps, t, ratio=1.):
    """Construct an ordered size map and check the original constraints."""
    boxes = [(x, a*(1-scale), b*(1+scale)) for x,a,b in cal]
    boxes.extend((x, t/depth(f+eps) if f+eps < 1 else 0.,
                  t*ratio/depth(f-eps) if f > eps else inf) for x,f in obs)
    sizes = {x: max(a for y,a,_ in boxes if y <= x) for x,_,_ in boxes}
    if (any(sizes[x] > b+1e-8 for x,_,b in boxes) or
            any(shell(t/sizes[x]) > f+eps+1e-10 or shell(t*ratio/sizes[x]) < f-eps-1e-10
                for x,f in obs)):
        raise ValueError("No numerical witness")
    return sizes


def nonparametric(points, cal):
    obs = [(x, f) for x, _, f in points]
    rev = reversal(obs)
    deletions = [obs[:i]+obs[i+1:] for i in range(len(obs))]
    uni = .5*(max(p[1] for p in obs)-min(p[1] for p in obs))
    order_spread = spread(obs, bounds(obs, [], 0.), 0.)
    results = []
    for src in ("20g", "20h", "union_box"):
        for snap in (True, False):
            ref = anchors(cal, points, src, snap)
            floor = scale_floor(ref)
            for s in (0., .025, .05, .10, .20):
                row = dict(source=src, matching="snap" if snap else "raw", radius_pct=100*s,
                           min_radius_pct=100*floor, compatible=int(s>=floor), order_pp=100*rev,
                           constant_pp=100*uni, delete_one_order_pp=100*min(map(reversal, deletions)))
                names = ["min_pp","delete_one_min_pp","one_pp","two_pp","three_pp"]
                names += ["spread_zero", "spread_1pp", "spread_order_only_zero"]
                for label in ("optimal", "2pp", "3pp", "4pp", "5pp"):
                    names += [label+"_min_cells",label+"_max_cells"]
                row.update(dict.fromkeys(names, ""))
                row["spread_order_only_zero"] = order_spread
                if s >= floor:
                    boxes = bounds(obs, ref, s)
                    for key, eps in (("spread_zero",0.), ("spread_1pp",.01)):
                        row[key] = spread(obs, boxes, eps)
                        witness(obs, ref, s, eps, interval(boxes, eps)[1], row[key])
                    e = optimum(boxes, rev)
                    row["min_pp"] = 100*e
                    row["delete_one_min_pp"] = 100*min(optimum(bounds(d,ref,s),reversal(d)) for d in deletions)
                    for name, k in zip(names[2:5], (1,2,3)):
                        row[name] = 100*tolerance(boxes, rev, k*CELL)
                    for label, budget in zip(("optimal","2pp","3pp","4pp","5pp"), (e,.02,.03,.04,.05)):
                        a,b = interval(boxes,budget)
                        if a <= b and budget >= rev:
                            row[label+"_min_cells"], row[label+"_max_cells"] = a/CELL, b/CELL
                            for t in (a, b):
                                witness(obs, ref, s, budget, t)
                    if abs(tolerance(boxes,rev,row["optimal_min_cells"]*CELL)-e) > 1e-10:
                        raise ValueError("Inconsistent minimum tolerance")
                results.append(row)
    return results


def intensity(points, _cal):
    """Order-only stress. Both intensity and fraction can move independently."""
    obs = [(x, f) for x, _, f in points]
    result = []
    for s in (0., .01, .025, .05, .06, .10, .20, .30, .32):
        pairs = [(a, b) for x,a in obs for y,b in obs if x*(1+s) <= y*(1-s)]
        row = dict(intensity_pct=100*s, min_pp=50*max([0.] + [b-a for a,b in pairs]))
        for label, e in (("zero", 0.), ("half_pp", .005), ("one_pp", .01)):
            thresholds = [(y-x)/(y+x) for x,a in obs for y,b in obs if b-a > 2*e]
            row[label+"_inf_intensity_pct"] = 100*max([0.]+thresholds)
        result.append(row)
    return result


def replay(path, write=False):
    points, cal = load(path)
    for fn in (audit, parametric, nonparametric, intensity):
        rows = fn(points,cal)
        target = OUT / ("optical_depth_"+fn.__name__+".csv")
        buf = StringIO()
        writer = DictWriter(buf, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        for row in rows:
            writer.writerow({k: format(v, ".9f") if isinstance(v,float) else v for k,v in row.items()})
        if write:
            target.write_text(buf.getvalue(), encoding="utf-8")
        elif target.read_text(encoding="utf-8") != buf.getvalue():
            raise ValueError("Aggregate mismatch: "+target.name)
        print(target.name, len(rows), "rows")


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--workbook", type=Path, required=True)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    replay(args.workbook, args.write)
