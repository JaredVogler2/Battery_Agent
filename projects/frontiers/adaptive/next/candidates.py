"""Candidate search for F10. Only certify.py is authoritative for the bounds."""
import csv
import sys
from pathlib import Path

import numpy as np
from scipy.optimize import brentq, root
from scipy.special import gammainc

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from recovery import observations

T, Y = np.array(list(observations().items()), dtype=float).T


def solve(order, tol, deadline=60):
    # Active constraints suggested by linear programs on a finite rate grid.
    if order == 1:
        seed = [.155, 3.05, 68., 21.5, 10.5]
        if tol > 1.7:
            seed = [.142, 1.65, 63.6, 26.9, 9.5]
        active, signs = [0, 1, 2, 4], [-1, -1, 1, -1]
    elif order in (9,10):
        seed = ([.725,1.854,7.05,22,31.5,45] if order==9 else
                [.834,2.15,7.99,24,30,44])
        active, signs = list(range(6)), [1,1,-1,1,-1,1]
    else:
        seed = [.21, .71, 3.34, 8.3, 40.8, 50.9]
        active, signs = [0, 2, 3, 4, 5], [1, 1, -1, 1, -1]
    n = 2 if order == 1 else 3
    u = np.maximum(T[active] - (order == 1)*deadline/60, 0)

    def eq(x):
        z = gammainc(order, np.outer(u, x[:n])) @ x[n:2*n]
        if order == 1:
            z += x[-1]
        if order in (9,10):
            return z - Y[active] - tol*np.array(signs)
        return np.r_[z - Y[active] - tol*np.array(signs), sum(x[n:]) - 100]

    x = root(eq, seed, tol=1e-12).x
    if np.max(abs(eq(x))) > 1e-8:
        raise ArithmeticError('active set inconsistent')
    return x, active


def dual(order, tol, minute, deadline=60):
    x, active = solve(order, tol, deadline)
    rates = x[:2 if order == 1 else 3]
    times = np.maximum(np.r_[T[active], minute/60] - (order == 1)*deadline/60, 0)
    sign = 1 if order == 1 else -1
    # Each supporting rate is a double root of the dual slack.
    rows = [np.r_[gammainc(order, k*times), 1] for k in rates]
    rows.extend(np.r_[times**order*np.exp(-k*times), 0] for k in rates)
    if order == 1:
        rows.append(np.ones(len(times)+1))
    if order in (9,10):
        rows.append(np.r_[np.zeros(len(times)),1])
    mat = np.array(rows)
    coeff = np.linalg.solve(np.delete(mat, -2, axis=1), -sign*mat[:, -2])
    weights = np.zeros(6)
    weights[active] = coeff[:-1]

    def derivative(k):
        return np.dot(times**order*np.exp(-k*times), np.r_[coeff[:-1], sign])

    grid = np.geomspace(.01, 10, 100)
    roots = [brentq(derivative, a, b) for a, b in zip(grid, grid[1:])
             if derivative(a)*derivative(b) < 0]
    return [order, tol, minute, deadline if order==1 else 0, *(f'{w:.15f}' for w in weights),
            f'{coeff[-1]+5e-9:.12f}', ' '.join(f'{z:.12f}' for z in roots)]


def generate():
    with (HERE/'dual.csv').open('w', newline='') as f:
        out = csv.writer(f, lineterminator='\n')
        out.writerow(['order','tolerance','minute','deadline',*[f'w{int(t)}' for t in T],'fee','roots'])
        for tol in (1, 1.25, 1.5):
            for delta in (range(5) if tol == 1 else [0]):
                for order, sign in [(1,-1), (5,1)]:
                    out.writerow(dual(order,tol,81+sign*delta))
        for order, deadline in [(1,69),(1,70),(9,0),(10,0)]:
            out.writerow(dual(order,1,81,deadline))
    with (HERE/'paths.csv').open('w', newline='') as f:
        out = csv.writer(f, lineterminator='\n')
        out.writerow(['order','tolerance','deadline','rates_per_hour','weights_pct','baseline_pct'])
        cases = [(j,tol,60 if j==1 else 0) for tol in (1,1.25,1.5) for j in (1,5)]
        cases.extend([(1,1.98,60),(1,1,69),(1,1,70),(9,1,0),(10,1,0)])
        for order, tol, deadline in cases:
            x, _ = solve(order, tol-1e-6, deadline)
            n = 2 if order == 1 else 3
            out.writerow([order,tol,deadline,' '.join(f'{k:.12f}' for k in x[:n]),
                          ' '.join(f'{v-1e-9:.12f}' for v in x[n:2*n]),
                          f'{x[-1]:.12f}' if n == 2 else '0'])


if __name__ == '__main__':
    generate()
