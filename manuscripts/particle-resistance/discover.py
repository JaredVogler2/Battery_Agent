"""Optional numerical discovery path for the alternative electrical windows.

Use a new directory. This reproduces the fitting strategy and searches for
certificates. Exact checks in windows.py use the archived inputs instead.
The numerical result of an optimization is never accepted as a lower bound.
"""
import argparse
from fractions import Fraction as Q
from pathlib import Path
import sys

import numpy as np
from scipy.optimize import root, minimize

from windows import BASE, cases, setup, require

# Previous L = .001, d <= 4, e = .05 witness seeds the exploratory fits.
START = np.array([2.7813964403306, .98704576208724, 1.257106270005, .23236249279874,
                  1.0355759862206, 277.70623667336, 1517.4338615112])


def fit(b, low, err, d):
    freq, ax, ay = np.array(b.DATA, float).T

    def metrics(params):
        x, gx, gy, a, m, t, n = params
        def j(f):
            return 1+m*f*f/(a*a+f*f)+n*f*f/(t*t+f*f)
        g = m*a/(a*a+freq*freq)+n*t/(t*t+freq*freq)
        residual = np.r_[gx/np.hypot(j(freq), (x+g)*freq)-ax,
                         gy/np.hypot(j(freq), (20*x+g)*freq)-ay]
        angles = [(x*i+g[1])*.02/(j(.02)+np.hypot(j(.02), (i*x+g[1])*.02))
                  for i in (1, 20)]
        return residual, j(10)/j(low), angles

    # Seed with the six active optical constraints at the original solution.
    # Move just inside the requested tolerances before rounding the result.
    e, d = err-1.e-8, d-1.e-7
    def first(z):
        r, dr, _ = metrics(np.exp(z))
        return np.r_[100*(r[[1, 4, 6, 9, 16, 17]]+np.array([e,-e,-e,-e,-e,e])), dr-d]

    def slack(z):
        r, dr, _ = metrics(np.exp(z))
        return np.r_[e-r, r+e, d-dr]

    def objective(z):
        u = np.exp(z)
        return np.log(1+u[4]+u[6])

    initial = np.exp(root(first, np.log(START), tol=1.e-12).x)
    sol = minimize(objective, np.log(initial), method='SLSQP',
                   constraints={'type': 'ineq', 'fun': slack},
                   options={'maxiter': 300, 'ftol': 1.e-12})
    u = np.exp(sol.x)
    return u, metrics(u)[2]


def discover(dest, row, low, err, d, bound, upper, skip, retry):
    b, s = setup(low, err)
    u, angles = fit(b, float(low), float(err), float(d))
    values = [format(v, '.14g') for v in u]
    _, p, _, dr = b.witness(dict(enumerate([d, *values])))
    name = row['name']
    require(p < upper, (name, 'rounded upper bound'))
    print(name, *values, 'P', float(p), 'd', float(dr), flush=True)
    if skip or (not bound and not retry):
        return
    trial = not bound
    if trial:
        bound = upper-Q(".02")  # archived failed attempts at 1083.90 and 335.10
    # A pristine imported search module for each recalibrated checker.
    sys.modules['envelope'] = b
    from windows import fresh
    search = fresh(BASE/'search.py')
    search.X_REF, search.Y_REF = [Q(str(round(float(v), 7))) for v in angles]
    run = search.Search(d, bound, max_nodes=550)
    run.initial = np.r_[run.initial, u[3], u[5]]
    path = dest/(name+'.json')
    try:
        run.save(path)
    except RuntimeError as exc:
        if trial and isinstance(exc.args[0], tuple) and exc.args[0][0] == 'search budget':
            print(name, 'no lower certificate at', float(bound), exc.args[0][:3], flush=True)
            return
        raise
    require(s.verify(path, s.amplitudes())[:3] == (d, 'absolute', bound), name)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('dest', type=Path)
    parser.add_argument('--fits-only', action='store_true')
    parser.add_argument('--retry-incomplete', action='store_true',
                        help='also retry the two unsuccessful lower proofs')
    parser.add_argument('--case', choices=[r['name'] for r, *_ in cases()])
    opt = parser.parse_args()
    opt.dest.mkdir(parents=True, exist_ok=False)
    for entry in cases():
        if opt.case in (None, entry[0]['name']):
            discover(opt.dest, *entry, opt.fits_only, opt.retry_incomplete)
