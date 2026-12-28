"""Bound cumulative oxygen fractions with linear certificates on rounded data."""
from fractions import Fraction as Q
from itertools import combinations

import numpy as np
from scipy.optimize import linprog

from voltage import HERE  # sets up access to the previous study
from balance import read, QUARTERS


def dot(a,b):
    return sum(x*y for x,y in zip(a,b,strict=True))


def solve(a,b):
    """Solve consistent full-column-rank systems with small rational matrices."""
    mat = [[*row,v] for row,v in zip(a,b,strict=True)]
    n = len(mat[0])-1
    for j in range(n):
        pivot = next((i for i in range(j,len(mat)) if mat[i][j]),None)
        if pivot is None:
            return None
        mat[j],mat[pivot] = mat[pivot],mat[j]
        mat[j] = [v/mat[j][j] for v in mat[j]]
        for i,row in enumerate(mat):
            if i!=j and row[j]:
                mat[i] = [x-row[j]*y for x,y in zip(row,mat[j])]
    if any(row[-1] for row in mat[n:]):
        return None
    return tuple(row[-1] for row in mat[:n])


def polytope(cycle,f,k,plotted):
    # Variables O_1,O_2,O_3,b,g with O_i=b-g*I_i and O_0=0,O_4=f.
    y,up,down,measured = read(cycle)
    widths = measured if plotted else QUARTERS
    A,B = [],[]
    for i in range(5):
        lower = max(Q(0),y[i]-k*down[i])
        upper = y[i]+k*up[i]
        for sign,bound in ((1,upper),(-1,lower)):
            A.append([Q(-sign*(j==i)) for j in (1,2,3)]+[Q(sign),-sign*bound])
            B.append(sign*f if i==4 else Q(0))
    for i,width in enumerate(widths,1):
        for sign in (1,-1):
            A.append([Q(sign*((j==i)-(j==i-1))) for j in (1,2,3)]+[Q(0),Q(0)])
            B.append((width if sign==1 else Q(0))-(sign*f if i==4 else Q(0)))
    A.append(list(map(Q,(0,0,0,0,-1))))
    B.append(Q(0))
    return A,B,widths


def optimize(A,B,c):
    """Use the solver to select active rows. Check exact matching primal and dual."""
    res = linprog([-float(x) for x in c],np.array(A,float),np.array(B,float),
                  bounds=(None,None),method="highs")
    if not res.success:
        raise ArithmeticError(res.message)
    active = np.flatnonzero(res.slack<1e-7)
    for ix in combinations(active,len(c)):
        sub = [A[i] for i in ix]
        x = solve(sub,[B[i] for i in ix])
        if x is None or any(dot(row,x)>v for row,v in zip(A,B)):
            continue
        dual = solve(list(zip(*sub)),c)
        if dual is None or min(dual)<0:
            continue
        value = dot(c,x)
        if value!=dot(dual,[B[i] for i in ix]):
            raise ArithmeticError("duality gap")
        return x,value
    raise ArithmeticError("no exact certificate")


def extreme(cycle,f,k,plotted,high):
    """Certify a single feasible point attaining all three componentwise extrema."""
    A,B,widths = polytope(cycle,f,k,plotted)
    sign = Q(1 if high else -1)
    best = [optimize(A,B,[sign*(i==j) for i in range(5)])[1] for j in range(3)]
    x,v = optimize(A,B,[sign,sign,sign,Q(0),Q(0)])
    if v!=sum(best) or x[-1]<=0:
        raise ArithmeticError("extrema do not coincide")
    nodes = (Q(0),*x[:3],f)
    # Select a deterministic representative among equivalent calibrations.
    # Each pair must satisfy O_i+gain*L_i <= O_j+gain*U_j.
    y,up,down,_ = read(cycle)
    low = [max(Q(0),a-k*b) for a,b in zip(y,down)]
    high_y = [a+k*b for a,b in zip(y,up)]
    gain = max((a-b)/(u-l) for a,l in zip(nodes,low)
               for b,u in zip(nodes,high_y) if u>l)
    intercept = max(o+gain*l for o,l in zip(nodes,low))
    intensities = tuple((intercept-o)/gain for o in nodes)
    if not all(max(0,obs-k*d)<=actual<=obs+k*u
               for obs,d,u,actual in zip(y,down,up,intensities)):
        raise ArithmeticError("invalid calibration")
    return nodes,widths,intensities
