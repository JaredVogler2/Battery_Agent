"""A15 / A17 / A64. Small, independent clock and charge check on six TUM files."""
from bisect import bisect_left
import csv
from datetime import datetime, timedelta
from hashlib import sha3_512
import io
import json
from pathlib import Path
from statistics import mean
from urllib.request import Request, urlopen

HERE = Path(__file__).resolve().parent
RESULTS = HERE.parents[1]/'projects'/'ageing'/'results'
SNAPSHOT = HERE/'ageing_clock.json'
URL = 'https://dataserv.ub.tum.de/public.php/dav/files/m1840745/'
IDS = (9339,9386,9494,9360,9496,9552)


def read(name):
    with (RESULTS/(name+'.csv')).open() as f:
        yield from csv.DictReader(f)


def source(n, root):
    item, = (r for tab in ('availability_inputs','cycling_inputs','repeat_inputs') for r in read(tab)
             if r['cohort']=='cycling' and r['record'].endswith('__%d.txt'%n))
    name = item['record']
    if root:
        data = (root/name).read_bytes()
    else:
        path, = (r['path'][:-3]+'txt' for r in read('folds') if Path(r['path']).stem+'.txt'==name)
        with urlopen(Request(URL+path,headers={'X-Requested-With':'XMLHttpRequest'}),timeout=90) as r:
            data = r.read(30_000_000)
    if sha3_512(data).hexdigest()!=item['sha3_512']:
        raise ValueError(name)
    return item,io.TextIOWrapper(io.BytesIO(data), encoding='latin1')


def extract(n,root):
    item,stream=source(n,root)
    head={}
    for line in stream:
        if line.startswith('~Time['):
            break
        k,_,value=line.strip()[1:].partition(': ')
        head[k]=value
    start,end=[datetime.strptime(head[k+' of Test'],'%d.%m.%Y %H:%M:%S') for k in ('Start','End')]
    assert (start.isoformat(),end.isoformat(),head['Testchannel'])==(item['start'],item['end'],item['channel'])
    assert line.split()[:7]==['~Time[h]','DataSet','t-Step[h]','Line','Command','U[V]','I[A]']
    steps = {}
    before = None
    events=[]
    qlist,vlist=[],[]
    for raw in stream:
        row=raw.strip().split('\t')
        number=int(row[3])
        if before and before[1]==row[1]:
            assert before[3]==row[3]
            events.append(dict(line=number,sample=int(row[1]),states=[int(r[16]) for r in (before,row)],
                t_s=round(3600*float(row[0]),6),delta_mV=round(1000*(float(row[5])-float(before[5])),5),
                rollback_mAh=round(1000*(float(row[10])-float(before[10])),6)))
        before=row
        if number not in (11,12,56):
            continue
        q,w,last=steps.get(number,(0.,0.,0.))
        t,v,i=map(float,(row[2],row[5],row[6]))
        assert t>=last
        dq=-i*(t-last)
        steps[number]=(q+dq,w+v*dq,t)
        if number==56 and n in (9339,9386,9494):
            qlist.append(q+dq)
            vlist.append(v)
    assert all(x<=y for x,y in zip(qlist,qlist[1:]))
    result=dict(file=item['record'],start=item['start'],end=item['end'],channel=item['channel'],
                elapsed_s=round(3600*float(before[0]),5),repeats=events,
                slow_mAh=round(steps[56][0]*1000,5),arrival_mAh=round((steps[11][0]+steps[12][0])*1000,5),
                arrival_Wh=round(steps[11][1]+steps[12][1],7))
    return result,qlist,vlist


def rebuild(root=None):
    records={}
    curves={}
    for n in IDS:
        r,q,v=extract(n,root)
        records[str(n)]=r
        curves[n]=q,v
    rows=[]
    for old,new in ((9339,9386),(9386,9494)):
        q0,v0=curves[old]
        q1,v1=curves[new]
        # Difference of total delivered charges fixes the offset before scoring.
        delta=q0[-1]-q1[-1]
        for a,b in ((20,90),(120,500),(500,1000)):
            def mae(d):
                return round(1000*mean(abs(v0[bisect_left(q0,j/1000+d)]-v1[bisect_left(q1,j/1000)])
                                      for j in range(a,b)),4)
            rows.append(dict(old=old,new=new,start_mAh=a,stop_mAh=b,mae_mV=mae(0.),offset_mae_mV=mae(delta)))
    return dict(files=records,comparison=rows)


def check(data):
    observed=[]
    for key,r in data['files'].items():
        start,end=map(datetime.fromisoformat,(r['start'],r['end']))
        gap=(end-start).total_seconds()-r['elapsed_s']
        print(key, 'header minus timer (s)',round(gap,3),r['repeats'])
        for e in r['repeats']:
            onset=start+timedelta(seconds=e['t_s'])
            observed.append((key,onset))
            print('   start clock',onset,'end clock',onset+timedelta(seconds=gap))
    assert [k for k,t in observed]==['9494','9496']
    assert 4.925 < (observed[0][1]-observed[1][1]).total_seconds() < 4.927
    for row in data['comparison']:
        print(row)


if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser()
    g=p.add_mutually_exclusive_group()
    g.add_argument('--raw',type=Path)
    g.add_argument('--web',action='store_true')
    args=p.parse_args()
    saved=json.loads(SNAPSHOT.read_text())
    if args.web or args.raw:
        if rebuild(args.raw)!=saved:
            raise ValueError('archive mismatch')
    check(saved)
