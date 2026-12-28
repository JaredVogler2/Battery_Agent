"""F05. Exclude mixtures of paths through at most four serial exponential waits."""
from fractions import Fraction as Q
from math import factorial
from pathlib import Path
import sys
import argparse

from recovery import observations,check,HOURS

sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'charging'/'scripts'))
from rest_certificate import exp_bounds

W = (3470,-2970,2343,-1097,122)
T = (1,2,4,6,12)
ROOTS = tuple(map(Q,('.25824015','.4792052','1.34420636','2.53579069')))
RATES = tuple(map(Q,('.222','.723','3.335')))
MASSES = tuple(map(Q,('9','40.5','50.5')))


def erlang(n,u):
    """Outward bounds for the cumulative distribution of n unit exponentials."""
    if n<1 or u<0:
        raise ValueError
    lower,upper=exp_bounds(u)
    s=sum(u**i/factorial(i) for i in range(n))
    return 1-s*upper,1-s*lower


def weighted(w,intervals):
    terms = [[a*x,a*y] for a,(x,y) in zip(w,intervals,strict=True)]
    return sum(map(min,terms)),sum(map(max,terms))


def derivative(k):
    # Divide by k^3/6. The zero at k=0 is excluded.
    return weighted([w*t**4 for w,t in zip(W,T)],(exp_bounds(k*t) for t in T))


def prove_four(values):
    """Check the dual sign on the entire continuum, including the limits."""
    if sum(W)<=0 or len(ROOTS)!=len(T)-1 or sorted(set(T))!=list(T):
        raise ArithmeticError
    previous=Q(0)
    for root in ROOTS:
        a,b=root-Q('1e-7'),root+Q('1e-7')
        l,r=derivative(a),derivative(b)
        if a<=previous or not (l[1]<0<r[0] or r[1]<0<l[0]):
            raise ArithmeticError('missing stationary point')
        # Each Erlang cdf is increasing in rate.
        box=[(erlang(4,t*a)[0],erlang(4,t*b)[1]) for t in T]
        if weighted(W,box)[0]<=0:
            raise ArithmeticError('uncertain dual sign')
        previous=b
    return -sum(w*values[t] for t,w in zip(T,W))/sum(map(abs,W))


def five(t):
    if min(MASSES)<0 or sum(MASSES)!=100:
        raise ArithmeticError('invalid mass')
    return weighted(MASSES,(erlang(5,k*t) for k in RATES))


def run(write=False):
    obs=observations()
    lo=prove_four(obs)
    hi=max(abs(v-obs[t]) for t in HOURS for v in five(t))
    if lo<=Q('1.73') or hi>=Q('.924'):
        raise ArithmeticError('failed to separate')
    rows=[]
    for t in (Q(5,6),Q(17,20),*HOURS):
        pred=five(t)
        rows.append(dict(minutes=int(60*t),graph=float(obs[t]) if t in obs else '',
                         serial5=float(pred[0]),
                         error=float(pred[0]-obs[t]) if t in obs else ''))
    check('serial.csv',rows,write)
    print(f'Four-stage lower bound {float(lo):.6f}, five-stage upper bound {float(hi):.6f} points.')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--write',action='store_true')
    run(p.parse_args().write)
