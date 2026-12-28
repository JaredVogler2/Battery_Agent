"""C44. Spherical step discrimination with free response gain and optional offset."""
import csv
from fractions import Fraction as Q
import io
from math import pi
from pathlib import Path
import sys

from diffusivity_order import SCALE, exponential
from uptake_timing import P2, SEEDS, bisect, check_pi, guess_D, jet, sqrt_down

OUTPUT = Path(__file__).resolve().parents[1]/'results/uptake_amplitude.csv'
P2_HI = P2+Q(1,10**15)
EPS = Q(1,10**10)
STEP = Q(1,10**11)
LAST = Q(80)
# Approximate stationary points. The checker proves alternating lower bounds
# and uniform upper bounds using rational intervals independently of the search.
CONTACTS = {
    ('mean_time',0): '.243472611233895 2.151601356250551 1.162673214031227 .013819080878892',
    ('mean_time',1): '.361572362381329 2.249967042605086 1.133334907530104 .012553526065470',
    ('mean_length',0): '.170131180228690 1.775596058269879 1.391556193661791 .046287312482054',
    ('mean_length',1): '.254697225757505 1.919428456098590 1.259869777173218 .041242493952576',
}


def unit(z):
    """Enclose normalized spherical uptake at z = pi² t / tau."""
    if z==0:
        return Q(0),Q(0)
    lo,hi,_,_ = jet(z)
    return 1-6*hi/(SCALE*P2),1-6*lo/(SCALE*P2_HI)


def slope(z):
    """Magnitude of the deficit derivative before the common 6/pi² factor."""
    _,_,down,up = jet(z)
    # Beyond N the ratio is <= exp(-z). Last exponential <= 2^-84.
    # Divide by exp(z)-1 >= z to bound the omitted derivative.
    return down/SCALE,up/SCALE+Q(1,2**84)/z


def mix(a,b,z):
    return tuple((x+y)/2 for x,y in zip(unit(z/a),unit(z/b)))


def residual(a,b,r,g,offset,left,right):
    """Use monotonicity of both predicted curves over a time bracket."""
    lo = mix(a,b,left)[0]-offset-g*unit(r*right)[1]
    hi = mix(a,b,right)[1]-offset-g*unit(r*left)[0]
    return lo,hi


def derivative(a,b,r,g,z):
    p,q,h = slope(z/a),slope(z/b),slope(z*r)
    return ((p[0]/a+q[0]/b)/2-g*r*h[1],(p[1]/a+q[1]/b)/2-g*r*h[0])


def alternate(a,b,r,g,offset,points,low,high,slack=0):
    """Opposite signs at successive points force a lower bound for every fit."""
    expected = 4 if points[0]==0 else 3
    if len(points)!=expected or not 0<=points[0] or any(x>=y for x,y in zip(points,points[1:])):
        raise ValueError('expected ordered triple or quadruple starting at zero')
    if not 0<low<high or min(a,b,r,g)<=0 or (expected==3 and offset):
        raise ValueError('invalid fit or bracket')
    for i,z in enumerate(reversed(points)):
        l,h = residual(a,b,r,g,offset,z,z+slack if z else z)
        if i%2:
            l,h = -h,-l
        if not low<l<=h<high:
            raise ArithmeticError('alternation failed')


def global_check(a,b,unknown,x,y,r,d):
    """Cover every time using the at-most-two-interior-extrema theorem."""
    if unknown not in (0,1) or not STEP<x<y<LAST or x+STEP>=y-STEP:
        raise ValueError('invalid contact points')
    offset = unknown*d
    g = 1-d-offset
    low,high = d-EPS,d+EPS
    points = ([Q(0)] if unknown else [])+[x,y,LAST]
    alternate(a,b,r,g,offset,points,low,high)
    # Endpoint residuals are -offset and 1-g-offset = d.
    for sign,z in ((1,x),(-1,y)):
        l,h = z-STEP,z+STEP
        if (min(sign*v for v in derivative(a,b,r,g,l))<=0 or
                max(sign*v for v in derivative(a,b,r,g,h))>=0):
            raise ArithmeticError('critical point not isolated')
        if max(map(abs,residual(a,b,r,g,offset,l,h)))>=high:
            raise ArithmeticError('contact residual too large')
    return low,high


def proposal(a,b,x,y,z=None,unknown=False):
    """Floating search only. Verify separately with ordered signs."""
    def u(t,r):
        return 1-6/pi**2*guess_D(float(t)*r)
    def m(t):
        return (u(t,1/float(a))+u(t,1/float(b)))/2
    if not z:
        def ratio(f):
            return f(y)/f(x)
    elif unknown:
        def ratio(f):
            return (f(z)-f(x))/f(y)
    else:
        def ratio(f):
            return (f(y)+f(z))/(f(x)+f(y))
    target = ratio(m)
    r = bisect(lambda t:ratio(lambda q:u(q,t))-target,1/float(b),1/float(a))
    def f(t):
        return u(t,float(r))
    if not z:
        g = m(x)/f(x)
    elif unknown:
        g = m(y)/f(y)
    else:
        g = (m(x)+m(y))/(f(x)+f(y))
    d = (m(x)-g*f(x))/(1+int(unknown))
    return r,Q(str(g)),Q(str(d))


def pair(a,b,x,y):
    """Certify the amplitude of an exact two-time match."""
    if not 0<a<b or not 0<x<y:
        raise ValueError('positive ordered times required')
    r,g,_ = proposal(a,b,x,y)
    m,n = mix(a,b,x),mix(a,b,y)
    lower,upper = r-STEP,r+STEP
    if not (unit(lower*y)[0]*m[0]>unit(lower*x)[1]*n[1] and
            unit(upper*y)[1]*m[1]<unit(upper*x)[0]*n[0]):
        raise ArithmeticError('pair rate bracket failed')
    if not g-EPS < m[0]/unit(upper*x)[1] <= m[1]/unit(lower*x)[0] < g+EPS:
        raise ArithmeticError('pair amplitude bracket failed')
    return r,g


def fixed(a,b,x,y,z,unknown):
    r,g,d = proposal(a,b,x,y,z,unknown)
    points = ([Q(0)] if unknown else [])+[x,y,z]
    alternate(a,b,r,g,d*unknown,points,d-EPS,d+EPS,slack=P2_HI-P2)
    return d


def early(a,t):
    """All-time bound up to t against the asymptotic amplitude/rate match."""
    if min(a,t)<=0:
        raise ValueError('positive time and lower diffusion time required')
    u = t/a
    e = Q(exponential(1/u)[1],SCALE)
    if e>=1:
        raise ArithmeticError('exponential lost resolution')
    return 12*(sqrt_down(u/3)+Q(1,10**16))*e/(1-e**3)


def bracket(d,scale=1):
    n = 10**11
    return float(Q((n*(d-EPS))//scale,n)),float(Q(-((-n*(d+EPS))//scale),n))


def results():
    check_pi()
    for (label,unknown),seed in CONTACTS.items():
        a,b,rows = SEEDS[label]
        _,u,v,*_ = map(Q,rows[0].split())
        r0,g0 = pair(a,b,u,v)
        # Reuse C41 and C43 times. Rational pi² proxy moves uptake < 1e-14.
        baseline = fixed(a,b,P2/10,3*P2/10,P2,unknown)
        extended = fixed(a,b,u,v,P2,unknown)
        x,y,r,d = map(Q,seed.split())
        global_check(a,b,unknown,x,y,r,d)
        early_bound = early(a,Q(1,100))
        row = dict(match=label,free_offset=unknown,a=float(a),b=float(b),
                   C43_pair_rate=round(float(r0),12),C43_pair_gain=round(float(g0),12),
                   early_gain_limit=round((float(a)**-.5+float(b)**-.5)**2/
                                          (2*(1/float(a)+1/float(b))),12),
                   early_gap_upper_001=float(Q(-((-early_bound*10**27)//1),10**27)),
                   z1=float(x),z2=float(y),z3=int(LAST),rate=float(r),
                   gain=float(1-(1+unknown)*d),offset=float(unknown*d),
                   time_1=round(float(x/P2),12),time_2=round(float(y/P2),12))
        for name,center,factor in [('pair_gain',g0,1),('C41_plus',baseline,2),
                                   ('C43_plus',extended,2),('optimal',d,2)]:
            row[name+'_lower'],row[name+'_upper'] = bracket(center,factor)
        yield row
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
        raise ValueError('stale C44 result')
    print('Verified amplitude fits, finite alternations and full-curve bounds.')


if __name__=='__main__':
    run('--write' in sys.argv)
