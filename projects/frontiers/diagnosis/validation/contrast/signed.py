"""Direction-neutral testing. All comparison legs recorded by Cui et al."""
import argparse
from statistics import mean,median

from instrument import segment
from analysis import profiles,run,fmt,scale,truth,split,read,group,slope
from collections import defaultdict


def change(a,b,m):
    h,k=a[3.5].h,b[3.5].h
    v={}
    for lo in (3.6,3.5):
        for meter,key in ((False,'voltage'),(True,'meter')):
            v[key+str(int(lo*10))]=segment(a,b,m,lo=lo,meter=meter,bidirectional=True)['raw_mS']
    for meter,key in ((False,'voltage'),(True,'meter')):
        v[key+'_390']=segment(a,b,m,hi=3.9,meter=meter,bidirectional=True)['raw_mS']
    sa,sb=h-a[4.].h,k-b[4.].h
    return dict(**v,segment_time=m*(sa-sb)/(3.75*min(sa,sb)),
                segment_time37=m*(sa-sb)/(3.7*min(sa,sb)),
                clock=(h-k)*m/(3.7*min(h,k)),
                clock_forward=(h-k)*m/(3.7*k),voltage_forward=segment(a,b,m)['raw_mS'])


def trials(raw,coarse):
    for c,n in sorted(raw):
        if n==1:
            continue
        for k in range(max(1,n-2),n):
            label=('rise' if n%2==0 else 'fall') if k==n-1 else (
                'both_on' if n%2==0 else 'off')
            yield dict(cell=c,cycle=n,previous=k,test=label,target=truth(n)-truth(k),
                       **change(raw[c,k],raw[c,n],scale(c)),
                       coarse=segment(coarse[c,k],coarse[c,n],scale(c),bidirectional=True)['raw_mS'])


def scores(records):
    for name,rows in split(records).items():
        if name=='523_no53':
            continue
        for test in ('rise','fall','both_on','off','adjacent'):
            cases=[r for r in rows if r['test']==test or
                   test=='adjacent' and r['test'] in ('rise','fall')]
            if not cases:
                continue
            for k in list(cases[0])[5:]:
                high=[r for r in cases if abs(r['target'])>=10-1e-8]
                low=[r for r in cases if abs(r['target'])<10-1e-8]
                def miss(t):
                    return sum(r[k]<t if r['target']>0 else r[k]>-t for r in high)
                def false(t):
                    return sum(abs(r[k])>=t for r in low)
                yield dict(group=name,test=test,method=k,n=len(cases),high=len(high),
                           mae=mean(abs(r[k]-r['target']) for r in cases),
                           mae_high=mean(abs(r[k]-r['target']) for r in high) if high else None,
                           bias=mean(r[k]-r['target'] for r in cases),
                           worst=max(abs(r[k]-r['target']) for r in cases),
                           FP=false(10.),FN=miss(10.),FP7=false(7.5),FN7=miss(7.5))


def calibrated(data):
    # Only adjacent changes. Same chemistry, other cells, both return directions.
    rows=[dict(cell=r['cell'],cycle=r['cycle'],previous=r['previous'],test=r['test'],
               target=r['target']) for r in data]
    for c in sorted({r['cell'] for r in data}):
        train=[r for r in data if r['cell']!=c and group(c)==group(r['cell'])]
        for key in ('clock','segment_time37','voltage35','voltage36','meter35'):
            x,y=zip(*[(r[key],r['target']) for r in train])
            b=slope(x,y)
            a=mean(y)-b*mean(x)
            centres={t:median(v for v,w in zip(x,y) if w==t) for t in sorted(set(y))}
            for r,out in zip(data,rows):
                if r['cell']!=c:
                    continue
                out['affine_'+key]=a+b*r[key]
                out['code_'+key]=min(centres,key=lambda v:abs(centres[v]-r[key]))
    return rows


def calibration(data):
    for r in scores(calibrated([r for r in data if r['test'] in ('rise','fall')])):
        if r['test'] in ('rise','fall','adjacent'):
            yield r


def fixed():
    obs=defaultdict(dict)
    for r in read('../challenge/life'):
        if r['H3']:
            obs[int(r['cell'])][int(r['cycle'])]={
                k:float(v) for k,v in r.items() if k in ('H1','H3','D1','D3','J1','J3')}
    for c,records in sorted(obs.items()):
        for tag in ('previous','first'):
            series=defaultdict(list)
            for n,b in sorted(records.items()):
                k=n-1 if tag=='previous' else 1
                if n==1 or k not in records:
                    continue
                a=records[k]
                def diff(u,key):
                    return u[key+'3']-u[key+'1']
                for key,m in (('H',720.),('D',1.)):
                    delta=m*(diff(a,key)-diff(b,key))
                    series[key].append(delta/diff(a if delta<0 else b,'J'))
                series['clock'].append(720*(a['H3']-b['H3'])/3.7/min(a['H3'],b['H3']))
            for method,x in series.items():
                yield dict(cell=c,ref=tag,method=method,n=len(x),minimum=min(x),maximum=max(x),
                           mae=mean(map(abs,x)),FP=sum(abs(v)>=10. for v in x),
                           FP7=sum(abs(v)>=7.5 for v in x))


def report():
    data=list(trials(*profiles()))
    return dict(changes=fmt(data),direction=fmt(list(scores(data))),
                fixed=fmt(list(fixed())),fitted=fmt(list(calibration(data))))


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--write',action='store_true')
    run(report(),p.parse_args().write)
