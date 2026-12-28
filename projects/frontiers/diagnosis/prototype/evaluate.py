"""F11. Offline reanalysis of derived paired changes and numerical controls."""
from pathlib import Path
from collections import defaultdict,Counter
from statistics import median
import argparse
import csv
import io
from prototype import WINDOW, estimate, inject, intersect, paired_slope, slope, bend

HERE = Path(__file__).resolve().parent
STATES = ('above','below','abstain','rise','conflict')
SCENARIOS = {
    'primary': (1,.1,.5), 'perfect_match': (1,.1,0), 'mismatch_1': (1,.1,1.),
    'mismatch_5': (1,.1,5.), 'error_005': (1,.05,.5), 'error_025': (1,.25,.5),
    'mismatch_08': (1,.1,.8), 'unrestricted': (1,.1,400.),
    'from_130': (2,.1,.5), 'from_190': (3,.1,.5), 'from_10': (0,.1,.5),
}


def parsed(r,prefix):
    t = list(map(int,r[prefix+'_ticks_us'].split()))
    v = list(map(int,r[prefix+'_drops_100nV'].split()))
    if (len(t)!=10 or len(v)!=10 or v[0]!=0 or
            any(abs(x-1000000*s)>200000 for x,s in zip(t,range(10,551,60)))):
        raise ValueError('source mismatch')
    return t,v


def sample(a,start=1):
    t,v=a
    return [x/1e6 for x in t[start:]],[-x/1e4 for x in v[start:]]


def subject(r):
    d,c = [parsed(r,k) for k in ('d','c')]
    ratings = {}
    for name,(start,e,m) in SCENARIOS.items():
        ratings[name] = estimate(sample(d,start),sample(c,start),e,m)
    dd,cc=sample(d),sample(c)
    bounds=ratings['primary']
    add=estimate(inject(dd,1.),inject(cc,1.))
    if max(abs(add.low-1-bounds.low),abs(add.high-1-bounds.high))>1.e-9:
        raise ArithmeticError('injection check')
    out={k:r[k] for k in ('cell','model','temp_C','soc','rank','count')}
    out.update(charge=slope(cc,1,-1),discharge=slope(dd,1,-1),
               pair=paired_slope(dd,cc,1,-1),low=bounds.low,high=bounds.high,
               state=bounds.state(),injected=add.state(),quiet_change=add.state()=='above' and bounds.state()=='below',
               admits_zero=bounds.contains(0),admits_target=bounds.contains(1),
               strict=max(float(r['d_peak_mA']),float(r['c_peak_mA']))<=2.,
               current_ratio=float(r['charge_mA'])/float(r['discharge_mA']))
    out['discharge_mA']=float(r['discharge_mA'])
    out['charge_mA']=float(r['charge_mA'])
    out['charge_first']=c[1][1]/1e4
    out['charge_second']=(c[1][2]-c[1][1])/1e4
    out['shape_floor_1s']=early_floor(c[1])
    out['prior_mass_floor']=max(0.,out['shape_floor_1s']-.1)/(62*.37/600)**2
    for arm,polarity,prefix in [(d,-1,'d'),(c,1,'c')]:
        n,m,w=bend(arm,polarity)
        out[prefix+'_shape']=n/m
        out[prefix+'_triple']=' '.join(str(10+60*i) for i in w) if w else ''
        n,m,w=bend(arm,polarity,True)
        out[prefix+'_initial']=n/m
    return out,ratings


def groups(rows,*keys):
    b=defaultdict(list)
    for row in rows:
        b[tuple(row[0][k] for k in keys)].append(row)
    return sorted(b.items())


def summarize(rows,scenario='primary',target=1.):
    cut=target/2
    block=[v[scenario] for _,v in rows]
    before=Counter(v.state(cut) for v in block)
    after=Counter(v.shift(target).state(cut) for v in block)
    return dict(n=len(rows),**{k:before[k] for k in STATES},
                **{'added_'+k:after[k] for k in STATES},
                admits_zero=sum(v.contains(0.) for v in block),
                admits_target=sum(v.contains(target) for v in block),
                below_to_above=sum(v.state(cut)=='below' and v.shift(target).state(cut)=='above' for v in block),
                admits_below_to_above=sum(v.contains(0.) and v.state(cut)=='below' and
                                          v.shift(target).state(cut)=='above' for v in block))


def report(rows):
    a=[s for s,_ in rows]
    res=summarize(rows)
    for method in ('charge','discharge','pair'):
        x=[s[method] for s in a]
        res[method+'_median']=median(x)
        res[method+'_above']=sum(v>.5 for v in x)
        res[method+'_reverse']=sum(v<-.5 for v in x)
        res[method+'_added_above']=sum(v+1>.5 for v in x)
    for k in ('c_shape','d_shape','c_initial','d_initial'):
        res[k+'_worst']=max(s[k] for s in a)
        for z in (.1,.5,1.):
            res[k+'_over_'+str(z)]=sum(s[k]>z for s in a)
    return res


def early_floor(drops):
    """Allow the first 3 elapsed times anywhere in [nominal-1, nominal+1] s."""
    a,b,c=drops[:3]
    return max(0,min((c-a)*p-60*(b-a) for p in [29,31]))/1200000


def triple_rows(rows):
    for (cell,temp,soc),g in groups(rows,'cell','temp_C','soc'):
        if len(g)!=3 or [a['rank'] for a,_ in g]!=['1','2','3']:
            continue
        if any(abs(a[k]/g[0][0][k]/i-1)>.02 for i,(a,_) in enumerate(g,1)
               for k in ['discharge_mA','charge_mA']):
            continue
        vals=[s['primary'] for _,s in g]
        v=intersect(vals)
        ok=all(x.low<=x.high and x.high>=0 for x in vals)
        yield dict(model=g[0][0]['model'],cell=cell,temp_C=temp,soc=soc,individually_possible=ok,
                   low=v.low,high=v.high,state=v.state(),
                   extra_conflict=ok and v.low>v.high,
                   paired_range=max(s['pair'] for s,_ in g)-min(s['pair'] for s,_ in g))


def tables():
    with (HERE/'paired.csv').open() as f:
        rows=[subject(r) for r in csv.DictReader(f) if r['status']=='ok']
    yield 'scores',[a for a,_ in rows]
    yield 'triples',list(triple_rows(rows))
    alerts=[a for a in rows if a[0]['pair']>.5]
    summary=[dict(group='all',key='all',**report(rows)),
             dict(group='selected',key='paired_above',**report(alerts))]
    for keys in [('model',),('model','temp_C'),('cell',),('soc',)]:
        for group,g in groups(rows,*keys):
            summary.append(dict(group='-'.join(keys),key='-'.join(group),**report(g)))
    yield 'summary',summary
    scenario=[]
    strict=[a for a in rows if a[0]['strict']]
    for name,g in [('all',rows),('strict',strict),('paired_above',alerts)]:
        for tag,(start,e,m) in SCENARIOS.items():
            scenario.append(dict(subset=name,case=tag,from_s=10+60*start,error=e,mismatch=m,
                                 target=1.,**summarize(g,tag)))
        scenario.append(dict(subset=name,case='1_mV_per_hour',from_s=70,error=.1,mismatch=.5,
                             target=WINDOW/3600,**summarize(g,target=WINDOW/3600)))
    yield 'controls',scenario


def render(rows):
    text=io.StringIO()
    w=csv.DictWriter(text,fieldnames=list(rows[0]),lineterminator='\n')
    w.writeheader()
    for r in rows:
        w.writerow({k:format(v,'.9f') if isinstance(v,float) else v for k,v in r.items()})
    return text.getvalue()


def replay(write=False):
    for name,rows in tables():
        path=HERE/(name+'.csv')
        expected=render(rows)
        if write:
            path.write_text(expected)
        elif expected!=path.read_text():
            raise ValueError('stale '+str(path))
        print(name,len(rows))


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--write',action='store_true')
    replay(p.parse_args().write)
