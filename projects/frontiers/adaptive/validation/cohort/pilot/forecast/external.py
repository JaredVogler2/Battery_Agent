"""Predeclared transfer challenge. Score all predictions and all refusals."""
import argparse
from bisect import bisect_right
from fractions import Fraction as F
from itertools import combinations,pairwise
from statistics import mean

from archive import curves, T, M, save, records
import coin
from coin import U
from prefix import grid
from selector import TIMES, SECOND, EARLY, LATE, GATE, boxes, observe

LEAD=5460*T
RADIUS=2*M


def val(x):
    return '' if x is None else f'{float(x):.6f}'


def seconds(t):
    return val(None if t is None else F(t,T))


def center(curves_,mode):
    b=boxes(curves_,mode)
    return {i:{t:r[0] for t,r in x.items()} for i,x in b.items()}


def samples(series,kind):
    trace=[(t,F(v,100)) for t,v,on in series]
    if kind=='interrupt':
        times=[(0,trace[0][1])]
        for (t,v,on),(q,w,state) in pairwise(series):
            if on and not state:
                expected=(300+(len(times)-1)*301)*U
                records.check(abs(t-expected)<=3*U,'interruption delay')
                times.append((expected+3*U,F(v,100)))
        return dict(times)
    if kind=='loaded':
        trace=[p for p,r in zip(trace,series) if r[2]]
    if kind=='past':
        return {t:trace[bisect_right(trace,t,key=lambda r:r[0])-1][1]
                for t in range(0,trace[-1][0],30*U)}
    if kind in ('grid','loaded'):
        return {k*30*U:z for k,z in enumerate(grid(trace,'grid',30*U))}
    raise ValueError('clock')


def selected(sample,kind):
    if kind=='interrupt':
        # Distinct interruption indices bracketing our late samples.
        k=sorted(sample)
        return {t:sample[k[r]] for t,r in zip(TIMES,(0,15,16,17))}
    return {t:sample[t*U//T] for t in TIMES}


def score(s,uid,train,library,durations,obs,target,prev):
    early = obs[SECOND]>=GATE
    path = (0,SECOND,EARLY if early else LATE)
    b = {i:{k:(v,v) for k,v in library[i].items()} for i in train}
    d = {i:durations[i] for i in train}
    used,ids,prediction = observe(b,d,RADIUS,obs.__getitem__)
    status='empty' if not ids else 'wide' if prediction is None else 'issued'
    err=None if prediction is None else abs(target-prediction)
    # Diagnostics use the entire three-query path, even if the device declines.
    nearest,i = min((max(abs(obs[t]-library[c][t]) for t in path),c) for c in train)
    dev = abs(durations[i]-target)
    fixed = abs(F(min(d.values())+max(d.values()),2)-target)
    last = None if prev is None else abs(prev-target)
    return [s,uid,seconds(target),len(train),len(used),status,' '.join(map(str,ids)),
            seconds(prediction),seconds(err),i,val(nearest/M),seconds(dev),seconds(fixed),
            seconds(last),'early' if early else 'late',*(val(F(obs[t],M)) for t in path)]


def compare(name,lib,d,obs,actual,*,split='half'):
    ids=list(actual)
    stop=len(ids)//2
    for r,i in enumerate(ids):
        if split=='half':
            if r<stop:
                continue
            train=ids[:stop]
        elif split=='omit':
            train=[j for j in ids if j!=i]
        elif split=='other':
            train=list(d)
        else:
            raise ValueError('split')
        prev=actual[ids[r-1]] if r else None
        yield score(name,i,train,lib,d,obs[i],actual[i],prev)


def summary(rows):
    yield ['series','policy','attempts','issued','miss_gt60','empty','wide',
           'within60','mean_abs_issued_s','worst_abs_issued_s']
    for label in dict.fromkeys(r[0] for r in rows):
        block=[r for r in rows if r[0]==label]
        for policy,n in [('three',8),('nearest',11),('constant',12),('previous',13)]:
            errs=[F(r[n]) for r in block if r[n]!='']
            counts=[sum(r[5]==k for r in block) if n==8 else 0 for k in ('empty','wide')]
            yield [label,policy,len(block),len(errs),sum(e>60 for e in errs),*counts,
                   sum(e<=60 for e in errs),val(mean(errs)) if errs else '',
                   val(max(errs)) if errs else '']


def oracle(es,kind,obs,d):
    """All samples available before the first possible deadline. No bias."""
    checks=[]
    for i,j in combinations(d,2):
        deadline=(min(d[i],d[j])-LEAD)*U/T
        common=obs[i].keys() & obs[j].keys()
        maxdiff=max(abs(obs[i][k]-obs[j][k]) for k in common if k<=deadline)
        checks.append((F(maxdiff,2),F(abs(d[i]-d[j]),2),i,j))
    barrier,_,i,j=min(row for row in checks if row[1]>60*T)
    for e in (2,5):
        hits=[(q,r,t) for z,q,r,t in checks if z<=e*M]
        err,a,b=max(hits,default=(0,'',''))
        yield [es,kind,e,len(d),len(checks),len(hits),seconds(err),a,b,val(barrier/M),i,j]


def run(write=False):
    a=curves()
    caps=center(a,'index')
    cd={i:r[-1][0] for i,r in a.items()}
    results = []
    for mode in ('index','grid'):
        obs=center(a,mode)
        for split in ('half','omit'):
            results.extend(compare(f'pouch_{mode}_{split}',obs,cd,obs,cd,split=split))
    optimism=[['uL_mg','clock','noise_mV','n','pairs','overlap','oracle_error_s',
               'i','j','noise_defeating_60s_mV','first_i','first_j']]
    for es,group in coin.load().items():
        d={i:F(r[-1][0]*T,U) for i,r in group.items()}
        records.check(min(d.values())>LEAD+5118*T,'insufficient warning')
        for kind in ('grid','past','loaded','interrupt'):
            x={i:samples(s,kind) for i,s in group.items()}
            obs={i:selected(row,kind) for i,row in x.items()}
            name=f'coin{es}_{kind}'
            if kind!='interrupt':
                results.extend(compare(name+'_pouch',caps,cd,obs,d,split='other'))
            results.extend(compare(name+'_half',obs,d,obs,d))
            optimism.extend(oracle(es,kind,x,d))
    header=['series','cycle','actual_s','train','readings','status','ids','forecast_s',
            'abs_err_s','nearest','needed_mV','nearest_abs_s','constant_abs_s',
            'previous_abs_s','third_query','v0_mV','v1_mV','v2_mV']
    save('outside',[header,*results],write)
    save('scores',summary(results),write)
    save('oracle',optimism,write)
    print(len(results),'replays',len(optimism)-1,'oracle comparisons')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--write',action='store_true')
    run(p.parse_args().write)
