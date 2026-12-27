"""C37. Test C35–C36 by withholding information from a published NCM85 trace."""
import argparse
import csv
import hashlib
import io
import math
from pathlib import Path

import area_moment as area
import quantiles as q

TRACE = q.BASE / "data/wolf_fig2c.csv"
PDF_SHA = "f699866d57dfbdaf4dbd00b1bc36c35dc139970d7cc03b097531f2d5c64c35c0"
CSV_SHA = "0352f191cd6ce2b5983f3bddc6ec497a707ab280f0957488fc8d4163f18d024b"
N = 1024


def extract(path):
    """Read PDF artwork in memory. Only the optional extraction imports PyMuPDF."""
    if hashlib.sha256(path.read_bytes()).hexdigest() != PDF_SHA:
        raise ValueError("expected PMC13658891.1.pdf")
    import fitz
    import numpy as np

    with fitz.open(path) as pdf:
        if pdf[5].get_contents() != [14]:
            raise ValueError("page 6 layout")
        stream = pdf.xref_stream(14)
        # Stop before ~2.8 million unrelated diffraction commands.
        stop = stream.index(b"0.90951 0.56475 0.068116 0.00293 sc")
        pdf.update_stream(14, stream[:stop] + b"\nQ")
        paths = pdf[5].get_drawings()
    if paths[127]["fill"] != paths[140]["fill"] or len(paths[127]["items"]) != 836:
        raise ValueError("pristine NCM path or legend changed")

    # Centre coordinates of major ticks in PDF points, measured from top left.
    x = [(p["rect"].x0+p["rect"].x1)/2 for p in paths[39:43]]
    y = [(p["rect"].y0+p["rect"].y1)/2 for p in paths[86:92]]
    ax, bx = np.polyfit([-2, -1, 0, 1], x, 1)
    ay, by = np.polyfit([0, 5, 10, 15, 20, 25], y, 1)
    if not (43.45 < ax < 43.46 and -4.05 < ay < -4.04):
        raise ValueError("axis calibration")
    print(f"X = {ax:.6f} log10(d) + {bx:.6f}, Y = {ay:.6f} v + {by:.6f}")

    # Include mixed-color pieces where the gray stroke crosses other curves.
    lines = []
    t = np.linspace(0, 1, 33)
    blend = np.stack(((1-t)**3, 3*t*(1-t)**2, 3*t*t*(1-t), t**3), axis=-1)
    for p in paths[127:136]:
        for op, *points in p["items"]:
            xy = np.array([(v.x, v.y) for v in points])
            if op == "c":
                xy = blend @ xy
            elif op != "l":
                raise ValueError("unexpected path element")
            lines.extend(np.column_stack((xy[:-1], xy[1:])))
    x0, y0, x1, y1 = np.asarray(lines).T

    def sample(n):
        buf = io.StringIO()
        buf.write("diameter_um,lower_ordinate_vol_pct,upper_ordinate_vol_pct\n")
        edges = np.linspace(min(x0.min(), x1.min()), max(x0.max(), x1.max()), n+1)
        for xi in (edges[1:]+edges[:-1])/2:
            keep = (x0 > xi) != (x1 > xi)
            ys = y0[keep]+(y1[keep]-y0[keep])*(xi-x0[keep])/(x1[keep]-x0[keep])
            if len(ys) < 2:
                raise ValueError("missing vertical stroke crossing")
            d = 10**((xi-bx)/ax)
            lo, hi = max(0., (ys.max()-by)/ay), max(0., (ys.min()-by)/ay)
            buf.write(f"{d:.7f},{lo:.6f},{hi:.6f}\n")
        return buf.getvalue().encode()

    # Check the effect of regridding the same artwork, independent of channel choice.
    refs = []
    for n in (256, N, 4096):
        raw = sample(n)
        ds, lo, hi = decode(raw)
        h = [(a+b)/2 for a, b in zip(lo, hi)]
        refs.append([floor(ds, h, length) for length in q.LENGTHS])
        if n == N:
            main = raw
    err = max(max(x)-min(x) for x in zip(*refs))
    if err > .0001:
        raise ArithmeticError("grid refinement")
    print(f"Maximum spread in log-grid midpoint floor, 256–4096 points: {err:.6g}")
    return main


def decode(raw):
    rows = csv.reader(io.StringIO(raw.decode()))
    next(rows)
    ds, low, high = zip(*(map(float, row) for row in rows))
    if (not all(0 < a < b < math.inf for a, b in zip(ds, ds[1:])) or
            not all(0 <= a <= b < math.inf for a, b in zip(low, high)) or sum(low) <= 0):
        raise ValueError("expected ordered positive sizes and nonnegative ordinates")
    return ds, low, high


def quantile(ds, heights, p):
    """Left quantile under unnormalized discrete volume weights."""
    threshold = p*math.fsum(heights)
    cumulative = 0.
    for d, h in zip(ds, heights):
        cumulative += h
        if cumulative >= threshold:
            return d
    raise ValueError("quantile out of range")


def floor(ds, heights, length):
    return math.fsum(heights)/math.fsum(
        h*q.response(2*length/d)[0] for d, h in zip(ds, heights))


def stroke(ds, low, high, length):
    """Extremes over independent per-column heights in the plotted stroke."""
    # Maximum CDF uses upper weights on the left, lower on the right.
    def median(left, right):
        prefix, suffix = 0., math.fsum(right)
        for d, l, r in zip(ds, left, right):
            prefix += l
            suffix -= r
            if prefix >= suffix:
                return d
        raise ArithmeticError("median")

    # Uptake decreases with diameter. Every optimum is some prefix switch.
    def switches(left, right):
        u = [q.response(2*length/d)[0] for d in ds]
        mass = math.fsum(right)
        total = math.fsum(r*v for r, v in zip(right, u))
        yield mass/total
        for l, r, v in zip(left, right, u):
            mass += l-r
            total += (l-r)*v
            yield mass/total

    return (median(high, low), median(low, high),
            min(switches(high, low)), max(switches(low, high)))


def cases(ds, low, high):
    center = [(a+b)/2 for a, b in zip(low, high)]
    # Hypothesis only. Equal logarithmic channels labelled at upper edges.
    width = math.log(ds[-1]/ds[0])/(len(ds)-1)*math.fsum(center)/100
    shift = math.exp(-width/2)
    yield "log_mid", ds, center
    yield "linear_mid", ds, [h*d for h, d in zip(center, ds)]
    yield "half_bin", [d*shift for d in ds], center


def analyze(mode, ds, h, length):
    cuts = tuple(quantile(ds, h, p) for p in area.PROBS)
    d32 = math.fsum(h)/math.fsum(w/d for w, d in zip(h, ds))
    actual = floor(ds, h, length)
    a, b, mono, parts = q.volume_bounds(cuts, length)
    c, e = area.bounds(cuts, length, d32)
    i, p, target = q.next_quantile(a, b, parts)
    extra = quantile(ds, h, p)
    selected = [*cuts[:i], extra, *cuts[i:]]
    values = [1., *(q.response(2*length/d)[0] for d in selected), 0.]
    levels = [0., *sorted((*area.PROBS, p)), 1.]
    masses = [y-x for x, y in zip(levels, levels[1:])]
    added_lo = math.fsum(w*u for w, u in zip(masses, values[1:]))
    added_hi = math.fsum(w*u for w, u in zip(masses, values))
    if (not math.isclose(target, added_hi/added_lo, abs_tol=1e-13, rel_tol=0) or
            abs(a-c) > 1e-13 or e > b+1e-13 or
            not max(c, added_lo)-1e-13 <= 1/actual <= min(e, added_hi)+1e-13):
        raise ArithmeticError("incompatible reconstructed population")
    return dict(mode=mode, length_um=length, d10_um=cuts[0], d50_um=cuts[1],
                d90_um=cuts[2], d32_um=d32, reconstructed_floor=actual,
                d50_floor=1/mono, c35_lo=1/b, c35_hi=1/a, c35_factor=b/a,
                c36_lo=1/e, c36_hi=1/c, c36_factor=e/c, next_percentile=p*100,
                next_d_um=extra, next_lo=1/added_hi, next_hi=1/added_lo,
                next_factor=target)


def results(raw):
    ds, lo, hi = decode(raw)
    rows, sensitivity = [], []
    for length in q.LENGTHS:
        for mode, sizes, h in cases(ds, lo, hi):
            rows.append(analyze(mode, sizes, h, length))
        for basis, mult in (("log", [1.]*len(ds)), ("linear", ds)):
            a, b = ([x*m for x, m in zip(v, mult)] for v in (lo, hi))
            dmin, dmax, pmin, pmax = stroke(ds, a, b, length)
            sensitivity.append(dict(basis=basis, length_um=length, d50_min_um=dmin,
                                    d50_max_um=dmax, floor_min=pmin, floor_max=pmax))
    return {"powder_curve.csv": rows, "powder_curve_stroke.csv": sensitivity}


def encode(rows):
    buf = io.StringIO()
    writer = csv.writer(buf, lineterminator="\n")
    writer.writerow(rows[0])
    for row in rows:
        writer.writerow(v if isinstance(v, str) else format(v, ".12g") for v in row.values())
    return buf.getvalue().encode()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pdf", type=Path, help="extract from local PMC13658891.1.pdf")
    parser.add_argument("--write", action="store_true", help="regenerate instead of verify")
    opts = parser.parse_args()
    raw = extract(opts.pdf) if opts.pdf else TRACE.read_bytes()
    if hashlib.sha256(raw).hexdigest() != CSV_SHA:
        raise ValueError("unexpected Figure 2c extract")
    output = {TRACE: raw}
    for name, rows in results(raw).items():
        output[q.BASE / "results" / name] = encode(rows)
    for path, data in output.items():
        if opts.write and (path != TRACE or opts.pdf):
            path.write_bytes(data)
        elif path.read_bytes() != data:
            raise SystemExit(f"Mismatch: {path.name}")
    print(("Regenerated" if opts.write else "Verified") +
          " C37, 24 conditional cases and 16 stroke checks.")


if __name__ == "__main__":
    main()
