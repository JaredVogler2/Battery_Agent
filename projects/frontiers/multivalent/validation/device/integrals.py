"""Charge-domain energy accounting, without file or network dependencies."""
from math import fsum, isfinite


def integral(points):
    """A nondecreasing capacity coordinate, arbitrary voltage. No extrapolation.

    Units are mWh for mAh and V, Wh/kg for mAh/g and V. The endpoint
    envelopes require that voltage stay between adjacent observations.
    """
    if len(points) < 2 or any(q < 0 or not isfinite(q+v) for q,v in points):
        raise ValueError('Bad observations')
    delta = [b-a for (a,u),(b,v) in zip(points, points[1:])]
    if min(delta) < 0 or max(delta) <= 0:
        raise ValueError('Split at resets or check the capacity axis')
    left = fsum(d*u for d,(q,u) in zip(delta, points))
    right = fsum(d*v for d,(q,v) in zip(delta, points[1:]))
    lo = fsum(d*min(u,v) for d,(q,u),(r,v) in zip(delta, points, points[1:]))
    hi = fsum(d*max(u,v) for d,(q,u),(r,v) in zip(delta, points, points[1:]))
    e = (left+right)*.5
    # Discrete summation by parts provides a second numerical calculation.
    q0,v0 = points[0]
    q1,v1 = points[-1]
    other = q1*v1 - q0*v0 - fsum(
        (v-u)*(q+r)*.5 for (q,u),(r,v) in zip(points, points[1:]))
    if abs(other-e) > 1.e-9 or not lo-1.e-9 <= e <= hi+1.e-9:
        raise ValueError('Inconsistent integration')
    return dict(samples=len(points), maximum_step=max(delta), start=q0,
                stop=q1, capacity=q1-q0, start_V=v0, stop_V=v1,
                mean_V=e/(q1-q0), energy=e, low=lo, high=hi)


def split(points):
    """Return branches, without sorting, separated by negative steps."""
    groups = []
    for p in points:
        if not groups or p[0] < groups[-1][-1][0]:
            groups.append([])
        groups[-1].append(p)
    return groups


def mg_turns(points, low=.45, high=2.10):
    """Locate low minima and the last high reading between successive lows.

    This is conditional segmentation of the unsigned pouch trace. No current
    or rest flag is published. The tail after the last low is censored.
    """
    minima = []
    inside = False
    for k, (q,v) in enumerate(points):
        if v < low:
            if not inside:
                minima.append(k)
            elif v < points[minima[-1]][1]:
                minima[-1] = k
            inside = True
        else:
            inside = False
    peaks = []
    for a,b in zip(minima, minima[1:]):
        candidates = [k for k in range(a,b) if points[k][1] > high]
        if not candidates:
            raise ValueError('Missing high crossing between minima')
        peaks.append(candidates[-1])
    return minima, peaks


def mg_pouch(points):
    """Aggregate directional quantities on a labelled capacity axis.

    Exclude a possible 30-step transition interval following each marker
    and compare with counting none of it as idle. The two cases bound
    intermediate dead intervals under the model stated in METHODS.md.
    """
    x,y = zip(*points)
    lows, peaks = mg_turns(points)
    steps = [v-u for u,v in zip(x,x[1:])]
    if min(steps) <= 0 or len(lows) < 2:
        raise ValueError('Unsigned capacity axis required')
    indexes = [max(range(k,k+45),key=lambda j:y[j]-y[j+1])-k for k in peaks]
    if min(indexes) != max(indexes):
        raise ValueError('No common post-peak transition')
    shift = indexes[0]
    invariant = 0
    for low in (.43, .45, .46):
        for high in (2.06, 2.08, 2.10):
            if mg_turns(points, low, high) == (lows,peaks):
                invariant += 1

    def aggregate(ranges):
        phases = [integral(points[i:j+1]) for i,j in ranges]
        return {key:fsum(p[key] for p in phases) for key in ['capacity','low','energy','high']}

    info = dict(samples=len(x), smallest_step=min(steps), largest_step=max(steps),
                transitions=len(peaks), shift=shift, same_markers=invariant,
                final_low=x[lows[-1]], tail_end=x[-1], first=integral(points[:lows[0]+1]))
    for name, skip in [('full',0), ('omit',shift)]:
        # Each complete charge is followed by its next discharge.
        dis = [(p+skip,b) for p,b in zip(peaks,lows[1:])]
        ch = [(a+skip,p) for a,p in zip(lows,peaks)]
        windows = {}
        for start,stop in [(0,5),(0,19),(0,20),(20,40),(40,47),(47,50),(0,50)]:
            if stop > len(peaks):
                continue
            d = dis[start:stop]
            c = ch[start:stop]
            windows[f'{start+1}-{stop}'] = dict(
                output=aggregate(d), input=aggregate(c),
                charge_high=fsum(steps[k] for i,j in c for k in range(i,j)
                                 if min(y[k], y[k+1]) >= 2.10))
        info[name] = windows
    return info
