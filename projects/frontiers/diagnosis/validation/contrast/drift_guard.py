"""Check profile repeatability against fixed-assignment histories."""
import argparse
from statistics import mean

from analysis import read,profiles,group,scale,truth,run,fmt


def study():
    obs={}
    phase={}
    for source in ('life','training'):
        for r in read('../challenge/'+source):
            if not r['H3']:
                continue
            k=int(r['cell']),int(r['cycle'])
            if source=='life':
                obs[k]=[float(r[s+'3'])-float(r[s+'1']) for s in 'HDJ']
            phase[k]=max(abs((float(r['seen_s'+str(i)])-375+179)%358-179)
                         for i in (1,2,3))
    raw,_=profiles()
    for k,row in raw.items():
        obs[k]=[getattr(row[3.5],s)-getattr(row[3.9],s) for s in ('h','d','j')]
    for (c,n),(h,d,j) in sorted(obs.items()):
        if (c,n-1) not in obs:
            continue
        h0,d0,j0=obs[c,n-1]
        m=scale(c)
        yield dict(cell=c,cycle=n,cohort='life' if c>=58 else group(c),
                   target=truth(n)-truth(n-1) if c<58 else 0.,
                   before=d0/h0,after=d/h,mismatch=abs(d0/h0-d/h)/m,
                   max_s=max(phase[c,n-1],phase[c,n]) if (c,n) in phase else None,
                   timing=m*(h0-h)/(j if h0>=h else j0),meter=(d0-d)/(j if d0>=d else j0))


def scores(data):
    train=[r for r in data if r['cohort']=='811']
    peak=max(r['mismatch'] for r in train)
    phase=max(r['max_s'] for r in train)
    for name in ('811','523','life'):
        cases=[r for r in data if r['cohort']==name]
        for kind,limit in [('NCM811',peak),('phase',phase)]+[('fraction',t) for t in (0.,.01,.02,.03,.05,.10,1.)]:
            if name=='523' and kind=='phase':
                continue
            key='max_s' if kind=='phase' else 'mismatch'
            for rule in ('abstain','meter'):
                pairs=[(r['timing'] if r[key]<=limit else r['meter'],r['target']) for r in cases
                       if rule=='meter' or r[key]<=limit]
                if not pairs:
                    continue
                yield dict(cohort=name,criterion=kind,limit=limit,flagged=sum(r[key]>limit for r in cases),
                           rule=rule,used=len(pairs),high=sum(abs(y)>=10 for u,y in pairs),
                           FP=sum(abs(y)<10 and abs(u)>=10 for u,y in pairs),
                           FN=sum(abs(y)>=10 and u*y<10*abs(y) for u,y in pairs),
                           mae=mean(abs(u-y) for u,y in pairs),worst=max(abs(u-y) for u,y in pairs))


def report():
    rows=list(study())
    flags=[r for r in rows if r['cohort']=='life' and
           (abs(r['timing'])>=10 or abs(r['meter'])>=10 or r['mismatch']>.01)]
    return dict(guard=fmt(list(scores(rows))),departures=fmt(flags))


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--write',action='store_true')
    run(report(),p.parse_args().write)
