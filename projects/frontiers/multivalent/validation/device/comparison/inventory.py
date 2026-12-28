"""Finite conversion inventory. D adds reduced sulfur, C removes it."""
import itertools
from math import fsum


def amounts(q, ce, q_charge=False, charge_over_discharge=True):
    if q < 0 or ce <= 0:
        raise ValueError('invalid charge or efficiency')
    r = ce if charge_over_discharge else 1/ce
    return (q/r, q) if q_charge else (q, q*r)


def bounds(q, ce, dq=0., de=0., q_charge=False, charge_over_discharge=True):
    """Lower bounds for unpaired C,D and for signed C-D, D-C within a pair."""
    if len(q)!=len(ce) or not len(q) or min(dq,de)<0:
        raise ValueError('invalid series')
    out = []
    for x, e in zip(q, ce):
        endpoints = itertools.product((x-dq,x+dq),(e-de,e+de))
        pairs = [amounts(u,v,q_charge,charge_over_discharge) for u,v in endpoints]
        out.append(tuple(map(min, zip(*[(c,d,c-d,d-c) for d,c in pairs]))))
    return out


def direct(discharge, charge):
    if len(discharge)!=len(charge) or not len(charge) or min(*discharge,*charge)<0:
        raise ValueError('invalid series')
    return [(c,d,c-d,d-c) for d,c in zip(discharge,charge)]


def witness(intervals, charge_first=False):
    """Largest guaranteed excursion in each direction, unknown initial inventory.
    In each cycle the terminal event of a witness is the same type as its start.
    Prior pairs are independent. Output indices are 1-based and inclusive.
    """
    best = {}
    for k,name in enumerate(('C','D')):
        first = bool(charge_first) == (k==0)
        # Reversed order mirrors the treatment of the unpaired event.
        line = intervals[::-1] if first else intervals
        value = -1.
        for j,row in enumerate(line):
            if value + row[k+2] < row[k]:
                i = j
                value = row[k]
            else:
                value += row[k+2]
            a,b = ((len(line)-j,len(line)-i) if first else (i+1,j+1))
            if value > best.get(name,-1):
                best.update({name:value, name+'_from':a, name+'_to':b})
    return best


def assess(q, ce, dq=0., de=0., q_charge=False, cd=True, first=False):
    """Sensitivity holds even if all reported q and CE are independently biased."""
    intervals = bounds(q,ce,dq,de,q_charge,cd)
    v = witness(intervals,first)
    return dict(**v, net_c_min=fsum(x[2] for x in intervals),
                net_c_max=-fsum(x[3] for x in intervals))


def critical(q, ce, capacity, q_charge=False, cd=True, first=False, dq=0):
    def passes(de):
        w = assess(q,ce,dq,de,q_charge,cd,first)
        return max(w['C'],w['D']) <= capacity
    if passes(0):
        return 0.
    lo,hi = 0.,min(ce)*.999
    if not passes(hi):
        raise ValueError('insufficient uncertainty')
    for _ in range(44):
        mid = (lo+hi)/2
        if passes(mid):
            hi = mid
        else:
            lo = mid
    return hi


def minimum_cost(blocks, amount):
    """Relax chronology. Assign the required charge to the cheapest voltage bins."""
    if amount<0 or any(q<0 or v<0 for v,q in blocks):
        raise ValueError('invalid charge budget')
    cost = 0.
    for v,q in sorted(blocks):
        draw=min(q,amount)
        cost += v*draw
        amount -= draw
        if amount<=0:
            return cost
    if amount>1e-7:
        raise ValueError('insufficient charge')
    return cost
