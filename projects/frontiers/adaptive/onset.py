"""F05. Rational proof for two latest allowed onset times, in minutes."""
import argparse
from fractions import Fraction as Q
from math import log
from recovery import check,det,observations,HOURS

# For lag m/n hours, x and y represent exp(-k/n) for the fast and slow modes.
# a and 100-a are their respective recovered percentages. Candidates only.
CASES = {
    50:('.646767136700906778','.974684577036072828','30.6046222457066851'),
    51:('.862480454924868999','.992264290135033411','30.2712929705632008'),
}
SUPPORT = (1,2,4,12)


def certify(minutes,values):
    x,y,a = map(Q,CASES[minutes])
    d = Q(minutes,60)
    if not 0<x<y<1 or not 0<a<100:
        raise ArithmeticError('invalid amplitudes or rates')
    def power(t):
        return t*d.denominator-d.numerator
    def prediction(t):
        return 100-a*x**power(t)-(100-a)*y**power(t)
    hi = max(abs(prediction(t)-values[t]) for t in HOURS)
    # P(z)=c-sum w_t*z^power(t) with two exact double roots.
    mat = []
    for z in (x,y):
        mat.append([Q(1)]+[-z**power(t) for t in SUPPORT])
        mat.append([Q(0)]+[-power(t)*z**(power(t)-1) for t in SUPPORT])
    cof = [(-1)**i*det([row[:i]+row[i+1:] for row in mat]) for i in range(5)]
    denom = sum(map(abs,cof[1:]))
    if cof[0]<0:
        denom = -denom
    v = [z/denom for z in cof]
    c,w = v[0],v[1:]
    fee = c-sum(w)
    if c<=0 or fee<0 or any(sum(i*j for i,j in zip(v,row)) for row in mat):
        raise ArithmeticError('invalid dual')
    # At most four positive roots counting multiplicities. P(0)>0.
    lo = -100*fee-sum(z*values[t] for z,t in zip(w,SUPPORT))
    if not 0<lo<=hi<lo+Q('1e-10'):
        raise ArithmeticError('bad bracket')
    return lo,hi,[prediction(t) for t in HOURS],w,fee


def results(obs):
    for minutes,(x,y,a) in CASES.items():
        lo,hi,curve,w,fee = certify(minutes,obs)
        n = Q(minutes,60).denominator
        yield dict(minutes=minutes,lower=(lo*10**9//1)/1e9,
                   upper=(-((-hi*10**9)//1))/1e9,fast_mass=a,
                   fast_per_h=-n*log(float(x)),slow_per_h=-n*log(float(y)),
                   penalty=float(fee),
                   **{f'weight_{t}h':float(i) for t,i in zip(SUPPORT,w)},
                   **{f'fit_{t}h':float(i) for t,i in zip(HOURS,curve)})


def run(write=False):
    obs=observations()
    if certify(50,obs)[0]<=1 or certify(51,obs)[1]>=1:
        raise ArithmeticError('failed to bracket delay')
    check('onset.csv',results(obs),write)
    print('At 1 point tolerance and a 100% cap, the minimum latest onset exceeds 50 min and is at most 51 min.')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--write',action='store_true')
    run(p.parse_args().write)
