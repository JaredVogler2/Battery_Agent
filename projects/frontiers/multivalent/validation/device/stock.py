"""Necessary charge inventory under two alternative Mg return conventions."""
from itertools import accumulate
from math import pi

F = 96485.33212
MG = 2*F/(3.6*24.305)  # mAh/g
CA = 2*F/(3.6*40.078)
AREA = pi*.6**2


def equivalent(vol_uL):
    """Mg inventory in mAh/cm2 at 0.4 mol/L, 12 mm effective area."""
    return 2*F*.4*vol_uL*1.e-6/(3.6*AREA)


def stock(discharge, recharge, metal, reserve):
    """All discharges, only the intervening recharges. Same units throughout.

    Upper bound on stock is the initial metal + accessible reserve.
    Discharge demand is met from that stock, each charge restores alpha
    times its input. Separate eta case restores eta times the last draw.
    """
    if (len(discharge) != len(recharge)+1 or len(discharge)<2 or
            min(discharge)<=0 or min(recharge)<=0 or min(metal,reserve)<0):
        raise ValueError('Invalid amounts')
    d, c = list(accumulate(discharge)), list(accumulate(recharge))
    # The jth required recharge precedes discharge j+1, j=1...n-1.
    lower, witness_low = max([((d[i+1]-metal)/q,i+1) for i,q in enumerate(c)]+[(0.,0)])
    upper, witness_high = min([((d[i]+reserve)/q,i+1) for i,q in enumerate(c)]+[(1.,0)])
    minimum_metal = max(d[0],max(d[i+1]-upper*q for i,q in enumerate(c)))
    minimum_reserve = max(0.,max(lower*q-d[i] for i,q in enumerate(c)))
    peak_excess = max(q-d[i] for i,q in enumerate(c))
    needed_return = max(0., max((v-metal)/d[i-1] for i,v in enumerate(d) if i))
    if discharge[0] > metal:
        raise ValueError('First discharge exceeds metal')
    return dict(discharge=d[-1], intervening_charge=c[-1], alpha_min=lower,
                alpha_max=upper, binding_low=witness_low, binding_high=witness_high,
                feasible=int(lower<=upper), minimum_metal=minimum_metal,
                minimum_reserve=minimum_reserve,
                excess_if_all=peak_excess,
                min_nonreturned=max(0.,peak_excess-reserve), eta_min=needed_return)


def inventory(capacity, efficiency):
    if len(capacity) != len(efficiency) or min(efficiency)<=0:
        raise ValueError('Bad CE values')
    d = [.0058*q for q in capacity]  # specific mAh/g to mAh/cm²
    def case(n, shift, reserve_ul, delta):
        c = [q/(r+delta) for q,r in zip(d,efficiency)]
        return stock(d[:n],c[shift:n-1+shift],.0022*MG,equivalent(reserve_ul))
    return [dict(cycles=n, shift=shift, available_uL=volume, ce_shift_pp=100*delta,
                 **case(n,shift,volume,delta))
            for n in [50,100,200,len(d)]
            for shift in [0,1] for volume in [0,100,200]
            for delta in ([0.,-.005,.005] if n==len(d) else [0.])]


def uncertain(discharge, numerator, ce, error, metal, reserve):
    """Allow independent +/- error in each CE ratio, positive denominator.

    Stock after each discharge is in [0, M+L-d_i], with fixed initial
    post-discharge state M-d_0. Demand must fit the preceding recharge.
    """
    if (len(numerator) != len(discharge)-1 or len(ce) != len(numerator)
            or min(ce) <= error or min(numerator) <= 0 or error < 0):
        raise ValueError('Invalid ratio limits')
    if discharge[0] > metal or max(discharge) > metal+reserve:
        return 1., 0.
    small = list(accumulate((q/(r+error) for q,r in zip(numerator,ce)),initial=0.))
    large = list(accumulate((q/(r-error) for q,r in zip(numerator,ce)),initial=0.))
    demand = list(accumulate(discharge))
    lo, hi = 0., 1.
    for i,d in enumerate(discharge[:-1]):
        low = metal-d if i == 0 else 0.
        high = metal-d if i == 0 else metal+reserve-d
        for j in range(i+1,len(demand)):
            delta = demand[j]-demand[i]
            # Highest possible increments must reach zero. Lowest increments
            # must fit the upper endpoint of the later checkpoint.
            lo = max(lo,(delta-high)/(large[j]-large[i]))
            hi = min(hi,(delta+metal+reserve-discharge[j]-low)/(small[j]-small[i]))
    return lo,hi


def tolerance(capacity, efficiency, shift):
    d = [.0058*q for q in capacity]
    m = .0022*MG
    def fit(e):
        lo,hi = uncertain(d,d[shift:len(d)-1+shift],efficiency[shift:len(d)-1+shift],e,m,0.)
        return lo<=hi
    if fit(0):
        return 0.
    low,high = 0.,.02
    if not fit(high):
        raise ValueError('Unbracketed tolerance')
    for _ in range(27):
        middle = .5*(low+high)
        if fit(middle):
            high = middle
        else:
            low = middle
    return high*100
