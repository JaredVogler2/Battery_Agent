"""C81. Six complex readings to predict ideal pulse resistance.

Frequencies are selected without using the impedance values or pulse outcomes.
The LP proposes weights. Exact arithmetic checks them on the full half-line.
"""
from fractions import Fraction as Q
from functools import lru_cache
from math import comb, factorial, lcm
import numpy as np
from scipy.optimize import linprog

TARGETS = (.2,.5,1,2,5,10)
TWOPI = Q('6.283185307179586')
TIMES = (10,100,1000,5000)  # milliseconds


def closest(frequencies,time_ms):
    if time_ms<=0 or not len(frequencies) or min(frequencies)<=0:
        raise ValueError('need a positive time and positive frequencies')
    u = np.asarray(frequencies)*time_ms*(2*np.pi/1000)
    indices = [int(np.argmin(np.abs(np.log(u/a)))) for a in TARGETS]
    if len(set(indices))!=len(TARGETS):
        raise ValueError('six distinct frequencies required')
    return indices


def propose(u,budget=2.5):
    n = len(u)
    x = np.geomspace(1e-5,1e5,1200)[:,None]
    v = np.asarray(u,float)
    matrix = np.hstack([x/(x*x+v*v),v/(x*x+v*v)])*(x/-np.expm1(-x))
    mat = np.hstack([matrix,-matrix])
    bounds = np.vstack([np.column_stack([s*mat,-np.ones(len(x))]) for s in (1,-1)]
                       +[np.r_[np.ones(4*n),0]])
    rhs = np.repeat([1,-1,budget],[len(x),len(x),1])
    objective = np.zeros(4*n+1)
    objective[-1] = 1
    E = np.vstack([np.r_[np.ones(n),np.zeros(n)],np.r_[np.zeros(n),1/v],
                   np.r_[np.zeros(n),v]])
    r = linprog(objective,bounds,rhs,np.column_stack([E,-E,[0,0,0]]),[1,1,0],
                options={'primal_feasibility_tolerance':1e-9,'dual_feasibility_tolerance':1e-9})
    if not r.success:
        raise ValueError(r.message)
    return r.fun,r.x[:2*n]-r.x[2*n:-1]


def rationalize(u,weights):
    """Round the free coefficients and solve the three equalities exactly."""
    n = len(u)
    a = [Q(f'{w:.10f}') for w in weights[:n]]
    b = [Q(f'{w:.10f}') for w in weights[n:]]
    a[-1] = 1-sum(a[:-1])
    u0,u1 = u[0],u[-1]
    A = 1-sum(w/t for w,t in zip(b[1:-1],u[1:-1],strict=True))
    B = -sum(w*t for w,t in zip(b[1:-1],u[1:-1],strict=True))
    b[0] = u0*(A*u1**2-B)/(u1**2-u0**2)
    b[-1] = u1*(B-A*u0**2)/(u1**2-u0**2)
    return a,b


def mul(p,q):
    z = [Q(0)]*(len(p)+len(q)-1)
    for j,x in enumerate(p):
        if x:
            for k,y in enumerate(q):
                z[j+k] += x*y
    return z


def scaled(p):
    scale = lcm(*(v.denominator for v in p))
    return [int(v*scale) for v in p]


def interval(p,r=16):
    """Positive half-line to [0,r], x = r z/(1+z)."""
    n = len(p)-1
    return [sum(p[i]*r**i*comb(n-i,j-i) for i in range(j+1)) for j in range(n+1)]


def shift(p,r=16):
    n = len(p)
    return [sum(p[i]*r**(i-j)*comb(i,j) for i in range(j,n)) for j in range(n)]


def nonnegative(p,depth=0):
    if min(p)>=0:
        return 1
    if depth>=30 or p[0]<0 or p[-1]<0:
        raise ArithmeticError('no positive certificate')
    n = len(p)-1
    left = [x<<(n-i) for i,x in enumerate(interval(p,1))]
    right = [x<<i for i,x in enumerate(shift(p,1))]
    return nonnegative(left,depth+1)+nonnegative(right,depth+1)


def certificate(u,a,b,delta):
    """For every x>=0 prove relative error <=delta at the specified time."""
    if (not 0<delta<1 or min(u)<=0 or sum(a)!=1
            or sum(v*t for v,t in zip(b,u,strict=True))!=0
            or sum(v/t for v,t in zip(b,u,strict=True))!=1
            or sum(map(abs,a+b))>Q(5,2)):
        raise ValueError('equality or noise limit')
    # x times the approximated step kernel = N / D.
    N,D = [Q(0)],[Q(1)]
    for t,v,w in zip(u,a,b,strict=True):
        q = [t*t,0,1]
        N = [j+k for j,k in zip(mul(N,q),mul(D,[0,w*t,v]),strict=True)]
        D = mul(D,q)
    order = 56
    E = [Q(1,factorial(i)) for i in range(order+1)]
    M = mul(N,E)
    low = mul(D,[0]+E[1:])
    high = mul(D,[0]+E[1:]+[Q(1,factorial(order+1))])
    # E <= exp(x) <= E + x^(m+1) exp(x)/(m+1)!
    upper = scaled([(1+delta)*y-z for y,z in zip(low,M,strict=True)])
    lower = scaled([z-(1-delta)*y for y,z in zip(high,M+[0],strict=True)])
    tail = scaled([z-(1-delta)*y for y,z in zip(mul(D,E),M,strict=True)])
    return nonnegative(upper),nonnegative(interval(lower)),nonnegative(shift(tail))


@lru_cache(None)
def design(frequencies,time_ms):
    u = [TWOPI*Q(time_ms,1000)*Q(str(f)) for f in frequencies]
    if len(set(u))!=len(TARGETS) or len(u)!=len(TARGETS) or min(u)<=0:
        raise ValueError('six distinct positive frequencies required')
    # Small slack for rational rounding.
    err,weights = propose(u,2.49999)
    a,b = rationalize(u,weights)
    # Round up to a half basis point and add one more for the continuum.
    delta = Q(2+int(err*20000),20000)
    leaves = certificate(u,a,b,delta)
    return a,b,delta,leaves


def estimate(f,x,y,ms):
    idx = closest(f,ms)
    hz = tuple(float(f[i]) for i in idx)
    a,b,delta,leaves = design(hz,ms)
    prediction = sum(float(v)*x[i]-float(w)*y[i] for v,w,i in zip(a,b,idx,strict=True))
    return float(prediction),float(delta),hz
