"""C41. Spherical step uptake with distributed diffusion times. Synthetic tests."""
import csv
import io
from math import exp, fsum, isfinite, pi, sqrt
from pathlib import Path
import sys

OUTPUT = Path(__file__).resolve().parents[1]/'results/path_spread.csv'
OBS = (.1,.3)


def uptake(t,tau):
    """Finite sum in the range used for the synthetic cases."""
    if not (0<t<1e6 and 0<tau<1e6):
        raise ValueError('positive finite times required')
    y = pi*pi*t/tau
    if y*201**2<64:
        raise ValueError('increase mode count')
    return 1-6/pi**2*fsum(exp(-y*n*n)/(n*n) for n in range(1,201))


def H(y):
    if not .05<=y<=50:
        raise ValueError('outside tested range')
    w = [exp(-y*n*n) for n in range(1,201)]
    return y*fsum(n*n*x for n,x in enumerate(w,1))/fsum(w)


def root(f,lo,hi):
    a,b = f(lo),f(hi)
    if not all(map(isfinite,(a,b))) or lo>hi or a*b>0:
        raise ValueError('bad bracket')
    if not a or not b:
        return lo if not a else hi
    for _ in range(58):
        m = (lo+hi)/2
        v = f(m)
        if v==0:
            return m
        if v*a<0:
            hi = m
        else:
            lo = m
    return (lo+hi)/2


def fitted(t,x,a,b):
    return root(lambda tau:uptake(t,tau)-x,a,b)


def envelope(t1,t2,x,a,b):
    if not (0<a<b and 0<t1<t2):
        raise ValueError('positive support and ordered times required')
    lo,hi = uptake(t1,b),uptake(t1,a)
    if lo>=hi or not lo<=x<=hi:
        raise ValueError('outside support or lost resolution')
    alpha = (x-lo)/(hi-lo)
    return ((1-alpha)*uptake(t2,b)+alpha*uptake(t2,a), uptake(t2,fitted(t1,x,a,b)))


def separation(t1,t2,x,y,a,b):
    low,high = envelope(t1,t2,x,a,b)
    if not low-1e-14<=y<=high+1e-14:
        raise ValueError('outside envelope')
    # Minimax on the monotone homogeneous curve. The two signed residuals cancel.
    tau = root(lambda u:uptake(t1,u)+uptake(t2,u)-x-y,a,b)
    return tau,max(abs(uptake(t1,tau)-x),abs(uptake(t2,tau)-y))


def example(label,a,b,c):
    def mix(t):
        return (uptake(t,a)+uptake(t,b))/2
    t1,t2 = OBS
    x,y = mix(t1),mix(t2)
    f1,f2 = fitted(t1,x,a,b),fitted(t2,y,a,b)
    lower,upper = envelope(t1,t2,x,a,b)
    best,d = separation(t1,t2,x,y,a,b)
    gamma = root(lambda z:H(z)-c,.5,4)/pi**2
    gap = lambda t:mix(t)-uptake(t,1)
    crossing = root(gap,.01,1)
    if not (a*gamma<crossing<b*gamma and f1<best<f2 and
            abs(lower-y)<2e-14 and upper>y and gap(t1)>0>gap(t2)):
        raise ArithmeticError('sign or shape')
    m1,m2 = (a+b)/2,(a*a+b*b)/2
    return dict(match=label,a=a,b=b,t1=t1,t2=t2,A1=x,A2=y,gap1=gap(t1),gap2=gap(t2),
                tau1=f1,tau2=f2,early_limit=(2/(1/sqrt(a)+1/sqrt(b)))**2,
                gamma=gamma,crossing=crossing,A2_chord=lower,A2_single=upper,
                best_tau=best,separation=d,half_tolerance=d/2,
                I0=m1/15,I1=2*m2/315,K=m2/(m1*m1))


def run(write=False):
    rows = [example('mean_time',.5,1.5,2),example('mean_length',.25,2.25,1.5)]
    buf = io.StringIO()
    out = csv.DictWriter(buf,fieldnames=rows[0],lineterminator='\n')
    out.writeheader()
    for row in rows:
        out.writerow({k:round(v,12) if isinstance(v,float) else v for k,v in row.items()})
    if write:
        OUTPUT.write_text(buf.getvalue())
    elif OUTPUT.read_text()!=buf.getvalue():
        raise ValueError('path spread results changed')
    print('Checked two spherical diffusion mixtures and two-time error thresholds.')


if __name__=='__main__':
    run('--write' in sys.argv)
