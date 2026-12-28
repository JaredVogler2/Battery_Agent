"""A64–65. Localize the counter exception and bracket registration thresholds."""
import argparse
from functools import lru_cache
from pathlib import Path
from statistics import mean

import numpy as np

from availability import inventory
from cycling_energy import artifact
from shift_window import extrema
from sodium_rate_extract import read,integrate,ROLES
from voltage import table

X = .50
TOL = 1e-5  # mV, only used to verify strict bracket signs


def lower(points,repeat):
    """Extremum of change in slow minus medium mean, in mV."""
    slow0,slow1,first0,first1,second0,second1 = points
    old = {'first':first0,'second':second0,'either':min(first0,second0)}
    new = {'first':first1,'second':second1,'either':max(first1,second1)}
    return 1000*(slow1-slow0+old[repeat]-new[repeat])


def bracket(evaluate,end):
    """Enclose the first zero of a continuous nonincreasing lower bound."""
    a,b = 0.,end
    left,right = evaluate(a),evaluate(b)
    if left<=0:
        raise ValueError('initial bound is not positive')
    if right>TOL:
        return dict(status='support exhausted',lo_mAh=b,hi_mAh='',at_lo_mV=right,at_hi_mV='')
    while b-a>1e-4:
        c = (a+b)/2
        middle = evaluate(c)
        if not right-1e-7<=middle<=left+1e-7:
            raise ValueError('nesting error')
        if abs(middle)<TOL:
            # Avoid issuing a bracket with a numerically ambiguous endpoint.
            l,r = max(0.,c-.00004),min(end,c+.00004)
            if evaluate(l)>TOL and evaluate(r)<-TOL:
                a,b,left,right = l,r,evaluate(l),evaluate(r)
                break
            raise ValueError('flat or numerically ambiguous root')
        if middle>0:
            a,left = c,middle
        else:
            b,right = c,middle
    if not left>TOL or not right<-TOL:
        raise ValueError('check bracket')
    return dict(status='crossing',lo_mAh=a,hi_mAh=b,at_lo_mV=left,at_hi_mV=right)


def extremes(curves,pairs,gain,reference):
    @lru_cache(None)
    def case(H):
        points = []
        for start,stop in pairs:
            row = []
            for role in (reference,'first','second'):
                for k,side in ((start,1),(stop,0)):
                    index = side if role==reference else 1-side
                    bounds = extrema(*curves[k,role],X,H/1000,gain=gain)
                    row.append(bounds[index][0])
            points.append(row)
        return points
    cap = min(curves[k,role][0][-1] for pair in pairs for k in pair
              for role in (reference,'first','second'))
    end = min(50.,1000*(cap*(1-gain)-X)-1e-6)
    if end<=0:
        raise ValueError('coverage')
    for repeat in ('second','first','either'):
        def bound(H):
            return mean(lower(p,repeat) for p in case(H))
        yield dict(metric='K' if reference=='charge' else 'G',gain=gain,repeat=repeat,initial_mV=bound(0.),max_tested_mAh=float(end),
                   **bracket(bound,end))


def nearby(curves,audit):
    """Compare supported means before and beyond the observed step."""
    changed = [r for r in audit if float(r['back_mAh'] or 0)>1]
    if len(changed)!=1 or changed[0]['role']!='slow':
        raise ValueError('inspect jump population')
    event = changed[0]
    serial = event['cell']
    refs = {r['cohort']:r for r in table('sodium_rate_screen')
            if r['cell']==serial and float(r['width_Ah'])==X}
    start,stop = refs['primary']['first_record'],refs['primary']['last_record']
    prev = refs['counter']['last_record']
    if stop!=event['record'] or prev==stop:
        raise ValueError('check chronology')
    for x in (.025,.05,.075,.09,.095,.1,.125,.15,.20,.25,.5,.75):
        for k in (start,prev,stop):
            raw = {}
            for role in ('charge','slow','first','second'):
                q,w = curves[k,role]
                raw[role] = np.interp(x,q,w)/x
            yield dict(record=k,width_Ah=x,**{name+'_V':float(v) for name,v in raw.items()},
                       gap_mV=float(1000*(raw['slow']-raw['second'])),
                       slow_loop_mV=float(1000*(raw['charge']-raw['slow'])))


def run(folder,write=False):
    refs = {r['record']:r for r in inventory()[1]}
    audit = table('sodium_rate_audit')
    source = {(r['record'],r['role']):r for r in audit}
    curves,output = {},[]
    for name in ('primary','counter'):
        pairs = [(r['first_record'],r['last_record']) for r in table('sodium_rate_screen')
                 if r['cohort']==name and float(r['width_Ah'])==X]
        if len(pairs)!=33:
            raise ValueError('serial count')
        for k in sorted({k for pair in pairs for k in pair}):
            if (k,'slow') in curves:
                continue
            for role,trace in zip(ROLES,read((folder,refs[k])),strict=True):
                check,curve = integrate(trace,role)
                if curve is None or any(str(round(v,9) if isinstance(v,float) else v)!=source[k,role][field]
                                        for field,v in check.items()):
                    raise ValueError('source mismatch')
                curves[k,role] = curve
        for gain in (.01,0.):
            for reference in ('slow','charge'):
                output.extend(dict(cohort=name,**z) for z in extremes(curves,pairs,gain,reference))
    compare = {(r['cohort'],r['metric']):float(r['mean_lo']) for r in table('sodium_rate_summary')
               if r['width_Ah']=='0.5' and r['offset_mAh']=='0'}
    for r in output:
        if r['gain']==.01 and r['repeat']=='second':
            if abs(r['initial_mV']-compare[r['cohort'],r['metric']]-.0004)>1e-5:
                raise ValueError('window comparison disagrees at zero shift')
    artifact('registration',output,write,'sodium_rate')
    artifact('nearby',list(nearby(curves,audit)),write,'sodium_rate')
    print('Checked',len(output),'registration comparisons and',len(curves),'raw paths.')


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--raw',required=True,type=Path)
    parser.add_argument('--write',action='store_true')
    args = parser.parse_args()
    run(args.raw,args.write)
