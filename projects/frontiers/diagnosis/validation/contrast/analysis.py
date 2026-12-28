"""Retrospective scorecards for calibrated and fresh references."""
import argparse
import csv
from collections import defaultdict
from math import fsum
from statistics import median,mean

from instrument import Landmark, estimate, terms, inner, centered
from extract_contrast import HERE, fmt
from comparison import truth


def read(name):
    with (HERE/(name+'.csv')).open() as f:
        return list(csv.DictReader(f))


def profiles():
    raw,coarse=defaultdict(dict),defaultdict(dict)
    for r in read('landmarks'):
        k=int(r['cell']),int(r['cycle'])
        v=float(r['level'])
        raw[k][v]=Landmark(*(float(r[s]) for s in Landmark._fields))
        if r['h10']:
            coarse[k][v]=Landmark(v,float(r['h10']),float(r['j10']),float(r['jump10']),0.)
    return raw,coarse


def scale(c):
    return 720 if c<53 or c>56 else 640


def group(c):
    return '811' if c<53 else '523'


def split(data):
    return {name:[r for r in data if test(r['cell'])]
        for name,test in [('811',lambda c:c<53),('523',lambda c:53<=c<=56),
                          ('523_no53',lambda c:54<=c<=56),('combined',lambda c:True)]}


def slope(x,y):
    z=centered(x)
    return inner(z,y)/inner(z,x)


def alternatives(a,b,ma,hi,lo,meter=False):
    """All options use the same reference and landmarks in this range."""
    x,y,j,d,p=terms(a,b,ma,hi,lo,meter)
    h=[v.h for v in y]
    v=[v.level for v in y]
    z=centered(j)
    def candidate(r):
        return inner(z,d)/inner(z,[t+r*m for t,m in zip(j,p)])
    def response(r):
        return (d[-1]-d[0])/(j[-1]-j[0]+r*(p[-1]-p[0]))
    # Control removing an unknown voltage displacement proportional to V.
    nuisance=centered(p)
    shift=inner(z,nuisance)/inner(nuisance,nuisance)
    filtered=[t-shift*u for t,u in zip(z,nuisance)]
    dr=[u.relax-w.relax for u,w in zip(y,x)]
    qspan=(x[-1].d-x[0].d) if meter else ma*(x[-1].h-x[0].h)
    short=qspan/(hi-lo)*mean(a/b for a,b in zip(dr,v))*3600/45
    return dict(pulse=candidate(median(a.jump for a in x)/(.0065625*ma)),
                test_R=candidate(median(a.jump for a in y)/(.0065625*ma)),
                clock=d[-1]/(3.7*h[-1]),integral=d[-1]/j[-1],
                segment=response(0),reg_segment=response(.04),
                slope=candidate(0),time=slope(h,d)/3.7,
                zero_intercept=inner(j,d)/inner(j,j),free_R=inner(filtered,d)/inner(filtered,j),
                R20=candidate(.02),R40=candidate(.04),R60=candidate(.06),R80=candidate(.08),
                short=short)


def error_score(y,out):
    pairs=[(v,t) for v,t in zip(out,y) if v is not None]
    e=[abs(max(0.,v)-t) for v,t in pairs]
    high=[abs(max(0.,v)-t) for v,t in pairs if t>=10.]
    low=[v for v,t in pairs if t<10.]
    target=[v for v,t in pairs if t>=10.]
    cutoff=max(low)
    return dict(n=len(pairs),missing=len(y)-len(pairs),high=len(high),
                MAE_all=mean(e),MAE_strong=mean(high),worst=max(high),
                second_worst=sorted(high)[-2],signed_worst=max(abs(v-t) for v,t in pairs),
                FP=sum(v>=10 for v in low),FN=sum(v<10 for v in target),
                FP7=sum(v>=7.5 for v in low),FN7=sum(v<7.5 for v in target),
                zero_FP_min_miss=sum(v<=cutoff for v in target),max_weak=cutoff,
                min_strong=min(target),second_min=sorted(target)[1])


def main_predictions(raw,coarse):
    old={(int(r['cell']),int(r['cycle'])):r for r in read('../intervention/readout')
         if r['first_test']=='2'}
    out=[]
    for c,n in sorted(raw):
        if n==1:
            continue
        ma=scale(c)
        row=raw[c,n]
        r=old[c,n]
        values=dict(cell=c,cycle=n,target=truth(n),first_clock35=float(r['voltage']),
                    first_meter35=float(r['aligned']),full=float(r['end']),
                    first_ready_s=row[3.5].ready,pulse_ready_s=row[3.6].ready,
                    earlier_s=row[3.5].ready-row[3.6].ready)
        for tag,k in [('first',1),('adjacent',n-1)]:
            a=raw[c,k]
            metrics=alternatives(a,row,ma,4.,3.6)
            main=estimate(a,row,ma)
            assert abs(metrics['pulse']-main['raw_mS'])<1e-8
            for key in metrics:
                values[tag+'_'+key]=metrics[key]
            for key in ['ohm','offset_mAh','radius_mAh','gain_mS_per_mAh']:
                values[tag+'_'+key]=main[key]
            alt=estimate(coarse[c,k],coarse[c,n],ma)
            values[tag+'_10mV']=None if not alt else alt['raw_mS']
            more=alternatives(a,row,ma,4.,3.5)
            for key in ('pulse','clock','integral','segment','slope'):
                values[tag+'_'+key+'35']=more[key]
            for level in (3.6,3.5):
                control=alternatives(a,row,ma,4.,level,True)
                for key in ('pulse','integral','segment','slope'):
                    values[tag+'_meter_'+key+str(int(10*level))]=control[key]
            values[tag+'_oldspan']=alternatives(a,row,ma,3.9,3.5)['segment']
        out.append(values)
    return out


def score(data):
    out=[]
    for label,rows in split(data).items():
        for k in rows[0]:
            if (k in {'cell','cycle','target','earlier_s'} or
               k.endswith(('ohm','offset_mAh','radius_mAh','gain_mS_per_mAh','ready_s'))):
                continue
            m=error_score([r['target'] for r in rows],[r[k] for r in rows])
            out.append(dict(group=label,method=k,**m))
    return out


def sensitivity(raw):
    for hi in (4.05,4.,3.95,3.9,3.85):
        for lo in (3.70,3.60,3.55,3.50,3.45):
            for ctype in ('811','523'):
                keys=[(c,n) for c,n in sorted(raw) if n>1 and group(c)==ctype]
                for mode,meter in [('first',False),('first',True),
                                   ('adjacent',False),('adjacent',True)]:
                    records=[alternatives(raw[c,1 if mode=='first' else n-1],raw[c,n],
                                          scale(c),hi,lo,meter) for c,n in keys]
                    for method in ('pulse','slope','free_R','segment','R40','reg_segment'):
                        m=error_score([truth(n) for c,n in keys],[r[method] for r in records])
                        yield dict(group=ctype,hi=hi,lo=lo,mode=mode,meter=int(meter),
                                   method=method,**m)


def episodes(data):
    """Signed changes and per-cell summary, using only adjacent pairs."""
    for c in sorted({r['cell'] for r in data}):
        rows=[r for r in data if r['cell']==c]
        for key in ('first_clock35','adjacent_clock35','adjacent_clock','adjacent_segment',
                    'adjacent_slope','adjacent_pulse','adjacent_pulse35','adjacent_meter_pulse36'):
            signed=[v[key]-v['target'] for v in rows if v['cycle']%2==0]
            y=[v['target'] for v in rows]
            m=error_score(y,[v[key] for v in rows])
            yield dict(cell=c,method=key,assigned_MAE=mean(map(abs,signed)),
                       assigned_bias=mean(signed),**m)


def life(raw):
    """Common reduced 3-level sensor, directly observed at fixed assignments."""
    observations=defaultdict(dict)
    for r in read('../challenge/life'):
        if r['H3']:
            observations[int(r['cell'])][int(r['cycle'])]=[
                tuple(float(r[k+str(i)]) for k in 'HJD') for i in (1,2,3)]
    for (c,n),m in raw.items():
        observations[c][n]=[(m[v].h,m[v].j,m[v].d) for v in (3.9,3.6,3.5)]
    for c,cases in sorted(observations.items()):
        for ref in ('first','previous'):
            values=[]
            for n,b in sorted(cases.items()):
                k=1 if ref=='first' else n-1
                if n==1 or k not in cases:
                    continue
                a=cases[k]
                h,j,d=zip(*b)
                diff=[scale(c)*(r[0]-t) for r,t in zip(a,h)]
                dd=[r[2]-t for r,t in zip(a,d)]
                def segment(z):
                    return (z[-1]-z[0])/(j[-1]-j[0])
                values.append(dict(cycle=n,target=truth(n) if c<58 else 0.,
                    clock=diff[2]/h[2]/3.7,segment=segment(diff),slope=slope(j,diff),
                    meter=segment(dd),early=(diff[1]-diff[0])/(j[1]-j[0])))
            for key in ('clock','segment','slope','meter','early'):
                low=[r[key] for r in values if r['target']<10]
                high=[r[key] for r in values if r['target']>=10]
                yield dict(group=group(c) if c<58 else 'fixed',cell=c,ref=ref,method=key,
                           n=len(values),high=len(high),max_weak=max(low),
                           FP7=sum(w>=7.5 for w in low),FN7=sum(w<7.5 for w in high),
                           FP=sum(w>=10 for w in low),FN=sum(w<10 for w in high),
                           at_max=max([r for r in values if r['target']<10],
                                       key=lambda r:r[key])['cycle'])


def generate():
    raw,coarse=profiles()
    data=main_predictions(raw,coarse)
    return dict(episode=fmt(data),scores=fmt(score(data)),cells=fmt(list(episodes(data))),
                scope=fmt(list(sensitivity(raw))),drift=fmt(list(life(raw))))


def run(files,write):
    for name,text in files.items():
        dest=HERE/(name+'.csv')
        if write:
            dest.write_text(text)
        elif text!=dest.read_text():
            raise ValueError('mismatch '+name)


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--write',action='store_true')
    run(generate(),p.parse_args().write)
