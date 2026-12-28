"""A18 Rehm CY independent calendar model check with cumulative Wh and Ah meters."""
import csv, math, statistics, bisect, hashlib
from pathlib import Path
from collections import defaultdict,Counter
from statistics import fmean as avg
import sys
root=Path('/workspace/Battery_Agent/projects/ageing')
folder=Path('/workspace/scratch/transfer-search/OCV/6_25Cel')
prefix=Path('/workspace/scratch/a18_design')
with (root/'results/voltage_inputs.csv').open() as fi:
    train=[(float(r['last_V']),float(r['arrival_Wh'])) for r in csv.DictReader(fi) if r['visit']=='1' and not r['excluded']]
x,y=zip(*sorted(train))
assert len(x)==24==len(set(x))
slope,intercept=statistics.linear_regression(x,y)
med=statistics.median(y)
print('train',len(x),x[0],x[-1],slope,intercept,med)
def lookup(v):
    if v<=x[0]: return y[0]
    if v>=x[-1]: return y[-1]
    i=bisect.bisect_left(x,v)
    return y[i-1]+(v-x[i-1])*(y[i]-y[i-1])/(x[i]-x[i-1])
def save(what,rows):
    with Path(str(prefix)+'_'+what+'.csv').open('w') as fout:
        wr=csv.DictWriter(fout,fieldnames=rows[0].keys())
        wr.writeheader()
        wr.writerows(rows)
def parse(path):
    f=path.open(encoding='latin-1')
    for line in f:
        if line.startswith('~Time'): break
    idx=line.strip().split('\t')
    assert idx[11]=='Ah[Ah]' and idx[15]=='Wh[Wh]' and idx[16]=='Wh-Step' and idx[13]=='Ah-Step'
    steps=[]; kprev=None
    tprev=-1
    times=Counter()
    for i,line in enumerate(f,1):
        r=line.split('\t')
        k=int(r[6]); t=float(r[0])
        if kprev!=k:
            kprev=k
            h=prev=0.
            steps.append(dict(k=k,cmd=r[7].lower(),intwh=0.,intah=0.,start=i,imin=math.inf,imax=-math.inf))
        if not (34<=k<=50 or 60<=k<=79): continue
        if t<=tprev: times['clock_tie' if t==tprev else 'clock_reversal']+=1
        tprev=t
        s=steps[-1]
        v=float(r[8]); a=float(r[9]);h=float(r[3])
        if h<prev: times['step_reversal']+=1
        s['intwh']-=v*a*(h-prev)
        s['intah']-=a*(h-prev)
        prev=h
        s.update(h=h,v=v,i=a,imin=min(s['imin'],a),imax=max(s['imax'],a),ah=float(r[11]),wh=float(r[15]),swh=-float(r[16]),sah=-float(r[13]),end=i)
    f.close()
    print('FILE',path.name.split('_')[2],i,times,path.stat().st_size,hashlib.sha256(path.read_bytes()).hexdigest())
    return steps
rows=[]
for path in sorted(folder.glob('CY*.txt')):
    cell=path.name.split('_')[2]
    steps=parse(path); ks=[s['k'] for s in steps]
    for rate,pre,first,mid,after,loop,end,p1,p2 in [('.1C',38,39,40,41,44,46,47,48),('1C',65,66,68,69,72,74,75,76)]:
        block=steps[ks.index(pre):len(ks)-ks[::-1].index(end)]
        rep=sum(s['k']==end for s in block)
        expected=[pre,first]+([67] if rate=='1C' else [])+[mid,after]+[loop,loop+1,end]+[p1,p2,loop,loop+1,end]*(rep-1)
        assert [s['k'] for s in block]==expected
        terminal=block[-1]
        origins=[j for j,s in enumerate(block) if s['k'] in [pre,mid,p2]]
        assert len(origins)==rep+1
        lastwh=block[0]['wh']-terminal['wh']; lastah=block[0]['ah']-terminal['ah']
        for step in block:
            if step['cmd']=='discharge' and (step['swh']<-1e-7 or step['sah']<-1e-7):
                print('  NET CHARGE within step',step)
        subset=[]
        for j,k in enumerate(origins):
            s=block[k]
            rest=[s]
            if k>0 and block[k-1]['cmd']=='pause': rest.insert(0,block[k-1])
            if k==0 and pre==65: rest.insert(0,steps[ks.index(pre)-1])
            hh=sum(t['h'] for t in rest)
            idle=1000*sum(abs(t['sah']) for t in rest)
            assert all(t['cmd']=='pause' for t in rest) and .95<=hh<=1.05 and idle<=.01
            v=s['v']; wh=s['wh']-terminal['wh']; ah=s['ah']-terminal['ah']
            assert wh>0 and ah>0
            suffix=block[k+1:]
            wh_i=sum(r['intwh'] for r in suffix)
            ah_i=sum(r['intah'] for r in suffix)
            wh_s=sum(r['swh'] for r in suffix)
            ah_s=sum(r['sah'] for r in suffix)
            subset.append(dict(cell=cell,rate=rate,pulse=j+1,at=s['k'],row=s['end'],t_h=hh,idle_mah=idle,V=v,
               inrange=x[0]<=v<=x[-1],wh=wh,ah=ah,wh_i=wh_i,ah_i=ah_i,swh=wh_s,sah=ah_s,wierr=abs(wh-wh_i)/lastwh,
               aierr=abs(ah-ah_i)/lastah,wserr=abs(wh-wh_s)/lastwh,aserr=abs(ah-ah_s)/lastah,
               lookup=lookup(v),linear=slope*v+intercept,median=med))
        rows.extend(subset)
        print('  ',rate,'n',len(subset),'n_in',sum(e['inrange'] for e in subset),'V last',subset[-1]['V'],'Ah/Wh',lastah,lastwh,'worsterrors', *(max(e[w] for e in subset) for w in ['wierr','aierr','wserr','aserr']), 'terminal V,I',terminal['v'],terminal['i'],'positive current',max(e['imax'] for e in block))
save('rows',rows)
print('Rest duration min/max',min(r['t_h'] for r in rows),max(r['t_h'] for r in rows),'highest rest mAh',max(r['idle_mah'] for r in rows))
def score(group,model,actual):
    errors=[r[model]-r[actual] for r in group]
    return dict(n=len(group),bias=avg(errors),mae=avg(map(abs,errors)),over=max(0,max(errors)),worst=min(errors),maxabs=max(map(abs,errors)),
                above=sum(e>.25 for e in errors),outside=sum(abs(e)>.25 for e in errors))
scores=[]
for rate in ['.1C','1C']:
    for which,pred in [('all',lambda e:True),('intermediate',lambda e:e['pulse']>1),('in-range',lambda e:e['inrange']),('first',lambda e:e['pulse']==1)]:
        group=[r for r in rows if r['rate']==rate and pred(r)]
        for actual in ['wh','wh_i','swh']:
            for model in ['lookup','linear','median']:
                cells=[]
                for cell in sorted(set(e['cell'] for e in group)):
                    z=score([e for e in group if e['cell']==cell],model,actual)
                    cells.append(z)
                    scores.append(dict(rate=rate,subset=which,model=model,actual=actual,cell=cell,**z))
                total=score(group,model,actual)
                for key in ['bias','mae']:
                    total[key]=avg(c[key] for c in cells)
                scores.append(dict(rate=rate,subset=which,model=model,actual=actual,cell='all',**total))
                if model=='lookup' and actual=='wh':
                    for f in [max,min]:
                        v=f(group,key=lambda r:r[model]-r[actual])
                        print(rate,which,f.__name__,v['cell'],v['pulse'],v['V'],v['lookup'],v['wh'],v['lookup']-v['wh'])
save('scores',scores)
for e in scores:
    if e['actual']=='wh' and (e['cell']=='all' or (e['model']=='lookup' and e['subset']=='all')):
        print(' '.join(f'{v:.8f}' if isinstance(v,float) else str(v) for v in e.values()))

for which in ['drop-fragment-only','end-after-20','exclude-cell']:
    groups=defaultdict(list)
    for r in rows:
        if r['rate']!='1C': continue
        err=r['lookup']-r['wh']
        if r['cell']=='MJBRe060':
            if r['pulse']==21 or which=='exclude-cell': continue
            if which=='end-after-20':
                err+=next(t['wh'] for t in rows if t['cell']=='MJBRe060' and t['rate']=='1C' and t['pulse']==21)
        groups[r['cell']].append(err)
    print(which, sum(map(len,groups.values())),avg(avg(e) for e in groups.values()),avg(avg(map(abs,e)) for e in groups.values()), max(map(max,groups.values())))
