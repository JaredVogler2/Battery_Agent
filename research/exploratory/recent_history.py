"""Exact finite-archive worst error for histories of equal length, no pulse index."""
from csv import DictReader,DictWriter
from statistics import median
from itertools import combinations
from pathlib import Path
from collections import defaultdict
from decimal import Decimal as D
import sys
out=Path('/workspace/scratch/')
base=Path('/workspace/Battery_Agent/projects/ageing/results')
def load(name):
    with (base/(name+'.csv')).open() as f: return list(DictReader(f))
def save(name,rows):
    with (out/('recent_history_'+name+'.csv')).open('w') as f:
        dst=DictWriter(f,fieldnames=list(rows[0]));dst.writeheader();dst.writerows(rows)
def histories():
    data=defaultdict(list)
    for r in load('chemistry_inputs'):
        if r['rate']=='1C':
            key=r['model'],int(r['chamber']),r['cell']
            assert int(r['pulse'])==1+len(data[key])
            data[key].append((D(r['last_V']),D(r['pulse_Wh']),D(r['actual'])))
    for key,rows in sorted(data.items()):
        for j,(_,e,w) in enumerate(rows):
            assert abs(sum(a[1]for a in rows[j:])-w)<D('1e-8') and e>0
        yield key,rows
def pair(a,i,j,L,eps=D('0.001'),meter=D('0.01'),start=0):
    # Endpoints i,j zero-based. Energy histories stop before the current pulse.
    dv=[a[i-d][0]-a[j-d][0] for d in range(L)]
    maxdv=max(map(abs,dv))
    pe=[(a[i-d][1],a[j-d][1])for d in range(1,L)]
    def req(x,y):return abs(x-y)/(x+y)
    maxde=max((req(*p)for p in pe),default=D(0))
    voltage=maxdv<=2*eps
    meterok=maxde<=meter
    common_v=(maxdv<=2*eps and max(dv)==min(dv))
    common_e=meterok and (not pe or all(x*pe[0][1]==y*pe[0][0]for x,y in pe))
    sums=(not pe or req(sum(x for x,y in pe),sum(y for x,y in pe))<=meter)
    return dict(bound_Wh=abs(a[i][2]-a[j][2])/2,i=i+1,j=j+1,Wi=a[i][2],Wj=a[j][2],
                voltage_crit_mV=500*maxdv,meter_crit_pct=100*maxde),dict(
                V=voltage,VE=voltage and meterok,EsumV=voltage and sums,EcV=voltage and common_e,
                Vc=common_v,ExactV=maxdv==0,VE_0p1=voltage and maxde<=D('.001'),
                VE_0p5=voltage and maxde<=D('.005'),VE_2=voltage and maxde<=D('.02'),
                V5= maxdv<=D('.01'),V0p1=maxdv<=D('.0002'),E=meterok)
def eval_file(key,a):
    model,T,cell=key
    for L in range(1,7):
        trials=defaultdict(list)
        for i,j in combinations(range(L-1,len(a)),2):
            row,s=pair(a,i,j,L)
            for label,ok in s.items():
                if ok:trials[label].append(row)
        for cutoff,first,last in [('own',L,len(a)),('fixed',6,len(a)),('fixed_interior',6,len(a)-1),('start6',L+5,len(a)),('start2',L+1,len(a))]:
            for label in s:
                pairs=[r for r in trials[label] if r['i']>=first and r['j']<=last]
                best=max(pairs,key=lambda r:r['bound_Wh'],default=dict(bound_Wh=D(0),i='',j='',Wi='',Wj='',voltage_crit_mV='',meter_crit_pct=''))
                yield dict(model=model,T=T,file=cell,L=L,selection=cutoff,features=label,n=last-first+1,conflicts=len(pairs),**best)
def summarize(rows):
    d=defaultdict(list)
    for r in rows:
        if r['model']!='HAIDI':continue
        for group,ok in [('all',True),('clean',r['file']!='MRe013'),('primary',r['T'] in (20,30,35))]:
            if ok:d[r['selection'],r['features'],group,r['L']].append(r)
    for (cohort,method,group,L), rr in sorted(d.items()):
        bs=[r['bound_Wh']for r in rr]
        top=max(rr,key=lambda r:r['bound_Wh'])
        yield dict(selection=cohort,features=method,group=group,L=L,n=len(rr),n_positive=sum(b>0 for b in bs),
                   n_gt01=sum(b>D('.1') for b in bs),n_gt025=sum(b>D('.25')for b in bs),minimum=min(bs),med=median(bs),worst=max(bs),cell=top['file'],T=top['T'],i=top['i'],j=top['j'],voltage_crit_mV=top['voltage_crit_mV'],meter_crit_pct=top['meter_crit_pct'])
if __name__=='__main__':
    rows=[r for k,a in histories() for r in eval_file(k,a)]
    sums=list(summarize(rows))
    save('certificates',rows);save('summary',sums)
    for x in sums:
        if x['selection']in('own','fixed') and x['features']in('V','VE')and x['group']=='all':
            print(*x.values())
