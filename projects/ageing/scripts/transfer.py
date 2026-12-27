"""First discharge check-ups in Rehm et al. as an out-of-study test."""
from itertools import groupby
from pathlib import Path
import csv
import hashlib
import sys
import numpy as np
from audit import ROOT,save
from benchmark import ridge,by_cell
from prefix import voltage_at

STORAGE=ROOT.parents[1]/'stationary'


def trace(path):
    with path.open(encoding='latin1') as stream:
        for row in stream:
            if row.startswith('~Battery serial:'):
                serial=row.strip().split(': ')[1]
            if row.startswith('~Time'):
                assert [row.split('\t')[i] for i in (3,4,6,12)]==['t-Step[h]','Line','U[V]','Ah-Step']
                break
        groups=groupby(csv.reader(stream,delimiter='\t'),lambda r:int(r[4]))
        seen=set()
        for line,rows in groups:
            if line not in (24,124) or line in seen:
                continue
            seen.add(line)
            data=list(rows)
            times=[float(r[3])*3600 for r in data]
            volts=[float(r[6]) for r in data]
            q=-float(data[-1][12])
            assert times[-1]>=900 and abs(3600*q/times[-1]/.625-1)<.02
            v=[voltage_at(times,volts,i*60) for i in range(1,16)]
            number,hold=next(groups)
            assert number==line+1
            tail=-float(list(hold)[-1][12])
            yield serial,('before' if line==24 else 'after'),1000*(q+tail),v
        assert len(seen)==2


def extract(folder):
    with (STORAGE/'results/reference_cells.csv').open() as f:
        reference={(int(r['temp']),r['cell']):r for r in csv.DictReader(f) if r['model']=='Na_HP'}
    rows=[]
    for chamber,manifest in [(10,'cold_'),(20,'mild_'),(25,'')]:
        for line in (STORAGE/(manifest+'inputs.sha256')).read_text().splitlines():
            digest,name=line.split()
            if not Path(name).name.startswith('CY_'):
                continue
            path=folder/name
            if hashlib.sha256(path.read_bytes()).hexdigest()!=digest:
                raise ValueError(name)
            for serial,position,capacity,v in trace(path):
                ref=reference[chamber,serial]
                assert abs(1000*float(ref[position+'_Ah_1'])-capacity)<.0001
                rows.append(dict(chamber=chamber,cell=serial,position=position,mAh=round(capacity,6),
                                 **{f'V{i+1}':round(x,9) for i,x in enumerate(v)}))
    assert len(rows)==24
    save('transfer_inputs.csv',rows)


def voltages(rows):
    return np.array([[float(r[f'V{i}']) for i in range(1,16)] for r in rows])


def relative(x):
    return x[:,1:]-x[:,:1]


def evaluate():
    with (ROOT/'prefixes.csv').open() as file:
        primary=list(csv.DictReader(file))
    with (ROOT/'transfer_inputs.csv').open() as file:
        test=list(csv.DictReader(file))
    assert set(r['cell'] for r in primary).isdisjoint(r['cell'] for r in test)
    summaries=[]
    individual=[]
    for chamber in ['serial_folds','10','20','25']:
        rows=primary if chamber=='serial_folds' else [r for r in test if r['chamber']==chamber]
        ids=np.array([r['cell'] for r in rows])
        actual=np.array([float(r['mAh']) for r in rows])
        if chamber!='serial_folds':
            assert len(set(ids))==4 and all(sum(ids==cell)==2 for cell in set(ids))
        errors={k:np.empty(len(rows)) for k in ['absolute','relative','median','nominal']}
        for fold in (['0','1','2'] if chamber=='serial_folds' else [None]):
            train=[r for r in primary if r['fold']!=fold]
            pos=np.array([r.get('fold')==fold for r in rows])
            x,xt=voltages(train),voltages(rows)[pos]
            y=np.array([float(r['mAh']) for r in train])
            for key,est in [('absolute',ridge(x,y,xt)),('relative',ridge(relative(x),y,relative(xt))),
                            ('median',np.median(y)),('nominal',1250)]:
                errors[key][pos]=est-actual[pos]
        base=by_cell(abs(errors['median']),ids).mean()
        for k,e in errors.items():
            mae=by_cell(abs(e),ids).mean()
            summaries.append(dict(chamber=chamber,model=k,mae=mae,bias=by_cell(e,ids).mean(),
                                  max_abs=max(abs(e)),thresholds_met=bool(mae<62.5 and mae<=.8*base)))
        if chamber!='serial_folds':
            for i,r in enumerate(rows):
                individual.append(dict(chamber=chamber,cell=ids[i],position=r['position'],mAh=actual[i],
                                       **{k:actual[i]+v[i] for k,v in errors.items()}))
    for name,group in [('transfer',summaries),('transfer_predictions',individual)]:
        save(name+'.csv',[{k:round(float(v),7) if isinstance(v,(float,np.floating)) else v
                           for k,v in row.items()} for row in group])


if __name__=='__main__':
    if len(sys.argv)>1:
        extract(Path(sys.argv[1]))
    evaluate()
