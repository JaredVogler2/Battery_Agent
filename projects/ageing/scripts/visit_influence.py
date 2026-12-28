"""A57. Sensitivity to whole-visit exclusions at a fixed 0.5 degree allowance."""
from math import inf
import sys

from cycling_energy import artifact
from rate_thermal import critical
from shared_rate import GRID, batches, local, program
from voltage import table

CAP = .5
TOL = 1e-7


def projected(lines,cap=CAP):
    """Allowed reciprocal magnitudes y>=0 from nonnegative c*y + m + 2*cap."""
    lo,hi = 0.,inf
    for label,c,m in lines:
        if c>0:
            lo = max(lo,(-m-2*cap)/c)
        elif c<0:
            hi = min(hi,(-m-2*cap)/c)
        elif m+2*cap<0:
            return None
    return (lo,hi) if hi>=lo and hi>0 else None


SCALE = 100.


def compact(x):
    """Return y/(100+y), including gamma=0 at the right limit."""
    return 1. if x==inf else x/(SCALE+x)


def lp_range(batch,s,mode):
    model = program(batch,s,mode)
    # Eliminate the fixed error radius. Multiply each row by (1-r)
    # where r=y/(SCALE+y), and rescale the free segment variables by
    # that same factor. This avoids nearly unbounded LP objectives.
    terms = []
    for i,k,a in model.entries:
        if k==1:
            model.rhs[i] -= a*CAP
        else:
            terms.append((i,k,a*SCALE if k==0 else a))
    model.entries = terms+[(i,0,x) for i,x in enumerate(model.rhs)]
    model.variables[:2] = [(0.,1.),(0.,0.)]
    lo = model.extreme(1)
    if lo.status==2:
        return None
    hi = model.extreme(-1)
    if not lo.success or not hi.success or min(lo.slack)<-1e-7 or min(hi.slack)<-1e-7:
        raise ValueError(('unresolved projection',batch[0][0],s,mode,lo.message,hi.message))
    end = hi.x[0]
    if lo.x[0]>end+1e-8 or not 0<=end<=1:
        raise ValueError('invalid reciprocal interval')
    return (float(lo.x[0]),float(end)) if end>0 else None


def deepest(intervals):
    """Largest overlap of closed intervals intersected with (0,1]."""
    endpoints = {x for bounds in intervals.values() if bounds for x in bounds if 0<x<inf}
    points = sorted(endpoints|{1.})
    # Include interiors so near coincidences do not become spurious witnesses.
    points += [a/2+b/2 for a,b in zip([0.]+points,points)]
    def drop(y,pad):
        return [k for k,b in intervals.items() if b is None or not b[0]+pad<=y<=b[1]-pad]
    best = min(len(drop(y,-TOL)) for y in points)
    for y in points:
        lost = drop(y,TOL)
        if len(lost)==best:
            return y,lost
    raise ValueError('overlap requires boundary review')


def grid_lines(row,s):
    cycle,conditions,_,points = row
    return [(f'{cycle}/{x}/{tag}',c,m) for x in GRID
            for tag,w,c,m in local(conditions,points[x],s)]


def analyze():
    margins,events,counts = [],[],[]
    refs = {(r['cohort'],r['cell'],r['sign']):float(r['required_C'])
            for r in table('shared_models') if r['mode']=='grid'}
    cached = {}
    for name,cell,batch in batches():
        for s,sign in ((1,'positive'),(-1,'negative')):
            lines = [line for row in batch for line in grid_lines(row,s)]
            exact = critical(lines)
            if abs(exact['min_C']-refs[name,cell,sign])>1e-6:
                raise ValueError('local threshold disagrees')
            by_key = {k:(c,m) for k,c,m in lines}
            for side in ('left','right'):
                label = exact[side]
                c,m = by_key.get(label,('',''))
                margins.append(dict(cohort=name,cell=cell,sign=sign,side=side,source=label,
                                    voltage_V=c,temp_C=m,min_C=exact['min_C'],
                                    magnitude_mV_K=exact['gamma_mV_K']))
            for mode in ('grid','combined'):
                base = dict(cohort=name,cell=cell,sign=sign,mode=mode)
                ranges = {}
                for row in batch:
                    key = (s,mode,cell,row[0],name=='first')
                    if key not in cached:
                        bounds = lp_range([row],s,mode)
                        if mode=='grid':
                            check = projected(grid_lines(row,s))
                            if ((bounds is None)!=(check is None) or
                                    (bounds and any(abs(a-compact(b))>TOL for a,b in zip(bounds,check)))):
                                raise ValueError('grid projection')
                        cached[key] = bounds
                    value = ranges[row[0]] = cached[key]
                    events.append(dict(**base,cycle=row[0],empty=value is None,
                                       r_lower=value[0] if value else '',
                                       r_upper=value[1] if value else ''))
                r,omit = deepest(ranges)
                # Exhaust all singleton omissions if one can restore agreement.
                unique = ''
                if len(omit)==1:
                    possible = [k for k in ranges if not deepest(
                        {z:v for z,v in ranges.items() if z!=k})[1]]
                    if len(possible)==1:
                        unique = possible[0]
                remove = {'CC':'1123','BOOST':'1085'}.get(cell)
                alt = {k:v for k,v in ranges.items() if k!=remove}
                counts.append(dict(**base,visits=len(batch),empty=sum(v is None for v in ranges.values()),
                                   minimum_drop=len(omit),example_drop='|'.join(omit),example_r=round(r,8),unique_single=unique,
                                   specific_removal=remove or '',
                                   additional_drop=len(deepest(alt)[1]) if remove else ''))
    return margins,events,counts


def run(write=False):
    for name,data in zip(('support','projection','influence'),analyze()):
        artifact(name,data,write,'shared')
        print('Verified',len(data),name,'rows.')


if __name__=='__main__':
    run('--write' in sys.argv)
