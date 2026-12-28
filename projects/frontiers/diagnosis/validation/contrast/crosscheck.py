"""Independent optional LP oracle for the profiled trajectory optimization."""
import argparse
from math import isfinite
from random import Random

import responsive
from analysis import profiles
from responsive import profile


def linear(lower,upper,caps,pl,pu,limit):
    """LP variables x[0:n] and u=absolute lambda. Sign handled by two solves."""
    import numpy as np
    from scipy.optimize import linprog
    n=len(lower)
    I=np.eye(n)
    T=I[1:]-I[:-1]
    D=np.r_[I,-I,T,-T]
    cost=np.r_[I[-1]-I[0],0.]
    b=np.r_[upper,[-v for v in lower],caps,np.zeros(n-1)]
    results=[]
    for sign in (-1,1):
        p,q=(pl,pu) if sign>0 else ([-x for x in pu],[-x for x in pl])
        A=np.column_stack((D,np.r_[p,[-v for v in q],np.zeros(2*(n-1))]))
        bounds=[(None,None)]*n+[(0.,limit if isfinite(limit) else None)]
        for direction in (-1,1):
            sol=linprog(direction*cost,A_ub=A,b_ub=b,bounds=bounds,method='highs')
            if sol.status==2:
                break
            if not sol.success:
                raise RuntimeError(sol.message)
            results.append(direction*sol.fun)
    return (min(results),max(results)) if results else None


def compare(*args):
    expected=linear(*args)
    result=profile(*args)
    if (result is None)!=(expected is None) or (
            result and max(abs(a-b) for a,b in zip(result,expected))>1e-6):
        raise ValueError((expected,result,args))
    return result


def run():
    responsive.profile=compare
    try:
        print(len(list(responsive.experiments(profiles()[0]))),'measured scenarios checked')
    finally:
        responsive.profile=profile
    rng=Random(100)
    for i in range(250):
        n=rng.randint(2,12)
        low=[rng.randint(-8,8) for _ in range(n)]
        high=[x+rng.randint(0,10) for x in low]
        caps=[rng.randint(0,5) for _ in range(n-1)]
        p=[rng.randint(-3,3) for _ in low]
        q=[a+rng.randint(0,3) for a in p]
        compare(low,high,caps,p,q,rng.choice([0.,.5,4.,float('inf')]))
    print(250,'random boxes checked')


if __name__=='__main__':
    run()
