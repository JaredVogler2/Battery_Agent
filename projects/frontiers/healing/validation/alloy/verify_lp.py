"""Optional independent linear programs for stock, path and stack optima."""
from fractions import Fraction as F
from itertools import product
import numpy as np
from scipy.optimize import linprog

from alloy import (K, LI, SI, MAH_MOL, ASSAYS, NAMED, RETAINED, RATIOS, RHI,
                   RLO, X0, read, closest_ratio, uncertainty)
from coupled import C_POS, limits
from target import Target, frontier
from stack import mass, certificate, CATHODE, SHEETS, AREAS

GAMMA = float(K)
C = float(C_POS)


def linear(cost, le, bounds=None, eq=None):
    def matrix(pairs):
        return dict(zip(("A_ub","b_ub"),map(np.array,zip(*pairs))))
    kwargs = matrix(le)
    if eq:
        kwargs.update({k.replace("ub","eq"):v for k,v in matrix(eq).items()})
    result = linprog(cost, **kwargs, bounds=bounds, method="highs")
    if not result.success:
        raise ValueError(result.message)
    return result.fun


def serial():
    # x are D_i (true first return), w_i (stock) and one error or common
    # loading floor. Adjacent residual inequalities only. No pair search.
    bands = [row.band() for row in read()]
    n = len(bands)
    for p in ASSAYS.values():
        for r in RATIOS.values():
            for case in ("absolute","relative","ratio"):
                if case == "ratio" and r != RHI:
                    continue
                val = uncertainty(bands,p,r,r)
                reference = {"absolute": val[0], "relative": val[1],
                             "ratio": -closest_ratio(bands,p)}[case]
                d = 2*n+1
                ident = np.eye(d)
                e = ident[-1]
                cons = []
                for i,b in enumerate(bands):
                    di, wi = ident[i],ident[n+i]
                    lower = float(K*p*r*b.flo)
                    upper = float(K*p*r*b.fhi)
                    if case == "ratio":
                        cons += [(e*lower-wi,0),(-di,-float(b.dlo)),(di,float(b.dhi))]
                    else:
                        a = float(b.dlo) if case=="relative" else 1
                        z = float(b.dhi) if case=="relative" else 1
                        cons += [(-wi,-lower),(-di-e*a,-float(b.dlo)),(di-e*z,float(b.dhi))]
                    cons.append((wi,upper))
                    if i:
                        cons.append((di-wi-ident[i-1]+ident[n+i-1],0))
                cost = e
                if case == "ratio":
                    cons.extend([(e,1),(-e,-float(RLO/RHI))])
                    cost = -e
                yield abs(linear(cost,cons)-float(reference))


def paths():
    # Variables are active input, diverted input and discharge.
    for row,p,r,x,h in product(read(), (NAMED,RETAINED), RATIOS.values(),
                               (X0,F("4.4")), (0,40)):
        stock = GAMMA*float(p*r*row.f)
        cap = float((1-p*row.f)*r*MAH_MOL*x/SI)
        cons = [([1,1,0],.7*C), ([1,0,0],cap-stock), ([0,1,0],h),
                ([-1,0,1],stock), ([-1,-1,1],.3*C)]
        yield abs(-linear([0,0,-1],cons)-float(limits(row.f,p,r,x).ceiling(h)))


def corners(t, z):
    # Work in true alloy g and total active g, each per g positive.
    # x = total g r, alloy g m, low input, target D, scale 1.
    a,b,q,d,s = np.eye(5)
    width = float(t.q_hi-t.q_lo)
    constraints = [(b+float(t.delta-1)*a,0), (float(t.delta)*a-b,0)]
    for i,p,j in product([0., width], (float(t.p_lo),float(t.p_hi)), [-1,1]):
        incoming = q+i*s
        alloy = b+j*float(t.delta)*a
        available = C*float(t.oxide)*s
        li = p*alloy*GAMMA
        si = (a-p*alloy)*float(t.x*MAH_MOL/SI)
        constraints += [(incoming-.7*float(z)*available,0),
                        (d-incoming-float(t.y-F(".7"))*available,0),
                        (incoming-float(t.usable)*(si-li),0),
                        (d-float(t.eta)*incoming-float(t.alpha)*li,0)]
    return constraints


def designs():
    r,m,q,d,s = np.eye(5)
    for y,z,basis,geom in product((F(".95"),F(1)), (F(".8"),F(".9"),F(1)),
                                  RATIOS.values(), AREAS):
        t = Target(y=y)
        cons = corners(t,z)
        # An independent fixed-ratio output upper bound.
        actual = -linear(-d, cons, eq=[(r,float(basis)),(s,1)])
        yield abs(actual-float(frontier(t,basis,z).output))
        # Homogeneous constraints allow the objective denominator to be
        # fixed to one, with all variables scaled by the same factor.
        w = float(mass(F(0),geom)[2] + SHEETS["LPSC_20"]*AREAS[geom][0])
        v = float(mass(F(1),geom)[0])
        best = -linear(-d*float(CATHODE)*3.6, cons, eq=[(v*r+w*s,1)])
        u,(g,_),*rest = certificate(t,z,geom)
        yield abs(best-float(CATHODE*u.output)*3.6/(v*float(g)+w))


if __name__ == "__main__":
    for routine in (serial, paths, designs):
        errors = list(routine())
        print(routine.__name__, len(errors), "maximum absolute difference", max(errors))
        if max(errors) > 1e-7:
            raise ArithmeticError(routine.__name__)
