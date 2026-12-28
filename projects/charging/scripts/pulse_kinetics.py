"""C89–90. Finite-time bounds for symmetric Butler–Volmer branches."""
import argparse
from math import asinh,exp,log,log1p,sinh,sqrt
from pathlib import Path
from statistics import median
from scipy.optimize import brentq
from impedance_pulses import inputs,groups,csv_text,OUT

THERMAL = 2*1000*8.31446261815324/96485.33212331002  # mV/K, one electron


def image(x,ratio):
    """asinh(ratio*sinh(x)) without overflow, x >= 0."""
    if ratio<=1 or x<0:
        raise ValueError('positive voltage and current ordering required')
    if x<30:
        return asinh(ratio*sinh(x))
    v = log(ratio)+x+log1p(-exp(-2*x))
    return v+log1p(sqrt(1+4*exp(-2*v)))-log(2)


def minimum(u,I,J,temp):
    """Lower bound on high-current resistance due to branches contributing u."""
    if not 0<I<J or temp<=-273.15 or u<0:
        raise ValueError('invalid magnitudes or temperature')
    scale = THERMAL*(temp+273.15)
    return scale*image(I*u/scale,J/I)/J


def bounds(s,h,I,J,temp,e=0):
    """Minimum U, minimum U/S, and maximum B over a common error allowance."""
    if min(s,h)<=0 or e<0:
        raise ValueError('positive resistance and nonnegative error required')
    minimum(0,I,J,temp)
    if h-e>s+e:
        return 'increase',None
    if s-e<=h+e:
        return 'compatible',(0.,0.,min(s,h)+e)
    S,H = s-e,h+e
    if minimum(S,I,J,temp)>H:
        return 'excess_drop',None
    def residual(u):
        return (u-minimum(u,I,J,temp))-(S-H)
    u = S if residual(S)<=0 else brentq(residual,0,S,xtol=1.e-11)
    return 'compatible',(u,u/S,S-u)


def cases(rows):
    def key(r):
        return r['model'],r['cell'],r['T'],r['soc']
    small = {(key(r),r['ms']):r for r in rows if r['kind']=='small'}
    for r in rows:
        if r['T']<=0 or r['kind']!='large' or r['ms']!=100:
            continue
        low = small[key(r),100]
        short = small.get((key(r),10))
        for variant in ('z','counter'):
            if r[variant] is None:
                continue
            for e in (0,1,5):
                S,H = low['z'],r[variant]
                I,J = -low['amp'],-r['amp']
                status,data = bounds(S,H,I,J,r['T'],e)
                yield dict(model=r['model'],cell=r['cell'],T=r['T'],timing=variant,
                    gap='short' if r['gap']<=1 else 'long',soc=r['soc'],error=e,
                    S=S,H=H,I=I,J=J,status=status,bound=data,khz=r['khz'],
                    short=short['z'] if short else None)


def summary(rows):
    feasible = [r for r in rows if r['bound'] is not None]
    n = len(feasible)
    def stat(i,fn):
        return fn([r['bound'][i] for r in feasible]) if n else ''
    short = [r for r in feasible if r['short'] is not None]
    return dict(n=len(rows),compatible=n,
        increases=sum(r['status']=='increase' for r in rows),
        excessive=sum(r['status']=='excess_drop' for r in rows),
        min_I=min(r['I'] for r in rows),max_I=max(r['I'] for r in rows),
        min_J=min(r['J'] for r in rows),max_J=max(r['J'] for r in rows),
        min_U=stat(0,min),median_U=stat(0,median),min_share=stat(1,min),
        median_share=stat(1,median),median_max_linear=stat(2,median),
        khz_above=sum(r['khz']>r['bound'][2] for r in feasible),
        short_available=len(short),
        short_above=sum(r['short']>r['bound'][2] for r in short))


def envelope(low,high,delay,e,temp):
    """Box in ideal resistance at a common comparison time, using recorded envelopes."""
    a,b = low['shape'],high['shape']
    I,J = a['hi'],b['lo'][delay]
    tau = b['earliest']-(0 if delay=='suffix' else delay)
    if not (b['lo'][0]>=0 and tau>0 and 0<I<J):
        return None
    # For the suffix rule, every backward average through a target sample
    # is at least J over windows no longer than tau.
    S = (low['sample_z']-e)*a['norm']/I*min(1,tau/a['latest'])
    H = (high['sample_z']+e)*b['norm']/J
    if S<=0:
        return None
    status,values = bounds(S,H,I,J,temp) if S>H else ('compatible',(0,0,S))
    return dict(tau=tau,I=I,J=J,status=status,share=values[1] if values else None)


def waveform(rows):
    small = {(r['model'],r['cell'],r['T'],r['soc']):r for r in rows
             if r['ms']==100 and r['kind']=='small'}
    pairs = [r for r in rows if r['T']>0 and r['ms']==100 and r['kind']=='large']
    for (model,T),block in groups(pairs,'model','T'):
        for delay in (0,2,5,10,'suffix'):
            for e in (0,1,5):
                valid = []
                for r in block:
                    low = small[r['model'],r['cell'],T,r['soc']]
                    data = envelope(low,r,delay,e,T)
                    if data is not None:
                        valid.append(data)
                positive = [z['share'] for z in valid if z['share'] is not None]
                yield dict(model=model,T=T,envelope=delay,error=e,n=len(block),
                    assessed=len(valid),incompatible=len(valid)-len(positive),
                    min_time_ms=min([z['tau'] for z in valid],default=''),
                    max_time_ms=max([z['tau'] for z in valid],default=''),
                    positive=sum(z>0 for z in positive),min_share=min(positive,default=''),
                    median_share=median(positive) if positive else '')


def voltage_threshold(low,high):
    '''Common error in mV per measured dip that erases strict suffix separation.'''
    a,b = low['shape'],high['shape']
    I,J,tau = a['hi'],b['lo']['suffix'],b['earliest']
    if not (b['lo'][0]>=0 and tau>0 and 0<I<J and a['latest']>0):
        raise ValueError('invalid suffix comparison')
    f = min(1,tau/a['latest'])/I
    g = 1/J
    vs = low['sample_z']*a['norm']
    vh = high['sample_z']*b['norm']
    return max(0.,(f*vs-g*vh)/(f+g))


def voltage_sensitivity(rows):
    small = {(r['model'],r['cell'],r['T'],r['soc']):r for r in rows
             if r['ms']==100 and r['kind']=='small'}
    pairs = [r for r in rows if r['T']>0 and r['ms']==100 and r['kind']=='large']
    for (model,T,cell),block in groups(pairs,'model','T','cell'):
        limits = [voltage_threshold(small[model,cell,T,r['soc']],r) for r in block]
        yield dict(model=model,T=T,cell=cell,n=len(block),min_mV=min(limits),
                   median_mV=median(limits),max_mV=max(limits),
                   **{f'above_{e}_mV':sum(v>e for v in limits) for e in (0,.5,1,2,3,5)})


def compute(rows):
    values = list(cases(rows))
    result = dict(envelope=list(waveform(rows)),voltage=list(voltage_sensitivity(rows)))
    for name,keys in [('temperature',('model','T','timing','error')),
                      ('serial',('model','cell','T','timing','error')),
                      ('gap',('model','T','timing','error','gap'))]:
        result[name] = [dict(zip(keys,key),**summary(g)) for key,g in groups(values,*keys)]
    return result


def verify(rows,write=False):
    for name,data in compute(rows).items():
        path = OUT/f'pulse_kinetics_{name}.csv'
        text = csv_text(data)
        if write:
            path.write_text(text)
        elif path.read_text()!=text:
            raise ValueError('stale '+str(path))
        print(path.name,len(data),'rows')


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source',type=Path)
    parser.add_argument('--write',action='store_true')
    args = parser.parse_args()
    verify(inputs(args.source)[0],args.write)
