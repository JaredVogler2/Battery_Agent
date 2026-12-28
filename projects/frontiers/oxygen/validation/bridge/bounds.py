"""Minimum lost Wh with a finite number of settled series lift levels."""
import argparse
from math import fsum
from evidence import read, save

GRID = 320
ETAS = (.90, .92, .94, .96, .98)
LEVELS = (1, 2, 3, 4, 8)


def phi(v, lift, eta):
    """Share of pack input dissipated in conversion alone."""
    return (1 - eta)*lift/(eta*v + lift)


def optimize(wh, eta, high_deficit, kmax):
    """Exact finite DP at either endpoint of the voltage bins.

    For each k return (full, full levels, clipped, clipped levels).
    Clipped means leaving the lowest-voltage suffix undelivered is allowed.
    """
    import numpy as np
    w = np.asarray(wh, dtype=float)
    n = len(w)
    if (not 0 < eta <= 1 or not 1 <= kmax <= n or not np.isfinite(w).all()
            or (w < 0).any()):
        raise ValueError("invalid fixed-level problem")
    deficit = (np.arange(n, dtype=float) + int(high_deficit))*16/n
    # Row j-1 charges all bins i at the minimum lift serving bin j-1.
    acc = np.zeros((n, n+1))
    acc[:, 1:] = np.cumsum(w*phi(48-deficit, deficit[:, None], eta), axis=1)
    # Cost of serving [h,j) with one lift. Invalid h>=j entries cannot win.
    cost = np.diagonal(acc[:, 1:])[:, None] - acc[:, :-1]
    cost[np.triu_indices(n, k=1)] = np.inf
    lost_suffix = w.sum() - w.cumsum()
    prev = np.full(n+1, np.inf)
    prev[0] = 0.
    back = []

    def path(j):
        lifts = []
        for h in reversed(back):
            lifts.append(float(deficit[j-1]))
            j = h[j-1]
        assert j == 0
        return tuple(reversed(lifts))

    rows = []
    for _ in range(kmax):
        choices = cost + prev[None, :-1]
        back.append(choices.argmin(axis=1))
        prev[0] = np.inf
        prev[1:] = choices.min(axis=1)
        clip = prev[1:] + lost_suffix
        j = int(clip.argmin()) + 1
        rows.append((float(prev[n]), path(n), float(clip[j-1]), path(j)))
    cont = float((w*phi(48-deficit, deficit, eta)).sum())
    return rows, cont


def fixed_eta(wh, high, avoid_Wh):
    """Smallest branch eta at ideal full-tail single lift for a loss allowance."""
    n = len(wh)
    lift = 16*(n-1+int(high))/n
    points = [(48-16*(i+int(high))/n, w) for i,w in enumerate(wh)]
    if avoid_Wh < 0:
        return None
    lo, hi = 0., 1.
    for _ in range(50):
        mid = (lo+hi)/2
        if fsum(w*phi(v,lift,mid) for v,w in points) > avoid_Wh:
            lo = mid
        else:
            hi = mid
    return hi


def group_bins(rows):
    out = {}
    for r in rows:
        cycle = int(r['cycle'])
        weights = out.setdefault(cycle, [])
        if int(r['bin']) != len(weights):
            raise ValueError("missing bin")
        weights.append(float(r['energy_Wh']))
    return out


def analyze(rows, write=False):
    grids, pricing = [], []
    for cycle, w in group_bins(rows).items():
        tail = fsum(w)
        for eta in ETAS:
            best, cont_lo = optimize(w, eta, False, max(LEVELS))
            worst, cont_hi = optimize(w, eta, True, max(LEVELS))
            for k in (*LEVELS, 'smooth'):
                if k == 'smooth':
                    lo = clip = cont_lo
                    hi = clip_hi = cont_hi
                    steps, short = (), ()
                else:
                    lo, _, clip, _ = best[k-1]
                    hi, steps, clip_hi, short = worst[k-1]
                show = lambda s: "|".join(f"{v:.3f}" for v in s)
                grids.append(dict(cycle=cycle, branch_eta_pct=eta*100, levels=k,
                    minloss_lo_Wh=lo, minloss_hi_Wh=hi, lifts_V=show(steps),
                    clipped_lo_Wh=clip, clipped_hi_Wh=clip_hi, clipped_lifts_V=show(short),
                    gain98_lo_Wh=.98*(.02*tail-hi), gain98_hi_Wh=.98*(.02*tail-lo),
                    gain99_hi_Wh=.98*(.01*tail-lo), clipped_gain98_hi_Wh=.98*(.02*tail-clip)))
        for peer in (.95,.98,.99):
            for burden in (0., 1., 3.):
                room = (1-peer)*tail - burden/.98
                threshold = lambda high: None if room < 0 else 100*fixed_eta(w, high, room)
                pricing.append(dict(cycle=cycle, peer_pct=100*peer,
                     extra_delivered_Wh=burden, module_eta_low_pct=threshold(False),
                     module_eta_high_pct=threshold(True)))
    save("levels.csv", grids, write)
    save("break_even.csv", pricing, write)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write", action="store_true")
    analyze(read("bins.csv"), p.parse_args().write)
    print("Discrete and smooth lift bounds checked.")
