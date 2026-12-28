"""Analytic acceptance gate and exact-arithmetic replay of two model comparisons."""
from fractions import Fraction as F
from math import isqrt,comb
import argparse
import json
from pathlib import Path
from path_model import solve,N,Q,ORDER

HERE=Path(__file__).resolve().parent
T=10**15
SCALE=10**6
GUARD=.005
TOL4=.0004
TOL6=.000025


def paired(strip,deposit,ledger):
    """Check voltage-derived polynomial coefficients for a single orientation pair.

    Both arguments are length-four vectors and contain constant, quadratic,
    quartic and sixth-order terms. The ledger is an accumulated edge difference.
    """
    dg=sum(strip)-sum(deposit)
    w4=strip[2]-deposit[2]-.11*dg
    w6=strip[3]-deposit[3]-.006*dg
    fail=[]
    if abs(dg)>GUARD or dg*ledger>0:
        fail.append('edge')
    if abs(w4)>TOL4 or abs(w6)>TOL6:
        fail.append('residual')
    if sum(strip)>1.053-20e-6 or sum(deposit)>1.06-20e-6:
        fail.append('peak')
    return ledger+dg,dg,w4,w6,fail


def hull3(polynomial):
    """Bernstein enclosure on 128 equal subintervals, exact rational arithmetic."""
    peak=F(0)
    for n in range(128):
        # Coefficients in t where z=(n+t)/128.
        q=[sum(c*comb(i,j)*n**(i-j)/128**i for i,c in enumerate(polynomial) if i>=j)
           for j in range(4)]
        for k in range(4):
            peak=max(peak,sum(q[i]*comb(k,i)/comb(3,i) for i in range(k+1)))
    return peak


def acceptance():
    """Maximize the prefix inequality over all signs and positions."""
    k=[F(-1,2),F(3,2),F(0),F(0)]
    h4=[F(1,5),F(-6,5),F(1),F(0)]
    h6=[F(2,7),F(-9,7),F(0),F(1)]
    beta=[c+F(11,100)*a+F(6,1000)*b for c,a,b in zip(k,h4,h6)]
    import itertools
    peak=F(0)
    for s,t,u in itertools.product((-1,1),repeat=3):
        # The coefficient of |B| multiplies the absolute cumulative edge error.
        g=[F(1),F(53,1000),F(0),F(0)]
        for i in range(4):
            g[i]+=s*F(str(GUARD))*beta[i]
            g[i]+=N*(t*F(str(TOL4))*h4[i]+u*F(str(TOL6))*h6[i])
        peak=max(peak,hull3(g))
    # Error budgets per independently reconstructed pair.
    # 2 ppm ratio, 500 ppm relative voltage/thermal scale, 20 ppm half imbalance.
    estimator=F(11,10)+F(62,10)*2+F(15,100)*F(41,1000)*F(1001,1000000)*SCALE
    actual=estimator+F(23,100)*20
    # Each discharge has unit charge. Each electrochemically available return
    # lies in [1-10ppm,1] times the preceding discharge, with no idle loss.
    correction=(2*actual+F(133,100)*10)/SCALE
    total=peak+N*correction+F(23,100)*20/SCALE
    return dict(steady_plus_feedback=float(peak),single_error_ppm=float(actual),
                repeated_error_ppm=float(correction*SCALE),required_draws=float(total),
                required_mAh_cm2=float(total*F(9,10)),
                margin_mAh_cm2=float(1-total*F(9,10)),
                remaining_per_pair_ppm=float((F(10,9)-total)/N*SCALE))


def divide(x,y,up):
    return (x+y-1)//y if up else x//y


def enclosure(x,k,span,u,up):
    """Positive Taylor enclosure. Integer units 1/T. Inputs already scaled."""
    def div(a,b):return divide(a,b,up)
    c2=x*x*T*T+k*k*u*u
    a=div(span**2*(isqrt(c2)+int(up)),T)
    b=div(span**4*k*k*u*u,2*T**3)
    assert a*10<=7*T and b*50<=3*T
    q=[T]
    squares=[]
    for n in range(ORDER):
        cube=div(sum(q[j]*squares[n-1-j] for j in range(n)),T)
        q.append(div(a*q[n]+b*cube,(2*n+2)*(2*n+3)*T))
        squares.append(div(sum(q[j]*q[n-j] for j in range(n+1)),T))
    return q


def bracket(x,k,span):
    """Certify a narrow interval enclosing the true v'(0)."""
    r=round(solve(x/T,k/T,span).q[0]*T)
    lo,hi=r-100000,r+100000
    assert lo*sum(enclosure(x,k,span,lo,True))+T*10000<T*T
    assert hi*sum(enclosure(x,k,span,hi,False))>T*T
    return lo,hi


def upper_pair(x,kl,ku,span):
    """For a whole current bin, upper bound edge and center density."""
    # v'(0) decreases with k. Enclose both factors independently.
    lo,_=bracket(x,ku,span)
    _,hi=bracket(x,kl,span)
    q=enclosure(x,ku,span,hi,True)
    values=[(2*n+1)*v for n,v in enumerate(q)]
    # Derivative tail < 6e-11, rounded up to 1e-10.
    if span==1:
        return divide(hi*sum(values),T,True)+100000,hi
    edge=divide(hi*(T+sum(values)),2*T,True)+100000
    center=divide(hi*sum(divide(v,4**n,True) for n,v in enumerate(values)),T,True)+100000
    return edge,center


def open_loop():
    """Two-world test of robust, unobserved schedules. No current split between modes."""
    # X=.1303, K=.06328 exactly, 100 intervals spanning 80 to 120 percent.
    x=1303*T//10000
    k=6328*T//100000
    data=[]
    for span in (1,2):
        worst=(0,0)
        for i in range(100):
            kl,ku=(k*(200+j)//250 for j in (i,i+1))
            edge,_=upper_pair(x*97//100,kl,ku,span)
            _,center=upper_pair(x*103//100,kl,ku,span)
            worst=max(worst,(edge+2*center,i))
        lower=F(3*T-worst[0],T)
        data.append(dict(span=span,bin=worst[1],weighted_gap_ppm=float(lower*SCALE),
                         required_mAh_cm2=float(F(9,10)*(1+N*lower/3))))
    return data


def report():
    return dict(acceptance=acceptance(),passive=open_loop())


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--write',action='store_true')
    output=json.dumps(report(),indent=2)+'\n'
    dest=HERE/'guarantee.json'
    print(output,end='')
    if p.parse_args().write:
        dest.write_text(output)
    elif output!=dest.read_text():
        raise ValueError('guarantee changed')
