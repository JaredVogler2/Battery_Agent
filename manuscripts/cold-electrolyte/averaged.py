"""Replace both finite regression loops with full averaging for the focal pair.

Only the regression draws are integrated out. These sensitivity cases condition
on a three-position selection per temperature and zero cluster removals.
Use a QR solve for every draw from the retained setpoints.
"""
import argparse
import csv
from functools import lru_cache
from itertools import combinations, product
from math import log10

import numpy as np

from audit import HERE, SOURCE, encode, require
from factorial import fit

T = tuple(range(-20, 61, 10))
BASE = (0, 1, 5)
TRIOS = tuple(combinations(range(6), 3))


def exact(values):
    """Enumerate every equiprobable draw of one observation per temperature."""
    ts = [t for t in T if values[t]]
    require(len(ts) >= 4, 'Insufficient support')
    d = np.array([1000/(t+273.15)-1000/253.15 for t in ts])
    x = np.column_stack([np.ones_like(d), d, d*d])
    q, r = np.linalg.qr(x)
    y = np.log10(np.array(list(product(*(values[t] for t in ts)))).T)
    b = np.linalg.solve(r, q.T @ y)
    mean_log = x @ b.mean(axis=1)
    err = np.log(np.abs(y - x @ b).mean())
    value = float(10**b[0].mean())
    require(abs(fit(values)-value) < 1e-11, 'Rational projection mismatch')
    return dict(zip(ts, mean_log)), value, float(err), y.shape[1]


@lru_cache(None)
def group(recipe):
    with (SOURCE/'data/curves.csv').open() as f:
        rows = [r for r in csv.DictReader(f) if r['recipe'] == recipe]
    data = {t:[float(r[f'k{t}']) for r in rows] for t in T}
    require(all(len(v) == 6 and min(v)>0 for v in data.values()), 'Expected six positive readings')
    return data


@lru_cache(None)
def score(recipe, selection, vary_at=None):
    """One position set across T, or one change to the baseline at a single T."""
    src = group(recipe)
    selected = {t:[src[t][i] for i in (selection if vary_at in (None,t) else BASE)]
                for t in T}
    interim, _, _, draws = exact(selected)
    require(draws == 3**9, 'Unexpected initial grid')
    final = {}
    for t, vs in selected.items():
        final[t] = [v for i,v in enumerate(vs)
                    if any(i != j and abs(log10(v/w)) <= .10 for j,w in enumerate(vs))
                    and abs(log10(v)-interim[t]) < .15]
    _, pred, error, n = exact(final)
    require(error <= -2.5, 'Failed final fit cutoff')
    return (sum(v >= 1.25 for v in selected[-20]), *(len(final[t]) for t in (-20,-10,0)),
            pred, error, n)


def scenarios():
    """400 cross-formulation choices, then 180 one-setpoint tests."""
    for t in (None, *T):
        b_options = TRIOS if t is None else (BASE,)
        block = []
        for ai, bi in product(TRIOS, b_options):
            a = score('Y053', ai, t)
            b = score('Y058', bi)
            if t is None:
                require((a[4]>b[4]) == (a[0]>=2), 'Unexpected ordering with fixed positions')
            block.append(dict(
                changed_A_setpoint='all' if t is None else t,
                A_positions=' '.join(map(str, ai)), B_positions=' '.join(map(str, bi)),
                A_upper_minus20=a[0], A_kept_minus20=a[1], A_kept_minus10=a[2],
                A_kept_zero=a[3], B_kept_minus20=b[1],
                A_final_draws=a[6], B_final_draws=b[6],
                A_log_error=f'{a[5]:.9f}', B_log_error=f'{b[5]:.9f}',
                Y053_mS_cm=f'{a[4]:.9f}', Y058_mS_cm=f'{b[4]:.9f}',
                A_minus_B=f'{a[4]-b[4]:.9f}', A_higher=int(a[4]>b[4])))
        print('A positions changed at', t if t is not None else 'all temperatures',
              '| A higher', sum(r['A_higher'] for r in block), 'of', len(block))
        yield from block


def verify(write=False):
    rows = list(scenarios())
    same = [r for r in rows[:400] if r['A_positions'] == r['B_positions']]
    require(len(same)==20 and sum(r['A_kept_minus20']==0 for r in same)==12, 'Direct support')
    require(min(abs(float(r['A_minus_B'])) for r in rows[:400]) > .1773, 'Margin changed')
    raw = encode(rows).encode('ascii')
    path = HERE/'averaged.csv'
    if write:
        path.write_bytes(raw)
    require(raw == path.read_bytes(), 'Stale averaged selections')
    print('All 580 cases agree with rational projection weights.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write', action='store_true')
    verify(parser.parse_args().write)
