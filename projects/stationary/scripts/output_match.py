"""S09. Apparent mode efficiency at equal delivered Wh per sampled cell."""
import csv
from fractions import Fraction as Q
from functools import lru_cache
from hashlib import sha256
import io
from itertools import pairwise
import sys
from typing import NamedTuple

from storage_control import Point, RESULTS, SOURCES, decimal, evaluate, line, shape

MODES = ('CP','CC')
REPEATS = ('2','1','mean')
MODELS = ('LFP','Na_HP')


def read(temp):
    filename,digest = SOURCES[temp]
    raw = (RESULTS/filename).read_bytes()
    if sha256(raw).hexdigest()!=digest:
        raise ValueError('extract changed')
    rows = list(csv.DictReader(io.StringIO(raw.decode())))
    if len(rows)!=240:
        raise ValueError('source inventory')
    return rows


def sample(rows,model,repeat):
    """Pair the two repeats by setting before averaging each coordinate."""
    if repeat not in REPEATS:
        raise ValueError('unknown repeat')
    selected = [r for r in rows if r['model']==model]
    ids = sorted({r['cell'] for r in selected})
    rates = sorted({r['rate'] for r in selected})
    points = {(r['cell'],r['mode'],r['rate'],r['repeat']):
              Point(Q(r['discharge_h']),Q(r['output_Wh']),Q(r['input_Wh'])-Q(r['output_Wh']))
              for r in selected}
    if len(ids)!=4 or len(rates)!=5 or len(points)!=len(selected) or len(points)!=80:
        raise ValueError('missing or duplicate pairs')
    def curve(cell,mode):
        items = []
        for rate in rates:
            a,b = [points[cell,mode,rate,k] for k in ('1','2')]
            if repeat=='mean':
                items.append(Point(*((x+y)/2 for x,y in zip(a,b))))
            else:
                items.append(points[cell,mode,rate,repeat])
        return tuple(sorted(items))
    return {m:{c:curve(c,m) for c in ids} for m in MODES}


def issues(curve):
    """Observed slopes must be invertible. Inserted points obey weak S08 order."""
    failures = []
    if any(min(p)<=0 for p in curve):
        failures.append('nonpositive')
    for i,(a,b) in enumerate(pairwise(curve),1):
        for reason,bad in (('time',a.time>=b.time),('output',a.output>=b.output),
                           ('loss',a.loss<=b.loss),('input',a.energy>b.energy),
                           ('power',a.output*b.time<b.output*a.time)):
            if bad:
                failures.append(f'{reason}@{i}')
    if all(a.time<b.time for a,b in pairwise(curve)):
        for i,(a,b,c) in enumerate(zip(curve,curve[1:],curve[2:]),1):
            if line(a,b,1)[1]<line(b,c,1)[1]:
                failures.append(f'output_curvature@{i}')
            if line(a,b,2)[1]>line(b,c,2)[1]:
                failures.append(f'loss_curvature@{i}')
    if not failures:
        shape(curve)
    return failures


class Bounds(NamedTuple):
    early: Point
    late: Point
    chord: Point


def inverse(p,value):
    return (value-p[0])/p[1]


@lru_cache(maxsize=16000)
def bounds(curve,o):
    """Exact time and loss extrema for one output, after checking observed shape."""
    if not curve[0].output<=o<=curve[-1].output:
        raise ValueError('unsupported output')
    if o==curve[0].output:
        return Bounds(*([curve[0]]*3))
    i = next(j for j,p in enumerate(curve) if p.output>=o)-1
    a,b = curve[i:i+2]
    out,loss = line(a,b,1),line(a,b,2)
    last = inverse(out,o)
    first = a.time*o/a.output
    minimum = max(b.loss,a.energy-o)
    for j in (i-1,i+1):
        if 0<=j<len(curve)-1:
            u,v = curve[j:j+2]
            adj = line(u,v,2)
            first = max(first,inverse(line(u,v,1),o),inverse(adj,b.energy-o))
            minimum = max(minimum,evaluate(adj,last))
    maximum = min(b.energy-o,evaluate(loss,first))
    result = Bounds(Point(first,o,maximum),Point(last,o,minimum),
                    Point(last,o,evaluate(loss,last)))
    if not (a.time<first<=last<=b.time and minimum<=maximum):
        raise ArithmeticError('infeasible insertion')
    for p in result:
        if p not in curve:
            shape(sorted((*curve,p)))
    return result


def mean(values):
    return sum(values)/len(values)


def knots(groups):
    curves = [c for group in groups.values() for c in group.values()]
    l = max(c[0].output for c in curves)
    h = min(c[-1].output for c in curves)
    if l>=h:
        raise ValueError('no common support')
    return sorted({p.output for c in curves for p in c if l<=p.output<=h})


def efficiency(o,loss):
    return 100*o/(o+loss)


class Margin(NamedTuple):
    output: Q
    adverse: Q
    favorable: Q

    @property
    def difference(self):
        return self.favorable-self.adverse

    @property
    def pp(self):
        return efficiency(self.output,self.adverse)-efficiency(self.output,self.favorable)


def margin(a,b,o):
    return Margin(o,mean([bounds(c,o).early.loss for c in a.values()]),
                  mean([bounds(c,o).late.loss for c in b.values()]))


def coarse(u,v):
    """Upper bound for the nonnegative part on a knot interval."""
    a,b = u.output,v.output
    if not (a<b and v.adverse<=u.adverse and v.favorable<=u.favorable):
        raise ArithmeticError('loss envelope order')
    return 100*b*max(0,u.difference,v.difference)/((a+v.adverse)*(a+v.favorable))


def certified(u,v,threshold):
    """Test threshold against the entire interval using loss chords.

    With the two bounding chords in the denominator the cross product
    is a quadratic in the unit interval coordinate. Check its exact minimum.
    """
    def form(p,q):
        return (threshold*(p.output+p.adverse)*(q.output+q.favorable)
                -100*p.output*q.difference)
    c,end = form(u,u),form(v,v)
    b = form(u,v)+form(v,u)-2*c
    a = end-b-c
    if min(c,end)<0:
        return False
    return not (a>0 and -2*a<b<0 and 4*a*c<b*b)


def scan(a,b,grid):
    pts = [margin(a,b,o) for o in grid]
    sign = max(p.difference for p in pts)
    raw = max(coarse(u,v) for u,v in pairwise(pts))
    best = max(pts,key=lambda p:p.pp)
    # Try to prove the knot optimum exactly before any subdivisions.
    intervals = list(pairwise(pts))
    extra = 0
    while intervals:
        u,v = intervals.pop()
        if certified(u,v,best.pp):
            continue
        if extra>=60:
            raise ArithmeticError('unresolved efficiency maximum')
        p = margin(a,b,(u.output+v.output)/2)
        best = max(best,p,key=lambda z:z.pp)
        intervals.extend(((u,p),(p,v)))
        extra += 1
    if (best.pp>0)!=(sign>0) or best.pp>raw:
        raise ArithmeticError('inconsistent sign proof')
    return dict(max_loss_gap_Wh=decimal(sign),candidate_Wh=decimal(best.output,digits=16),
                max_lower_pp=decimal(best.pp,-1),max_upper_pp=decimal(best.pp,1),
                positive_bound_pp=decimal(raw,1),positive=best.pp>0,
                at_least_half_pp=best.pp>=Q(1,2),subdivisions=extra)


def summary(temp,model,repeat,groups):
    row = dict(temp_C=temp,model=model,repeat=repeat)
    fail = [f'{m}/{cell}/'+','.join(f) for m,g in groups.items()
            for cell,c in g.items() if (f:=issues(c))]
    row.update(failed_curves=len(fail),failures='|'.join(fail))
    if not fail:
        grid = knots(groups)
        row.update(low_Wh=decimal(grid[0],digits=16),high_Wh=decimal(grid[-1],digits=16),
                   knots=len(grid))
        for a,b in (MODES,MODES[::-1]):
            row.update({a+'_'+key:value for key,value in scan(groups[a],groups[b],grid).items()})
    return row


def time_lines(curve,o):
    """Earliest time is a maximum of affine functions. Latest time is affine.

    Use a strict interior representative o to select the measured segment.
    Return (slope, intercept) in delivered energy, for use on its closure.
    """
    i = next(j for j,p in enumerate(curve) if p.output>o)-1
    a,b = curve[i:i+2]
    early = [(a.time/a.output,Q(0))]
    for j in (i-1,i+1):
        if 0<=j<len(curve)-1:
            u,v = curve[j:j+2]
            c,d = line(u,v,1)
            e,f = line(u,v,2)
            early.extend([(1/d,-c/d),(-1/f,(b.energy-e)/f)])
    c,d = line(a,b,1)
    return early,(1/d,-c/d)


def minimum_max(lines,lo,hi):
    """Minimize the upper envelope of affine lines. Verify by active slopes."""
    stack = []
    for m,b in sorted(set(lines)):
        while stack:
            M,B,start = stack[-1]
            if M!=m:
                t = (B-b)/(m-M)
                if start is None or t>start:
                    break
            stack.pop()
        stack.append((m,b,t if stack else None))
    t = hi
    for m,b,start in stack:
        if m>=0:
            t = lo if start is None else max(lo,min(hi,start))
            break
    v = max(m*t+b for m,b in lines)
    slopes = [m for m,b in lines if m*t+b==v]
    if (t>lo and min(slopes)>0) or (t<hi and max(slopes)<0):
        raise ArithmeticError('missing supporting slopes')
    return v,t


def separation(groups,paired):
    """Minimum time mismatch over all common outputs, allowing all completions."""
    best = None
    curves = {(key,c):curve for key,v in groups.items() for c,curve in v.items()}
    for l,h in pairwise(knots(groups)):
        pieces = {k:time_lines(curve,(l+h)/2) for k,curve in curves.items()}
        lines = {(Q(0),Q(0))}
        for (mode,c),(early,_) in pieces.items():
            for (other,cell),(_,late) in pieces.items():
                if paired and (cell!=c or mode==other):
                    continue
                lines.update((m-late[0],b-late[1]) for m,b in early)
        v,t = minimum_max(lines,l,h)
        if best is None or v<best[0]:
            best = v,t
    v,t = best
    test = max([Q(0)]+[bounds(p,t).early.time-bounds(q,t).late.time
               for (mode,c),p in curves.items() for (other,cell),q in curves.items()
               if not paired or (cell==c and mode!=other)])
    if test!=v:
        raise ArithmeticError('duration witness')
    return v,t


def witnesses(temp,model,repeat,groups,target,delta):
    """Per cell and pooled lower/upper efficiencies with independent target errors."""
    if delta<0:
        raise ValueError('negative output tolerance')
    for label in (*sorted(groups['CP']),'pooled'):
        ids = sorted(groups['CP']) if label=='pooled' else [label]
        record = dict(temp_C=temp,model=model,repeat=repeat,cell=label,
                      target_Wh=decimal(target,digits=3),allowance_Wh=decimal(delta,digits=3))
        low,high,chord = {},{},{}
        for mode,g in groups.items():
            a,b = target-delta,target+delta
            first = [bounds(g[c],a).early for c in ids]
            last = [bounds(g[c],b).late for c in ids]
            low[mode] = efficiency(a,mean([p.loss for p in first]))
            high[mode] = efficiency(b,mean([p.loss for p in last]))
            chord[mode] = efficiency(target,mean([bounds(g[c],target).chord.loss for c in ids]))
            record.update({mode+'_early_h':decimal(min(p.time for p in first),-1),
                           mode+'_late_h':decimal(max(p.time for p in last),1),
                           mode+'_low_pct':decimal(low[mode],-1),
                           mode+'_high_pct':decimal(high[mode],1)})
        yield dict(**record,chord_pp=decimal(chord['CP']-chord['CC']),
                   lower_pp=decimal(low['CP']-high['CC'],-1),
                   upper_pp=decimal(high['CP']-low['CC'],1))


def primary_knots(temp,model,groups):
    """Secondary check of the individual cells on the common knot union."""
    cp,cc = groups['CP'],groups['CC']
    for o in knots(groups):
        cellwise = [margin({c:cp[c]},{c:cc[c]},o).pp for c in cp]
        pooled = margin(cp,cc,o).pp
        if min(cellwise)>0 and pooled<min(cellwise):
            raise ArithmeticError('harmonic-mean comparison')
        for c,pp in zip(cp,cellwise):
            yield dict(temp_C=temp,model=model,repeat='2',output_Wh=decimal(o,digits=16),
                       cell=c,CP_cell_lower_pp=decimal(pp,-1),
                       CP_min_cell_lower_pp=decimal(min(cellwise),-1),
                       CP_pooled_lower_pp=decimal(pooled,-1),
                       CP_pooled_upper_pp=decimal(-margin(cc,cp,o).pp,1))


def tables():
    comparisons,checks,gaps,cells = [],[],[],[]
    for temp in SOURCES:
        rows = read(temp)
        for model in MODELS:
            for repeat in REPEATS:
                groups = sample(rows,model,repeat)
                item = summary(temp,model,repeat,groups)
                comparisons.append(item)
                if item['failed_curves']:
                    continue
                if repeat=='2':
                    cells.extend(primary_knots(temp,model,groups))
                for paired in (True,False):
                    gap,o = separation(groups,paired)
                    gaps.append(dict(temp_C=temp,model=model,repeat=repeat,
                                     comparison='paired' if paired else 'all',
                                     output_Wh=decimal(o,digits=16),exact_output=str(o),
                                     minimum_lower_min=decimal(60*gap,-1),
                                     minimum_upper_min=decimal(60*gap,1)))
                targets = {(10,'LFP'):Q('5.23'),(25,'Na_HP'):Q('3.365')}
                if (temp,model) in targets:
                    for delta in (Q(0),Q('.001')):
                        checks.extend(witnesses(temp,model,repeat,groups,targets[temp,model],delta))
    return {'output_match':comparisons,'output_match_witnesses':checks,
            'output_match_gaps':gaps,'output_match_cells':cells}


def run(write=False):
    for stem,rows in tables().items():
        buf = io.StringIO()
        out = csv.DictWriter(buf,fieldnames=rows[0],lineterminator='\n')
        out.writeheader()
        out.writerows(rows)
        path = RESULTS/(stem+'.csv')
        if write:
            path.write_text(buf.getvalue())
        elif path.read_text()!=buf.getvalue():
            raise ValueError('stale '+stem)
        print('Checked',len(rows),stem,'rows.')


if __name__=='__main__':
    run('--write' in sys.argv)
