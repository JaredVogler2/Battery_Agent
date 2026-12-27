"""Re-extract the onset and match current and timing across two Basytec formats."""
import csv
import hashlib
from itertools import groupby
from math import isfinite
from pathlib import Path
import re
import shutil
import sys
import urllib.request

from audit import ROOT, save
from calendar_files import sources
from transfer import STORAGE

URL = ('https://dataserv.ub.tum.de/public.php/dav/files/m1762675/'
       'Corresponding%20Data%20for%20Rehm%20(2025)/EfficiencyMeasurements/')
TARGETS = [10] + list(range(60, 901, 60))


def files(folder, fetch=False):
    for stem in ['cold_', 'mild_', '', 'hot_']:
        base = ROOT.parent if stem=='hot_' else STORAGE
        sizes = dict(line.split() for line in (base/(stem+'sizes.txt')).read_text().splitlines())
        for line in (base/(stem+'inputs.sha256')).read_text().splitlines():
            digest,name = line.split()
            path = folder/name
            if not path.name.startswith('CY_'):
                continue
            if fetch and not path.exists():
                path.parent.mkdir(parents=True,exist_ok=True)
                req=urllib.request.Request(URL+name,headers={'X-Requested-With':'XMLHttpRequest'})
                tmp=path.with_suffix('.part')
                with urllib.request.urlopen(req,timeout=180) as response, tmp.open('wb') as out:
                    shutil.copyfileobj(response,out)
                if tmp.stat().st_size!=int(sizes[name]):
                    raise ValueError(name)
                tmp.replace(path)
            with path.open('rb') as f:
                if hashlib.file_digest(f,'sha256').hexdigest()!=digest:
                    raise ValueError(name)
            yield path


def measurement(main,hold):
    # Rows have step hours, terminal voltage, current, surface temperature and signed step Ah.
    areas=[]
    for step in (main,hold):
        elapsed=area=0.
        for t,v,i,temp,q in step:
            if t<elapsed or not all(map(isfinite,(t,v,i,temp,q))):
                raise ValueError('invalid clock or measurement')
            area -= (t-elapsed)*i
            elapsed=t
        areas.append(area)
    if not main or not hold or main[-1][4]>=0 or hold[-1][4]>0:
        raise ValueError('missing discharge or reversed polarity')
    q=-main[-1][4]-hold[-1][4]
    if q<=0 or main[-1][0]*3600<900:
        raise ValueError('invalid capacity or short discharge')
    diff=abs(sum(areas)/q-1)
    if diff>.005:
        raise ValueError(f'integration error {diff:.6f}')
    samples=[]
    for sec in TARGETS:
        # Use no reading more than 1 ms beyond the requested time (clock rounding).
        r=next((r for r in reversed(main) if r[0]*3600<=sec+.001),None)
        if r is None or sec-r[0]*3600>1 or abs(-r[2]/.625-1)>.02:
            raise ValueError(f'unmatched sample at {sec} seconds')
        samples.append(r)
    return dict(mAh=round(q*1000,6),integration_error=round(diff,9),
                max_time_error_s=round(max(abs(r[0]*3600-s) for r,s in zip(samples,TARGETS)),7),
                max_current_error_A=round(max(abs(r[2]+.625) for r in samples),7),
                initial_C=main[0][3],final_prefix_C=samples[-1][3],
                V10s=round(samples[0][1],9),
                **{f'V{k}':round(r[1],9) for k,r in enumerate(samples[1:],1)})


def read(path,cell,reference):
    with path.open(encoding='latin1') as stream:
        meta={}
        for line in stream:
            if line.startswith('~Time['):
                cols=line.strip().split('\t')
                break
            k,_,v=line[1:].partition(':')
            meta[k]=v.strip()
        serial=meta['Battery serial']
        if serial!=cell and not (serial.isdigit() and 'MJBRe'+serial==cell):
            raise ValueError((path,serial,cell))
        cols_wanted=[cols.index(c) for c in ['t-Step[h]','U[V]','I[A]','T1[°C]','Ah-Step']]
        line_index=cols.index('Line')
        def unpack(row):
            return tuple(float(row[k]) for k in cols_wanted)
        groups=groupby((line.split('\t') for line in stream),lambda r:int(r[line_index]))
        wanted={24:'before',124:'after'} if reference else {17:'first'}
        for n,rows in groups:
            if n not in wanted:
                for r in rows:
                    last=r
                previous=unpack(last)
                previous_command=last[cols.index('Command')]
                continue
            position=wanted.pop(n)
            def discharging(part):
                for row in part:
                    if row[cols.index('Command')]!='Discharge':
                        raise ValueError('unexpected command')
                    yield unpack(row)
            main=list(discharging(rows))
            next_n,rows=next(groups)
            if next_n!=n+1:
                raise ValueError('missing hold')
            hold=list(discharging(rows))
            try:
                result=measurement(main,hold)
            except ValueError as e:
                yield position,None,str(e)
            else:
                yield position,dict(preceding=previous_command,prior_s=round(3600*previous[0],4),
                                    prior_A=previous[2],**result),''
            if not wanted:
                return
        raise ValueError(f'missing steps in {path}')


def main(development,calendar,efficiency):
    with (ROOT/'prefixes.csv').open() as f:
        training=list(csv.DictReader(f))
    with (ROOT/'transfer_inputs.csv').open() as f:
        previous={(r['chamber'],r['cell'],r['position']):r for r in csv.DictReader(f)}
    records=[]
    rejected=[]
    def add(path,cell,group,fold='',storage='',history='',chamber='',original=None):
        for position,obs,reason in read(path,cell,group=='efficiency'):
            info=dict(group=group,cell=cell,fold=fold,storage=storage,history=history,chamber=chamber,
                      record=path.stem,position=position)
            if obs is None:
                rejected.append(dict(**info,reason=reason))
                continue
            old=original or previous.get((chamber,cell,position))
            if old:
                for key in ['mAh']+[f'V{i}' for i in range(1,16)]:
                    if float(old[key])!=obs[key]:
                        raise ValueError((path,key,old[key],obs[key]))
            records.append(dict(**info,**obs))
    for r in training:
        path=development/(r['record']+'.txt')
        if hashlib.sha3_512(path.read_bytes()).hexdigest()!=r['text_sha3_512']:
            raise ValueError(path)
        add(path,r['cell'],'development',fold=r['fold'],original=r)
    for name,digest in sources(calendar):
        path=calendar/Path(name).name
        if hashlib.sha3_512(path.read_bytes()).hexdigest()!=digest:
            raise ValueError(path)
        cell,storage=re.search(r'(MJBRe\d+)_Calendar(\d+)Cel',name).groups()
        add(path,cell,'calendar',storage=storage,history='NoCU' if 'NoCU' in name else 'CU10')
    for path in files(efficiency):
        add(path,path.name.split('_')[2],'efficiency',chamber=path.parent.name[2:4])
    print(len(records),'eligible',len(rejected),'rejected')
    for r in rejected:
        print(r['record'],r['position'],r['reason'])
    save('transient_inputs.csv',records)
    with (ROOT/'transient_exclusions.csv').open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(records[0])[:8]+['reason'],lineterminator='\n')
        writer.writeheader()
        writer.writerows(rejected)


if __name__=='__main__':
    if sys.argv[1]=='--fetch':
        list(files(Path(sys.argv[2]),fetch=True))
    else:
        main(*map(Path,sys.argv[1:]))
