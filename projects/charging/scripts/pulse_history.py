"""C91–94. Pulse comparisons with unknown initial polarization.

All times in seconds, currents in A, voltage changes in mV.
"""
import argparse
from itertools import combinations
from math import exp, expm1, log, log1p
from scipy.optimize import brentq
from pathlib import Path
from statistics import median

import numpy as np

from rehm_impedance import records,OUT
from impedance_pulses import csv_text,groups,pulses,summarize_pulses


def history_factor(rest,duration):
    """Sharp surviving voltage change per unit absolute initial RC voltage."""
    if rest<=0 or duration<=0:
        raise ValueError('rest and duration must be positive')
    x = duration/rest
    return x/(1+x)*exp(-log1p(x)/x)


def ratio(low,high):
    """Largest multiplier, zero flags no positive certificate."""
    x,u,end_u = low
    y,v,end_v = high
    if (len(x)!=len(u)+1 or len(y)!=len(v)+1 or not len(u) or not len(v)
            or x[0]!=0 or y[0]!=0 or end_u<=0 or np.any(u<=0)):
        raise ValueError('need two step functions and positive denominator')
    dx,dy = np.diff(x),np.diff(y)
    if np.any(dx<=0) or np.any(dy<=0):
        raise ValueError('lags must increase')
    a,b = np.cumsum(dx*u),np.cumsum(dy*v)
    # Beyond either record the shorter integral stays constant.
    over_x = np.interp(x[1:],y,np.r_[0.,b])/a
    over_y = b/np.interp(y[1:],x,np.r_[0.,a])
    return max(0.,float(min(end_v/end_u,over_x.min(),over_y.min())))


def margin(d1,d2,q,h1,h2,budget):
    if q<=0:
        raise ValueError('no positive comparison')
    return (q*(d1-budget*h1)-(d2+budget*h2))/(1+q)


def reading(t,v,i,a,b,target,clock,rest):
    """Return a voltage change and a pair of backward current envelopes."""
    start = int(np.searchsorted(t[:a],t[a-1]-rest,side='right'))-1
    if start<0:
        return 'rest'
    pre = i[start:a]
    rest_steps = np.diff(t[start:a])
    if np.any(rest_steps<0):
        raise ValueError('rest clock')
    if np.max(abs(pre))>.03:
        return 'background'
    origin = t[a-1] if clock=='early' else t[a]
    local = t[a:b+1]-origin
    if clock=='early':
        j = np.searchsorted(local,target,side='right')-1
    elif clock=='late':
        j = np.searchsorted(local,target)
    elif clock=='nearest':
        j = int(np.argmin(abs(local-target)))
    else:
        raise ValueError(clock)
    if j<1 or j>=len(local) or abs(local[j]-target)>.01000001:
        return 'time'
    k = a+j
    x = t[k]-t[a-1:k+1][::-1]
    if np.any(np.diff(x)<=0):
        raise ValueError('pulse clock')
    active = i[a:k+1][::-1]
    lo = np.minimum(active[:-1],active[1:])
    hi = np.maximum(active[:-1],active[1:])
    lo = np.r_[lo,min(0.,float(pre[-1]))]
    hi = np.r_[hi,max(float(active.max()),float(pre[-1]))]
    L = t[a-1]-t[start]
    return dict(dip=float(1000*(v[a-1]-v[k])),edges=x,lo=lo,hi=hi,
                end=float(i[k]),base=float(i[a-1]),pmin=float(pre.min()),
                pmax=float(pre.max()),duration=float(x[-1]),rest=float(L),
                max_step=float(rest_steps.max()),cost=history_factor(L,x[-1]),gap=float(t[a]-t[a-1]))


def envelope(sample,ma,upper):
    """Account for rest leakage and current uncertainty."""
    err = ma/1000
    gain = 1+sample.get('coef',0.)
    cost = sample.get('span',0.)*(max(0.,sample['pmax']+err)-min(0.,sample['pmin']-err))
    if upper:
        y = sample['hi']+err+cost-min(0.,sample['pmin']-err)
        last = sample['end']-sample['base']+2*gain*err
    else:
        y = sample['lo']-err-cost-max(0.,sample['pmax']+err)
        last = sample['end']-sample['base']-2*gain*err
    return sample['edges'],y,last


def compare(low,high):
    out = {}
    for ma in (0,1,5):
        for label,a,b in [('down',low,high),('up',high,low)]:
            q = ratio(envelope(a,ma,True),envelope(b,ma,False))
            if q<=0:
                raise ArithmeticError('insufficient current separation')
            for budget in (0,1000,5000):
                scale = (1+q)/(q*(1+a.get('coef',0.))+1+b.get('coef',0.))
                out[label,ma,budget] = scale*margin(a['dip'],b['dip'],q,a['cost'],b['cost'],budget)
            if not ma:
                out[label+'_q'] = q
                out[label+'_penalty'] = scale*1000*(q*a['cost']+b['cost'])/(1+q)
    return out


def decay(rest,duration,s,rate):
    """Future and previous falls of one unit exponential decay."""
    f = exp(-rate*rest)*(-expm1(-rate*duration))
    g = exp(-rate*(rest-s))*(-expm1(-rate*s))
    return f,g


def extrema(rest,duration,s,c):
    """Rates of the maximum and minimum of F-cG. Interior multiplier only."""
    if not 0<s<rest or duration<=0 or not 0<c<duration/s:
        raise ValueError('invalid decay parameters')
    def derivative(k):
        return (c*(rest-s)-(1+c)*rest*exp(-s*k)
                +(rest+duration)*exp(-(s+duration)*k))
    mid = log((rest+duration)*(s+duration)/((1+c)*rest*s))/duration
    end = max(2*mid,log(2*(1+c)*rest/(c*(rest-s)))/s)
    a = brentq(derivative,0,mid)
    b = brentq(derivative,mid,end)
    return a,b


def correction(rest,duration,s,method='minimax'):
    """Return multiplier and worst unit initial-state error."""
    if not 0<s<rest or duration<=0:
        raise ValueError('need a previous time inside rest')
    def residual(k,c):
        f,g = decay(rest,duration,s,k)
        return f-c*g
    hi = duration/s
    if method=='slope':
        # Strictly negative inside the domain. Minimum is the later root.
        def derivative(k):
            return (hi*(rest-s)-(1+hi)*rest*exp(-s*k)
                    +(rest+duration)*exp(-(s+duration)*k))
        mid = log1p(duration/rest)/duration
        end = max(2*mid,log(2*(1+hi)*rest/(hi*(rest-s)))/s)
        return hi,-residual(brentq(derivative,mid,end),hi)
    if method!='minimax':
        raise ValueError(method)
    def balance(c):
        if c==0:
            return history_factor(rest,duration)
        if c==hi:
            return -correction(rest,duration,s,'slope')[1]
        a,b = extrema(rest,duration,s,c)
        return residual(a,c)+residual(b,c)
    c = brentq(balance,0,hi,xtol=1e-14)
    a,b = extrema(rest,duration,s,c)
    return c,max(residual(a,c),-residual(b,c))


def adjusted(low,high,lag,prior,prior_i,method):
    c,h = correction(low['rest'],low['duration'],lag,method)
    # Prior voltage change is measured in the discharge-loss direction.
    a = dict(low,dip=low['dip']-c*prior,cost=h,coef=c,
             span=c*max(1,lag/low['duration']),
             base=low['base']+c*(low['base']-prior_i))
    return compare(a,high)


def after_rest(t,v,i,runs):
    a,b = runs[0]
    low = reading(t,v,i,a,b,.1,'nearest',4)
    high = reading(t,v,i,*runs[1],.1,'nearest',3000)
    if isinstance(low,str) or isinstance(high,str):
        raise ValueError('missing short-rest reading')
    for ms in (100,250,500,1000):
        p = int(np.argmin(abs(t[:a-1]-(t[a-1]-ms/1000))))
        lag = float(t[a-1]-t[p])
        if abs(lag-ms/1000)>.026:
            raise ValueError('prior time')
        prior = float(1000*(v[p]-v[a-1]))
        for method in ('minimax','slope'):
            yield dict(ms=ms,method=method,lag=lag,prior=prior,
                       max_step=max(low['max_step'],high['max_step']),
                       stats=adjusted(low,high,lag,prior,float(i[p]),method))


def long_runs(t,i):
    ind = np.flatnonzero(i>.3)
    return [(int(g[0]),int(g[-1])) for g in np.split(ind,np.where(np.diff(ind)>1)[0]+1)
            if len(g)>3 and 8<=t[g[-1]]-t[g[0]]<=12]


def old_runs(time,v,current,counter):
    runs = pulses(time,v,current,counter)
    if ('large',100) not in runs:
        return None
    chosen = []
    for kind in ('small','large'):
        p = summarize_pulses(runs[kind,100])
        chosen.append(p['shape']['indices'])
    return chosen


def score(model,cell,T,soc,time,v,current,counter):
    if T<=0:
        return
    t = (time-time[0])*3600
    i = -current
    def one(runs,old):
        tag = dict(model=model,cell=cell,T=T,soc=soc)
        if len(runs)!=3 and not old:
            yield dict(**tag,status='no_triple',runs=len(runs))
            return
        amps = [float(np.median(i[a:b+1])) for a,b in runs]
        if not old and max(abs(amp/amps[1]-k/2)/(k/2) for k,amp in enumerate(amps,1))>.02:
            yield dict(**tag,status='amplitudes',runs=len(runs))
            return
        if not old:
            yield dict(**tag,status='triple',runs=len(runs))
        for ms in ([100] if old else [100,1000,5000]):
            for clock in ('nearest','bracket'):
                clocks = ('nearest','nearest') if clock=='nearest' else ('early','late')
                cache = {}
                def sample(num,rule):
                    if (num,rule) not in cache:
                        rest = 4 if old and not num else 3000
                        cache[num,rule] = reading(t,v,i,*runs[num],ms/1000,rule,rest)
                    return cache[num,rule]
                for x,y in combinations(range(len(runs)),2):
                    pair = 'short' if old else f'{x+1}-{y+1}'
                    a,b = sample(x,clocks[0]),sample(y,clocks[1])
                    base = dict(**tag,ms=ms,clock=clock,pair=pair)
                    if isinstance(a,str) or isinstance(b,str):
                        yield dict(**base,status=a if isinstance(a,str) else b)
                        continue
                    yield dict(**base,status='ok',amp_low=amps[x],amp_high=amps[y],
                               gap_low=a['gap'],gap_high=b['gap'],rest_low=a['rest'],
                               rest_high=b['rest'],max_step=max(a['max_step'],b['max_step']),
                               dip_low=a['dip'],dip_high=b['dip'],
                               stats=compare(a,b))
    if soc in (15,30,45,60,75):
        yield from one(long_runs(t,i),False)
    if T==10 and model in ('CY','HAKADI'):
        old = old_runs(time,v,current,counter)
        if old:
            yield from one(old,True)
            for detail in after_rest(t,v,i,old):
                yield dict(model=model,cell=cell,T=T,soc=soc,status='adjusted',**detail)


def extract(root):
    for row in records(root,kind='timeseries_raw',counter=True):
        yield from score(*row)

def stats(block):
    ok = [r for r in block if r['status'] in ('ok','adjusted')]
    out = dict(total=len(block),used=len(ok))
    for status in ('time','rest','background'):
        out['lost_'+status] = sum(r['status']==status for r in block)
    def values(name,ma=0,M=1000):
        return [r['stats'][name,ma,M] for r in ok]
    d = values('down')
    out.update(min_margin_mV=min(d,default=''),median_margin_mV=median(d) if d else '',
               max_margin_mV=max(d,default=''),
               max_history_cost_mV=max((r['stats']['down_penalty'] for r in ok),default=''))
    for e in (0,.5,1,2,5):
        out[f'down_{e}mV'] = sum(x>e for x in d)
    out['up_1mV'] = sum(x>1 for x in values('up'))
    for ma in (0,1,5):
        for M in (0,1000,5000):
            out[f'at1mV_{ma}mA_{M}mV'] = sum(x>1 for x in values('down',ma,M))
    out['at5mV_5mA_5000mV'] = sum(x>5 for x in values('down',5,5000))
    screened = [r for r in ok if r.get('max_step',0)<=61]
    out['rest_checked'] = len(screened)
    out['checked_1mV'] = sum(r['stats']['down',0,1000]>1 for r in screened)
    out['checked_stress'] = sum(r['stats']['down',5,5000]>5 for r in screened)
    return out


def estimates(rows):
    base = [r for r in rows if 'pair' in r]
    extra = [r for r in rows if r['status']=='adjusted']
    coverage = [r for r in rows if 'runs' in r]
    result = dict(coverage=sorted(coverage,key=lambda r:(r['model'],r['T'],r['cell'],r['soc'])))
    for name,src,keys in [
        ('conditions',base,('model','T','clock','pair','ms')),
        ('adjustment',extra,('model','ms','method'))]:
        result[name] = [dict(zip(keys,key),**stats(block)) for key,block in groups(src,*keys)]
    main = [r for r in base if r['ms']==100 and r['clock']=='nearest'
            and r['pair'] in ('1-3','short')]
    detail = []
    for r in sorted(main,key=lambda r:(r['pair'],r['model'],r['T'],r['cell'],r['soc'])):
        row = {k:r[k] for k in ('model','T','cell','soc','pair','status')}
        keys = ('amp_low','amp_high','gap_low','gap_high','rest_low','rest_high','max_step','dip_low','dip_high')
        row.update({k:r.get(k,'') for k in keys})
        ok = r['status']=='ok'
        st = r.get('stats',{})
        row.update(change_mOhm=(r['dip_high']/r['amp_high']-r['dip_low']/r['amp_low']) if ok else '',
                   q=st.get('down_q',''),history_mV=st.get('down_penalty',''),
                   down_mV=st.get(('down',0,1000),''),up_mV=st.get(('up',0,1000),''),
                   stress_mV=st.get(('down',5,5000),''))
        detail.append(row)
    result['primary'] = detail
    shared = []
    for (model,),block in groups([r for r in detail if r['pair']=='1-3'],'model'):
        values = {(r['T'],r['cell'],r['soc']):r['down_mV'] for r in block if r['status']=='ok'}
        for warm in (20,25,30,35,45):
            pairs = [(v,values[warm,c,s]) for (T,c,s),v in values.items()
                     if T==10 and (warm,c,s) in values]
            for e in (1,5):
                shared.append(dict(model=model,warmer=warm,mV=e,n=len(pairs),
                              cold_only=sum(x>e>=y for x,y in pairs),warm_only=sum(y>e>=x for x,y in pairs),
                              both=sum(min(x,y)>e for x,y in pairs),neither=sum(max(x,y)<=e for x,y in pairs)))
    result['matched'] = shared
    return result


def verify(root,write=False):
    data = estimates(list(extract(root)))
    for name,rows in data.items():
        path = OUT/f'pulse_history_{name}.csv'
        text = csv_text(rows)
        if write:
            path.write_text(text)
        elif text!=path.read_text():
            raise ValueError('stale '+str(path))
        print(path.name,len(rows),'rows')
    return data


if __name__=='__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('source',type=Path)
    p.add_argument('--write',action='store_true')
    args = p.parse_args()
    verify(args.source,args.write)
