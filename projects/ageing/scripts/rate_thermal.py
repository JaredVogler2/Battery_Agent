"""A51–53. Necessary inequalities at matched charge for a shared voltage curve."""
from collections import defaultdict
from math import inf
import sys

from cycling_energy import artifact
from rate_visits import cohorts, PREFIXES, RATES
from voltage import table

GUARD = 1e-7  # V, A and degrees C, wider than table rounding


def weights(rows):
    limits = []
    for r in rows:
        delta = float(r['max_delta_A'])+.024+GUARD
        j = float(r['nominal_A'])
        limits.append((j-delta,j+delta))
    (a,b),(c,d),(e,f) = limits
    if not 0<a<=b<c<=d<e<=f:
        raise ValueError('overlapping current ranges')
    return (c-b)/(f-b),(d-a)/(e-a)


def conditions(theta,pp,sign=1,temperature_error=None):
    """Inequalities constant + slope * |gamma| >= 0, in V for gamma in V/K."""
    low,high = theta
    # low-rate voltage >= 1C >= high-rate. Bound 1C by two endpoint chords.
    for tag,w in (('low_one',(1,-1,0)),('one_high',(0,1,-1)),('low_high',(1,0,-1)),
                  ('above', (1-low,-1,low)),('below', (high-1,1,-high))):
        constant = slope = 0.
        for k,z in zip(w,pp):
            constant += k*float(z['hi_V' if k>0 else 'lo_V']) + abs(k)*GUARD
            if temperature_error is not None:
                t = -k*sign
                slope += (t*float(z['hi_C' if t>0 else 'lo_C'])+
                          abs(t)*(temperature_error+GUARD))
        yield tag,constant,slope


def feasible(lines):
    lo,hi = 0.,inf
    left,right = 'zero','unbounded'
    for label,c,m in lines:
        if m>0 and -c/m>lo:
            lo,left = -c/m,label
        elif m<0 and -c/m<hi:
            hi,right = -c/m,label
        elif m==0 and c<0:
            return dict(ok=False,min_mV_K='',max_mV_K='',lower_by=label,upper_by=label)
    return dict(ok=lo<=hi,min_mV_K=1000*lo,max_mV_K=1000*hi if hi<inf else '',
                lower_by=left,upper_by=right)


def summarize(cohort,cell,visit,error,by_sign):
    sides = {}
    for name,s in (('positive',1),('negative',-1)):
        sides[name] = feasible(by_sign[s])
    return dict(cohort=cohort,cell=cell,visit=visit,error_C=error,
                excluded=not any(side['ok'] for side in sides.values()),
                **{k+'_'+key:val for k,r in sides.items() for key,val in r.items()})



def critical(lines):
    """Infimum of the independent temperature allowance in the relaxed test.

    For each sign and y=1/abs(gamma), every inequality is a line
    t >= -c*y/2 - m/2. Build its upper envelope on y>=0.
    """
    from fractions import Fraction
    if all(c>=0 for _,c,m in lines):
        return dict(min_C=0.,gamma_mV_K=0.,left='zero slope',right='zero slope')
    items = [(Fraction(0),Fraction(0),'zero error')]
    items += [(-Fraction(str(c))/2,-Fraction(str(m))/2,label) for label,c,m in lines]
    hull = []
    for a,b,tag in sorted(items):
        start = Fraction(0)
        while hull:
            u,v,_,prior = hull[-1]
            if a!=u:
                start = (v-b)/(a-u)
                if start>prior:
                    break
            hull.pop()
        hull.append((a,b,tag,start if hull else Fraction(0)))
    # A negative c guarantees a positive final slope. At the first
    # positive slope the optimum is bracketed by two supporting lines
    # or lies at y=0, the infinite-coefficient limit.
    j = next(i for i,(a,b,label,start) in enumerate(hull) if a>0)
    a,b,right,y = hull[j]
    if j and (hull[j-1][0]>0 or hull[j-1][0]*y+hull[j-1][1]!=a*y+b):
        raise ArithmeticError('invalid supporting lines')
    value = a*y+b
    if any(u*y+v>value for u,v,label in items):
        raise ArithmeticError('invalid upper envelope')
    return dict(min_C=float(value),gamma_mV_K=float(1000/y) if y else 'limit',
                left=hull[j-1][2] if j else 'infinite coefficient',right=right)


def needed(cohort,cell,visit,lines):
    pairs = {name:critical(lines[s]) for name,s in (('positive',1),('negative',-1))}
    return dict(cohort=cohort,cell=cell,visit=visit,
                required_C=min(side['min_C'] for side in pairs.values()),
                **{k+'_'+key:val for k,r in pairs.items() for key,val in r.items()})


def analyze(audit,source):
    pp = {(r['record'],float(r['x_Ah'])):r for r in source}
    currents,heat,thresholds = [],[],[]
    for cohort,cell,batch in cohorts(audit):
        if cohort not in ('primary','first','compact'):
            continue
        all_lines = {e:defaultdict(list) for e in (0.,.5)}
        for _,v in batch:
            theta = weights([v[k] for k in RATES])
            visit = v['one']['cycle']
            clean = not any(int(v[k]['bad_temp']) for k in RATES)
            by_error = {e:defaultdict(list) for e in all_lines}
            for x in PREFIXES:
                rows = [pp[v[k]['record'],x] for k in RATES]
                margin = {k:c for k,c,_ in conditions(theta,rows)}
                worst = min(margin,key=margin.get)
                currents.append(dict(cohort=cohort,cell=cell,cycle=visit,x_Ah=x,
                                     theta_low=theta[0],theta_high=theta[1],
                                     lo_residual_mV=-1000*margin['above'],
                                     hi_residual_mV=1000*margin['below'],
                                     excluded=margin[worst]<0,limiting=worst,
                                     discrepancy_mV=500*max(0.,-margin[worst]),
                                     valid_temperature=clean))
                if clean:
                    for e in all_lines:
                        for s in (1,-1):
                            for tag,c,m in conditions(theta,rows,s,e):
                                line = (f'{visit}/{x}/{tag}',c,m)
                                by_error[e][s].append(line)
                                all_lines[e][s].append(line)
            if clean:
                thresholds.append(needed(cohort,cell,visit,by_error[0.]))
                for e,lines in by_error.items():
                    heat.append(summarize(cohort,cell,visit,e,lines))
        thresholds.append(needed(cohort,cell,'all',all_lines[0.]))
        for e,lines in all_lines.items():
            heat.append(summarize(cohort,cell,'all',e,lines))
    return currents,heat,thresholds


def run(write=False):
    current,heat,thresholds = analyze(table('rates_audit'),table('rates_prefix'))
    artifact('current',current,write,'rates')
    artifact('thermal',heat,write,'rates')
    artifact('threshold',thresholds,write,'rates')


if __name__=='__main__':
    run('--write' in sys.argv)
