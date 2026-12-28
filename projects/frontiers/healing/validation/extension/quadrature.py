"""Energy from plotted cumulative charge vs voltage, no operating model."""
from math import isfinite


def lower_area(points, floor, ceiling):
    """Below each anchor voltage the delivered capacity is at least that anchor."""
    v, q, total = ceiling, 0., 0.
    for x, y in sorted(points, key=lambda p: -p[1]):
        if not floor <= y <= ceiling:
            raise ValueError("voltage outside limits")
        total += q * (v - y)
        v, q = y, max(q, x)
    return total + q * v


def upper_area(points, floor, ceiling, last):
    """Above each anchor voltage the delivered capacity is at most that anchor."""
    v, q, total = floor, last, floor * last
    for x, y in sorted(points, key=lambda p: p[1]):
        if not floor <= y <= ceiling:
            raise ValueError("voltage outside limits")
        total += q * (y - v)
        v, q = y, min(q, x)
    return total + q * (ceiling - v)


def integral(points, floor, ceiling, dx=0, dv=0):
    """Interior knots and the final capacity at cutoff, ordered by voltage.

    Returns the central polyline and deterministic lower and upper step bounds.
    Q in mAh/g, V in V, energy in Wh/kg.
    """
    if not points or min(floor, dx, dv) < 0 or ceiling <= floor:
        raise ValueError("invalid bounds")
    last, cutoff = points[-1]
    if cutoff != floor or last <= dx:
        raise ValueError("missing terminal condition")
    lo, hi = [], []
    q0, v0, mid = 0., ceiling, 0.
    for i, (x, y) in enumerate(points):
        if not (0 <= x <= last + 2*dx and floor <= y <= v0
                and isfinite(x) and isfinite(y)) or x < q0 - 2*dx - 1e-10:
            raise ValueError(f"non-monotone or unphysical reading {x} {y} after {q0} {v0}")
        q = min(last, max(q0, x))
        mid += (q - q0) * (v0 + y) / 2
        q0, v0 = q, y
        err = 0 if i == len(points) - 1 else dv
        lo.append((max(0, x-dx), max(floor, y-err)))
        hi.append((x+dx, min(ceiling, y+err)))
    a = lower_area(lo, floor, ceiling)
    b = upper_area(hi, floor, ceiling, last+dx)
    if not a <= mid <= b:
        raise ValueError("inconsistent quadrature")
    return mid, a, b
