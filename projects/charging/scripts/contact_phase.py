"""C71–72. Resistance constraints and phase discriminators for Niu et al. S19."""
import argparse
from fractions import Fraction as Q
from math import asin,atan,degrees,inf,sqrt
from pathlib import Path

from optical_controls import read_pairs
from optical_relaxation import OUT,table,verify

BUDGETS = [Q(v,1000) for v in (30,50,75,100)]


def contact(path):
    raw = next(rows for key,rows,r in read_pairs(path) if key=='S19_enhanced_weak')
    return [tuple(Q(str(v)) for v in row) for row in raw]


def intervals(rows,e):
    peaks = [max(row[i] for row in rows) for i in (1,2)]
    return [(f,*[(max(0,z/v-e),z/v+e) for z,v in zip((x,y),peaks)]) for f,x,y in rows]


def restrict(lowers,uppers):
    """Project a band of affine inequalities onto a nonnegative slope."""
    lo,hi = Q(0),inf
    for a,b in lowers:
        for c,d in uppers:
            if b>d:
                hi = min(hi,(c-a)/(b-d))
            elif b<d:
                lo = max(lo,(c-a)/(b-d))
            elif a>c:
                return None
    return (lo,hi) if lo<=hi else None


def times(bands,i):
    # A signal G/sqrt(1+f^2 t) lies in every interval iff all intervals
    # for G^2 intersect. The time coordinate t=(2 pi R C)^2.
    L = [(v[i][0]**2,(v[0]*v[i][0])**2) for v in bands]
    U = [(v[i][1]**2,(v[0]*v[i][1])**2) for v in bands]
    return restrict(L,U)


def circuit(rows,e):
    bands = intervals(rows,e)
    X,Y = times(bands,1),times(bands,2)
    if not X or not Y:
        return None
    return Y[0]/X[1],Y[1]/X[0] if X[0] else inf


def fixed_cost(rows,r):
    def fits(e):
        box = circuit(rows,e)
        return box is not None and box[0]<=r*r<=box[1]
    # Locate by floats and then verify both endpoints with rational inputs.
    m = 10**8
    raw = [tuple(map(float,row)) for row in rows]
    l,h = 0,m//2
    while h-l>1:
        j = (l+h)//2
        box = circuit(raw,j/m)
        if box and box[0]<=r*r<=box[1]:
            h=j
        else:
            l=j
    if (l and fits(Q(l,m))) or not fits(Q(h,m)):
        raise ArithmeticError('unverified fixed ratio bracket')
    return h/m


def bands_for_phase(rows,e,spread=Q(1)):
    """Enclose k_i with b <= b_i <= spread*b. Exact without spread for free r."""
    data = intervals(rows,e)
    def inverse(f,z):
        l,h = z
        return 1/(f*h)**2,1/(f*l)**2 if l else None
    boxes = [(inverse(f,X),inverse(f,Y)) for f,X,Y in data]
    # q=a p+b, a>0 and b>=0. Unrestricted r, common C_i per frequency.
    lows = [(Q(0),Q(0))]+[(u/spread,-h/spread) for (l,h),(u,v) in boxes if h is not None]
    highs = [(v,-l) for (l,h),(u,v) in boxes if v is not None]
    ab = restrict(lows,highs)
    if not ab or ab[0]<=0 or ab[1]==inf:
        raise ValueError('expected positive finite gain interval')
    amin,amax = ab
    bmin = max(t+m*amax for t,m in lows)
    bmax = min(t+m*amin for t,m in highs)
    if not 0<=bmin<=bmax:
        raise ArithmeticError('bad intercepts')
    bmax *= spread
    for (l,h),(u,v) in boxes:
        # At the most favorable gain and intercept for each direction,
        # a*p_i must still lie in the intersection of its two boxes.
        upper = min(amax*h if h is not None else inf,v-bmin if v is not None else inf)
        lower = max(amin*l,u-bmax)
        floor = bmin/upper if upper!=inf else Q(0)
        ceiling = bmax/lower
        if not 0<=floor<=ceiling:
            raise ArithmeticError('bad projection')
        yield floor,ceiling


def gap(k,r):
    return degrees(atan(sqrt(k*(r*r-1-k))/(r+1+k)))


def extremes(l,h,small=5,large=20):
    """Enclosures over BOTH ratio families using the same relaxed k interval."""
    if not 0<=l<=h or l>small**2-1:
        raise ValueError('empty small-ratio case')
    upper = min(h,large*large-1)
    low_angle = degrees(asin(sqrt(l/(small*small-1))))
    high_angle = degrees(asin(sqrt(upper/(large*large-1))))
    low_diff = gap(min(max(small-1,l),h),small)
    high_diff = min(gap(l,large),gap(upper,large))
    return low_angle,high_angle,low_diff,high_diff


def record(**kwargs):
    return {k:(f'{float(v):.9f}' if isinstance(v,(float,Q)) else v)
            for k,v in kwargs.items()}


def main_phase(rows):
    fixed = []
    tests = []
    for e in BUDGETS:
        low,high = circuit(rows,e)
        fixed.append(record(peak_error=e,min_ratio=sqrt(low),max_ratio=sqrt(high),
                            same_cost=fixed_cost(rows,1),twenty_cost=fixed_cost(rows,20)))
        for (f,x,y),(l,h) in zip(rows,bands_for_phase(rows,e),strict=True):
            a,b,c,d = extremes(l,h)
            tests.append(record(peak_error=e,Hz=str(float(f)),k_min=l,k_max=h,
                        small_min_enhanced=a,large_max_enhanced=b,enhanced_gap=a-b,
                        small_max_difference=c,large_min_difference=d,difference_gap=d-c))
    return fixed,tests


def deletions(rows,e=Q('.05')):
    checks = []
    for i,reject in enumerate(rows):
        reduced = rows[:i]+rows[i+1:]
        low,high = circuit(reduced,e)
        cases = list(bands_for_phase(reduced,e))
        for target in (Q('.2'),Q('.4')):
            if target==reject[0]:
                continue
            idx = [v[0] for v in reduced].index(target)
            a,b,c,d = extremes(*cases[idx])
            checks.append(record(removed_Hz=str(float(reject[0])),target_Hz=str(float(target)),
                min_ratio=sqrt(low),max_ratio=sqrt(high),small_max_difference=c,
                large_min_difference=d,difference_gap=d-c))
    return checks


def loss_stress(rows,e=Q('.05')):
    results = []
    small_ceil = degrees(asin(4/6))
    for eta in map(Q,('0','0.1','0.25','0.5','0.75','1','2','3','5')):
        spread = 1+2*eta/21
        minimum_effective = (20+eta)/(1+eta)
        for (f,x,y),(l,h) in zip(rows,bands_for_phase(rows,e,spread),strict=True):
            if l>=minimum_effective**2-1:
                # The relaxed envelope alone permits a vanishing lag gap.
                bound = 0.
            else:
                bound = min(gap(l,minimum_effective),
                            gap(min(h,minimum_effective**2-1),minimum_effective))
            results.append(record(extra_loss=eta,Hz=str(float(f)),
                ratio_floor=minimum_effective,large_min_difference=bound,
                small_max_difference=small_ceil,difference_gap=bound-small_ceil))
    return results


def compute(path):
    rows = contact(path)
    fixed,phase = main_phase(rows)
    return {OUT/('contact_phase_'+name+'.csv'):table(values) for name,values in
            [('fixed',fixed),('windows',phase),('deletions',deletions(rows)),('loss',loss_stress(rows))]}


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('workbook',type=Path)
    parser.add_argument('--write',action='store_true')
    args = parser.parse_args()
    verify(compute(args.workbook),args.write)
