"""Charge-equivalent bounds, with cycle numbers starting at one.

Writing a pair as (I, D) means full-cell charge then discharge.
"""
from itertools import product
from math import fsum, inf


def from_ce(q, ce, branch="D"):
    """The workbook CE scale is percent."""
    if ce <= 0 or q < 0 or branch not in ("D", "I"):
        raise ValueError((q, ce, branch))
    if branch == "D":
        return q * 100.0 / ce, q
    return q, q * ce / 100.0


def corners(q, ce, dq, dce, branches=("D",)):
    """Sufficient for any signed linear combination of I,D on this row."""
    return [from_ce(max(q + x, 0), ce + y, b)
            for x, y, b in product((-dq, dq), (-dce, dce), branches)]


def both_channels(i, d, ce, tol=0.05, tol_ce=0.005):
    """Vertices of an I,D rectangle intersected with a CE wedge."""
    il, ih, dl, dh = i - tol, i + tol, d - tol, d + tol
    low, high = (ce - tol_ce) / 100, (ce + tol_ce) / 100
    candidates = list(product((il, ih), (dl, dh)))
    for ratio in (low, high):
        candidates.extend((x, x * ratio) for x in (il, ih))
        candidates.extend((y / ratio, y) for y in (dl, dh))
    eps = 1e-10
    good = [(x, y) for x, y in candidates if il - eps <= x <= ih + eps
            and dl - eps <= y <= dh + eps and low * x - eps <= y <= high * x + eps]
    if not good:
        raise ValueError((i, d, ce))
    return good


def histories(pairs, initial=0, cap=inf):
    """Exact simultaneous extrema for cumulative permanent sink at each discharge.

    Returns B, L_min and L_max with a zero at index 0. Witnesses can put
    incremental loss on charge, even in the model allowing a discharge sink.
    """
    if initial < 0 or initial > cap:
        raise ValueError("initial stock")
    B, lo = [0.0], [0.0]
    for i, d in pairs:
        if i < 0 or d < 0:
            raise ValueError("unsigned capacities required")
        B.append(B[-1] + (i - d))
        lo.append(max(lo[-1], initial + B[-1] + d - cap))
    hi = [initial + b for b in B]
    for k in range(len(B) - 2, 0, -1):
        hi[k] = min(hi[k], hi[k+1])
    hi[0] = 0.0
    # Total loss in a cycle cannot exceed I here. This also handles a
    # nonzero opening preload whose full loss in cycle one may be infeasible.
    throughput = 0.0
    for k, (i, _) in enumerate(pairs, 1):
        throughput += i
        hi[k] = min(hi[k], throughput)
    if any(x > y + 1e-8 for x, y in zip(lo, hi)):
        raise ValueError("no feasible inventory")
    for L in (lo, hi):
        for k, (i, d) in enumerate(pairs, 1):
            r = initial + B[k] - L[k]
            assert -1e-8 <= L[k] - L[k-1] <= i + 1e-8
            assert r >= -1e-8 and r + d <= cap + 1e-8
    return B, lo, hi


def linear(rows, a, b, start, middle, end):
    """One-based a<b. Each row lists possible pairs at relevant extrema."""
    if not 1 <= a < b <= len(rows):
        raise ValueError((a, b))
    values = []
    for k in range(a, b + 1):
        u, v = start if k == a else end if k == b else middle
        values.append([u * i + v * d for i, d in rows[k-1]])
    return [fsum(map(fn, values)) for fn in (min, max)]


def bounds(rows, a, b):
    """Range of W=B_b-B_a, G=D_a-D_b-W and fade on same rows.

    In G, D_b cancels exactly. Never count it as an independent error twice.
    """
    return dict(W=linear(rows, a, b, (0, 0), (1, -1), (1, -1)),
                G=linear(rows, a, b, (0, 1), (-1, 1), (-1, 0)),
                fade=linear(rows, a, b, (0, 1), (0, 0), (0, -1)))


def excursion(key, pairs, uncertain, a, c, group):
    """Use the last earlier discharge at the return rate. b=c-1."""
    if c <= a + 1:
        raise ValueError("need an intervening cycle")
    b = c - 1
    ia, da = pairs[a-1]
    ic, dc = pairs[c-1]
    w = fsum(i - d for i, d in pairs[a:b])
    x, y = bounds(uncertain, a, b), bounds(uncertain, a, c)
    el, eh = bounds(uncertain, b, c)["W"]
    return dict(key=key, group=group, a=a, c=c, Ia=ia, Da=da, Db=pairs[b-1][1],
                Ic=ic, Dc=dc, W=w, Wbox=x["W"], Ebox=[-eh, -el],
                Gbox=x["G"], errorbox=y["G"])


def diagnose(record):
    """Return closure, assay threshold, and signed prediction errors."""
    d, w, i, r = (record[k] for k in ("Da", "W", "Ic", "Dc"))
    e = r - i
    g = d - record["Db"] - w
    wl, wh = record["Wbox"]
    el, eh = record["Ebox"]
    return dict(E=e, G=g, net=w-e, threshold=e-w/2, threshold_low=el-wh/2,
                predicted=d-w, err_I=d-w-i, err_D=i+w-r,
                repeat_D_err_I=d-i, repeat_I_err_I=record["Ia"]-i,
                repeat_D_err_D=d-r, net_low=wl-eh, net_high=wh-el)
