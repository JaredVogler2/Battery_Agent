"""Exploratory alternative grouped folds and diagnostic subgroups after primary scoring."""
import csv
import numpy as np
from audit import ROOT,save
from benchmark import predict,by_cell,shuffled
from collections import Counter


def check():
    with (ROOT/'prefixes.csv').open() as file:
        rows=list(csv.DictReader(file))
    with (ROOT/'predictions.csv').open() as file:
        pred={r['record']:r for r in csv.DictReader(file) if r['cohort']=='primary'}
    ids=np.array([r['cell'] for r in rows])
    protocols=np.array([r['protocol'] for r in rows])
    f=np.array([int(r['fold']) for r in rows])
    y=np.array([float(r['mAh']) for r in rows])
    x=np.array([[float(r['V'+str(j)]) for j in range(1,16)] for r in rows])
    _,idx,inv,n=np.unique(ids,return_index=True,return_inverse=True,return_counts=True)
    patterns={'protocol_and_count':np.array([f'{p}_{m}' for p,m in zip(protocols[idx],n)]),
              'protocol':protocols[idx]}
    result=[]
    for restriction,key in patterns.items():
        for seed in range(100):
            g=shuffled(f[idx],key,seed)[inv.ravel()]
            if restriction=='protocol_and_count':
                assert Counter(zip(protocols,f))==Counter(zip(protocols,g))
            else:
                assert Counter(zip(protocols[idx],f[idx]))==Counter(zip(protocols[idx],g[idx]))
            assert len(set(zip(ids,g)))==len(idx)
            p=predict(x,y,g,[15])
            result.append(dict(restriction=restriction,seed=seed,
                               nn15_mae=by_cell(abs(p['nn15']-y),ids).mean(),
                               ridge15_mae=by_cell(abs(p['ridge15']-y),ids).mean()))
    save('regroup.csv',result)
    subgroups={'all':np.ones(len(rows),dtype=bool),'below_750':y<750,
               '750_to_below_1000':(y>=750)&(y<1000),'at_least_1000':y>=1000}
    subgroups.update({p:protocols==p for p in sorted(set(protocols))})
    summaries=[]
    for name,mask in subgroups.items():
        for model in ('nn15','ridge15'):
            err=np.array([float(pred[r['record']][model]) for r in rows])-y
            summaries.append(dict(group=name,model=model,records=int(mask.sum()),cells=len(set(ids[mask])),
                                  record_mae=abs(err[mask]).mean(),record_bias=err[mask].mean(),
                                  median_min_withheld=np.median([float(r['discharge_min'])-15 for r,m in zip(rows,mask) if m])))
    save('subgroups.csv',summaries)


if __name__=='__main__':
    check()
