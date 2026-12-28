"""Post hoc, offline current and voltage readout for a complete dynamic profile.

Only the two pre-aligned arrays are inputs to readout. The two-window kernel
requires 10 Hz. This file contains no resistor values or event annotations.
"""
from statistics import median
from extract import integrate, jumps, local, scan, stairs


def estimate(y, i, records, threshold, pulse_values):
    active = sorted((j, v) for j, v in records if abs(v) >= threshold)
    result = dict(edges=len(active), status='ambiguous', first_s='', last_s='', on_mS='', off_mS='',
                  Vh='', first_mAh='', two_mAh='')
    if not active:
        result.update(status='quiet', first_mAh=0., two_mAh=0.)
        return result
    if len(active)!=2 or active[0][1]<=0 or active[1][1]>=0:
        return result
    g = []
    for j, step in active:
        prior = [z for t,z in pulse_values if t < j/10-3]
        if len(prior)<5 or median(prior)<=0:
            return result
        _, b, c, _ = local(y,j,10)
        g.append(1000*step/(median(prior)*(b+c)/2))
    start, stop = active[0][0], active[1][0]
    exposure = integrate(y,start,stop,10)
    result.update(status='pair', first_s=start/10, last_s=stop/10, on_mS=g[0], off_mS=g[1],
                  Vh=exposure, first_mAh=g[0]*exposure, two_mAh=(g[0]-g[1])*exposure/2)
    return result


def readout(y,i):
    if len(i)!=len(y) or len(y)<61:
        raise ValueError('expected aligned 10 Hz records')
    scores = {'joint':[], 'pair':[]}
    for method, j, step, _ in scan(y, i, 10):
        if method in scores:
            scores[method].append((j,step*1000))
    pulses = {'joint':[], 'pair':[]}
    for r in stairs(y,i,10):
        values = (r[key] for key in ('outer_before','inner_before','inner_after','outer_after'))
        for method,step in zip(('pair','joint'), jumps(*values,10)):
            pulses[method].append((r['seconds'],1000*step/r['delta_A']))
    for method in ('pair','joint'):
        for t in (1.,2.):
            yield dict(method=method, threshold_mV=t, **estimate(y,i,scores[method],t,pulses[method]))
