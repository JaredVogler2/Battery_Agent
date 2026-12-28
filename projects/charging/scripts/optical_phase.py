"""C66. Joint phase and log-amplitude bounds for positive optical relaxations."""
import argparse
import json
from fractions import Fraction as Q
from pathlib import Path

from optical_relaxation import OUT,load,one_pole,table,verify

TRIALS = Path(__file__).with_name('optical_phase_trials.json')


def annihilate(f,coeff,order):
    """Remove linear nuisance parameters exactly by adjusting extreme entries."""
    c = {int(i):Q(z) for i,z in coeff.items()}
    if not c:
        return c
    first,last = min(c),max(c)
    if order:
        c[first] -= sum(c.values())
    if order==2:
        change = sum(f[i]*v for i,v in c.items())/(f[last]-f[first])
        c[first] += change
        c[last] -= change
    for k in range(order):
        if sum(f[i]**k*v for i,v in c.items()):
            raise ArithmeticError('uncancelled nuisance')
    return c


def I(x):
    from mpmath import iv
    x = Q(x)
    return iv.mpf(x.numerator)/x.denominator


def response(f,t,ref):
    """Integral of two kernels between zero and t, using a common log reference."""
    from mpmath import iv
    if t is None:
        return iv.pi/2,iv.ln(I(ref)/I(f))
    return iv.atan2(I(t),I(f)),iv.ln(I((1+(t/f)**2)/(1+(t/ref)**2)))/2


def support(f,p,q):
    """Upper enclosure of the integral of the positive part on [0,infinity)."""
    import sympy as sp
    from mpmath import iv
    if sum(q.values()):
        raise ValueError('amplitude contrast needs zero sum')
    t = sp.Symbol('t')
    nodes = sorted(set(p)|set(q))
    den = {j:t*t+f[j]**2 for j in nodes}
    num = sp.Poly(sum((p.get(i,0)*f[i]+q.get(i,0)*t)*
                     sp.prod(den[j] for j in nodes if j!=i) for i in nodes),t)
    if num.is_zero:
        return I(0)
    # Isolate every real sign change exactly. Bound rather than drop
    # the small neighborhoods of roots. This includes tangent zeros.
    roots = [(Q(a),Q(b)) for (a,b),m in num.intervals(inf=0,eps=sp.Rational(1,10**24))]
    peak = sum((abs(p.get(i,0))+abs(q.get(i,0))/Q(2))/f[i] for i in nodes)
    total = I(peak*sum(b-a for a,b in roots))
    def primitive(u):
        value = I(0)
        for i in nodes:
            phase,log = response(f[i],u,f[0])
            value += I(p.get(i,0))*phase+I(q.get(i,0))*log
        return value
    l = Q(0)
    for a,b in roots+[(None,None)]:
        mid = l+1 if a is None else (l+a)/2
        if num.eval(mid)>0:
            total += primitive(a)-primitive(l)
        l = b
    return total


def lower(f,lag,amp,trial):
    from mpmath import iv
    p = annihilate(f,trial['p'],2*trial['free'])
    q = annihilate(f,trial['q'],1)
    bound = sum(I(w*lag[i])*iv.pi/180 for i,w in p.items())
    bound += sum(I(w)*iv.ln(I(amp[i])) for i,w in q.items())
    bound -= I(sum(map(abs,q.values())))*iv.ln(I(trial['K']))
    bound -= support(f,p,q)
    return (bound/I(sum(map(abs,p.values()))))*180/iv.pi


def upper(f,lag,amp,trial):
    """A union of disjoint bands defines a finite positive RC sum."""
    from mpmath import mp,iv
    c,d = trial['phase']
    if trial['bands'][-1][1] is not None:
        raise ValueError('need a strictly proper trial')
    if not trial['free'] and (c or d):
        raise ValueError('unexpected phase parameter')
    ph,log = [],[]
    for freq,angle,a in zip(f,lag,amp,strict=True):
        shift = I(c+d*freq)-I(angle)*iv.pi/180
        gain = -iv.ln(I(a))
        prev = 0
        for l,u in trial['bands']:
            if l<=0 or prev is None or l<prev or (u is not None and u<=l):
                raise ValueError('invalid band')
            prev = u
            left = response(freq,l,f[0])
            right = response(freq,u,f[0])
            shift += right[0]-left[0]
            gain += right[1]-left[1]
        ph.append(abs(shift)*180/iv.pi)
        log.append(gain)
    peak = max(mp.mpf(v.b) for v in log)-min(mp.mpf(v.a) for v in log)
    if peak>mp.mpf((2*iv.ln(I(trial['K']))).a):
        raise ArithmeticError('trial exceeds amplitude budget')
    return max(mp.mpf(v.b) for v in ph),mp.exp(peak/2)


def pinned(f,lag,amp):
    """Single time forced by the strictly binding concavity triple."""
    from mpmath import iv,mp
    x,y = [r*r for r in f],[v*v for v in amp]
    pair,low,single,indices = one_pole(x,y)
    if not pair<low==single:
        raise ValueError('need a strict triple')
    i,j,k = indices
    t2 = (y[i]-y[k])/(x[k]*y[k]-x[i]*y[i])
    line = [(1+t2*u)*v for u,v in zip(x,y,strict=True)]
    if min(line)<=0 or max(line)/min(line)!=single:
        raise ArithmeticError('not attained')
    b = iv.sqrt(I(t2))
    theta = [I(v)-iv.atan2(I(freq)*b,I(1))*180/iv.pi for v,freq in zip(lag,f)]
    z = [mp.mpf(w.mid) for w in theta]
    r = [mp.mpf(v.numerator)/v.denominator for v in f]
    from itertools import combinations
    affine = max(abs(z[j]-(z[i]*(r[k]-r[j])+z[k]*(r[j]-r[i]))/(r[k]-r[i]))/2
                 for i,j,k in combinations(range(len(r)),3))
    return dict(tau_s=f'{float((b/(2*iv.pi)).mid):.9f}',
                fixed_deg=f'{float(max(map(abs,z))):.8f}',
                offset_deg=f'{float((max(z)-min(z))/2):.8f}',
                affine_deg=f'{float(affine):.8f}')


def analysis(src):
    from mpmath import iv,mp
    iv.dps=50
    mp.dps=70
    f,amp = zip(*src['2a'])
    lag = [-v for r,v in src['2b']]
    results = []
    for trial in json.loads(TRIALS.read_text(),parse_float=Q):
        lo = mp.mpf(lower(f,lag,amp,trial).a)
        hi,gain = upper(f,lag,amp,trial)
        if not 0<=hi-lo<0.002:
            raise ArithmeticError(('phase gap',float(lo),float(hi)))
        results.append(dict(phase='offset_delay' if trial['free'] else 'fixed',
                amplitude_factor=str(float(trial['K'])),
                lower_degrees=f'{float(mp.floor(lo*10**5)/10**5):.5f}',
                upper_degrees=f'{float(mp.ceil(hi*10**5)/10**5):.5f}',
                trial_factor=f'{float(gain):.9f}',
                active_amplitudes=len(trial['q']),active_phases=len(trial['p'])))
    return {OUT/'optical_phase_pinned.csv':table([pinned(f,lag,amp)]),
            OUT/'optical_phase_joint.csv':table(results)}


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('workbook',type=Path)
    parser.add_argument('--write',action='store_true')
    args = parser.parse_args()
    verify(analysis(load(args.workbook)),args.write)
