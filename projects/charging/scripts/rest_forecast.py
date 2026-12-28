"""C97–98. Check predictions at observed voltages during continuing rest."""
import argparse
from collections import Counter
from functools import lru_cache
from math import sqrt
from pathlib import Path
from statistics import mean
import numpy as np

from impedance_pulses import csv_text,groups,OUT
from rest_design import design,fixed,correction
from rest_certificate import C,D,X,Y
from rest_records import lfp,sodium

EPS = (.05,.1,.5,1.,2.5)
METHODS = ('hold','slope','sqrt','ols','old','noisy')


def forecast(t,v,L,T,eps):
    """Prediction made at the last supplied sample. Clocks in ms, voltage in mV."""
    nominal = design(L/1000,T/1000,2*eps/1000)[0]
    def prior(lag):
        j = int(np.argmin(abs(t[1:-1]-(t[-1]-1000*lag))))+1
        return (int(t[-1])-int(t[j]))/1000,float(v[-1]-v[j])
    actual = int(t[-1])/1000
    s,d = prior(nominal)
    c,risk = fixed(actual,T/1000,s,2*eps/1000)
    old,previous = prior(.25)
    w = balanced_old(actual,T/1000,old)
    mask = t>=t[-1]-1000
    x,y = t[mask].astype(float)-t[-1],v[mask]-v[-1]
    z = x-x.mean()
    line = y.mean()+(T-x.mean())*(z@y)/(z@z)
    root = (sqrt(actual+T/1000)-sqrt(actual))/(sqrt(actual)-sqrt(actual-s))
    return dict(hold=0.,slope=T/1000/s*d,sqrt=root*d,ols=float(line),
                old=w*previous,noisy=c*d),s,c,eps+1000*risk


@lru_cache(maxsize=50000)
def balanced_old(L,T,s):
    return correction(L,T,s)[0]


def select(row,L,T):
    if 'skip' in row:
        return row['skip']
    t,i = row['t'],row['i']
    anchor = int(np.argmin(abs(t-L)))
    end = int(np.argmin(abs(t-(t[anchor]+T))))
    if (anchor<2 or end<=anchor or abs(t[anchor]-L)>65 or
            abs(t[end]-t[anchor]-T)>65):
        return 'time'
    gaps = np.diff(t[:end+1])
    if min(gaps)<=0 or max(gaps)>200:
        return 'clock'
    return anchor,end,float(max(abs(i[:end+1])))


def evaluate(rows):
    for L in (1000,2000,4000,8000):
        for T in (100,1000,5000):
            for row in rows:
                base = {k:row[k] for k in ('source','cell','file','clean','load','direction')}
                base.update(L=L,T=T)
                chosen = select(row,L,T)
                if isinstance(chosen,str):
                    yield dict(**base,status=chosen)
                    continue
                a,b,amps = chosen
                t,v = row['t'],row['v']
                delta = float(v[b]-v[a])
                for eps in (EPS if (L,T)==(4000,1000) else (.5,)):
                    pred,s,c,risk = forecast(t[:a+1],v[:a+1],L,T,eps)
                    errors = {k:abs(y-delta) for k,y in pred.items()}
                    yield dict(**base,status='ok' if amps<=.03 else 'current',
                               eps=eps,delta=delta,dt=int(t[b]-t[a])-T,lag=s,weight=c,
                               limit=risk,**errors)


def primary(row):
    """Hold fixed the primary anchor, returning only past inputs and a separate target."""
    timing = select(row,4000,1000)
    if isinstance(timing,str):
        return None
    a,b,amps = timing
    if amps>.03:
        return None
    t,v = row['t'][:a+1],row['v'][:a+1]
    def diff(ms):
        j = int(np.argmin(abs(t[:-1]-(int(t[-1])-ms))))
        return float(v[-1]-v[j])
    triple = float(C)*diff(1000*float(X))-float(D)*diff(1000*float(Y))
    return np.array([diff(ms) for ms in range(100,2001,100)]),triple,float(row['v'][b]-v[-1])


def fit(training):
    """Optimal nonnegative weighted MAE scale per candidate, then choose a lag."""
    x = np.stack([r['x'] for r in training])
    y = np.array([r['y'] for r in training])
    files = Counter((r['cell'],r['file']) for r in training)
    counts = Counter(c for c,_ in files)
    w = np.array([1/(counts[r['cell']]*files[r['cell'],r['file']]) for r in training])
    w /= w.sum()
    choices = []
    for j,col in enumerate(x.T):
        use = col!=0
        if use.any():
            ratios = y[use]/col[use]
            weights = abs(col[use])*w[use]
            order = np.argsort(ratios)
            k = np.searchsorted(np.cumsum(weights[order]),.5*weights.sum())
            c = max(0.,float(ratios[order[k]]))
        else:
            c = 0.
        choices.append((float(w@abs(col*c-y)),j,c))
    return min(choices)


def transfer(rows):
    pairs = []
    for row in rows:
        if row['direction']!='discharge':
            continue
        p = primary(row)
        if p is None:
            continue
        x,triple,y = p
        pairs.append(dict(source=row['source'],cell=row['cell'],file=row['file'],
                          load=row['load'],x=x,triple=triple,y=y))
    scores = []
    for (source,cell),test in groups(pairs,'source','cell'):
        train = [r for r in pairs if r['source']=='A123' and r['cell']!=cell]
        avg,j,c = fit(train)
        for r in test:
            scores.append(dict(source=source,cell=cell,file=r['file'],load=r['load'],
                           ntrain=len(train),lag=(j+1)*100,coef=c,train=avg,
                           fitted=abs(c*r['x'][j]-r['y']),triple=abs(r['triple']-r['y'])))
    return scores


def summary(block,methods=METHODS):
    """Equal weights for cells, files per cell and valid pauses per file."""
    cells = groups(block,'cell')
    subsets = [[g for k,g in groups(c,'file')] for _,c in cells]
    def avg(key):
        return mean(mean(mean(r[key] for r in f) for f in files) for files in subsets)
    out = dict(cells=len(cells),files=sum(map(len,subsets)),n=len(block))
    out.update((m,avg(m)) for m in methods)
    if 'noisy' in methods:
        for m in ('hold','slope','sqrt','ols','old'):
            out['beats_'+m] = sum(r['noisy']<r[m] for r in block)
        out['max_clock_ms'] = max(abs(r['dt']) for r in block)
        out['mean_lag_s'] = avg('lag')
        out['mean_weight'] = avg('weight')
    return out


def design_table():
    for L in (1,2,4,8):
        for T in (.1,1,5):
            for eps in EPS:
                s,c,r,b = design(L,T,2*eps/1000)
                yield dict(rest_s=L,ahead_s=T,eps_mV=eps,lag_s=s,weight=c,
                           ideal_error_mV=eps+1000*r,history_cutoff_s=b)


def tables(data):
    scores = list(evaluate(data))
    valid = [r for r in scores if r['status']=='ok']
    primary = [r for r in valid if r['eps']==.5 and r['L']==4000 and r['T']==1000]
    result = {}
    for name,batch,keys in [
        ('times',[r for r in valid if r['eps']==.5],('source','direction','L','T')),
        ('noise',[r for r in valid if r['L']==4000 and r['T']==1000],('source','direction','cell','eps')),
        ('pulses',primary,('source','direction','load')),
        ('files',primary,('source','direction','cell','file'))]:
        result[name] = [dict(zip(keys,k),**summary(g)) for k,g in groups(batch,*keys)]
    counts = []
    keys = ('source','direction','cell','L','T')
    main = [r for r in scores if r.get('eps',.5)==.5]
    for k,g in groups(main,*keys):
        counts.append(dict(zip(keys,k),candidate=len(g),
                      **{s:sum(r['status']==s for r in g) for s in ('ok','protocol','time','clock','current')}))
    result['coverage'] = counts
    result['sensitivity'] = []
    for source,direction,name,subset in [
        ('A123','discharge','complete',[r for r in primary if r['clean']]),
        ('HAKADI','discharge','idle',main),('HAKADI','charge','idle',main)]:
        block = [r for r in subset if r['source']==source and r['direction']==direction and
                 r['status'] in ('ok','current') and (r['L'],r['T'])==(4000,1000)]
        result['sensitivity'].append(dict(source=source,direction=direction,screen=name,**summary(block)))
    extra = transfer(data)
    result['transfer'] = []
    for (source,cell),block in groups(extra,'source','cell'):
        r = block[0]
        result['transfer'].append(dict(source=source,cell=cell,ntrain=r['ntrain'],lag=r['lag'],
                  coef=r['coef'],train=r['train'],**summary(block,('fitted','triple'))))
    return result


def verify(data,write=False):
    for name,rows in data.items():
        path = OUT/f'rest_forecast_{name}.csv'
        expected = csv_text(rows)
        if write:
            path.write_text(expected)
        elif expected!=path.read_text():
            raise ValueError('stale '+str(path))
        print(path.name,len(rows),'rows')


def replay(a123,monikes,write=False):
    data = tables(list(sodium(monikes))+list(lfp(a123)))
    verify(data,write)
    return data


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--a123',type=Path)
    parser.add_argument('--monikes',type=Path)
    parser.add_argument('--write',action='store_true')
    args = parser.parse_args()
    if bool(args.a123)!=bool(args.monikes):
        parser.error('supply both archives or neither')
    verify({'design':list(design_table())},args.write)
    if args.a123:
        replay(args.a123,args.monikes,args.write)
