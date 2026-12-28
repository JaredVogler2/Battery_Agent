"""Generate supporting weights and explicit counterexamples for readout.py."""
import csv
from pathlib import Path
import sys
import numpy as np
from scipy.optimize import linprog
from scipy.special import gammainc

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from recovery import observations


def search(order, rate, tol):
    obs = observations()
    t = np.array(list(obs))
    y = np.array([float(v) for v in obs.values()])
    k = np.geomspace(.0001, 1e4, 600)

    def basis(q):
        x = (t + q/rate - (order == 1))[:, None] * k
        return np.c_[np.ones(len(t)), gammainc(order, x)]

    lo, hi = y-tol, y+tol
    A = np.r_[basis(hi), -basis(lo), np.ones((1, len(k)+1))]
    b = np.r_[hi, -lo, 100.]
    res = linprog(np.r_[np.zeros(len(k)+1), 1.],
                  np.c_[A, np.r_[-np.ones(12), 0]], b,
                  bounds=[(.00001, None)] + [(0, None)]*len(k) + [(None, None)])
    if not res.success:
        raise ArithmeticError(res.message)
    if res.fun > 0:
        w = -res.ineqlin.marginals
        return [[rate, tol, order, 'dual', int(i % 6), int(1 if i < 6 else -1),
                 f'{w[i]:.9f}'] for i in range(12) if w[i] > 1e-9]
    return [[rate, tol, order, 'path', i, f'{a:.9f}', f'{v-1.e-7:.8f}']
            for i, (a,v) in enumerate(zip(np.r_[0,k], res.x[:-1])) if v > 1e-8]


if __name__ == '__main__':
    with (HERE/'inputs.csv').open('w',newline='') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(['rate','error','order','type','index','sign_or_k','weight'])
        for r in (50,60,75,85,90,100):
            w.writerows(search(1,r,1))
        w.writerows(search(1,50,1.3))
        for r in (50,60):
            w.writerows(search(5,r,.5))
