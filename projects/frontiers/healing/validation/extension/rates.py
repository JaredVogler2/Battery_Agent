"""Rate and wear disentanglement on a rate test with a return block."""
from math import exp, inf, log
from common import records


def markers(name, error):
    if not 0 <= error < 100:
        raise ValueError("row error")
    for x in records("rate_readings"):
        if x["anode"] != name:
            continue
        q = (443.5-float(x["center_row"]))*160/307
        eps = error * 160/307
        yield (float(x["C"]), q-eps, q+eps)


class Infeasible(ValueError):
    pass


def identified(rows, kind):
    """All attainable pointwise factors or penalties, with a nonincreasing baseline.

    For a factor, log(observation) + penalty = log(slow baseline).
    Absolute loss uses untransformed capacity. Fix slowest penalty to 0.
    """
    if kind not in ("ratio", "absolute") or not rows:
        raise ValueError("model or observations")
    f = log if kind == "ratio" else float
    keys = sorted({k for k, low, high in rows})
    n = len(keys)
    if any(lo <= 0 or hi < lo for k, lo, hi in rows):
        raise ValueError("bad observation")
    w = [[0. if j == i else inf for j in range(n)] for i in range(n)]
    for k in range(1, n):
        w[k][k-1] = 0.  # more severe rate cannot reduce penalty
    for a, (k, lo, hi) in enumerate(rows):
        i = keys.index(k)
        for s, lower, _ in rows[a+1:]:
            j = keys.index(s)
            w[i][j] = min(w[i][j], f(hi)-f(lower))
    for m in range(n):
        for i in range(n):
            for j in range(n):
                w[i][j] = min(w[i][j], w[i][m]+w[m][j])
    if min(w[i][i] for i in range(n)) < -1e-10:
        raise Infeasible("no common factors and monotone baseline")
    if kind == "ratio":
        return {k:(exp(-w[0][i]), exp(w[i][0])) for i, k in enumerate(keys)}
    return {k:(-w[i][0], w[0][i]) for i, k in enumerate(keys)}


def bracket(rows, kind):
    """A weaker test, allowing the rate response to change every cycle.

    At intervening checkpoints the mean factor or penalty in each block
    is bounded only by the two slow readings and the observation errors.
    """
    keys = sorted({k for k, low, high in rows})
    first, last = rows[4][2], rows[20][1]
    out = {}
    for k in keys[1:]:
        pts = [(l,h) for s,l,h in rows if s == k]
        lo = sum(p[0] for p in pts)/len(pts)
        hi = sum(p[1] for p in pts)/len(pts)
        out[k] = (lo/first, hi/last) if kind == "ratio" else (last-hi, first-lo)
    return out


def contrasts(error, kind, method):
    values = []
    for name in ("Si", "treated"):
        x = list(markers(name, error))
        values.append(method(x, kind))
    for k in (.2, .5, 1.):
        a, b = values[0][k], values[1][k]
        u, v = (b, a) if kind == "ratio" else (a, b)
        yield k, a[0], a[1], b[0], b[1], u[0]-v[1], u[1]-v[0]


def tolerance(condition, top=15.):
    lo = 0.
    if condition(0.):
        return 0.
    if not condition(top):
        return inf
    for _ in range(50):
        x = (lo+top)/2
        if condition(x):
            top = x
        else:
            lo = x
    return top


def rate_bounds():
    yield ("model", "kind", "px", "feasible", "rate_C", "Si_min", "Si_max",
           "treated_min", "treated_max", "advantage_min", "advantage_max")
    for method in (bracket, identified):
        for kind in ("ratio", "absolute"):
            for error in (0, 1, 2, 3, 5, 7):
                try:
                    for r in contrasts(error, kind, method):
                        yield method.__name__, kind, error, True, *r
                except Infeasible:
                    yield method.__name__, kind, error, False, *([""]*7)


def rate_stress():
    yield ("model", "kind", "rate_C", "min_feasible_px", "min_px_no_edge")
    for method in (bracket, identified):
        for kind in ("ratio", "absolute"):
            for k in (.2, .5, 1.):
                def holds(e, null=False):
                    try:
                        row = next(r for r in contrasts(e, kind, method) if r[0] == k)
                        return not null or row[-2] <= 0
                    except Infeasible:
                        return False
                yield (method.__name__, kind, k, tolerance(holds),
                       tolerance(lambda e: holds(e, True)))
