"""C36. Sharp uptake bounds for volume percentiles and a spherical Sauter diameter."""
import argparse
import math

import quantiles as q

PROBS = (.1, .5, .9)
SCENARIOS = (8., 10., 12.)  # hypothetical, micrometres


def _bins(ds, probs, dmin=0., dmax=math.inf):
    ds, probs = tuple(ds), tuple(probs)
    ps = (0., *probs, 1.)
    if len(ds) != len(probs) or not all(a < b for a, b in zip(ps, ps[1:])):
        raise ValueError("need a strictly increasing probability in (0,1) for each diameter")
    if not (0 <= dmin <= dmax and dmin < math.inf and dmax > 0 and
            all(dmin <= d <= dmax and 0 < d < math.inf for d in ds) and
            all(a <= b for a, b in zip(ds, ds[1:]))):
        raise ValueError("ordered finite positive diameters inside support required")
    masses = tuple(b-a for a, b in zip(ps, ps[1:]))
    edges = [1/d if d else math.inf for d in (dmin, *ds, dmax)]
    return masses, edges[1:], edges[:-1]


def _mean(m, xs):
    return math.fsum(w*x for w, x in zip(m, xs))


def _uptake(m, xs, length):
    return _mean(m, (q.response(2*length*x)[0] for x in xs))


def _clip(c, low, high):
    return [min(h, max(l, c)) for l, h in zip(low, high)]


def _upper(m, low, high, length, mu):
    # Sum of clipped coordinates is monotone. Either the first bin alone
    # supplies the requested mean at the upper bracket or every bin saturates.
    a, b = 0., min(high[0], mu/m[0])
    for _ in range(70):
        c = (a+b)/2
        if _mean(m, _clip(c, low, high)) < mu:
            a = c
        else:
            b = c
    z = _clip(b, low, high)
    if not math.isclose(_mean(m, z), mu, rel_tol=2e-13):
        raise ArithmeticError("moment residual")
    return _uptake(m, z, length)


def bounds(ds, length, d32, probs=PROBS, dmin=0., dmax=math.inf):
    """Return sharp (infimum, supremum) of uptake, allowing atoms.

    ds are left volume quantiles at probs. Length, diameters and any support
    bounds must use the same unit. Zero and infinity denote open support ends.
    """
    if not (0 < length < math.inf and 0 < d32 < math.inf):
        raise ValueError("positive finite diffusion length and D32 required")
    m, low, high = _bins(ds, probs, dmin, dmax)
    start, end = _mean(m, low), _mean(m, high)
    mu = 1/d32
    # Exact lower endpoint requires a finite maximum diameter. At the
    # upper endpoint all reported quantiles must be the minimum diameter.
    if ((math.isinf(dmax) and start and d32 >= 1/start) or
            (math.isfinite(end) and high[:-1] != low[:-1] and d32 <= 1/end) or
            (mu < start and not math.isclose(mu, start, rel_tol=2e-15)) or
            (mu > end and not math.isclose(mu, end, rel_tol=2e-15))):
        raise ValueError("D32 incompatible with left quantiles and support")
    mu = max(start, min(end, mu))
    lower = _uptake(m, low, length)
    if dmin > 0:
        # Fill the least costly chords first, from largest inverse diameter.
        extra = mu-start
        for w, l, h in zip(m, low, high):
            if h > l:
                used = min(extra, w*(h-l))
                slope = (q.response(2*length*h)[0]-q.response(2*length*l)[0])/(h-l)
                lower += used*slope
                extra -= used
    return lower, _upper(m, low, high, length, mu)


def interval_bounds(ds_lo, ds_hi, length, d32_lo, d32_hi, probs=PROBS):
    """Independent closed measurement intervals, no diameter cutoffs."""
    if not (0 < d32_lo <= d32_hi < math.inf and 0 < length < math.inf):
        raise ValueError("positive ordered D32 interval and positive length required")
    a, b, probs = tuple(ds_lo), tuple(ds_hi), tuple(probs)
    if len(a) != len(b) or not all(0 < x <= y < math.inf for x, y in zip(a, b)):
        raise ValueError("invalid diameter intervals")
    # Impose monotonicity, including for overlapping or nested intervals.
    a = [max(a[:i+1]) for i in range(len(a))]
    b = [min(b[i:]) for i in range(len(b))]
    if any(x > y for x, y in zip(a, b)):
        raise ValueError("intervals exclude every ordered set of quantiles")
    m, low, _ = _bins(b, probs)
    _, _, high = _bins(a, probs)
    start = _mean(m, low)
    if start and d32_lo >= 1/start:
        raise ValueError("D32 interval incompatible with percentiles")
    return _uptake(m, low, length), _upper(m, low, high, length, 1/d32_lo)


def crossover(ds, length):
    """D32 where the remaining factor equals C35's best extra-percentile factor."""
    old_lo, old_hi, _, parts = q.volume_bounds(ds, length)
    _, _, target = q.next_quantile(old_lo, old_hi, parts)
    m, low, high = _bins(ds, PROBS)
    a, b = 0., 1/length
    while _uptake(m, _clip(b, low, high), length) < target*old_lo:
        b *= 2
    for _ in range(70):
        c = (a+b)/2
        if _uptake(m, _clip(c, low, high), length) < target*old_lo:
            a = c
        else:
            b = c
    return 1/_mean(m, _clip(b, low, high))


def results():
    labs = q.read_table(q.TABLE.read_bytes())
    details, summaries = [], []
    for length in q.LENGTHS:
        rows = []
        for line, ds in labs:
            old = q.one(line, ds, length)
            cross = crossover(ds, length)
            m, low, _ = _bins(ds, PROBS)
            for d32 in SCENARIOS:
                lo, hi = bounds(ds, length, d32)
                rows.append(dict(length_um=length, line_no=line, assumed_d32_um=d32,
                                 d32_sup_um=1/_mean(m, low), uptake_lo=lo, uptake_hi=hi,
                                 floor_lo=1/hi, floor_hi=1/lo, floor_factor=hi/lo,
                                 original_factor=old["floor_factor"],
                                 next_factor=old["next_floor_factor"], crossover_um=cross))
        details.extend(rows)
        for d32 in SCENARIOS:
            group = [r for r in rows if r["assumed_d32_um"] == d32]
            factors = [r["floor_factor"] for r in group]
            cross = [r["crossover_um"] for r in group]
            summaries.append(dict(length_um=length, assumed_d32_um=d32,
                                  factor_min=min(factors), factor_max=max(factors),
                                  crossover_min_um=min(cross), crossover_max_um=max(cross),
                                  narrower_lines=sum(r["floor_factor"] < r["next_factor"]
                                                     for r in group)))
    return {"area_moment.csv": details, "area_moment_summary.csv": summaries}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    for name, rows in results().items():
        path = q.BASE / "results" / name
        if args.write:
            path.write_bytes(q.encode(rows))
        elif path.read_bytes() != q.encode(rows):
            raise SystemExit(f"Mismatch: {path.name}")
    print(("Regenerated" if args.write else "Verified") + " C36, 168 hypothetical D32 cases.")


if __name__ == "__main__":
    main()
