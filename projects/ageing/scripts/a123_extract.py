"""A31–32. Reconstruct A123 net delivered Wh for each complete long pause.

Data source https://doi.org/10.5683/SP3/23MFNE (Borealis v1.1, CC BY-SA 4.0).
"""
import argparse
from concurrent.futures import ProcessPoolExecutor
import csv
from datetime import datetime
from hashlib import sha256
from itertools import groupby
import math
from pathlib import Path
import re

from borealis import MANIFEST, path_for
from cycling_energy import artifact

MAIN = 'HPPC_Multi_Pulse_A12'
RETURN = 'HPPC_4pulse_Return'
SERIALS = {'652693':'SN1140','652694':'SN0756','652727':'SN0030'}


def stamp(s):
    return datetime.strptime(s,'%m/%d/%Y %I:%M:%S %p').isoformat()


def seconds(s):
    h,m,t = s.split(':')
    return int(h)*3600+int(m)*60+float(t)


def read(job):
    folder, info = job
    path = path_for(folder,info)
    raw = path.read_bytes()
    if len(raw)!=int(info['bytes']) or sha256(raw).hexdigest()!=info['sha256']:
        raise ValueError('changed file '+str(path))
    pos = raw.index(b'Time Stamp,')
    meta = dict(r[:2] for r in csv.reader(raw[:pos].decode('latin1').splitlines()) if len(r)>=2)
    cell = re.search(r'SN[0-9]+', meta['Battery Name'])[0]
    cycle = int(path.parent.name.split()[-1])
    body = raw[pos:]
    rows = csv.reader(body.decode('latin1').splitlines())
    if next(rows)[:13] != ['Time Stamp','Step','Status','Prog Time','Step Time','Cycle',
                           'Cycle Level','Procedure','Voltage','Current','Temperature','Capacity','WhAccu']:
        raise ValueError('changed header')
    if next(rows)[8:13] != ['[V]','[A]','[C]','[Ah]','[Wh]']:
        raise ValueError('changed units')
    uid = cell+'_'+meta['Measurement ID']
    prev_t = None
    n = flags = repeated = rollback = negative_step = single = 0
    main_Wh = sum_Ah = sum_Wh = 0.
    pauses = []
    messages = []
    previous = None
    def readings():
        for row in rows:
            if row[2]=='MSG':
                messages.append(row[8])
            else:
                yield row
    for (proc,step), batch in groupby(readings(),key=lambda r:(r[7],int(r[1]))):
        if proc not in (MAIN,RETURN):
            raise ValueError((path,proc))
        prior_s = 0.
        count = 0
        max_current = 0.
        step_Wh = 0.
        for row in batch:
            t, s = seconds(row[3]),seconds(row[4])
            v,i,temp,ah,wh = map(float,row[8:13])
            if not all(map(math.isfinite,(v,i,temp,ah,wh,s,t))):
                raise ValueError('invalid data')
            if not n:
                first = row
            flags += '*' in row[2]
            if prev_t is not None:
                repeated += t==prev_t
                rollback += t<prev_t
            dt = s-prior_s
            negative_step += dt<0
            sum_Ah -= dt*i/3600
            sum_Wh -= dt*v*i/3600
            step_Wh -= dt*v*i/3600
            max_current = max(max_current,abs(i))
            if not count:
                initial = row
            count += 1
            n += 1
            prior_s,prev_t = s,t
        if proc==MAIN and row[2].startswith('DCH'):
            main_Wh += step_Wh
        single += count==1 and max_current>0
        if proc==MAIN and step in (7,13,19) and row[2].startswith('PAU') and abs(s-1800)<1:
            if max_current!=0:
                raise ValueError('nonzero rest current')
            if previous and previous[:2]==(MAIN,step-1):
                if (not previous[4].startswith('DCH') or previous[3]<=0 or
                        abs(seconds(initial[4])-10)>=.25 or
                        abs(seconds(initial[3])-previous[5]-10)>=.25 or
                        abs(t-previous[5]-1800)>=1):
                    raise ValueError('discharge or rest timing mismatch')
                pauses.append(dict(record=uid,cell=cell,cycle=cycle,pulse=len(pauses)+1,
                                   step=step,preceding_s=previous[2],preceding_Wh=previous[3],
                                   first_s=seconds(initial[4]),end_s=s,V_10=initial[8],V_end=row[8],
                                   first_C=initial[10],end_C=row[10],counter_Wh=wh,counter_Ah=ah,
                                   partial_Wh=sum_Wh,partial_Ah=sum_Ah,main_Wh=main_Wh))
        previous = (proc,step,s,step_Wh,row[2],t)
    for p in pauses:
        p.update(actual=p['counter_Wh']-wh, delivered_Ah=p['counter_Ah']-ah,
                 integral_Wh=sum_Wh-p.pop('partial_Wh'),integral_Ah=sum_Ah-p.pop('partial_Ah'),
                 main_Wh=main_Wh-p['main_Wh'])
    diff_Wh = max((abs(p['actual']-p['integral_Wh']) for p in pauses),default=0.)
    diff_Ah = max((abs(p['delivered_Ah']-p['integral_Ah']) for p in pauses),default=0.)
    complete = (first[7]==RETURN and first[1]=='1' and seconds(first[4])<1
                and proc==MAIN and step==25 and abs(s-10)<1)
    audit = dict(archive=info['archive'],name=info['name'],record=uid,cycle=cycle,cell=cell,
                 folder_match=cell==SERIALS[info['archive']],body_sha256=sha256(body).hexdigest(),
                 start=stamp(first[0]),end=stamp(row[0]),first_step=first[1],last_step=row[1],
                 program_s=prev_t-seconds(first[3]),rows=n,rests=len(pauses),flagged_rows=flags,
                 messages="|".join(messages), repeated_time=repeated,backwards=rollback,negative_step=negative_step,
                 single_active=single,complete=complete,end_Wh=wh,end_Ah=ah,
                 max_diff_Wh=diff_Wh,max_diff_Ah=diff_Ah,
                 meter_ok=diff_Wh<=.04 and diff_Ah<=.0125)
    return audit,pauses


def run(folder,write=False):
    with MANIFEST.open() as f:
        entries = list(csv.DictReader(f,delimiter='\t'))
    if len(entries)!=118:
        raise ValueError('inventory')
    seen, tests, extracts = {}, [], []
    with ProcessPoolExecutor(max_workers=3) as pool:
        for audit,rows in pool.map(read,[(folder,r) for r in entries]):
            digest = audit['body_sha256']
            audit['duplicate_of'] = seen.get(digest,'')
            if not audit['duplicate_of']:
                if not audit['folder_match'] or audit['record'] in seen.values():
                    raise ValueError('conflicting cell or duplicate ID')
                seen[digest] = audit['record']
                extracts.extend(rows)
            tests.append(audit)
    artifact('audit',tests,write,'a123')
    artifact('inputs',extracts,write,'a123')
    print('Checked',len(entries),'exports,',len(seen),'unique tables and',len(extracts),'pauses.')


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--raw',type=Path,required=True)
    parser.add_argument('--write',action='store_true')
    args = parser.parse_args()
    run(args.raw,args.write)
