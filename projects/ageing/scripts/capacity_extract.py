"""A34–A35. Audit and integrate A123 capacity checks, Borealis v1.1 CC BY-SA 4.0."""
import argparse
from bisect import bisect_left
from datetime import datetime
import csv
from hashlib import sha256
import math
from pathlib import Path
import re

from a123_extract import SERIALS, stamp, seconds
from borealis import path_for
from borealis_capacity import MANIFEST
from cycling_energy import artifact


def prefix(curve, q):
    """Integrated Wh to q Ah, using the same right-endpoint samples as the total."""
    if not 0<=q<=curve[-1][0]:
        raise ValueError('outside discharge')
    i = bisect_left(curve,q,key=lambda x:x[0])
    x,y,_ = curve[i]
    if x==q:
        return y
    a,b,_ = curve[i-1]
    return b+(y-b)*(q-a)/(x-a)


def read(folder, info):
    path = path_for(folder,info)
    raw = path.read_bytes()
    if sha256(raw).hexdigest()!=info['sha256'] or len(raw)!=int(info['bytes']):
        raise ValueError('source changed')
    at = raw.index(b'Time Stamp,')
    meta = dict(r[:2] for r in csv.reader(raw[:at].decode('latin1').splitlines()) if len(r)>1)
    cell = re.search(r'SN[0-9]+',meta['Battery Name'])[0]
    cycle = int(path.parent.name.split()[-1])
    record = cell+'_'+meta['Measurement ID']
    arm = path.stem[-1]
    if (not meta['Test section'].endswith('Cap_1C'+arm) or
            meta['Measurement ID']!=path.stem.split('_')[0]):
        raise ValueError('measurement identity')
    body = raw[at:]
    it = csv.reader(body.decode('latin1').splitlines())
    if next(it)[:14]!=['Time Stamp','Step','Status','Prog Time','Step Time','Cycle','Cycle Level',
                       'Procedure','Voltage','Current','Temperature','Capacity','WhAccu','Cnt']:
        raise ValueError('header')
    if next(it)[8:13]!=['[V]','[A]','[C]','[Ah]','[Wh]']:
        raise ValueError('units')
    rows,issues = [],[]
    for r in it:
        if r[2] in ('MSG','ERR'):
            issues.append(r[2]+' '+r[8])
        else:
            rows.append(r)
    step = {'a':28,'b':39}[arm]
    if sorted(set(int(r[1]) for r in rows))!=list(range(step-1,step+3)):
        raise ValueError('protocol')
    program = [seconds(r[3]) for r in rows]
    if (any(t<u for t,u in zip(program[1:],program)) or
            any(int(a[1])>int(b[1]) for a,b in zip(rows,rows[1:]))):
        raise ValueError('sequence')
    if len({r[13] for r in rows})!=1:
        raise ValueError('cycle count changed')
    cnt = int(float(rows[0][13]))
    rest = [r for r in rows if int(r[1])!=step]
    active = [r for r in rows if int(r[1])==step]
    if any(r[2]!='PAU' or float(r[9])!=0 for r in rest):
        raise ValueError('unexpected active interval')
    if any(float(r[11]) or float(r[12]) for r in rest if int(r[1])<step):
        raise ValueError('counter origin')
    def wall_time(value):
        if ' ' not in value:  # Cycler omits the time at midnight
            value += ' 12:00:00 AM'
        return datetime.fromisoformat(stamp(value))
    wall = [wall_time(r[0]) for r in active]
    wall_offset = [(w-wall[0]).total_seconds()-seconds(r[4]) for w,r in zip(wall,active)]
    offsets = [seconds(r[3])-seconds(r[4]) for r in active]
    spread = max(wall_offset)-min(wall_offset)
    if not issues and (spread>3 or max(offsets)-min(offsets)>.1):
        raise ValueError(('clock gap',path,spread,max(offsets)-min(offsets)))
    if any(float(r[k])>float(p[k]) for k in (11,12) for p,r in zip(active,active[1:])):
        raise ValueError('counter reset')
    curve = [(0.,0.,float(active[0][8]))]
    peak_dt = peak_deviation = previous = ah = wh = 0.
    for r in active:
        t = seconds(r[4])
        v,i,c,x,y = map(float,r[8:13])
        dt = t-previous
        if (r[2]!='DCH' or dt<0 or i>0 or not all(map(math.isfinite,(v,i,c,x,y,t)))
                or not 0<v<5 or x>0 or y>0):
            raise ValueError('unexpected discharge')
        peak_dt = max(peak_dt,dt)
        peak_deviation = max(peak_deviation,abs(i+2.5))
        ah -= dt*i/3600
        wh -= dt*i*v/3600
        if ah>curve[-1][0]:
            curve.append((ah,wh,v))
        previous = t
    count_Ah,count_Wh = -x,-y
    if not (count_Ah>0 and count_Wh>0 and ah>0 and wh>0):
        raise ValueError('discharge sign')
    end_V = float(active[-1][8])
    if (abs(end_V-2.5)>.005 or peak_dt>10.1 or peak_deviation>.05) and not issues:
        raise ValueError('review current, voltage or clock')
    row = dict(archive=info['archive'],name=info['name'],body_sha256=sha256(body).hexdigest(),
               cell=cell,record=record,arm=arm,cycle=cycle,cnt=cnt,consistent=cycle==cnt,
               start=stamp(rows[0][0]),end=stamp(rows[-1][0]),
               dch_start=stamp(active[0][0]),dch_end=stamp(active[-1][0]),
               duration_s=previous,samples=len(active),max_step_s=peak_dt,max_delta_A=peak_deviation,
               wall_spread_s=spread,program_spread_s=max(offsets)-min(offsets),
               min_V=min(float(r[8]) for r in active),start_C=float(active[0][10]),end_C=float(active[-1][10]),cutoff_V=end_V,
               counter_Ah=count_Ah,counter_Wh=count_Wh,integral_Ah=ah,integral_Wh=wh,
               after_Wh=-float(rows[-1][12]),after_Ah=-float(rows[-1][11]),
               meter_ok=abs(ah-count_Ah)<=.0125 and abs(wh-count_Wh)<=.04,
               warnings='|'.join(issues))
    return row,curve


def extract(folder):
    with MANIFEST.open() as stream:
        entries = list(csv.DictReader(stream,delimiter='\t'))
    if len(entries)!=241:
        raise ValueError('inventory')
    curves,seen,baseline = {},{},{}
    rows = []
    for item in entries:
        r,curve = read(folder,item)
        duplicate = seen.get(r['body_sha256'],'')
        r['duplicate_of'] = duplicate
        rows.append(r)
        if duplicate:
            continue
        key = r['record'],r['arm']
        if key in curves or r['cell']!=SERIALS[r['archive']]:
            raise ValueError('record collision')
        seen[r['body_sha256']] = r['name']
        curves[key] = curve
    for r in rows:
        if not r['duplicate_of'] and r['cycle']==0 and r['consistent']:
            key = r['cell'],r['arm']
            if key in baseline:
                raise ValueError('multiple initial records')
            baseline[key] = curves[r['record'],r['arm']]
    for r in rows:
        d = curves[r['record'],r['arm']]
        ref = baseline[r['cell'],r['arm']]
        q = min(ref[-1][0],d[-1][0])
        r.update(common_Ah=q,common_initial_Wh=prefix(ref,q),common_now_Wh=prefix(d,q))
    return rows,curves


GAIN_PCT = (0,.1,.5,1,2)


def uncertain_prefix(ref,q,pct):
    """Minimum earlier mean voltage under independent per-file current gain errors."""
    p = pct/100
    if not (0<=p<1 and 0<q<ref[-1][0]):
        raise ValueError('expected shorter subsequent discharge')
    lo,hi = q*(1-p)/(1+p),q*(1+p)/(1-p)
    if hi>=ref[-1][0]:
        return None  # equal charge is possible, so strict sign reversal is not forced
    choices = [lo,hi]+[x for x,_,_ in ref if lo<x<hi]
    return min((prefix(ref,x)/x,x) for x in choices)


def alignment(rows,curves):
    base = {(r['cell'],r['arm']):curves[r['record'],r['arm']] for r in rows
            if r['cycle']==0 and r['consistent'] and not r['duplicate_of']}
    for r in rows:
        q = r['integral_Ah']
        ref = base[r['cell'],r['arm']]
        if r['duplicate_of'] or not r['cycle'] or q>=ref[-1][0]:
            continue
        for pct in GAIN_PCT:
            sol = uncertain_prefix(ref,q,pct)
            yield dict(record=r['record'],arm=r['arm'],gain_pct=pct,always_shorter=bool(sol),
                       min_initial_V=sol[0] if sol else '',argmin_Ah=sol[1] if sol else '')


def run(folder,write=False):
    rows,curves = extract(folder)
    artifact('capacity_audit',rows,write,'a123')
    artifact('capacity_alignment',list(alignment(rows,curves)),write,'a123')
    print('Checked',len(rows),'exports and',len(curves),'distinct capacity tables.')


if __name__=='__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--raw',type=Path,required=True)
    p.add_argument('--write',action='store_true')
    args = p.parse_args()
    run(args.raw,args.write)
