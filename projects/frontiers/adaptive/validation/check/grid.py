"""Minimax audit by projecting two independent grids with a common report."""
from fractions import Fraction as Q
from itertools import product
from math import inf

from enumerate_lp import Row, basis, eliminate


def regions(t, speed, cap, meter, rate=None, penalty=0, floors=(), roofs=(), *, stamped=False):
    """Project to (start, report, target), retaining stop time if requested."""
    t, speed, cap, penalty = map(Q, (t, speed, cap, penalty))
    slow, fast, drift, error = map(Q, meter)
    if speed >= slow or (rate is not None and slow != fast):
        raise ValueError('First passage not automatic or surface rate unknown')
    if rate is None:
        rate = slow
        floors = tuple((s, rate, q) for s, q in floors)
        roofs = tuple((s, rate, q) for s, q in roofs)
    anchors = tuple(floors) + tuple(roofs)
    times = sorted({t} | {s for s, _, _ in anchors})
    rates = sorted({rate, slow} | {r for _, r, _ in anchors})
    keys = [(s, r) for s, r in product([*times, None], rates) if (s, r) != (t, rate)]
    one, h, report, y, stop, *other = basis(5 + len(keys))
    grid = {(t, rate): y, **dict(zip(keys, other))}
    q = grid[None, slow]
    fixed = [h - one*drift, stop,
             stop - h + one*drift - q*(1/fast), h + one*drift + q*(1/slow) - stop,
             q + one*error - report, report + one*error - q]
    fixed.extend(grid[s, r] - one*v for s, r, v in floors)
    fixed.extend(one*v - grid[s, r] for s, r, v in roofs)
    for z in grid.values():
        fixed.extend((z, one*cap-z))
    for s in [*times, None]:
        for a, b in zip(rates, rates[1:]):
            diff = grid[s, a] - grid[s, b]
            fixed.extend((diff, one*(penalty*(b-a))-diff))
    for i in range(len(times)+1):
        order = times[:i] + [None] + times[i:]
        rows = fixed.copy()
        for s, u in zip(order, order[1:]):
            ds = (stop if u is None else one*u) - (stop if s is None else one*s)
            rows.append(ds)
            for r in rates:
                diff = grid[u, r] - grid[s, r]
                rows.extend((diff, ds*speed-diff))
        poly = eliminate([(v, False) for v in rows], 4 if stamped else 3)
        if poly is not None:
            yield poly


def adversaries(*args, **kwargs):
    """Project paired schedules to (start, target gap)."""
    pieces = list(regions(*args, **kwargs))
    for first, second in product(pieces, repeat=2):
        # Both worlds share the reported charge and the nominal start.
        # Their target values are y and y + gap.
        constraints = [(Row((Q(0), Q(0), Q(1), Q(0), Q(0))), False)]
        for factor, rows in enumerate((first, second)):
            for (b, h, report, y), _ in rows:
                constraints.append((Row((b, h, y*factor, report, y)), False))
        poly = eliminate(constraints, 2)
        if poly is not None:
            yield poly


def coverage(polygons, width):
    """Largest connected prefix of nominal starts supporting a gap >= width."""
    intervals = []
    for poly in polygons:
        rows = poly + [(Row((-width, Q(0), Q(1))), False)]
        bounds = eliminate(rows, 1)
        if bounds is None:
            continue
        a = max(-b for (b, m), _ in bounds if m == 1)
        b = min((b for (b, m), _ in bounds if m == -1), default=inf)
        if a <= b:
            intervals.append((a, b))
    if not intervals:
        return None
    intervals.sort()
    start, end = intervals[0]
    for left, right in intervals[1:]:
        if left > end:
            break
        end = max(end, right)
    return start, end


def worst(polygons, h):
    """Largest gap supported at a given nominal start h."""
    widths = []
    for poly in polygons:
        slack = [(c+a*h, b) for (c, a, b), _ in poly]
        if any(val < 0 and not b for val, b in slack):
            continue
        lower = max(-val/b for val, b in slack if b > 0)
        upper = min(-val/b for val, b in slack if b < 0)
        if lower <= upper:
            widths.append(upper)
    return max(widths)
