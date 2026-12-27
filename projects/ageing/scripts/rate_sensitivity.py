"""A23. Sensitivity of the exploratory A22 transfer to calibration and readings."""
from collections import defaultdict
from itertools import product
import sys

import numpy as np

from cycling_energy import artifact, metrics
from intermittent import CELLS
from rate_error import ANCHORS, TEST, split, train
from voltage import table


def extremes(x,y,c,tol):
    """Piecewise-linear interpolation with endpoint clamping."""
    values = [float(np.interp(c+delta,x,y)) for delta in (-tol,tol)]
    values.extend(v for u,v in zip(x,y) if abs(c-u)<=tol)
    return min(values),max(values)


def assess():
    data = [r for r in split() if r['match']=='voltage']
    curves,inputs = defaultdict(list),{}
    for r in table('intermittent_inputs'):
        if r['rate']=='0.1C':
            curves[r['cell'],int(r['chamber'])].append((float(r['last_V']),float(r['actual'])))
        else:
            name = f"{r['cell']}_{r['chamber']}_1C_{r['pulse']}"
            inputs[name] = float(r['last_V'])
    curves = {key:tuple(zip(*sorted(values))) for key,values in curves.items()}
    for x,y in curves.values():
        if len(set(x))!=len(x):
            raise ValueError('resolve voltage ties')
    for held in CELLS:
        tests = [r for r in data if r['cell']==held and r['chamber'] in TEST]
        for omitted in ['none']+[c for c in CELLS if c!=held]:
            fit = train([r for r in data if r['cell']!=omitted],held)
            factors = [fit[t]['scale'] for t in ANCHORS]
            perturbations = [(0,0)] if omitted!='none' else [(0,0),(1,0),(5,0),(0,1),(1,1),(5,1)]
            for mv,deg in perturbations:
                errors = []
                for r in tests:
                    t = r['chamber']
                    x,y = curves[held,t]
                    powers = extremes(x,y,inputs[r['record']],mv/1000)
                    scales = extremes(ANCHORS,factors,t,deg)
                    candidates = [a*b-r['actual'] for a,b in product(powers,scales)]
                    err = max(candidates,key=abs)
                    errors.append(dict(r,adjusted=err+r['actual']))
                stats,_ = metrics(errors,'adjusted')
                top = max(errors,key=lambda r:abs(r['adjusted']-r['actual']))
                yield dict(held=held,omitted=omitted,mV=mv,deg_C=deg,records=stats['records'],
                           worst_mae_Wh=stats['mae_Wh'],max_abs_Wh=stats['max_abs_Wh'],
                           worst_record=top['record'],outside=sum(
                               abs(r['adjusted']-r['actual'])>.1 for r in errors))


def run(write=False):
    artifact('sensitivity',list(assess()),write,'rate_error')


if __name__=='__main__':
    run('--write' in sys.argv)
