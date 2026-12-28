"""C82–84. Pair small-signal GEIS and finite pulses from Rehm et al."""
from pathlib import Path
import argparse
import csv
from collections import defaultdict
from statistics import median
from io import StringIO
import numpy as np
from rehm_impedance import spectra, records, OUT, FILES
from impedance_step import design, estimate, TIMES


def suffix_floor(local,mag,j,tau):
    """Minimum backward average for piecewise lower current between samples."""
    start = max(0.,local[j]-tau)
    k = int(np.searchsorted(local[:j+1],start,side='right'))-1
    nodes = np.array(local[k:j+1],dtype=float,copy=True)
    nodes[0] = start
    y = np.minimum(mag[k:j],mag[k+1:j+1])
    d = np.diff(nodes)[::-1]
    if len(y)==0 or min(d)<=0:
        raise ValueError('need strictly increasing sampling times')
    return min(float(mag[j]),float(min(np.cumsum(y[::-1]*d)/np.cumsum(d))))


def pulses(time,voltage,current,discharge):
    """Reduced voltage and current data in mΩ. Preserve polarity and repeats."""
    t = (time-time[0])*3600000
    indices = np.flatnonzero(abs(current)>.05)
    runs = []
    for g in np.split(indices,np.flatnonzero(np.diff(indices)>1)+1):
        if len(g)<5:
            continue
        a,b = int(g[0]),int(g[-1])
        d = t[b]-t[a]
        amp = float(np.median(current[g]))
        if 120<=d<=180 and .06<abs(amp)<.4:
            key = 'small' if amp<0 else 'charge'
        elif 180<d<=12000 and amp<-.45:
            key = 'large'
        else:
            continue
        if a<5 or np.max(abs(current[a-5:a]))>.03 or t[a]-t[a-5]>275:
            continue
        runs.append((key,a,b,amp))
    norm = [-i for key,a,b,i in runs if key=='small']
    out = defaultdict(list)
    for key,a,b,amp in runs:
        if key=='large':
            if not norm or not 8.5<=-amp/median(norm)<=11.5:
                continue
        v0 = median(voltage[a-5:a])
        i0 = median(current[a-5:a])
        gap = t[a]-t[a-1]
        if gap<=0 or np.min(np.diff(t[a:b+1]))<0:
            raise ValueError('nonincreasing pulse clock')
        local = t[a:b+1]-t[a]
        offset = float(discharge[a])*3600000/abs(amp)
        valid = (key=='large' and abs(discharge[a-1])<=1e-9
                 and 0<=offset<=gap+.05)
        # Nominal results do not depend on whether a counter is usable.
        for ms in TIMES if key=='large' else TIMES[:2]:
            def read(target,last=False,details=False):
                j = np.searchsorted(local,target)
                if j>0 and (j==len(local) or target-local[j-1]<local[j]-target):
                    j -= 1
                if j<2 or j+2>=len(local) or abs(local[j]-target)>max(.51,.01*ms):
                    return None
                w = slice(a+j-2,a+j+3)
                change = median(current[w])-(current[a-1] if last else i0)
                if abs(change/amp-1)>.03:
                    return None
                if details:
                    # Envelope for the exploratory comparison of nonideal steps.
                    mag = i0-current[a:a+j+3]
                    lower = {}
                    for delay in (0,2,5,10):
                        start = max(0,np.searchsorted(local,delay,side='right')-1)
                        lower[delay] = float(min(mag[start:]))
                    if key=='large':
                        tau = local[j-2]
                        lower['suffix'] = min(suffix_floor(local,mag,g,tau)
                                              for g in range(j-2,j+3))
                    return dict(norm=-change,lo=lower,hi=float(max(mag)),indices=(a,b),
                                earliest=local[j-2],latest=local[j+2]+gap)
                return 1000*(median(voltage[w])-(voltage[a-1] if last else v0))/change
            z = read(ms)
            if z is None:
                continue
            out[key,ms].append(dict(z=z,amp=amp,gap=gap,last=read(ms,True),
                                    shape=read(ms,details=True) if ms==100 and amp<0 else None,
                                    early=read(ms-.4),late=read(ms+.4),
                                    midpoint=read(ms-gap/2),
                                    offset=offset if valid else None,
                                    counter=read(ms-offset) if valid else None))
    return out


def summarize_pulses(samples):
    def med(k):
        v = [p[k] for p in samples if p[k] is not None]
        return float(median(v)) if v else None
    z = [p['z'] for p in samples]
    representative = min(samples,key=lambda p:abs(p['z']-median(z)))
    return dict(n=len(z),shape=representative['shape'],sample_z=representative['z'],
                **{k:med(k) for k in samples[0] if k!='shape'},
                first=z[0],end=z[-1],spread=float(np.ptp(np.percentile(z,[10,90]))))


def nearest(f,x,target):
    return float(x[np.argmin(np.abs(np.log(f/target)))])


def inputs(root,models=tuple(FILES)):
    curves = {}
    weights = {}
    for m,c,T,s,f,x,y in spectra(root,models):
        k = m,c,T,s
        if k in curves:
            raise ValueError('repeated condition')
        curves[k] = f,1000*x,1000*y
    rows = []
    seen = set()
    for m,c,T,s,time,v,i,q in records(root,models,'timeseries_raw',counter=True):
        k = m,c,T,s
        if k in seen:
            raise ValueError('repeated time series')
        seen.add(k)
        if k not in curves:
            continue
        f,x,y = curves[k]
        for (kind,ms),samples in pulses(time,v,i,q).items():
            data = summarize_pulses(samples)
            pred,d,hz = estimate(f,x,y,ms)
            a,b,delta,leaves = design(hz,ms)
            weights[ms,hz] = (a,b,delta,leaves)
            rows.append(dict(model=m,cell=c,T=T,soc=s,kind=kind,ms=ms,
                        **data,six=pred,delta=d,
                        angular=nearest(f,x,1000/(2*np.pi*ms)),
                        inverse=nearest(f,x,1000/ms),khz=nearest(f,x,1000),
                        f=f,x=x))
    return rows,curves,seen,weights


def average(v):
    return sum(v)/len(v)


def groups(rows,*keys):
    result = defaultdict(list)
    for r in rows:
        result[tuple(r[n] for n in keys)].append(r)
    return sorted(result.items())


def error(row,name='six'):
    return abs(row[name]-row['z'])


def scores(rows):
    out = []
    for (model,kind,ms),rr in groups(rows,'model','kind','ms'):
        train = min(r['cell'] for r in rr)
        ref = [r for r in rr if r['cell']==train]
        best = min(ref[0]['f'],key=lambda f:sum(abs(nearest(r['f'],r['x'],f)-r['z']) for r in ref))
        for (cell,),block in groups(rr,'cell'):
            n = len(block)
            mae = {name:average([error(r,name) for r in block])
                   for name in ('six','angular','inverse','khz')}
            trained = average([abs(nearest(r['f'],r['x'],best)-r['z']) for r in block])
            out.append(dict(model=model,cell=cell,kind=kind,ms=ms,n=n,
                       repeats=sum(r['n'] for r in block),
                       avg_mOhm=average([r['z'] for r in block]),**mae,
                       six_bias=average([r['six']-r['z'] for r in block]),
                       six_pct=average([100*error(r)/abs(r['z']) for r in block]),
                       over=sum(r['six']>r['z'] for r in block),
                       reference=train,trained_Hz=best,trained_mae=trained,
                       held=int(cell!=train)))
    return out


def aggregated(detail):
    out = []
    for model in (*FILES,'all'):
        data = [r for r in detail if r['model']==model or model=='all']
        for (kind,ms),rr in groups(data,'kind','ms'):
            for split in ('all','held'):
                g = [r for r in rr if split=='all' or r['held']]
                if not g:
                    continue
                vals = {k:average([r[k] for r in g])
                        for k in ('six','angular','inverse','khz','six_bias','six_pct')}
                out.append(dict(model=model,kind=kind,ms=ms,split=split,cells=len(g),
                           n=sum(r['n'] for r in g),repeats=sum(r['repeats'] for r in g),
                           **vals,over=sum(r['over'] for r in g),
                           trained=average([r['trained_mae'] for r in g]) if split=='held' else '',
                           gain_pct=100*(1-vals['six']/vals['angular'])))
    return out


def sensitivity(rows):
    out = []
    for (model,kind,ms),g in groups(rows,'model','kind','ms'):
        for name in ('z','last','early','late','first','end'):
            data = [r for r in g if r[name] is not None]
            if not data:
                continue
            v = np.array([r[name] for r in data])
            diff = np.array([r['six'] for r in data])-v
            margin = abs(diff)-np.array([r['delta']+1.e-14 for r in data])*abs(v)
            per_channel = margin/np.array([3.5+r['delta']+1.e-14 for r in data])
            out.append(dict(model=model,kind=kind,ms=ms,variant=name,n=len(data),
                       six_mae=np.mean(abs(diff)),bias=np.mean(diff),over=int(sum(diff>0)),
                       median_change=np.median(abs(v-[r['z'] for r in data])),
                       exceeds_ideal=int(sum(margin>0)),exceeds_01=int(sum(per_channel>.1)),
                       exceeds_05=int(sum(per_channel>.5)),exceeds_1=int(sum(per_channel>1))))
    return out


def clock(rows):
    out = []
    long = [r for r in rows if r['kind']=='large' and r['ms'] in TIMES[:2]]
    for (model,ms),rr in groups(long,'model','ms'):
        for side in ('short','long'):
            block = [r for r in rr if (r['gap']<=1)==(side=='short')]
            if not block:
                continue
            for test in ('counter','all_clocks'):
                g = [r for r in block if r['counter'] is not None and
                     (test=='counter' or r['midpoint'] is not None)]
                row = dict(model=model,ms=ms,gap=side,test=test,nominal=len(block),
                           offsets=sum(r['offset'] is not None for r in block),n=len(g))
                for key in ('z','midpoint','counter'):
                    row[key] = (average([abs(r['six']-r[key]) for r in g])
                                if g and (key!='midpoint' or test=='all_clocks') else '')
                row['improved'] = sum(abs(r['six']-r['counter'])<error(r) for r in g)
                row['median_offset_ms'] = median([r['offset'] for r in g]) if g else ''
                out.append(row)
    return out


def paired(rows):
    def key(r):
        return r['model'],r['cell'],r['T'],r['soc'],r['ms']
    small = {key(r):r for r in rows if r['kind']=='small'}
    long = [r for r in rows if r['kind']=='large' and key(r) in small]
    out = []
    for cut in ('all','short'):
        for variant in ('z','counter'):
            for group in ('all','T','soc'):
                for (m,ms,*v),block in groups(long,'model','ms',*([group] if group!='all' else [])):
                    g = [r for r in block if r[variant] is not None and
                         (cut=='all' or r['gap']<=1)]
                    if not g:
                        continue
                    delta = np.array([r[variant]-small[key(r)]['z'] for r in g])
                    width = np.array([small[key(r)]['spread'] for r in g])
                    out.append(dict(model=m,ms=ms,gap=cut,timing=variant,subgroup=group,
                        level=v[0] if v else '',n=len(g),median_delta=np.median(delta),
                        median_repeat_width=np.median(width),below=int(sum(delta<0)),
                        below_by_width=int(sum(delta < -width)),above_by_width=int(sum(delta>width)),
                        small_mae=average([error(small[key(r)]) for r in g]),
                        large_mae=average([abs(r['six']-r[variant]) for r in g])))
    return out


def coverage(rows,curves,seen):
    out = []
    for model in FILES:
        for T in sorted({k[2] for k in set(curves)|seen if k[0]==model}):
            g = [r for r in rows if r['model']==model and r['T']==T]
            total = lambda keys:sum(k[0]==model and k[2]==T for k in keys)
            counts = {kind+'_'+str(ms):sum(r['kind']==kind and r['ms']==ms for r in g)
                      for kind in ('small','charge','large') for ms in
                      (TIMES if kind=='large' else TIMES[:2])}
            out.append(dict(model=model,T=T,possible=33,spectra=total(curves),
                       timeseries=total(seen),paired=total(set(curves)&set(seen)),**counts))
    return out


def calculations(rows,curves,seen,weights):
    main = [r for r in rows if r['T']>0]
    extra = [r for r in rows if r['T']<=0]
    detail = scores(main)
    rules = []
    for (ms,hz),(a,b,d,leaves) in sorted(weights.items()):
        rules.append(dict(ms=ms,hz=' '.join(map(str,hz)),
                     real=' '.join(map(str,a)),negative_imag=' '.join(map(str,b)),
                     sum_abs=float(sum(map(abs,a+b))),fraction_bound=float(d),
                     proof_leaves=' '.join(map(str,leaves))))
    return dict(coverage=coverage(rows,curves,seen),rules=rules,
                cells=detail,errors=aggregated(detail),extra=scores(extra),
                sensitivity=sensitivity(main),clock=clock(main),matched=paired(main))


def csv_text(rows):
    buf = StringIO()
    w = csv.DictWriter(buf,fieldnames=list(rows[0]),lineterminator='\n')
    w.writeheader()
    for row in rows:
        w.writerow({k:f'{v:.8f}' if isinstance(v,(float,np.floating)) else v
                    for k,v in row.items()})
    return buf.getvalue()


def verify(results,write=False):
    for name,rows in results.items():
        path = OUT/('impedance_pulses_'+name+'.csv')
        expected = csv_text(rows)
        if write:
            path.write_text(expected)
        elif expected!=path.read_text():
            raise ValueError('stale '+str(path))
        print(path.name,len(rows),'rows')


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source',type=Path)
    parser.add_argument('--write',action='store_true')
    args = parser.parse_args()
    verify(calculations(*inputs(args.source)),args.write)
