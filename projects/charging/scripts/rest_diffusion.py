"""C99–100. Finite pulse versus alternative timing laws."""
import argparse
from math import log, sqrt
from pathlib import Path

import numpy as np

from impedance_pulses import groups
from pulse_history import long_runs
from rehm_impedance import records
from rest_forecast import select,summary,verify
from rest_records import lfp,sodium

TIMES = ((4000,1000),(2000,5000),(4000,5000),(8000,5000))
RULES = ('hold','slope','log_time','sqrt_time','inverse','nominal','ten','duration','offset')


def ratio(L,T,s,D):
    """Free response of a rectangular current applied to a half-space."""
    if not 0<s<L or min(T,D)<=0:
        raise ValueError('invalid times')
    def f(t):
        return D/(sqrt(t+D)+sqrt(t))
    return (f(L)-f(L+T))/(f(L-s)-f(L))


def weights(L,T,s,D,offset):
    return dict(hold=0.,slope=T/s,log_time=log((L+T)/L)/log(L/(L-s)),
        sqrt_time=(sqrt(L+T)-sqrt(L))/(sqrt(L)-sqrt(L-s)),
        inverse=(1/sqrt(L)-1/sqrt(L+T))/(1/sqrt(L-s)-1/sqrt(L)),
        nominal=ratio(round(L/1000)*1000,T,900,10000),ten=ratio(L,T,s,10000),
        duration=ratio(L,T,s,D),offset=ratio(L+offset,T,s,D))


def rehm(root):
    for model,cell,temp,soc,time,v,i in records(root,kind='timeseries_raw'):
        if temp<=0:
            continue
        t = (time-time[0])*3600
        for a,b in long_runs(t,-i):
            meta = dict(source=model,cell=cell,file=cell,T=temp,load='regular',offset=0)
            D = t[b]-t[a]
            if not 9.9<=D<=10.1:
                yield dict(**meta,skip='protocol')
                continue
            k = b+1
            while k<len(t) and abs(i[k])>.03:
                k += 1
            if k>=len(t) or t[k]-t[b]>.1:
                yield dict(**meta,skip='start')
                continue
            j = np.searchsorted(t,t[k]+14.)
            yield dict(**meta,t=1000*(t[k:j]-t[k]),v=1000*v[k:j],i=i[k:j],duration=1000*D)


def archive(rows):
    for r in rows:
        if r['direction']!='discharge':
            continue
        if 'skip' in r:
            continue
        ms = r['duration']
        load = ('short' if ms<9950 else 'regular') if r['source']=='A123' else (
            'long' if ms>=100000 else 'regular')
        yield dict(r,load=load,T=0)


def score(rows):
    for r in rows:
        tag = {k:r[k] for k in ('source','cell','file','T','load')}
        for L,T in TIMES:
            base = dict(**tag,rest=L,ahead=T)
            x = select(r,L,T)
            if isinstance(x,str):
                yield dict(**base,status=x)
                continue
            a,b,amps = x
            if amps>.03:
                yield dict(**base,status='current')
                continue
            t,v = r['t'],r['v']
            j = int(np.argmin(abs(t[:a]-(t[a]-900))))
            if j==0:
                raise ValueError('zero previous timestamp')
            w = weights(t[a],T,t[a]-t[j],r['duration'],r['offset'])
            if T==1000:
                w['fitted'] = .89743590
            errors = {name:float(k*(v[a]-v[j])-(v[b]-v[a])) for name,k in w.items()}
            yield dict(**base,status='ok',ms=r['duration'],**errors)


def measures(block):
    valid = [r for r in block if r['status']=='ok']
    out = dict(total=len(block))
    for status in ('start','protocol','time','clock','current'):
        out['lost_'+status] = sum(r['status']==status for r in block)
    if not valid:
        return dict(out,cells=0,files=0,n=0,**{name:'' for name in RULES+('fitted',)},
                    **{'bias_'+name:'' for name in RULES+('fitted',)},min_D_ms='',max_D_ms='')
    methods = RULES+('fitted',) if valid[0]['ahead']==1000 else RULES
    signed = summary(valid,methods)
    abs_rows = [dict(r,**{k:abs(r[k]) for k in methods}) for r in valid]
    out.update(summary(abs_rows,methods))
    for key in RULES+('fitted',):
        if key=='fitted' and key not in methods:
            out[key]=''
        out['bias_'+key] = signed.get(key,'')
    out['min_D_ms'] = min(r['ms'] for r in valid)
    out['max_D_ms'] = max(r['ms'] for r in valid)
    return out


def tables(external,commercial):
    output = {}
    for name,data,keys in [
        ('external',external,('source','load','rest','ahead')),
        ('commercial',commercial,('source','rest','ahead')),
        ('temperatures',commercial,('source','T','rest','ahead')),
        ('cells',external+commercial,('source','load','cell','rest','ahead'))]:
        output['diffusion_'+name] = [dict(zip(keys,key),**measures(block)) for key,block in groups(data,*keys)]
    return output


def replay(a123,monikes,source,write=False):
    external = list(score(archive(sodium(monikes,True))))+list(score(archive(lfp(a123,True))))
    data = tables(external,list(score(rehm(source))))
    verify(data,write)
    return data


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--a123',type=Path,required=True)
    parser.add_argument('--monikes',type=Path,required=True)
    parser.add_argument('--rehm',type=Path,required=True)
    parser.add_argument('--write',action='store_true')
    args = parser.parse_args()
    replay(args.a123,args.monikes,args.rehm,args.write)
