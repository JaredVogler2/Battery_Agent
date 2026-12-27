"""Within-cell reference changes and check-up history comparisons by nominal condition."""
from collections import defaultdict
from datetime import datetime
import hashlib
from itertools import groupby
import csv
from math import isfinite
from pathlib import Path
import re
from statistics import mean
import sys

from audit import save
from checkups import manifest
from calendar_files import initial,sources
from prefix import segment


def capacity(main,hold):
    t,_,a,q=segment(main)
    _,_,b,h=segment(hold)
    if q<=0 or h<0 or t[-1]<=0 or abs(q*3600/t[-1]/.625-1)>.02:
        raise ValueError('discharge rate or sign')
    error=abs((a+b)/(q+h)-1)
    if not isfinite(error) or error>.005:
        raise ValueError(f'integration error {error:.6f}')
    return (q+h)*1000


def inspect(path,serial,check_target=False):
    with path.open(encoding='latin1') as file:
        header={}
        for line in file:
            if line.startswith('~Time['):
                cols=line.rstrip().split('\t')
                if [cols[k] for k in [2,3,4,5,6,10]]!=['t-Step[h]','Line','Command','U[V]','I[A]','Ah-Step']:
                    raise ValueError('unexpected columns')
                break
            k,_,v=line[1:].partition(':')
            header[k]=v.strip()
        if header['Battery serial'].removeprefix('MJBRe')!=serial:
            raise ValueError('serial mismatch')
        start=datetime.strptime(header['Start of Test'],'%d.%m.%Y %H:%M:%S')
        groups=groupby(csv.reader(file,delimiter='\t'),lambda row:int(row[3]))
        values=[]
        last_charge=None
        for number,group in groups:
            if len(values)==2 and check_target:
                for row in group:
                    if row[4]=='Charge':
                        last_charge=float(row[10])
                continue
            if number!=17:
                continue
            main=list(group)
            following,hold=next(groups)
            if following!=18:
                raise ValueError('missing hold')
            values.append(capacity(main,hold))
            if len(values)==2:
                second_cc=-float(main[-1][10])
                if not check_target:
                    break
        if len(values)!=2:
            raise ValueError('missing repeat')
        ratio=None
        if check_target:
            if last_charge is None:
                raise ValueError('missing charge to storage target')
            ratio=100*last_charge/second_cc
            if not abs(ratio-int(path.stem.split('_')[-1]))<=.002:
                raise ValueError('initial target mismatch')
        return start,values,header,ratio


def history_index(folder):
    index=defaultdict(list)
    for p in manifest(folder):
        if '/calendar_ageing/' not in p or not p.endswith('.txt'):
            continue
        m=re.search(r'/0([1-9])_CheckUp/.*MJBRe_?([0-9]{3})_',p)
        if m:
            index[m[2]].append(int(m[1]))
    return {cell:sorted(checks) for cell,checks in index.items()}


def match(folder):
    ids=defaultdict(dict)
    for source,digest in initial(folder)+sources(folder):
        file=Path(source)
        serial=re.search('MJBRe([0-9]{3})',source)[1]
        key=file.parent.name
        path=folder/file.name if key=='10_CheckUp' else folder/key/file.name
        if hashlib.sha3_512(path.read_bytes()).hexdigest()!=digest or key in ids[serial]:
            raise ValueError(path)
        ids[serial][key]=path
    history_map=history_index(folder)
    pairs=[]
    metadata=[]
    excluded=[]
    for serial,files in sorted(ids.items()):
        visits=history_map.get(serial,[])
        data=dict(cell='MJBRe'+serial,intermediate_count=len(visits),
                  intermediate_folders=' '.join(map(str,visits)))
        if '00_Init_CUs' in files:
            canonical=files['00_Init_CUs']
            first,a,header,ratio=inspect(canonical,serial,True)
            data.update(suffix=canonical.stem.split('_')[-1],target_check_pct=ratio,
                        initial_channel=header['Testchannel'],initial_date_field=header['Battery manufacturing date'],
                        initial_plan=header['Testplan'])
        data.update(final_channel='',final_date_field='',final_plan='',alternate_end='')
        metadata.append(data)
        if '10_CheckUp' not in files:
            excluded.append(dict(cell='MJBRe'+serial,baseline='all',reason='no final record'))
            continue
        if '00_Init_CUs' not in files:
            raise ValueError('missing primary baseline '+serial)
        final=files['10_CheckUp']
        storage=re.search('Calendar([0-9]+)Cel',final.name)[1]
        history='NoCU' if 'NoCU' in final.name else 'CU10'
        if visits!=([] if history=='NoCU' else list(range(1,10))):
            raise ValueError('unexpected archive history '+serial)
        last,b,final_header,_=inspect(final,serial)
        data.update(final_channel=final_header['Testchannel'],
                    final_date_field=final_header['Battery manufacturing date'],
                    final_plan=final_header['Testplan'])
        if not data['final_plan'].endswith('_'+data['suffix']+'per.pln'):
            raise ValueError('final plan disagrees with nominal target')
        for key in ('00_Init_CUs','00_neu'):
            if key not in files:
                continue
            baseline=files[key]
            suffix=baseline.stem.split('_')[-1]
            try:
                if key=='00_neu':
                    first,a,alt_header,_=inspect(baseline,serial)
                    data['alternate_end']=alt_header['End of Test'] or 'incomplete'
                days=(last-first).total_seconds()/86400
                if days<=0:
                    raise ValueError('nonpositive elapsed time')
            except (ValueError,StopIteration) as exc:
                excluded.append(dict(cell='MJBRe'+serial,baseline=key,reason=str(exc) or 'incomplete steps'))
                continue
            pairs.append(dict(cell='MJBRe'+serial,baseline=key,storage=storage,suffix=suffix,
                              history=history,start=first.isoformat(),end=last.isoformat(),days=days,
                              initial1=a[0],initial2=a[1],final1=b[0],final2=b[1],
                              retention1=100*b[0]/a[0],retention2=100*b[1]/a[1],
                              final_change_mAh=b[1]-b[0],final_tester=data['final_channel'].split()[0]))
    return pairs,excluded,metadata


def contrast(rows,scenario="primary"):
    paired={r['cell']:r for r in rows if r['baseline']=='00_Init_CUs'}
    if scenario=='alternate':
        paired.update({r['cell']:r for r in rows if r['baseline']=='00_neu'})
    groups=defaultdict(list)
    for r in paired.values():
        if scenario!='final921' or r['final_tester']=='921':
            groups[r['storage'],r['suffix']].append(r)
    for (temp,suffix),group in sorted(groups.items()):
        a=[r for r in group if r['history']=='CU10']
        b=[r for r in group if r['history']=='NoCU']
        result=dict(scenario=scenario,storage=temp,suffix=suffix,
                    n_CU10=len(a),n_NoCU=len(b))
        for k in ('days','retention1','retention2','final_change_mAh'):
            left=mean(r[k] for r in a) if a else None
            right=mean(r[k] for r in b) if b else None
            result[k+'_CU10']=left
            result[k+'_NoCU']=right
            result[k+'_diff']=left-right if a and b else None
        yield result


def summarize(rows):
    for scenario in ('primary','alternate','final921'):
        for matched in (False,True):
            keep=[r for r in rows if r['scenario']==scenario and r['days_diff'] is not None
                  and (not matched or abs(r['days_diff'])<=30)]
            if not keep:
                continue
            for repeat in (1,2):
                x=[r[f'retention{repeat}_diff'] for r in keep]
                loo=[(sum(x)-v)/(len(x)-1) for v in x] if len(x)>1 else []
                yield dict(scenario=scenario,within30=matched,repeat=repeat,strata=len(keep),
                           mean_pp=mean(x),min_pp=min(x),max_pp=max(x),negative=sum(v<0 for v in x),
                           loo_min=min(loo,default=None),loo_max=max(loo,default=None))


def main(folder):
    pairs,excluded,metadata=match(folder)
    contrasts=[r for mode in ('primary','alternate','final921') for r in contrast(pairs,mode)]
    for name,table in [('pairs',pairs),('metadata',metadata),('exclusions',excluded),('contrasts',contrasts),
                       ('summary',list(summarize(contrasts)))]:
        save('calendar_'+name+'.csv',[{k:round(v,6) if isinstance(v,float) else v
                                       for k,v in row.items()} for row in table])


if __name__=='__main__':
    main(Path(sys.argv[1]))
