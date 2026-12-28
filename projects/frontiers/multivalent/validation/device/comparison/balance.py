"""Core arithmetic for offline summaries and optional source checks."""
from math import fsum


def integrate(q, v):
    """Energy per gram or kg on the input mass basis. Never sort a reset."""
    if len(q) != len(v) or len(q) < 2 or q[-1] <= q[0]:
        raise ValueError('empty or unequal profiles')
    pairs = list(zip(q, q[1:], v, v[1:]))
    if any(b < a for a,b,_,_ in pairs):
        raise ValueError('decreasing coordinate')
    low = fsum((b-a)*min(x,y) for a,b,x,y in pairs)
    high = fsum((b-a)*max(x,y) for a,b,x,y in pairs)
    return dict(n=len(q), span=float(q[-1]-q[0]), mean=(low+high)/2/(q[-1]-q[0]),
                energy=(low+high)/2, lower=low, upper=high)


def elapsed(discharge, efficiencies, rate, alignment, deadline, idle=0):
    """At fixed discharge current 50 mA/g. Stop at last known discharge."""
    if (any(q <= 0 for q in discharge) or any(c <= 0 for c in efficiencies)
            or rate <= 0 or alignment not in (0,1) or idle < 0):
        raise ValueError('invalid schedule')
    t, total, complete = 0., 0., 0
    for k, q in enumerate(discharge):
        work = min(q, 50*max(deadline-t, 0.))
        total += work
        if work < q:
            return dict(delivery=total, completed=complete, ended=False)
        complete += 1
        t += work/50
        if k == len(discharge)-1:
            break
        i = k+alignment
        t += discharge[i]/(rate*efficiencies[i])+idle
    return dict(delivery=total, completed=complete, ended=True, last_h=t)


def coating_mass(foil_um, bp, deposit, copper_fraction):
    """mg per cm² for Mg foil, BP, deposit and a fraction of 12 µm Cu."""
    return .174*foil_um+bp+deposit+10.752*copper_fraction


def collection(width, length, n, fraction, sheet, contact, current, metal=.0015):
    """Trial flow voltage cost. SI units. A full-width ideal lead at one end."""
    if min(width,length,current) <= 0 or min(sheet,contact,metal) < 0:
        raise ValueError('invalid geometry or resistance')
    if n == 0:
        if fraction:
            raise ValueError('unsupported topology')
        return current*sheet*length**2/3
    if n < 1 or not 0 < fraction <= 1:
        raise ValueError('unsupported collector')
    pitch = width/n
    # Uniform transfer over each contact. Carry a through-plane penalty independently.
    return current*(sheet*pitch**2*(1-fraction)**2/12
                    + contact/fraction + metal*length**2/(3*fraction))


def required_sheet(width, length, n, fraction, contact, current, allowed):
    """Largest sheet resistance certified by this trial flow, other terms fixed."""
    zero = collection(width, length, n, fraction, 0, contact, current)
    slope = collection(width, length, n, fraction, 1, contact, current)-zero
    if slope <= 0:
        raise ValueError('sheet irrelevant')
    return (allowed-zero)/slope
