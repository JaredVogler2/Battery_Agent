"""Independent exact benchmark for first meetings. No imports from the solver."""
from fractions import Fraction as Q


class Row(tuple):
    """Linear form with constant first, e.g. (c,a,b) means c + ax + by."""
    def __add__(self, other):
        return Row(x+y for x, y in zip(self, other, strict=True))

    def __sub__(self, other):
        return Row(x-y for x, y in zip(self, other, strict=True))

    def __mul__(self, scalar):
        return Row(x*scalar for x in self)


def basis(n):
    return [Row(Q(i == j) for i in range(n)) for j in range(n)]


def simplify(rows):
    """Keep the tighter parallel inequality. Strict inequalities win ties."""
    reduced = {}
    for line, strict in rows:
        scale = next((abs(x) for x in line[1:] if x), None)
        if scale is None:
            if line[0] < 0 or (line[0] == 0 and strict):
                return None
            continue
        norm = line * (1/scale)
        key = norm[1:]
        if key not in reduced or (norm[0], not strict) < reduced[key]:
            reduced[key] = (norm[0], not strict)
    return [(Row((b,) + key), not closed) for key, (b, closed) in reduced.items()]


def eliminate(rows, keep=1):
    """Fourier–Motzkin projection, constraints are form >= 0 or > 0."""
    while True:
        rows = simplify(rows)
        if not rows or len(rows[0][0]) == keep + 1:
            return rows
        j = min(range(keep + 1, len(rows[0][0])),
                key=lambda i: sum(v[i] > 0 for v, _ in rows) * sum(v[i] < 0 for v, _ in rows))
        lower, upper, retained = [], [], []
        for line, strict in rows:
            coef = line[j]
            v = Row(line[:j] + line[j+1:])
            if not coef:
                retained.append((v, strict))
            else:
                dest = lower if coef > 0 else upper
                dest.append((v * (-1/coef), strict))
        rows = retained + [(hi-lo, s or t) for lo, s in lower for hi, t in upper]


def interval(rows):
    bounds = eliminate(rows)
    if bounds is None:
        return None
    lo, strict = max((-a, strict) for (a, b), strict in bounds if b == 1)
    hi, closed = min((a, not strict) for (a, b), strict in bounds if b == -1)
    if lo < hi or (lo == hi and not strict and closed):
        return lo, hi, not strict, closed


def schedules(boxes):
    """All weak orders of actual stop times plus target, pruned by interval order."""
    # Box = earliest time, latest time, lowest charge, highest charge.
    orders = [()]
    for i, (t, T, q, U) in enumerate(boxes):
        following = []
        for order in orders:
            for j in range(len(order)+1):
                if any(boxes[a][0] >= T or boxes[a][2] > U
                       for tied in order[:j] for a in tied):
                    continue
                def later(groups):
                    return all(t < boxes[a][1] and q <= boxes[a][3]
                               for tied in groups for a in tied)
                if later(order[j:]):
                    following.append(order[:j] + ((i,),) + order[j:])
                if j < len(order) and later(order[j+1:]) and all(
                        t <= boxes[a][1] and boxes[a][0] <= T and
                        q <= boxes[a][3] and boxes[a][2] <= U
                        for a in order[j]):
                    following.append(order[:j] + (order[j] + (i,),) + order[j+1:])
        orders = following
    return orders


def union(slices):
    """Return all components. Any genuine gap would falsify a single-interval result."""
    out = []
    for a, b, lc, rc in sorted(slices, key=lambda z: (z[0], not z[2])):
        if not out or a > out[-1][1] or (a == out[-1][1] and not (lc or out[-1][3])):
            out.append((a, b, lc, rc))
        else:
            l, h, left, right = out[-1]
            end = rc if h < b else right if h > b else right or rc
            out[-1] = (l, max(h, b), left, end)
    return out


def project(data, target, speed, cap=100):
    """Exact domain of F(target) for rows (start, delivery rate, low, high or None)."""
    target, speed, cap = map(Q, (target, speed, cap))
    one, y, *charges = basis(len(data)+2)
    values = [y] + charges
    times, rates = [one * target], [None]
    boxes = [(target, target, Q(0), cap)]
    for q, (h, r, lo, hi) in zip(charges, data, strict=True):
        h, r, lo = map(Q, (h, r, lo))
        hi = min(cap, Q(hi)) if hi is not None else cap
        if lo > hi:
            return []
        times.append(one*h + q*(1/r))
        rates.append(r)
        boxes.append((h+lo/r, h+hi/r, lo, hi))
    basic = []
    for q, (_, _, a, b) in zip(values, boxes):
        basic.extend([(q-one*a, False), (one*b-q, False)])
    slices = []
    for order in schedules(boxes):
        lp = basic.copy()
        for j, tied in enumerate(order):
            i = tied[0]
            for other in tied[1:]:
                for x in (times, values):
                    lp.extend([(x[i]-x[other], False), (x[other]-x[i], False)])
            if j:
                k = order[j-1][0]
                dt, dq = times[i]-times[k], values[i]-values[k]
                lp.extend([(dt, True), (dq, False), (dt*speed-dq, False)])
            # At every earlier knot the demand of each later test must still
            # lie strictly below inventory. This also holds before that test starts.
            for stop in tied:
                if stop:
                    for knot in order[:j]:
                        k = knot[0]
                        slack = (times[i]-times[k])*rates[stop] - (values[i]-values[k])
                        lp.append((slack, True))
        section = interval(lp)
        if section is not None:
            slices.append(section)
    return union(slices)
