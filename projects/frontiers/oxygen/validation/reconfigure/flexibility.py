"""Relax the handover rule to every admissible assignment, even chattering."""
from itertools import permutations
from math import sqrt, isqrt
from fractions import Fraction as F
from routing import read, fit, matrix, STATES, LIGHT, DEVICE_G, I, RESERVE, electrical, material


def buckets(cycle,n):
    return [(tuple(map(int,r["eligible_s"].split())),float(r["Ah"]))
            for r in read("availability") if int(r["N"])==n and int(r["cycle"])==cycle]


def dispatch(z,order,groups):
    q = dict.fromkeys(z,0.)
    for eligible,a in groups:
        q[next(s for s in order if s in eligible)] += a
    return [q[s] for s in z]


def shape_weight(n,x):
    d,_ = fit(n,x)
    return sum(map(sqrt,d))


def shadow_score(n,q,steps=32):
    """Feasible nonnegative virtual path charges, no optimizer assumed.

    If all paths have equal resistance in a given state, their total Ah
    may be split arbitrarily without changing the calculated total heat.
    The path charges below are witnesses for the lower bound only.
    """
    seams,paths = matrix(n)
    p = list(paths.values())
    mass = [s*len(group) for s,group in zip(q,p)]
    y = [[x]*len(group) for x,group in zip(q,p)]
    for _ in range(steps):
        d = [0.]*(3*len(seams))
        for group,counts in zip(p,y):
            for path,w in zip(group,counts):
                for i in path:
                    d[i] += w
        deriv = [1/sqrt(x) if x else 0. for x in d]
        for i,group in enumerate(p):
            z = [w*sum(deriv[j] for j in path) for w,path in zip(y[i],group)]
            if mass[i]:
                scale = mass[i]/sum(z)
                y[i] = [x*scale for x in z]
    # Renormalize with exact rationals. Allow one last-place uncertainty
    # in each of seven saved bucket totals and round every root *down*.
    d = [F(0)]*(3*len(seams))
    for group,counts,x in zip(p,y,q):
        z = [max(1, round(w*10**9)) for w in counts]
        total = F(max(0,round(x*10**10)-7)*len(group), 10**10)
        for path,w in zip(group,z):
            for j in path:
                d[j] += total*w/sum(z)
    return sum(isqrt(v.numerator*10**16//v.denominator) for v in d)/10**8


def limits(cases):
    yield ("cycle","N","Tj_C","efficiency","mass_g","least_shape_weight",
           "centered_shape_weight","min_relaxed_g_for_Wh","min_displaced_g_both",
           "remaining_g","light_loss_Wh_min","light_vs_peer_Wh_max",
           "limit_g_per_device_zero_extra_mass","limit_g_per_device_0p5g_extra_per_cell",
           "shadow_lower","balanced_min_g_for_Wh","balanced_displaced_g_for_both",
           "balanced_remaining_g")
    for k,n,base,e,t,peer in cases:
        g = buckets(k,n)
        z = STATES[n]
        choices = sorted({tuple(dispatch(z,order,g)) for order in permutations(z)})
        lower = min(shadow_score(n,x) for x in choices)
        if not all(0<len(s)<=2 for s,_ in g) or len(g)!=7:
            raise ValueError("revisit table rounding")
        best = min(choices,key=lambda x:shape_weight(n,x))
        m = min(fit(n,x,LIGHT)[1] for x in choices)
        ref = n*345/120
        fixed = electrical(n,base,2.2,1)[1]
        for temp,r in ((60,1.8),(100,2.2),(125,2.5)):
            for eta in (.98,.99):
                lam = RESERVE*n*(e-(1-eta)*peer)/(750*n+ref)
                budget = RESERVE*n*(1-eta)*peer-fixed
                light = RESERVE*I*m*(2*r+1)*.001
                for chip in (DEVICE_G,1.):
                    a,b,m0,_,req = material(n,best,r,chip,.05,budget,lam)
                    def threshold(mass):
                        # Require M<=mass at the energy boundary. For these
                        # rows lambda*mass > budget, so adding more mass
                        # cannot recover gravimetric performance.
                        if lam*mass<=budget:
                            return ""
                        return (max(0.,sqrt(budget*mass)-sqrt(b)))**2/a
                    D = m0*budget*(lower/shape_weight(n,best))**2
                    mm = max(D/budget,sqrt(D/lam))
                    need = mm+(D/mm-budget)/lam
                    yield (k,n,temp,eta,chip,shape_weight(n,best),shape_weight(n,base),
                           m0,req,ref-req,light,budget-light,threshold(ref),threshold(ref-.5*n),
                           lower,D/budget,need,ref-need)
