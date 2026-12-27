"""Replay recorded HAKADI charges with a fixed early temperature rule."""
import csv
from collections import Counter
from itertools import groupby
from statistics import median
import sys
from compare import write
from fetch import traces
from extract import step, LINES

MODES = {**LINES, 110:'CC', 114:'CP'}


def detect(samples, nominal):
    low = float('inf')
    rise = 0.
    for t, q, temp in samples:
        if q > nominal*.60:
            break
        low = min(low, temp)
        rise = max(rise, temp-low)
        if rise >= 5:
            return t, True
    return None, q >= nominal*.60


def replay(path, chamber):
    with path.open(encoding='latin1') as file:
        header = {}
        for line in file:
            if line.startswith('~Time'):
                break
            k, _, v = line[1:].partition(':')
            header[k] = v.strip()
        nominal = float(header['Nominal battery capacity [Ah]'])
        assert nominal == 1.5 and header['Battery name']=='HAKADI_SIB'
        cell = header['Battery serial']
        steps = groupby(csv.reader(file, delimiter='\t'),lambda row:int(row[4]))
        counts = Counter()
        for line, rows in steps:
            if line not in MODES:
                continue
            block = 'later' if line>=110 else 'sweep'
            mode = MODES[line]
            counts[block,mode] += 1
            data = list(rows)
            when, valid = detect(((float(r[3]),float(r[12]),float(r[17])) for r in data),nominal)
            ch = step(data)
            nxt, discharge = next(steps)
            assert nxt==line+1
            dis = step(discharge)
            assert ch[2]>0 and dis[2]<0 and max(ch[4],dis[4])<.005
            net = (ch[2]+dis[2])/nominal
            yield dict(temp=chamber,cell=cell,block=block,mode=mode,index=counts[block,mode],
                       test=int(chamber==20 or block=='later'),scored=int(valid),
                       flag=int(when is not None),target=int(net>.15),
                       lead_minutes=None if when is None else (ch[0]-when)*60,
                       net_fraction=net,charge_Ah=ch[2],discharge_Ah=-dis[2],
                       charge_Wh=ch[1],discharge_Wh=-dis[1],charge_hours=ch[0],
                       discharge_hours=dis[0],charge_peak_C=ch[3])
        assert counts=={(b,m):n for b,n in [('sweep',10),('later',8)] for m in ['CC','CP']}, counts


def metrics(rows, baseline=False):
    counts = Counter()
    lead = []
    for row in rows:
        if not row['scored']:
            continue
        flag = row['temp']==10 if baseline else row['flag']
        actual = row['target']
        counts[bool(flag),bool(actual)] += 1
        if flag and actual and not baseline:
            lead.append(row['lead_minutes'])
    tp, fp, tn, fn = [counts[k] for k in [(1,1),(1,0),(0,0),(0,1)]]
    sens = tp/(tp+fn) if tp+fn else None
    fpr = fp/(fp+tn) if fp+tn else None
    ba = (1+sens-fpr)/2 if None not in (sens,fpr) else None
    return dict(total=len(rows),unscored=len(rows)-sum(counts.values()),tp=tp,fp=fp,tn=tn,fn=fn,
                sensitivity=sens,false_positive_rate=fpr,balanced_accuracy=ba,
                median_lead_min=median(lead) if lead else None)


def main(folder):
    records = []
    for t in (10,20,25):
        for path in traces(folder,cold=t==10,mild=t==20):
            if path.name.startswith('Sh_'):
                records.extend(replay(path,t))
    assert len(records)==432
    write('warning_cycles.csv',records)
    summary = []
    for cols in [('test',),('test','temp','block'),('test','temp','cell'),('test','mode')]:
        key = lambda r:tuple(r[c] for c in cols)
        for values, group in groupby(sorted(records,key=key),key):
            rows = list(group)
            for base in (False,True):
                summary.append(dict(group='_'.join(cols),value='_'.join(map(str,values)),
                                    rule='chamber' if base else 'rise',**metrics(rows,base)))
    write('warning_summary.csv',summary)


if __name__=='__main__':
    main(sys.argv[1])
