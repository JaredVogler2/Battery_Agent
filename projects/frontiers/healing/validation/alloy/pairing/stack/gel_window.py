"""Independent Fig S19a terminal-energy check. Aggregate results only."""
from bisect import bisect_left, bisect_right
from pathlib import Path
from statistics import median
from argparse import ArgumentParser
from published import source, S19, HERE, check
import csv


def red_branch(folder):
    """Discharge Q(V) in native pixels. Mask the crossing with the charge stroke."""
    import fitz
    with fitz.open(source(folder, S19)) as pdf:
        pix = fitz.Pixmap(pdf, 111)
        mask = fitz.Pixmap(pdf, 112)
        if (pix.width, pix.height) != (1245, 928):
            raise ValueError("Wrong panel")
        for x in (373, 463, 552, 641, 731):
            if max(mask.pixel(x+i, 380)[0] for i in (-1, 0, 1)) < 150:
                raise ValueError("Check capacity ticks")
        for y in (78, 121, 164, 207, 249, 291, 334, 377):
            if max(mask.pixel(368, y+i)[0] for i in (-1, 0, 1)) < 150:
                raise ValueError("Check voltage ticks")
        points = []
        for y in range(100, 377):
            if 184 <= y <= 206:
                continue
            idx = []
            for x in range(374, 680):
                r, g, b = pix.pixel(x, y)[:3]
                if r-g <= 30 or r-b <= 30 or mask.pixel(x, y)[0] <= 100:
                    continue
                if (y < 184 and x < 512) or (y > 206 and x > 512):
                    if not (y < 220 and x > 600):  # legend
                        idx.append(x)
            if idx:
                if max(idx)-min(idx) > 10:
                    raise ValueError("Overlapping strokes")
                points.append((median(idx), y))
    if len(points) < 200 or not 666 <= points[-1][0] <= 670:
        raise ValueError("Incomplete trace")
    return points


def envelope(points, floor, cap, stress=0, rise=0.):
    """Wh from layer-cake integration. cap in Ah. Monotone discharge.

    Upper steps (+1) relax each crossing toward higher charge and voltage,
    lower (-1) converse. Nominal uses row interpolation, then trapezoids.
    rise (V) permits higher aged voltages at the same absolute charge.
    """
    xs, ys = zip(*points)
    # Make monotone majorant/minorant at the pixel level.
    from itertools import accumulate
    if stress < 0:
        q = list(accumulate(reversed(xs), min))[::-1]
    else:
        q = list(accumulate(xs, max))
    q = [max(0, (x-373+stress*4)*4/(358-stress*2)) for x in q]
    v = [2.5 + (377-y+stress*2)*1.75/(299-2*stress)+rise for y in ys]
    v[-1] = 2.5+rise  # terminal charge at the 2.5 V crossing
    # Start estimate 4.25 V. Upper step to 4.3 V gives visible branch
    # the most favorable admissible energy across unresolved top rows.
    v = v[::-1] + [max(v[0], 4.25+rise)]
    q = q[::-1] + [0.]
    def capacity(t):
        if t < v[0]:
            return cap
        if stress > 0:
            j = bisect_left(v, t)
            # Just before threshold, take the next point of larger capacity.
            return min(cap, q[min(len(q)-2, max(0, j-1))])
        if stress < 0:
            j = min(len(q)-1, bisect_left(v, t))
            return min(cap, q[j])
        i = bisect_right(v, t)
        if i == len(v):
            return 0.
        alpha = (t-v[i-1])/(v[i]-v[i-1])
        return min(cap, (1-alpha)*q[i-1]+alpha*q[i])
    # Upper endpoint capacity at a lifted floor can include a tail beyond
    # the measured trace. Nominal first-cycle output has no unmeasured tail.
    if rise > 0 and stress != 1:
        raise ValueError("Uplift is for upper stress only")
    knots = sorted({floor, 4.30, *(x for x in v if floor < x < 4.30)})
    e = floor*capacity(floor)
    for a, b in zip(knots, knots[1:]):
        area = capacity((a+b)/2) if stress else (capacity(a)+capacity(b))/2
        e += (b-a)*area
    return e, capacity(floor)


def budget_rows(folder):
    with (HERE/"gel.csv").open() as f:
        r, = [z for z in csv.DictReader(f) if z["panel"] == "5c" and z["baseline"] == "LE_pressure"]
    charges = {"average400": float(r["Upy_Ah"])/400, "cycle400": float(r["Upy_last_Ah"])}
    points = red_branch(folder)
    yield ("floor_V", "rows", "first_Wh", "first_low", "first_high", "first_Ah",
           "first_300_mass_g", "first_250_mass_g", "basis", "late_Ah",
           "upper_Wh", "upper_50mV_Wh", "upper_50mV_mass_g_300",
           "upper_50mV_mass_g_250", "upper_50mV_Whkg_nameplate", "required_uplift_V")
    m = 3.44*3.7*1000/346.3
    for f in (2.5, 3., 3.2):
        first, q = envelope(points, f, 5.)
        low, high = [envelope(points, f, 5., t)[0] for t in (-1, 1)]
        for name, cap in charges.items():
            def late(v):
                return envelope(points, f, cap*1.01, 1, v)[0]
            upper = late(.05)
            lo, hi = 0., 2.
            for _ in range(45):
                mid = (lo+hi)/2
                if late(mid) >= .30*m:
                    hi = mid
                else:
                    lo = mid
            yield (f, len(points), first, low, high, q, first/.30, first/.25,
                   name, cap, late(0.), upper, upper/.30, upper/.25, 1000*upper/m, hi)


if __name__ == "__main__":
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("folder", type=Path)
    cli.add_argument("--write", action="store_true")
    args = cli.parse_args()
    check({"gel_window": budget_rows(args.folder)}, args.write)
