"""Full-cell profile reductions. Only calculated summaries are saved, no trace redistribution."""
from math import fsum, sqrt
from itertools import pairwise

ETA = 0.85
GAUSS3 = ((-.6 ** .5, 5 / 18), (0., 8 / 18), (.6 ** .5, 5 / 18))


def split_cycle(points):
    """Separate concatenated charge and discharge at the single Ah reset."""
    cuts = [i for i, (a, b) in enumerate(pairwise(points), 1) if a[0] - b[0] > 1]
    if len(cuts) != 1:
        raise ValueError("expected exactly one capacity reset")
    return points[:cuts[0]], points[cuts[0]:]


def segments(points, cuts):
    """Split lines exactly at voltage crossings, keep the source order."""
    if points[0][0] > 0:
        points = [(0., points[0][1]), *points]
    for (q0, v0), (q1, v1) in pairwise(points):
        if q1 < q0:
            raise ValueError("backward capacity increment")
        if q1 == q0:
            continue
        mid = [v for v in cuts if min(v0, v1) < v < max(v0, v1)]
        if not mid:
            yield q1 - q0, v0, v1
        else:
            knots = [v0] + sorted(set(mid), reverse=v0 > v1) + [v1]
            for a, b in pairwise(knots):
                yield (q1 - q0) * (b - a) / (v1 - v0), a, b


def terminal(points):
    return fsum(dq * (a + b) / 2 for dq, a, b in segments(points, []))


def processed_fraction(v, bus, eta):
    """Input power of the auxiliary stage divided by battery power on the modeled path."""
    z = max(0., 1 - v / bus)
    return z / (eta + (1 - eta) * z)


def peak_watts(vmin, bus, amperes, eta):
    """Worst case active input of the series stage at constant cell current."""
    v_star = max(vmin, bus / (1 + sqrt(eta)))
    return amperes * v_star * processed_fraction(v_star, bus, eta)


def reduce_profile(points, bus=3., floor=0., eta=ETA):
    """Integrate on linear segments. Wh for Ah traces, Wh/kg for mAh/g traces."""
    if not 0 < eta <= 1 or not 0 <= floor < bus:
        raise ValueError("invalid conversion assumptions")
    high, low, moment, processed, q_low, stranded = [], [], [], [], [], []
    for dq, a, b in segments(points, (bus, floor)):
        v = (a + b) / 2
        e = v * dq
        if v >= bus:
            high.append(e)
        elif v < floor:
            stranded.append(e)
        else:
            low.append(e)
            q_low.append(dq)
            # Exact integral of V (1 - V/U), since V is linear on the segment.
            moment.append(dq * (v - (a*a + a*b + b*b) / (3 * bus)))
            for x, weight in GAUSS3:
                node = v + x * (b - a) / 2
                processed.append(dq * weight * node * processed_fraction(node, bus, eta))
    return dict(high=fsum(high), tail=fsum(low), unused=fsum(stranded), deficit=fsum(moment),
                stage_in=fsum(processed), tail_capacity=fsum(q_low))


def rht_common(points):
    """Discard q<1 mAh/g in both reference half cells, avoiding small initial reversals."""
    i = next(j for j, (q, _) in enumerate(points) if q >= 1)
    q0, v0 = points[i - 1]
    q1, v1 = points[i]
    v = v0 + (v1 - v0) * (1 - q0) / (q1 - q0)
    return [(0., v)] + [(q - 1, v) for q, v in points[i:]]


def series_mean(groups):
    """Mean per-cell voltage of an ideal series string, stopped at first cell limit."""
    from bisect import bisect_left, bisect_right

    # Duplicate Q at pauses has zero energy. Use the last sample at exactly that Q
    # to define a single-valued curve for the series interpolation stress.
    traces = []
    for multiplicity, points in groups:
        curve = dict(points)
        curve.setdefault(0., points[0][1])
        grid = sorted(curve)
        traces.append((multiplicity, grid, curve))
    stop = min(grid[-1] for _, grid, _ in traces)
    support = sorted({q for _, grid, _ in traces for q in grid[:bisect_right(grid, stop)]})
    mean = []
    for q in support:
        total, count = 0., 0
        for n, grid, curve in traces:
            if q in curve:
                v = curve[q]
            else:
                j = bisect_left(grid, q)
                a, b = grid[j-1], grid[j]
                v = curve[a] + (curve[b] - curve[a]) * (q-a) / (b-a)
            total += n * v
            count += n
        mean.append((q, total / count))
    return mean
