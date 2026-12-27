"""Matched validation study. Every output error is relative to a held-out check-up."""
import csv
from collections import Counter
import numpy as np
from audit import ROOT, save


def shuffled(folds,protocols,seed):
    rng=np.random.default_rng(seed)
    out=folds.copy()
    for p in np.unique(protocols):
        pos=protocols==p
        out[pos]=rng.permutation(folds[pos])
    return out


def ridge(train,y,test):
    center=train.mean(axis=0)
    scale=train.std(axis=0)
    scale[scale<1e-12]=1
    x=(train-center)/scale
    beta=np.linalg.solve(x.T@x+np.eye(x.shape[1]),x.T@(y-y.mean()))
    return y.mean()+((test-center)/scale)@beta


def nearest(train,y,test):
    d=((train[None,:,:]-test[:,None,:])**2).sum(axis=2)
    mask=d==d.min(axis=1,keepdims=True)
    return (mask@y)/mask.sum(axis=1)


def predict(x,y,folds,minutes,copies=None):
    predictions={}
    for fold in np.unique(folds):
        test=folds==fold
        train=~test
        def put(name,values):
            if name not in predictions:
                predictions[name]=np.empty(len(y))
            predictions[name][test]=values
        put('median',np.median(y[train]))
        for m in minutes:
            tr=x[train,:m]
            val=x[test,:m]
            put('nn'+str(m),nearest(tr,y[train],val))
            put('ridge'+str(m),ridge(tr,y[train],val))
            if m==15:
                put('single15',ridge(tr[:, -1:],y[train],val[:, -1:]))
                if copies is not None:
                    # Positive control only. Deliberately expose an exact twin for curated targets.
                    twin=test & (copies>1)
                    put('twin15',nearest(np.vstack([tr,x[twin,:m]]),np.r_[y[train],y[twin]],val))
    return predictions


def by_cell(values,ids):
    return np.array([values[ids==cell].mean(axis=0) for cell in np.unique(ids)])


def evaluate(rows,cohort,minutes,summary,details,paired,shuffle_stats):
    rows=sorted(rows,key=lambda r:(r['cell'],r['sha3_512']))
    ids=np.array([r['cell'] for r in rows])
    protocols=np.array([r['protocol'] for r in rows])
    folds=np.array([int(r['fold']) for r in rows])
    copies=np.array([int(r['copies']) for r in rows])
    assert len(set(ids))>=30 and len(set(protocols))==9
    assert all(len(set(folds[ids==cell]))==1 for cell in set(ids))
    x=np.array([[float(r['V'+str(j)]) for j in range(1,max(minutes)+1)] for r in rows])
    y=np.array([float(r['mAh']) for r in rows])
    assert np.isfinite(x).all() and np.isfinite(y).all()
    grouped=predict(x,y,folds,minutes,copies)
    grouped['charge']=np.array([float(r['prior_charge_mAh']) for r in rows])
    unseen=predict(x,y,protocols,minutes)
    mixed={m:[] for m in unseen}
    for seed in range(100):
        f=shuffled(folds,protocols,seed)
        assert Counter(zip(protocols,folds))==Counter(zip(protocols,f))
        pred=predict(x,y,f,minutes)
        for model,v in pred.items():
            mixed[model].append(v)
        overlap=np.array([np.any((ids==c)&(f!=k)) for c,k in zip(ids,f)])
        shuffle_stats.append(dict(cohort=cohort,seed=seed,overlap=overlap.mean(),
                                   nn15_mae=by_cell(abs(pred['nn15']-y),ids).mean(),
                                   ridge15_mae=by_cell(abs(pred['ridge15']-y),ids).mean()))
    for model,estimate in grouped.items():
        e=estimate-y
        errors=by_cell(abs(e),ids)
        stats=dict(cohort=cohort,model=model,records=len(y),cells=len(errors),
                   cell_mae=errors.mean(),cell_bias=by_cell(e,ids).mean(),
                   record_p95_abs=np.quantile(abs(e),.95),record_max_abs=max(abs(e)),
                   worst_cell_mae=errors.max(),protocol_holdout_mae=None,
                   shuffle_mae=None,shuffle_p05=None,shuffle_p95=None,
                   relative_reduction=None,min_loo_delta=None,max_loo_delta=None)
        if model in mixed:
            draws=np.array(mixed[model])
            across=by_cell(abs(draws-y).T,ids)
            deltas=errors-across.mean(axis=1)
            loo=(deltas.sum()-deltas)/(len(deltas)-1)
            means=across.mean(axis=0)
            stats.update(protocol_holdout_mae=by_cell(abs(unseen[model]-y),ids).mean(),
                         shuffle_mae=means.mean(),shuffle_p05=np.quantile(means,.05),
                         shuffle_p95=np.quantile(means,.95),
                         relative_reduction=1-means.mean()/errors.mean(),
                         min_loo_delta=loo.min(),max_loo_delta=loo.max())
            if model in ('nn15','ridge15'):
                for cell,a,b in zip(np.unique(ids),errors,across.mean(axis=1)):
                    paired.append(dict(cohort=cohort,model=model,cell=cell,
                                       protocol=protocols[ids==cell][0],records=int((ids==cell).sum()),
                                       grouped_mae=a,shuffle_mae=b,delta=a-b))
        summary.append(stats)
    for i,row in enumerate(rows):
        details.append(dict(cohort=cohort,cell=ids[i],protocol=protocols[i],record=row['record'],
                            fold=folds[i],target=y[i],nn15=grouped['nn15'][i],
                            twin15=grouped['twin15'][i],ridge15=grouped['ridge15'][i],
                            charge=grouped['charge'][i],median=grouped['median'][i],
                            withheld_minutes=float(row['discharge_min'])-15))


def run():
    with (ROOT/'folds.csv').open() as file:
        digests={r['path'].split('/')[-1][:-4]:r['sha3_512'] for r in csv.DictReader(file)}
    def read(name):
        with (ROOT/name).open() as file:
            return [dict(row,sha3_512=digests[row['record']]) for row in csv.DictReader(file)]
    data=read('prefixes.csv')
    extra=read('short.csv')
    tables=[[],[],[],[]]
    evaluate(data,'primary',[5,15,30],*tables)
    if extra:
        evaluate(data+extra,'inclusive',[15],*tables)
    for name,rows in zip(('benchmark','predictions','paired','shuffles'),tables):
        save(name+'.csv',[{k:round(float(v),7) if isinstance(v,(float,np.floating)) else v
                           for k,v in row.items()} for row in rows])


if __name__=='__main__':
    run()
