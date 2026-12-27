"""Apply the A04 models without fitting to the calendar or efficiency results."""
import csv
from collections import Counter
import numpy as np
from audit import ROOT,save
from benchmark import by_cell,ridge
from transfer import voltages

CHAMBERS = ('10','20','25','30','35','45')


def features(rows):
    v=voltages(rows)
    drop=np.array([float(r['V10s']) for r in rows])-v[:,0]
    slope=v[:,4]-v[:,14]
    if not np.all(np.isfinite(slope)) or np.any(slope<=0):
        raise ValueError('nonpositive slope magnitude, withhold secant fit')
    return dict(trace=v,terminal=v[:,[-1]],transient=np.column_stack([v[:,-1],drop]),
                secant=(.625*(10/60)/slope)[:,None])


def predictions(training,test):
    x,z=features(training),features(test)
    y=np.array([float(r['mAh']) for r in training])
    if {r['cell'] for r in training}&{r['cell'] for r in test}:
        raise ValueError('serial leakage')
    fits={key:ridge(mat,y,z[key]) for key,mat in x.items()}
    fits['median']=np.full(len(test),np.median(y))
    fits['nominal']=np.full(len(test),1250.)
    return [dict(group=r['group'],cell=r['cell'],record=r['record'],position=r['position'],
                 storage=r['storage'],history=r['history'],chamber=r['chamber'],
                 actual=float(r['mAh']),**{k:p[i] for k,p in fits.items()})
            for i,r in enumerate(test)]


def groups(rows):
    for name in ('development','calendar'):
        yield name,[r for r in rows if r['group']==name]
    for k in ('history','storage'):
        for value in sorted({r[k] for r in rows if r[k]}):
            yield k+'_'+value,[r for r in rows if r[k]==value]
    for t in CHAMBERS:
        yield 'chamber_'+t,[r for r in rows if r['chamber']==t]


def metrics(rows):
    for key,subset in groups(rows):
        ids=np.array([r['cell'] for r in subset])
        count=Counter(ids)
        if key=='calendar':
            assert len(count)>=30 and max(count.values())==1
        if key.startswith('chamber'):
            assert len(count)==4 and set(count.values())=={2}
        for name in ('trace','terminal','transient','secant','median','nominal'):
            e=np.array([r[name]-r['actual'] for r in subset])
            yield dict(cohort=key,model=name,records=len(subset),cells=len(count),
                       mae=by_cell(abs(e),ids).mean(),bias=by_cell(e,ids).mean(),
                       max_abs=max(abs(e)),under=int(sum(e<0)))


def gate(stats):
    scores={(r['cohort'],r['model']):r['mae'] for r in stats}
    c=scores['calendar','transient']
    checks=[dict(group='calendar',absolute=c<62.5,vs_trace=c<=.9*scores['calendar','trace'],
                 vs_median=c<=.8*scores['calendar','median'])]
    for t in CHAMBERS:
        name='chamber_'+t
        score=scores[name,'transient']
        checks.append(dict(group=name,absolute=score<62.5,vs_trace=score<=scores[name,'trace']+5,
                           vs_median='NA'))
    return checks


def main():
    with (ROOT/'transient_inputs.csv').open() as f:
        data=list(csv.DictReader(f))
    train=[r for r in data if r['group']=='development']
    assert len(train)==130
    results=predictions(train,[r for r in data if r['group']!='development'])
    for fold in ('0','1','2'):
        results.extend(predictions([r for r in train if r['fold']!=fold],
                                   [r for r in train if r['fold']==fold]))
    stats=list(metrics(results))
    for name,table in [('predictions',results),('summary',stats),('gate',gate(stats))]:
        save('transient_'+name+'.csv',
             [{k:round(float(v),7) if isinstance(v,(float,np.floating)) else v
               for k,v in row.items()} for row in table])


if __name__=='__main__':
    main()
