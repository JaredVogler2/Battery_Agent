"""Check capacity targets with SciPy/HiGHS, independently of the analytic solver.

Use counter volume V, V times nominal counter oxidation, and residual mAh.
Build inequalities from interval endpoints at every measurement corner.
"""
import csv
from itertools import product
from pathlib import Path

import numpy as np
from scipy.optimize import linprog


def solve(h_max, offset, blank=1., optimize_radius=False, fixed_counter=None,
          fixed_working=.5, fixed_v=None):
    unit = 96485.33212 * .100 / 3600
    sides = []

    def slacks(point, i, j, k, w, g, o):
        volume, amount, rho = point
        A = 25 * unit * (1 + .01*i)
        c = unit * (1 + .01*j)
        a, b = .90*A, .90*c*volume
        x = fixed_working + .01*k
        z = (x-.05)*A + c*(amount+(.01*w-.05)*volume) + g*rho
        z1 = z + o*offset
        total = z1 + 60
        left = a + 60 - h_max
        out = [z, a+b-z, z1, a+b-z1, amount-.06*volume, .94*volume-amount]
        # Width of intersection of the two allowable charge intervals.
        for top in (z, a):
            for bottom in (0, z-b):
                out.append(top-bottom-blank*a)
        for top in (total, left):
            for bottom in (0, total-b):
                out.append(top-bottom-100)
        if optimize_radius:
            # To exclude the 50/50 comparison, bound its unfilled capacity at h=0.
            z50 = (.45+.01*k)*A + c*(.45+.01*w)*volume + g*rho + o*offset
            out.append(100-(a+b-z50))
        return np.asarray(out)

    for signs in product((-1, 1), repeat=6):
        const = slacks(np.zeros(3), *signs)
        matrix = np.column_stack([const-slacks(p, *signs) for p in np.eye(3)])
        sides.append((matrix, const))
    M, r = (np.concatenate(g, axis=0) for g in zip(*sides))
    bounds = [(0, None) if fixed_v is None else (fixed_v, fixed_v),
              (0, None), (0, None) if optimize_radius else (0, 0)]
    eq = {} if fixed_counter is None else dict(A_eq=[[-fixed_counter, 1, 0]], b_eq=[0])
    obj = [0, 0, -1] if optimize_radius else [1, 0, 0]
    result = linprog(obj, A_ub=M, b_ub=r, bounds=bounds, method="highs", **eq)
    if result.status == 2:
        return None
    if not result.success:
        raise ValueError(result.message)
    v, amount, rho = result.x
    return np.array([v, amount/v, rho])


def check_reversal():
    """Solve for actual endpoint states and charge instead of using the screen.

    Fix P=80 to exhibit attainability. Include midpoints of both inventories.
    """
    import reversal
    for v, low in ((52.5, .05), (55, .066)):
        guard = (low, 1-low)
        spec = reversal.MEAN if v == 52.5 else reversal.TIGHT
        best, least = [], []
        for factor1, factor2 in product([.99, 1, 1.01], repeat=2):
            a = 25*factor1*96485.33212*.1/3600
            c = v*factor2*96485.33212*.1/3600
            # Initial fractions, net drift, high and low liquid fractions,
            # solid charge at the two endpoints. Enforce total balance twice.
            x, y, drift, xh, yh, xl, yl, ph, pl = np.eye(9)
            total = a*x+c*y+drift
            eq = [a*xh+c*yh+ph-total, a*xl+c*yl+pl-total]
            bounds = [(.351, .371)]*2+[(-3, 3)]+[guard]*4+[(0, 80)]*2
            charge = c*(yl-yh)
            gradient = xh-yh
            for obj, cap, rhs, group in [(-charge, gradient, .20, best),
                                         (gradient, -charge, -100, least)]:
                sol = linprog(obj, A_ub=[cap], b_ub=[rhs], A_eq=eq, b_eq=[80, 80],
                              bounds=bounds, method='highs')
                if not sol.success:
                    raise ValueError(sol.message)
                group.append(sol.fun)
        np.testing.assert_allclose(-min(best), reversal.ceiling(v, spec, .20), atol=1e-8, rtol=0)
        np.testing.assert_allclose(min(least), reversal.minimum_gradient(v, spec)['min_gradient'],
                                   atol=1e-8, rtol=0)
        print('Reversal LP agrees (mL, max charge at 0.20, min gradient at 100)', v, -min(best), min(least))


def check_assays():
    """Charge-coordinate LP with variable A and C, including both assays."""
    import assay
    from random import Random
    rng = Random(2201)
    q = 96485.33212*.1/3600
    # Working and counter inventory, both initial charges, both at reversal,
    # transfer drift and nonnegative solid shortfall.
    a, c, x0, y0, xh, yh, drift, loss = np.eye(8)
    eq = [xh+yh-x0-y0-drift-loss]
    counts = {'inconsistent': 0, 'open': 0, 'excluded': 0}
    for v, guard in ((55., .066), (52.5, .05)):
        upper = 1-guard
        bounds = [(.99*25*q, 1.01*25*q), (.99*v*q, 1.01*v*q)]+[(0, None)]*4+[
            (-3, 3), (0, None)]
        inputs = [(r['working'], r['counter'], r['error_working'], r['error_counter'])
                  for r in assay.examples() if r['volume'] == v]
        inputs += [(rng.uniform(0, 100), rng.uniform(0, 100),
                    rng.uniform(0, 5), rng.uniform(0, 5)) for _ in range(160)]
        inputs += [(rng.uniform(45, 60), rng.uniform(21, 28),
                    rng.uniform(0, 2), rng.uniform(0, 2)) for _ in range(120)]
        for x, y, e, r in inputs:
            answer = assay.bounds(v, x, y, e, r)
            counts[answer['decision']] += 1
            ub = []
            for var, capacity, center, err in [(x0,a,36.1,1), (y0,c,36.1,1), (xh,a,x,e), (yh,c,y,r)]:
                ub.extend([var-capacity*(center+err)/100, capacity*(center-err)/100-var,
                           var-capacity*upper, capacity*guard-var])
            sol = linprog(yh-upper*c, A_ub=ub, b_ub=np.zeros(len(ub)),
                          A_eq=eq, b_eq=[0], bounds=bounds, method='highs')
            if answer['decision'] == 'inconsistent':
                if sol.status != 2:
                    raise ValueError('LP expected inconsistency', v, x, y, e, r, sol.message)
            else:
                if not sol.success:
                    raise ValueError(sol.message)
                np.testing.assert_allclose(-sol.fun, answer['upper_mAh'], atol=1e-7, rtol=0)
    print('Independent two-assay LP agrees', counts)


if __name__ == '__main__':
    from fixture import optimal
    from controls import optimum

    got = solve(15.5, 2, optimize_radius=True)
    np.testing.assert_allclose(got, optimal(), atol=1e-8, rtol=0)
    print('Independent LP agrees (mL, nominal fraction, residual mAh)', got)
    # Fix the proposed common working fraction. The computed optimum must
    # achieve it on the counter as well. This checks the proposed crossing.
    v, f, radius = optimum()
    opt = solve(15.5, 2, optimize_radius=True, fixed_working=f)
    np.testing.assert_allclose(opt, (v, f, radius), atol=1e-8, rtol=0)
    with Path(__file__).with_name('tolerances.csv').open() as file:
        for row in csv.DictReader(file):
            for fill, col in [(None, 'minimum_mL'), (.5, 'minimum_mL_at_50_pct')]:
                result = solve(float(row['excess_max_mAh']), float(row['between_run_offset_mAh']),
                               float(row['blank_fraction']), fixed_counter=fill)
                if row[col]:
                    np.testing.assert_allclose(result[0], float(row[col]), atol=5.1e-7, rtol=0)
                elif result is not None:
                    raise ValueError('Unexpected feasible volume', result)
    print('Equal-fill crossing and 48 volume or infeasibility checks passed.')
    check_reversal()
    check_assays()
