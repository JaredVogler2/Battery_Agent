"""A57 offline cross-check in voltage units, without reciprocal LP variables.

Use x = 100 |gamma| with gamma in V/K. The reported compact coordinate
is r = 1/(1+x). This map is applied only after solving the native problem.
"""
from itertools import combinations
from math import inf, isfinite

import numpy as np
from scipy.optimize import linprog

from rate_visits import cohorts, RATES
from voltage import table

EDGES = (0., .75, 1., 1.5)
GUARD = 1e-7
CAP = .5


def observations():
    """Intersect each supplied prefix with the A49 work and temperature bounds."""
    fields = ('lo_V', 'hi_V', 'lo_C', 'hi_C')
    boxes = {(r['record'], float(r['x_Ah']), float(r['y_Ah'])):
             tuple(float(r[k]) for k in fields) for r in table('shared_windows')}
    for row in table('rates_prefix'):
        key = row['record'], 0., float(row['x_Ah'])
        if key in boxes:
            boxes[key] = tuple(fn(x, float(row[k])) for fn, x, k in
                               zip((max, min, max, min), boxes[key], fields))
    return boxes


def project(traces, boxes, sign):
    """Return grid and combined projections for one visit and coefficient sign."""
    keys = [r['record'] for r in traces]
    limits = []
    for row in traces:
        j = float(row['nominal_A'])
        e = float(row['max_delta_A']) + .024 + GUARD
        limits.append((j-e, j+e))
    (a,b), (c,d), (e,f) = limits
    if not 0 < a <= b < c <= d < e <= f:
        raise ValueError('unsupported current ranges')
    lo, hi = (c-b)/(f-b), (d-a)/(e-a)
    weights = [(1,-1,0), (0,1,-1), (1,0,-1), (1-lo,-1,lo), (hi-1,1,-hi)]

    def readings(l, h):
        for key in keys:
            u, v, p, q = boxes[key,l,h]
            if u > v or p > q:
                raise ValueError('empty measurement box')
            yield u-GUARD, v+GUARD, p-GUARD, q+GUARD

    # Each pointwise condition has form 100*c + m*x >= 0. Intersect
    # half-lines directly before adding any shared-window variables.
    lower, upper = 0., inf
    for i in range(1,31):
        point = list(readings(i/20, i/20))
        for w in weights:
            voltage = temperature = 0.
            for k,(u,v,p,q) in zip(w,point):
                voltage += max(k*u, k*v)
                temperature += max(-sign*k*p, -sign*k*q) + abs(k)*CAP
            if temperature > 0:
                lower = max(lower, -100*voltage/temperature)
            elif temperature < 0:
                upper = min(upper, -100*voltage/temperature)
            elif voltage < 0:
                return None, None
    if upper < lower:
        return None, None
    grid = 1/(1+upper), 1/(1+lower)

    # Unknowns after x are nine corrected segment voltages times 100
    # and nine signed contributions from sensor errors in the same units.
    lhs, rhs = [], []
    for j in range(3):
        for w in weights:
            line = np.zeros(19)
            line[1+3*j:4+3*j] = np.negative(w)
            lhs.append(line)
            rhs.append(0.)
    for k in range(10,19):
        for side in (-1,1):
            line = np.zeros(19)
            line[k], line[0] = side, -CAP
            lhs.append(line)
            rhs.append(0.)
    for i,j in combinations(range(4),2):
        fractions = np.diff(EDGES[i:j+1]) / (EDGES[j]-EDGES[i])
        for k,(u,v,p,q) in enumerate(readings(EDGES[i], EDGES[j])):
            for side in (-1,1):
                line = np.zeros(19)
                for n,weight in enumerate(fractions,i):
                    line[1+3*n+k] = line[10+3*n+k] = side*weight
                line[0] = min(side*sign*p, side*sign*q)
                lhs.append(line)
                rhs.append(100*max(side*u, side*v))

    def solve(direction):
        return linprog([direction]+[0.]*18, A_ub=lhs, b_ub=rhs, method='highs',
                       bounds=[(lower, None if upper==inf else upper)]+[(None,None)]*18,
                       options={'primal_feasibility_tolerance':1e-8,
                                'dual_feasibility_tolerance':1e-8})
    start = solve(1)
    if start.status == 2:
        return grid, None
    end = solve(-1)
    if not start.success or (not end.success and end.status != 3):
        raise ValueError((keys, start.message, end.message))
    return grid, (0. if end.status == 3 else 1/(1+end.x[0]), 1/(1+start.x[0]))


def run():
    boxes = observations()
    rows = table('shared_projection')
    saved = {(r['cohort'],r['cell'],r['sign'],r['mode'],r['cycle']):r for r in rows}
    if not rows or len(saved) != len(rows):
        raise ValueError('missing projections or repeated keys')
    cache = {}
    maximum = 0.
    for cohort,cell,batch in cohorts(table('rates_audit')):
        if cohort not in ('primary','first','compact'):
            continue
        for _,visit in batch:
            traces = [visit[k] for k in RATES]
            if any(int(r['bad_temp']) for r in traces):
                continue
            for sign,label in ((1,'positive'),(-1,'negative')):
                group = sign, tuple(r['record'] for r in traces)
                if group not in cache:
                    cache[group] = project(traces, boxes, sign)
                for mode,interval in zip(('grid','combined'), cache[group]):
                    key = cohort,cell,label,mode,visit['one']['cycle']
                    row = saved.pop(key, None)
                    if row is None or row['empty'] != str(interval is None):
                        raise ValueError(('coverage or feasibility disagreement',key))
                    if interval is None:
                        continue
                    for field,value in zip(('r_lower','r_upper'),interval):
                        error = abs(value-float(row[field]))
                        if not isfinite(error) or error > 1e-6:
                            raise ValueError(('projection endpoint',key,field,error))
                        maximum = max(maximum,error)
    if saved:
        raise ValueError('unexpected projection rows')
    print(f'Checked {len(rows)} visit projections in voltage units, maximum endpoint error {maximum:.3g}.')


if __name__ == '__main__':
    run()
