"""Extract first reference-discharge targets and voltage prefixes from pinned Basytec files."""
from bisect import bisect_right
import csv
from datetime import datetime
import hashlib
from itertools import groupby
from math import isfinite
from pathlib import Path
import re
import sys
from audit import save, ROOT
from checkups import file_for, sample, manifest


def voltage_at(seconds, volts, cutoff):
    i=bisect_right(seconds,cutoff+.001)-1
    if i<0 or cutoff-seconds[i]>15:
        raise ValueError('missing prefix sample')
    return volts[i]


def segment(rows):
    times,volts=[],[]
    prev=area=0.
    for r in rows:
        t=float(r[2])
        if t<prev or r[4]!='Discharge':
            raise ValueError('unexpected discharge structure')
        area -= float(r[6])*(t-prev)
        prev=t
        times.append(t*3600)
        volts.append(float(r[5]))
    return times,volts,area,-float(r[10])


def read(path,r,minutes=30):
    with path.open(encoding='latin1') as file:
        meta={}
        for line in file:
            if line.startswith('~Time['):
                cols=line.rstrip().split('\t')
                if [cols[i] for i in [2,3,4,5,6,10]]!=['t-Step[h]','Line','Command','U[V]','I[A]','Ah-Step']:
                    raise ValueError('unexpected columns')
                break
            k,_,v=line[1:].partition(':')
            meta[k]=v.strip()
        serial=re.fullmatch(r'(?:MJBRe_?)?(\d{3})',meta['Battery serial'])
        if serial is None or 'MJBRe'+serial[1]!=r['cell']:
            raise ValueError('serial mismatch')
        stamp=datetime.strptime(meta['Start of Test'],'%d.%m.%Y %H:%M:%S')
        groups=groupby(csv.reader(file,delimiter='\t'),lambda a:int(a[3]))
        previous=[]
        input_ah=0.
        for line,group in groups:
            if line!=17:
                if line in (14,15):
                    for row in group:
                        last=row
                    input_ah+=float(last[10])
                previous.append(line)
                continue
            if 14 not in previous or 15 not in previous:
                raise ValueError('charge missing')
            t,v,main_int,main=segment(group)
            line2,g=next(groups)
            if line2!=18:
                raise ValueError('hold missing')
            tail,_,tail_int,hold=segment(g)
            break
        else:
            raise ValueError('missing step 17')
    q=main+hold
    if t[-1]<60*minutes:
        raise ValueError(f'constant-current step under {minutes} min')
    if q<=0 or hold<0:
        raise ValueError('incomplete discharge')
    if abs(main*3600/t[-1]/.625-1)>.02:
        raise ValueError('current mismatch')
    error=abs((main_int+tail_int)/q-1)
    if error>.005:
        raise ValueError('integral mismatch')
    prefix=[voltage_at(t,v,60*i) for i in range(1,minutes+1)]
    if not all(map(isfinite,prefix+[error,q])):
        raise ValueError('nonfinite values')
    return dict(start=stamp.isoformat(),channel=meta['Testchannel'],plan=meta['Testplan'],
                mAh=round(q*1000,6),prior_charge_mAh=round(input_ah*1000,6),discharge_min=round((t[-1]+tail[-1])/60,5),
                integration_error=round(error,9),
                **{f'V{i+1}':round(x,9) for i,x in enumerate(prefix)})


def main(folder):
    lookup=manifest(folder)
    data,excluded,extra=[],[],[]
    for r in sample():
        path=file_for(r,folder)
        sha=hashlib.sha3_512(path.read_bytes()).hexdigest()
        if sha!=lookup[r['path'][:-3]+'txt']:
            raise ValueError(path)
        base=dict(cell=r['cell'],protocol=r['protocol'],fold=r['fold'],copies=r['copies'],
                  record=path.stem,text_sha3_512=sha)
        try:
            data.append(dict(**base,**read(path,r)))
        except (ValueError,StopIteration,IndexError,KeyError) as e:
            exclusion=dict(**base,reason=str(e) or type(e).__name__)
            excluded.append(exclusion)
            if str(e)=='constant-current step under 30 min':
                try:
                    extra.append(dict(**base,**read(path,r,15)))
                except ValueError as e2:
                    exclusion['reason']+=' / '+str(e2)
    if len(set(x['text_sha3_512'] for x in data))!=len(data):
        raise ValueError('duplicated text digest')
    print(len(data),'records;',len(excluded),'excluded')
    save('prefixes.csv',data)
    if extra:
        save('short.csv',extra)
    else:
        (ROOT/'short.csv').write_text('record\n')
    with (ROOT/'exclusions.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=[*base,'reason'],lineterminator='\n')
        w.writeheader()
        w.writerows(excluded)


if __name__=='__main__':
    main(Path(sys.argv[1]))
