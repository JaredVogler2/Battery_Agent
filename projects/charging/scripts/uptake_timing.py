"""C43. Global bounds on two-time spherical discrimination under scale uncertainty."""
import csv
from fractions import Fraction as Q
from functools import lru_cache
import io
from math import exp, isqrt, pi, sqrt
from pathlib import Path
import sys

from diffusivity_order import enclosed, SCALE

OUTPUT = Path(__file__).resolve().parents[1]/'results/uptake_timing.csv'
P2 = Q('9.869604401089358')
EPS = Q(1,10**9)
FIRST, LAST = Q(1,1000), Q(128)
# Exploratory stationary points. Columns are k, z1, z2, gap in series units,
# singleton rates at scales 1 and k, and weight for scale k. Only rational
# inequalities below accept a proposed pair or its global upper certificate.
SEEDS = {
    'mean_time': (Q(1,2),Q(3,2),[
        '1 .268752572762 2.561002377722 .032587558005 1.090823495352 0 0',
        '2 .397190513172 3.507938457293 .027667748449 1.100986601694 .553118799125 5.974008154',
        '4 .592062186391 4.560739908513 .017672393352 1.111447694068 .285520723410 37.781036054',
        '8 .813556246878 5.676272501777 .009498443497 1.106568182067 .146987062642 247.945096134']),
    'mean_length': (Q(1,4),Q(9,4),[
        '1 .194312166682 2.316419986578 .106684174698 1.124104859092 0 0',
        '2 .289139933293 3.162320374444 .096076797814 1.142147109742 .579727104740 4.953510623',
        '4 .447477285030 4.127113554755 .071156965368 1.147103250144 .315013828949 23.373210463',
        '8 .666863577644 5.282677626352 .044804212102 1.100094078434 .173391575220 104.393692903'])
}


def check_pi():
    """Certify the rational pi² bracket by the alternating Machin series."""
    def atan(n):
        p = sum(Q((-1)**j,(2*j+1)*n**(2*j+1)) for j in range(20))
        return p,p+Q(1,41*n**41)
    a,b = atan(5)
    c,d = atan(239)
    if not P2<(16*a-4*d)**2<(16*b-4*c)**2<P2+Q(1,10**15):
        raise ArithmeticError('pi squared interval')


def guess_D(z):
    """Fast floating proposal only. Never used as a verified function bound."""
    if z<.18:
        return pi*pi/6-sqrt(pi*z)+z/2
    return sum(exp(-z*n*n)/(n*n) for n in range(1,int(sqrt(40/z))+1))


def bisect(f,left,right):
    for _ in range(55):
        t = (left+right)/2
        if f(t)>0:
            left = t
        else:
            right = t
    return Q(str((left+right)/2))


def fit(a,b,x,y,p):
    """Propose a balanced singleton rate at inverse mixture scale p."""
    c,d = float(p/a),float(p/b)
    u,v = float(x),float(y)
    target = (guess_D(u*c)+guess_D(u*d)+guess_D(v*c)+guess_D(v*d))/2
    return bisect(lambda r:guess_D(u*r)+guess_D(v*r)-target,d,c)


@lru_cache(maxsize=10000)
def jet(z):
    if z<=0:
        raise ValueError('positive exponential argument required')
    return enclosed([(Q(1),Q(1))],z)


def limits(u,v):
    """Lines bounding D on a segment from u to v, given by endpoint values.

    Units are SCALE. A tangent to one finite truncation bounds from below,
    a chord through upper values of the full series bounds from above.
    """
    m = (u+v)/2
    low,_,down,up = jet(m)
    return [(low+(m-z)*(down if m>=z else up),jet(z)[1]) for z in (u,v)]


def residual(left,right):
    """Return bounds for D(single) - mean D(mixture), for affine arguments."""
    single,a,b = [limits(i,j) for i,j in zip(left,right,strict=True)]
    lower = min(x[0]-(y[1]+z[1])/2 for x,y,z in zip(single,a,b))
    upper = max(x[1]-(y[0]+z[0])/2 for x,y,z in zip(single,a,b))
    return lower/SCALE,upper/SCALE


def visit(l,h,propose,passes):
    def step(l,h,left,right,depth):
        bounds = [residual(x,y) for x,y in zip(left,right,strict=True)]
        if passes(bounds):
            return 1
        if depth>=50 or l==h:
            raise ArithmeticError(('unproved interval',float(l),float(h)))
        m = (l+h)/2
        mid = propose(m)
        return step(l,m,left,mid,depth+1)+step(m,h,mid,right,depth+1)
    return step(l,h,propose(l),propose(h),0)


def lower(a,b,k,x,y,level):
    """One pair of times. Prove separation for every mixture scale in [1,k]."""
    if not 0<a<b or not 0<x<y or k<1 or level<=0:
        raise ValueError('ordered times and positive scale required')
    def propose(p):
        fitted = fit(a,b,x,y,p)
        return [(t*fitted,t*p/a,t*p/b) for t in (x,y)]
    def passes(bounds):
        return bounds[0][0]>level and bounds[1][1]<-level
    return visit(Q(1)/k,Q(1),propose,passes)


def sqrt_down(x):
    return Q(isqrt((x.numerator*10**32)//x.denominator),10**16)


def tails(a,b,s,r,level):
    c,d = 1/(a*s),1/(b*s)
    # Early scaled uptake lies between sqrt(pi*z)-z/2 and sqrt(pi*z).
    gap = abs((sqrt_down(c)+sqrt_down(d))/2-sqrt_down(r))+Q(2,10**16)
    if 2*(sqrt_down(FIRST)+Q(1,10**16))*gap+FIRST*max((c+d)/2,r)/2>=level:
        raise ArithmeticError('early tail')
    if jet(min(c,d,r)*LAST)[1]>=level*SCALE:
        raise ArithmeticError('late tail')


def upper(a,b,k,r,u,w,level):
    """A weighted rate obstruction, covering every pair of positive times."""
    if not (r>0 and ((k==1 and u==w==0) or (k>1 and min(u,w)>0))):
        raise ValueError('invalid dual weights')
    tails(a,b,Q(1),r,level)
    if k>1:
        tails(a,b,k,u,level)
    total = r+w*u
    def propose(z):
        if k==1:
            return [(z*r,z/a,z/b)]
        # At each z split the same weighted total to approximately equate
        # residuals at the two endpoint scales. Interpolate z*rate, not rate.
        t = float(z)
        g = (guess_D(t/float(a))+guess_D(t/float(b)))/2
        h = (guess_D(t/float(a*k))+guess_D(t/float(b*k)))/2
        m,v = float(total),float(w)
        def difference(j):
            return guess_D(t*j)-g-guess_D(t*((m-j)/v))+h
        j = bisect(difference,0.,m)
        if not 0<j<total:
            j = r
        return [(z*j,z/a,z/b),(z*(total-j)/w,z/(a*k),z/(b*k))]
    return visit(FIRST,LAST,propose,lambda bounds:all(-level<l and h<level for l,h in bounds))


def baseline(a,b,k):
    # C41 times. Relative discrepancy from rational pi² is < 10^-15.
    x,y = P2/10,3*P2/10
    def at(p):
        r = fit(a,b,x,y,p)
        def value(t):
            triple = (t*r,t*p/a,t*p/b)
            return residual(triple,triple)
        return max(value(x)[1],-value(y)[0])
    endpoint = min(at(Q(1)),at(Q(1)/k))
    proposal = Q(round(endpoint*10**11),10**11)
    low,high = proposal-EPS,proposal+EPS
    count = lower(a,b,k,x,y,low)
    if endpoint>=high:
        raise ArithmeticError('baseline upper failed')
    return low-Q(1,10**14),high+Q(1,10**14),count


def tolerances(low,high):
    # Outward rounding in uptake units to 10 decimal places.
    n = 10**10
    return (float(Q((3*n*low)//(P2+Q(1,10**15)),n)),
            float(Q(-((-3*n*high)//P2),n)))


def results():
    check_pi()
    for label,(a,b,seeds) in SEEDS.items():
        for row in seeds:
            k,x,y,h,r,u,w = map(Q,row.split())
            lo,hi = h-EPS,h+EPS
            scales = lower(a,b,k,x,y,lo)
            times = upper(a,b,k,r,u,w,hi)
            base_lo,base_hi,count = baseline(a,b,k)
            low,high = tolerances(lo,hi)
            l0,h0 = tolerances(base_lo,base_hi)
            yield dict(match=label,scale_max=int(k),a=float(a),b=float(b),
                       time_1=round(float(x/P2),12),time_2=round(float(y/P2),12),
                       tolerance_lower=low,tolerance_upper=high,
                       C41_lower=l0,C41_upper=h0,scale_intervals=scales,time_intervals=times,
                       C41_intervals=count,z1=float(x),z2=float(y),gap_scaled=float(h),
                       rate_1=float(r),rate_max=float(u) if k>1 else '',
                       weight_max=float(w) if k>1 else '')
            jet.cache_clear()


def run(write=False):
    rows = list(results())
    buf = io.StringIO()
    out = csv.DictWriter(buf,fieldnames=rows[0],lineterminator='\n')
    out.writeheader()
    out.writerows(rows)
    if write:
        OUTPUT.write_text(buf.getvalue())
    elif OUTPUT.read_text()!=buf.getvalue():
        raise ValueError('stale C43 certificates')
    print('Checked eight global timing certificates and fixed-time comparisons.')


if __name__=='__main__':
    run('--write' in sys.argv)
