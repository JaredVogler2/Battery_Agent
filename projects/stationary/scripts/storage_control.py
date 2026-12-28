"""S08. Bounds on apparent CP versus CC efficiency under duration mismatch."""
from bisect import bisect_left
import csv
from fractions import Fraction as Q
from functools import lru_cache
from hashlib import sha256
from heapq import heappop, heappush
import io
from itertools import combinations, pairwise
from math import lcm
from pathlib import Path
import sys
from typing import NamedTuple

RESULTS = Path(__file__).resolve().parents[1]/'results'
OUT = RESULTS/'control_margin.csv'
SOURCES = {
    10: ('cold_cycles.csv','ee30f346e98e1734c160acddd67f1c4d9cead0fecf1f10802cf3ad15ebe7f714'),
    25: ('cycles.csv','5a22f180a153d5c1b405104dea1cb5fb3507fccfadaee3c5262149e6c2023b6b'),
}
MINUTES = (0,1,3,5,10,15,20)
TOL = Q(9999,10**9)  # leave room for outward rounding to 9 decimal places
PAD = Q(1,10**10)


class Point(NamedTuple):
    time: Q
    output: Q
    loss: Q

    @property
    def energy(self):
        return self.output+self.loss


def shape(curve):
    if len(curve)<2 or any(min(p)<=0 for p in curve):
        raise ValueError('nonpositive data')
    for a,b in pairwise(curve):
        if not (a.time<b.time and a.output<=b.output and a.loss>=b.loss
                and a.energy<=b.energy and a.output*b.time>=b.output*a.time):
            raise ValueError('monotonicity')
    for a,b,c in zip(curve,curve[1:],curve[2:]):
        if (line(a,b,1)[1]<line(b,c,1)[1] or line(a,b,2)[1]>line(b,c,2)[1]):
            raise ValueError('curvature')


def load(temp):
    path,digest = SOURCES[temp]
    raw = (RESULTS/path).read_bytes()
    if sha256(raw).hexdigest()!=digest:
        raise ValueError('recheck S08 input version')
    rows = list(csv.DictReader(io.StringIO(raw.decode())))
    if len(rows)!=240:
        raise ValueError('inventory')
    groups = {}
    for model in ('LFP','Na_HP'):
        for mode in ('CP','CC'):
            sub = [r for r in rows if (r['model'],r['mode'],r['repeat'])==(model,mode,'2')]
            ids = sorted({r['cell'] for r in sub})
            if len(ids)!=4 or len(sub)!=20:
                raise ValueError('missing cells')
            curves = {}
            for cell in ids:
                records = [r for r in sub if r['cell']==cell]
                if len(records)!=5 or len({r['rate'] for r in records})!=5:
                    raise ValueError('missing setting')
                points = sorted(Point(Q(r['discharge_h']),Q(r['output_Wh']),
                                      Q(r['input_Wh'])-Q(r['output_Wh'])) for r in records)
                shape(points)
                if any(a.output>=b.output or a.loss<=b.loss for a,b in pairwise(points)):
                    raise ValueError('recheck strict decrease of the guarantee with mismatch')
                if points[0].time>=2 or points[-1].time<=8:
                    raise ValueError('duration support')
                curves[cell] = tuple(points)
            groups[model,mode] = curves
        if groups[model,'CC'].keys()!=groups[model,'CP'].keys():
            raise ValueError('modes use different cells')
    return groups


def line(a,b,index):
    slope = (b[index]-a[index])/(b.time-a.time)
    return a[index]-slope*a.time,slope


def evaluate(p,t):
    return p[0]+p[1]*t


@lru_cache(maxsize=512)
def candidates(curve,i,upper):
    a,b = curve[i:i+2]
    if not upper:
        return (line(a,b,1),),(line(a,b,2),)
    outputs = [(b.output,Q(0)),(Q(0),a.output/a.time)]
    losses = [(b.loss,Q(0))]
    for j in (i-1,i+1):
        if 0<=j<len(curve)-1:
            u,v = curve[j:j+2]
            outputs.append(line(u,v,1))
            losses.append(line(u,v,2))
    # Clip the joint extreme to a.input <= output + loss <= b.input.
    cap = outputs+[(b.energy-c,-m) for c,m in losses]
    floor = losses+[(a.energy-c,-m) for c,m in outputs]
    return tuple(cap),tuple(floor)


def insert(curve,t,upper):
    if not curve[0].time<=t<=curve[-1].time:
        raise ValueError('extrapolation')
    i = next(k for k,p in enumerate(curve) if p.time>=t)
    if curve[i].time==t:
        return curve[i]
    cap,floor = candidates(curve,i-1,upper)
    return Point(t,min(evaluate(l,t) for l in cap),max(evaluate(l,t) for l in floor))


def pooled(group,t,upper,verify=False):
    out = loss = Q(0)
    for curve in group.values():
        p = insert(curve,t,upper)
        if verify and p not in curve:
            shape(sorted((*curve,p)))
        out += p.output
        loss += p.loss
    return Point(t,out,loss)


def knots(group,upper):
    points = {Q(2),Q(8)}
    for curve in group.values():
        points.update(p.time for p in curve if 2<p.time<8)
        for i,(a,b) in enumerate(pairwise(curve)):
            for lines in candidates(curve,i,upper):
                for (u,v),(w,z) in combinations(lines,2):
                    if v!=z:
                        t = (w-u)/(v-z)
                        if a.time<t<b.time and 2<t<8:
                            points.add(t)
    return sorted(points)


class Efficiency:
    """Exact pooled efficiency, a ratio of two affine functions on each piece."""
    def __init__(self,group,upper):
        self.times = knots(group,upper)
        values = [pooled(group,t,upper) for t in self.times]
        self.coefficients = []
        for a,b in pairwise(values):
            if a.output>b.output or a.loss<b.loss:
                raise ValueError('nonmonotone envelope')
            u,v = line(a,b,1)
            w,z = line(a,b,2)
            terms = 100*u,100*v,u+w,v+z
            factor = lcm(*(p.denominator for p in terms))
            self.coefficients.append(tuple(int(p*factor) for p in terms))

    def piece(self,t):
        if not 2<=t<=8:
            raise ValueError('out of domain')
        i = max(0,bisect_left(self.times,t)-1)
        return self.coefficients[i]

    def __call__(self,t):
        a,b,c,d = self.piece(t)
        n,m = t.numerator,t.denominator
        return Q(a*m+b*n,c*m+d*n)


def positive(lower,upper,d,s):
    """Exact sign test on the full window via cross-multiplied quadratics."""
    d,s = Q(d),Q(s)
    k2 = ((1-s)/(1+s))**2
    left,right = 2+d,8-d
    cuts = {left,right}
    cuts.update(t+d for t in lower.times if left<t+d<right)
    cuts.update(t-d for t in upper.times if left<t-d<right)
    for l,h in pairwise(sorted(cuts)):
        mid = (l+h)/2
        a,b,c,e = lower.piece(mid-d)
        u,v,w,z = upper.piece(mid+d)
        a,c = a-b*d,c-e*d
        u,w = u+v*d,w+z*d
        # Sign of k²*lower(t-d) - upper(t+d) for l <= t <= h.
        A = k2*b*z-v*e
        B = k2*(a*z+b*w)-u*e-v*c
        C = k2*a*w-u*c
        if max((A*t+B)*t+C for t in (l,h))>0:
            return True
        if A<0 and l < -B/(2*A) < h and 4*A*C-B*B<0:
            return True
    return False


def threshold(lower,upper,s):
    """Bracket the last positive margin in minutes on the explored 0–20 range."""
    if not positive(lower,upper,Q(0),s):
        return '',''
    l,h = 0,200000
    if positive(lower,upper,Q(h,600000),s):
        raise ValueError('increase threshold search support')
    while h-l>1:
        mid = (l+h)//2
        if positive(lower,upper,Q(mid,600000),s):
            l = mid
        else:
            h = mid
    return decimal(Q(l,10000),digits=4),decimal(Q(h,10000),digits=4)


def maximize(lower,upper,d,s):
    """Maximize f(t)-g(t). Each interval has upper bound f(right)-g(left)."""
    d,s = Q(d),Q(s)
    if not 0<=d<3 or not 0<=s<1:
        raise ValueError('invalid uncertainties')
    k = (1-s)/(1+s)
    def evaluate_at(t):
        return k*lower(t-d),upper(t+d)/k
    left,right = 2+d,8-d
    fl,gl = evaluate_at(left)
    fr,gr = evaluate_at(right)
    best,witness = max((fl-gl,left),(fr-gr,right))
    # Negative bounds order the heap from greatest to least promise.
    heap = [(gl-fr,left,right,fl,gl,fr,gr)]
    while -heap[0][0]>best+TOL:
        _,l,h,fl,gl,fr,gr = heappop(heap)
        t = (l+h)/2
        f,g = evaluate_at(t)
        if not (fl<=f<=fr and gl<=g<=gr):
            raise ArithmeticError('envelope order')
        if f-g>best:
            best,witness = f-g,t
        heappush(heap,(gl-f,l,t,fl,gl,f,g))
        heappush(heap,(g-fr,t,h,f,g,fr,gr))
    live = [(l,h) for neg,l,h,*_ in heap if -neg>=best-PAD]
    return (best,-heap[0][0],witness,min(l for l,h in live),max(h for l,h in live),
            len(heap),len(live))


def decimal(x,direction=0,digits=9):
    scale = 10**digits
    value = (x*scale//1 if direction<0 else -((-x*scale)//1)
             if direction>0 else round(x*scale))
    return ('-' if value<0 else '')+f'{abs(value)//scale}.{abs(value)%scale:0{digits}d}'


def rows():
    for temp in SOURCES:
        data = load(temp)
        for model in ('LFP','Na_HP'):
            samples = {mode:data[model,mode] for mode in ('CP','CC')}
            eta = {(mode,upper):Efficiency(group,upper) for mode,group in samples.items()
                   for upper in (False,True)}
            cases = [('CP','CC',i,Q(0)) for i in MINUTES]
            cases.extend(('CP','CC',i,Q(1,1000)) for i in (0,5))
            cases.append(('CC','CP',0,Q(0)))
            for a,b,minutes,s in cases:
                d,k = Q(minutes,60),(1-s)/(1+s)
                lower,upper = eta[a,False],eta[b,True]
                lo,hi,t,left,right,count,kept = maximize(lower,upper,d,s)
                p = pooled(samples[a],t-d,False,True)
                q = pooled(samples[b],t+d,True,True)
                f,g = k*100*p.output/p.energy,100*q.output/(q.energy*k)
                if not (lo==f-g and left<=t<=right and lo<=hi<=lo+TOL):
                    raise ArithmeticError('witness failed')
                if (lo>0)!=positive(lower,upper,d,s) or lo<=0<=hi:
                    raise ArithmeticError('margin sign unresolved')
                cutoff = threshold(lower,upper,s) if not minutes else ('','')
                yield dict(temp_C=temp,model=model,repeat=2,mode_A=a,mode_B=b,
                           mismatch_min=minutes,scale_fraction=decimal(s,digits=3),
                           chord_4h_pp=decimal(lower(4)-eta[b,False](4)),
                           guaranteed_4h_pp=decimal(k*lower(4-d)-upper(4+d)/k,-1),
                           lower_pp=decimal(lo,-1),upper_pp=decimal(hi,1),
                           witness_h=str(t),witness_decimal_h=decimal(t),
                           A_low_pct=decimal(f),B_high_pct=decimal(g),
                           optimizer_min_h=decimal(left,-1),optimizer_max_h=decimal(right,1),
                           leaves=count,retained_leaves=kept,
                           cutoff_lower_min=cutoff[0],cutoff_upper_min=cutoff[1])


def run(write=False):
    data = list(rows())
    out = io.StringIO()
    writer = csv.DictWriter(out,fieldnames=data[0],lineterminator='\n')
    writer.writeheader()
    writer.writerows(data)
    if write:
        OUT.write_text(out.getvalue())
    elif OUT.read_text()!=out.getvalue():
        raise ValueError('stale control_margin.csv')
    print(f'Checked {len(data)} mode comparisons over continuous discharge duration.')


if __name__=='__main__':
    run('--write' in sys.argv)
