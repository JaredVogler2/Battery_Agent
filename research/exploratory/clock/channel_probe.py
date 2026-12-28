"""C58–59. One-turn diameter laws and the variation required by rate data."""
import argparse
import csv
from fractions import Fraction as Q
from itertools import accumulate
from io import StringIO
from pathlib import Path
from facet_capacity import RATES, OUT, read, mean, hull, facets, ceiling


def ranges(counts,rounded):
    """Attainable lower and upper mass of a consecutive subset, [i,j)."""
    if rounded:
        total = 20000
        low,high = [max(0,c-1) for c in counts],[c+1 for c in counts]
    else:
        total = sum(counts)
        low = high = counts
    l,h = [list(accumulate(v,initial=0)) for v in (low,high)]
    if not l[-1]<=total<=h[-1] or min(low)<0 or total<=0:
        raise ValueError('infeasible shares')
    def get(i,j):
        if j<=i:
            return Q(0),Q(0)
        lower,upper = l[j]-l[i],h[j]-h[i]
        return Q(max(lower,total-h[-1]+upper),total),Q(min(upper,total-l[-1]+lower),total)
    return get


def masks(a,b,rounded):
    if len(a)!=len(b):
        raise ValueError('mismatched channels')
    A,B = ranges(a,rounded),ranges(b,rounded)
    peak = {(Q(0),Q(0)),(Q(1),Q(1))}
    valley = peak.copy()
    for i in range(len(a)):
        for j in range(i,len(a)):
            peak.add((A(i+1,j)[0],B(i,j+1)[1]))
            valley.add((1-A(i,j+1)[1],1-B(i+1,j)[0]))
    return peak,valley


def excursions(a,b,rounded):
    """Worst positive and negative differences B minus A on a prefix."""
    A,B = ranges(a,rounded),ranges(b,rounded)
    return (max(B(0,i+1)[1]-A(0,i)[0] for i in range(len(a))),
            max(A(0,i+1)[1]-B(0,i)[0] for i in range(len(a))))

import numpy as np
from scipy.optimize import minimize
from itertools import product
_,a,b,blocks,_=read(Path('/workspace/scratch/li_source.xlsx'))
A,B=map(lambda u:float(mean(u)),blocks[5])
xs=[(i/sum(a), j/sum(b)) for i,j in zip(a,b)]
def solve(order):
 def cost(v):
  m,t=v
  if min(v)<=0:return 1e4
  z,x=0,0
  for i,(c,d) in enumerate(xs):
   if not (c or d):continue
   z,x=max(z,x-t),max(x,z-t)
   bit=order.get(i)
   z,x=max(z,x-t+(d if bit!='AB' else -m*c)),max(x+d-m*c,z-t+(d if bit!='BA' else -m*c))
  return -(B-m*A-280*max(z,x))/t if t>0 else 1e4
 sol=minimize(cost,[1,.10],method='Nelder-Mead',tol=1e-10)
 return (-sol.fun,sol.x,order)
for rng in [[54],[53,54],[53,54,55],[52,53,54,55],[52,53,54,55,56]]:
 vals=sorted([solve(dict(zip(rng,o))) for o in product(('AB','BA'),repeat=len(rng))],key=lambda x:x[0])
 print(rng,vals[:2])

