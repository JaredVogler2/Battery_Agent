"""Nonlinear sheet model and an estimator using voltages at four positions.

All quantities in the dimensionless model refer to an individual electrode.
Independent of hardware. Terminal voltages for the inverse are sheet differences.
"""
from math import comb, sqrt, fsum, asinh
from typing import NamedTuple
from functools import lru_cache

L=.02                        # half length, m
J=9.                         # A/m², stripping reference
VT=.02569258                 # V, RT/F
SHEET=.4516299362            # ohm/square, as in the parent study
RHO=.0013863385              # Ω m²
K=SHEET*L**2*J/VT
X=SHEET*L**2/RHO
Q=.9                         # mAh/cm² drawn per pass
N=499                        # intervening returns
COEF=((8000048,101505,-8084852,-1529985,-2621),
      (1204,31352,10597624,1700399,-3867),
      (-1591,-31,231729,295743,4281))
ORDER=12


class Profile(NamedTuple):
    x:float
    k:float
    span:int
    q:tuple

    def actual(self,t):
        """Normalized local current at fraction t from dormant end of the domain."""
        return fsum((2*j+1)*v*t**(2*j) for j,v in enumerate(self.q))

    def local(self,s):
        """Charge-weighted mean of mirror images. |s| in half lengths from center."""
        if self.span==1:
            return self.actual(abs(s))
        return .5*(self.actual((1-s)/2)+self.actual((1+s)/2))

    def primitive(self,t):
        return fsum(v*t**(2*j+2)/(2*j+2) for j,v in enumerate(self.q))

    def observations(self):
        if self.span!=2:
            raise ValueError('single-edge pair required')
        outer=4*self.k*VT*self.primitive(1.)
        inner=4*self.k*VT*(self.primitive(.75)-self.primitive(.25))
        return inner,outer

    @lru_cache(maxsize=1024)
    def current_polynomial(self):
        """Ordinary powers of z=s²."""
        if self.span==1:
            return tuple((2*n+1)*q for n,q in enumerate(self.q))
        return tuple(fsum((2*n+1)*q*comb(2*n,2*i)/4**n
                          for n,q in enumerate(self.q) if i<=n) for i in range(len(self.q)))

    def loss(self):
        """Terminal minus uniform intrinsic polarization in volts."""
        if self.x<=0:
            raise ValueError('positive x required')
        return VT*(asinh(self.k*self.actual(1.)/self.x)-asinh(self.k/self.x))


def series(a,b,num=ORDER):
    """Odd-power solution of y''=a y+b y³, y(0)=0, y'(0)=1."""
    terms=[1.]
    square=[]
    for i in range(num):
        cube=sum(terms[j]*square[i-1-j] for j in range(i))
        terms.append((a*terms[i]+b*cube)/((2*i+2)*(2*i+3)))
        square.append(sum(terms[j]*terms[i-j] for j in range(i+1)))
    return terms


@lru_cache(maxsize=256)
def solve(x=X,k=K,span=2,num=ORDER):
    """Floating-point primal model. Separate enclosure script checks deployment bounds."""
    if span not in (1,2) or min(x,k)<0 or max(x,k)>.55 or num<3:
        raise ValueError('outside solver domain')
    u=.9
    for _ in range(50):
        a=span**2*sqrt(x*x+(k*u)**2)
        b=span**4*(k*u)**2/2
        c=series(a,b,num)
        f=1/fsum(c)
        if abs(f-u)<1e-14:
            return Profile(x,k,span,tuple(t*f for t in c))
        u=f
    raise ArithmeticError('no convergence')


def features(inner,outer,thermal=VT):
    if min(outer,thermal)<=0 or not 0<=inner<outer:
        raise ValueError('invalid differential signal')
    m=.5-inner/outer
    p=(outer/thermal)**2
    return m,p,m*m,m*p,p*p


def infer(inner,outer,thermal=VT):
    """Estimated normalized current as coefficients of 1, s², s⁴, s⁶."""
    f=features(inner,outer,thermal)
    a=tuple(fsum(x*y for x,y in zip(row,f))/1.e6 for row in COEF)
    return (1-sum(v/(2*i+3) for i,v in enumerate(a)),*a)


def evaluate(coeff,s):
    return fsum(v*s**(2*i) for i,v in enumerate(coeff))


def indicator(profile):
    return evaluate(infer(*profile.observations()),1.)
