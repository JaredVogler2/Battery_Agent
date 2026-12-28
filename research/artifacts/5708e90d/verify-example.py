"""Exact standalone upper and lower witnesses for the 4 s example. Python 3."""
from fractions import Fraction as Q

c=Q('0.3770861046006758')
def f(x):
    return x**80-x**82
def g(x):
    return x**75-x**80
def derivative(x):
    return -75*c+80*(1+c)*x**5-82*x**7

# Removing x^74 leaves a polynomial with two sign changes. These disjoint
# brackets give both positive roots, by continuity and Descartes' rule.
def root(a,b):
    sig = derivative(a)>0
    assert derivative(a)*derivative(b)<0
    for _ in range(80):
        x=(a+b)/2
        if derivative(x)==0:
            return x,x
        if (derivative(x)>0)==sig:
            a=x
        else:
            b=x
    return a,b

roots=[root(Q(96,100),Q(97,100)),root(Q(99,100),Q(1))]
def upper(a,b):
    # (1+c)x^80 - x^82 - c*x^75, with rational interval endpoints.
    lo=(1+c)*a**80-b**82-c*b**75
    hi=(1+c)*b**80-a**82-c*a**75
    return max(abs(lo),abs(hi))
assert f(Q(0))==g(Q(0))==f(Q(1))==g(Q(1))==0
bound=1000*max(upper(a,b) for a,b in roots)

# Two signed initial amplitudes. The earlier change vanishes and the
# magnitude of the target is unchanged if both signs are reversed.
x=Q('0.9941544172946256')
y=Q('0.9643937974834941')
w=g(y)/(g(x)+g(y))
assert 0<w<1 and w*g(x)==(1-w)*g(y)
witness=1000*abs(w*f(x)-(1-w)*f(y))
assert Q('0.2750250108')<witness<=bound<Q('0.2750250109')
print('Exact rational bounds: 0.2750250108 < minimax error in mV < 0.2750250109')
print('Only for 4 s rest, 100 ms readout, 250 ms prior window and 1 V total absolute initial voltage.')
print('The prior reading here measures the exact free change. No assertion about instrument errors.')

