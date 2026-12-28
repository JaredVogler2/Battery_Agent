"""Aggregate CALCE data at charge and discharge checkpoints. Raw replay only."""
import argparse
import csv
import io
import os
from datetime import datetime
from math import fsum
from source import HERE,manifest,path_for

HEADER=('Data_Point','Test_Time(s)','Date_Time','Step_Time(s)','Step_Index','Cycle_Index',
        'Current(A)','Voltage(V)','Charge_Capacity(Ah)','Discharge_Capacity(Ah)')


def history(path):
    import numpy as np
    from openpyxl import load_workbook
    book=load_workbook(path,read_only=True,data_only=True)
    numbers=[]
    clocks=[]
    ends=[]
    try:
        for sheet in book.worksheets:
            if not sheet.title.startswith('Channel_'):
                continue
            values=sheet.iter_rows(max_col=10,values_only=True)
            if tuple(next(values))!=HEADER:
                raise ValueError('schema '+str(path))
            for row in values:
                if all(x is None for x in row):
                    continue
                stamp=row[2]
                if not isinstance(stamp,datetime):
                    raise ValueError('time field '+repr(stamp))
                clocks.append(stamp)
                numbers.append(row[:2]+row[3:])
            ends.append(len(numbers))
    finally:
        book.close()
    m=np.array(numbers,dtype=float)
    if len(m)<2 or not np.isfinite(m).all() or m.shape[1]!=9:
        raise ValueError('missing data '+str(path))
    wall=np.asarray([(x-clocks[0]).total_seconds() for x in clocks])
    return m.T,wall,ends


def significant(t,step,cycle,c,d):
    """Ends of combined active legs. Return checkpoints and signed leg labels."""
    import numpy as np
    starts=[0,*(np.flatnonzero((np.diff(step)!=0)|(np.diff(cycle)!=0))+1),len(t)]
    chunks=[]
    for left,right in zip(starts,starts[1:]):
        a,b=max(0,left-1),right-1
        if b<=a:
            continue
        q=1000*((c[b]-c[a])-(d[b]-d[a]))
        if abs(q)<10:
            continue
        direction=1 if q>0 else -1
        if chunks and chunks[-1][1]==direction:
            chunks[-1]=(b,direction)
        else:
            chunks.append((b,direction))
    if not chunks or chunks[-1][0]!=len(t)-1:
        chunks.append((len(t)-1,0))
    return chunks


def checkpoint(data):
    """All elapsed intervals from the first recorded sample through the last."""
    import numpy as np
    ix,t,st,step,cycle,i,v,c,d=data
    h=np.diff(t)/3600
    if min(h)<0 or min(np.diff(c))<0 or min(np.diff(d))<0 or min(v)<=0:
        raise ValueError('invalid history')
    left=0
    for k,(right,label) in enumerate(significant(t,step,cycle,c,d),1):
        a=slice(left,right)
        b=slice(left+1,right+1)
        im=1000*fsum(h[a]*(i[a]+i[b])*.5)
        iw=1000*fsum(h[a]*np.abs(i[b]-i[a])*.5)
        vm=fsum(h[a]*(v[a]+v[b])*.5)
        vw=fsum(h[a]*np.abs(v[b]-v[a])*.5)
        yield dict(checkpoint=k,leg=label,end_row=int(ix[right]),hours=float((t[right]-t[left])/3600),
                   charge=float(1000*(c[right]-c[left])),discharge=float(1000*(d[right]-d[left])),
                   integral_mAh=im,delta_mAh=iw,Vh=vm,delta_Vh=vw)
        left=right


def process(row,folder):
    import numpy as np
    path=path_for(folder,row)
    data,wall,sheets=history(path)
    ix,t,st,step,cycle,i,v,c,d=data
    raw_rows=len(t)
    repeats=(np.diff(wall)==0)&(np.diff(data,axis=1)==0).all(axis=0)
    keep=np.r_[True,~repeats]
    data,wall=data[:,keep],wall[keep]
    ix,t,st,step,cycle,i,v,c,d=data
    dt=np.diff(t)
    breaks=(np.diff(ix)!=1)|(dt<0)|(np.diff(c)<0)|(np.diff(d)<0)
    split=[0,*(np.flatnonzero(breaks)+1),len(t)]
    stats=dict(rows=raw_rows,repeats=int(sum(repeats)),sheets=len(sheets),points_skipped=int(sum(np.diff(ix)!=1)),
               counter_resets=int(sum((np.diff(c)<0)|(np.diff(d)<0))),
               reversals=int(sum(dt<0)),zero_time=int(sum(dt==0)),largest_step_s=float(max(dt)),
               wall_drift_s=float(wall[-1]-(t[-1]-t[0])),
               largest_wall_jump_s=float(max(abs(np.diff(wall)-dt))),
               min_V=float(min(v)),max_V=float(max(v)),blocks=len(split)-1,invalid_blocks=0)
    entries=[]
    for n,(a,b) in enumerate(zip(split,split[1:]),1):
        if b-a<2 or min(v[a:b])<=0:
            stats["invalid_blocks"]+=1
            continue
        entries.extend(dict(block=n,**r) for r in checkpoint(data[:,a:b]))
    stats['legs']=len(entries)
    stats['bad_current_envelope']=sum(
        abs(r['integral_mAh']-r['charge']+r['discharge'])>r['delta_mAh']+.001 for r in entries)
    stats['counter_net_mAh']=fsum(r['charge']-r['discharge'] for r in entries)
    stats['integral_net_mAh']=fsum(r['integral_mAh'] for r in entries)
    stats['max_leg_error_mAh']=max((abs(r['integral_mAh']-r['charge']+r['discharge']) for r in entries),default=None)
    return stats,entries


def rounded(rows):
    text=io.StringIO()
    writer=csv.DictWriter(text,fieldnames=list(rows[0]),lineterminator='\n')
    writer.writeheader()
    for row in rows:
        writer.writerow({k:format(x,'.9f') if isinstance(x,float) else x for k,x in row.items()})
    return text.getvalue()


def check(name,rows,write=False):
    table=HERE/(name+'.csv')
    text=rounded(rows)
    if write:
        table.write_text(text)
    elif table.read_text()!=text:
        raise ValueError('stale '+name)
    print(name,len(rows),flush=True)


def verify(folder,write=False):
    audits=[]
    segments=[]
    for row in manifest():
        key={k:row[k] for k in ('cell','pos')}
        stats,entries=process(row,folder)
        audits.append(dict(**key,**stats))
        segments.extend(dict(**key,**entry) for entry in entries)
        print(row['name'],stats['rows'],len(entries),stats['blocks'],flush=True)
    check('integrity',audits,write)
    check('segments',segments,write)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('folder',nargs='?',default=os.environ.get('CALCE_CS2'))
    p.add_argument('--write',action='store_true')
    args=p.parse_args()
    if not args.folder:
        p.error('supply CALCE_CS2 or workbook folder')
    verify(args.folder,args.write)
