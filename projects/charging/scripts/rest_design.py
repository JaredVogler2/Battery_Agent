"""C95–96. Noisy two-reading recovery with signed initial mode voltages."""
from functools import lru_cache
from math import exp,log1p
from scipy.optimize import brentq

from pulse_history import correction,decay,extrema,history_factor


@lru_cache(maxsize=50000)
def balanced(L,T,s):
    c,E = correction(L,T,s)
    a,b = extrema(L,T,s,c)
    A,B = decay(L,T,s,a)[1],decay(L,T,s,b)[1]
    u = a*exp(-a*(L-s))
    v = b*exp(-b*(L-s))
    level = (A*v-B*u)/(u+v)
    return c,E,a,b,A,B,level


def fixed(L,T,s,q):
    """Weight and normalized worst absolute increment error, q=2*epsilon/M."""
    if q<0:
        raise ValueError('negative uncertainty')
    c,E,a,_,A,_,_ = balanced(L,T,s)
    if q<=A:
        return c,E+q*c
    peak = log1p(T/L)/T
    if q>=decay(L,T,s,peak)[1]:
        return 0.,history_factor(L,T)
    k = brentq(lambda k:decay(L,T,s,k)[1]-q,a,peak)
    c = ((L+T)*exp(-k*T)-L)/(L-(L-s)*exp(k*s))
    return c,decay(L,T,s,k)[0]


@lru_cache(maxsize=512)
def design(L,T,q):
    """Interior optimum for the range of schedules in this study.

    The bracket is numerical. A root inside it solves the unrestricted
    one-past-time design, even compared with times outside this bracket.
    """
    if L<=0 or T<=0 or q<=0:
        raise ValueError('require positive times and noise')
    def fun(s):
        return balanced(L,T,s)[-1]-q
    lo,hi = .002*L,.9*L
    if not fun(lo)<0<fun(hi):
        raise ValueError('outside the implementation bracket')
    s = brentq(fun,lo,hi)
    c,E,a,b,A,B,_ = balanced(L,T,s)
    p = (q+B)/(A+B)
    def witness(z):
        return p*decay(L,T,z,a)[1]-(1-p)*decay(L,T,z,b)[1]
    # Zero marks when the two hypotheses cease to be indistinguishable
    # under a uniform error on every raw voltage, including the baseline.
    cutoff = brentq(witness,s,L) if witness(L)<0 else L
    return s,c,E+q*c,cutoff
