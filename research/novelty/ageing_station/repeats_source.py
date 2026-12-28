"""Reduce six constant-current and hold pairs in the 251 + 104 selected check-ups."""
import argparse
import csv
from hashlib import sha256,sha3_512
from pathlib import Path
import re
from extract import PIN
from station import HERE,table

CALENDAR='003 007 009 017 027 037 039 042 045 052 059 070 075 079 083 090'.split()


def inventory(folder):
    raw=(folder/'checksums.sha3-512').read_bytes()
    if sha256(raw).hexdigest()!=PIN:
        raise ValueError('publisher manifest')
    return {key.replace(chr(92),'/'):h for h,key in
            (s.split(' *') for s in raw.decode('utf-8-sig').splitlines())}


def find(folder,calendar):
    selected={v['record'] for v in table(HERE,'impact_visits') if v['good_mat']=='1'}
    for k,h in inventory(folder).items():
        path=Path(k)
        if path.name in selected:
            yield 'cyc',folder/path.name,h
        elif '/calendar_ageing/' in k and path.suffix=='.txt' and path.parent.name!='00_neu':
            cell=re.search(r'MJBRe_?(\d{3})',k)
            if not cell or cell[1] not in CALENDAR:
                continue
            rel=path.name if path.parent.name=='10_CheckUp' else path.relative_to(path.parents[1])
            raw=calendar/rel
            yield 'cal',raw if raw.exists() else folder/rel,h


def blocks(data):
    """Keep the arrival discharge and the two passes plus charge before GITT."""
    q=[]
    for line in data.splitlines():
        if line.startswith(b'~Testplan: '):
            plan=line[11:].decode()
        if line.startswith(b'~'):
            continue
        fields=line.split(b'\t')
        t=int(fields[3])
        if t>32:
            break
        if fields[4] not in (b'Charge',b'Discharge'):
            continue
        if not q or q[-1][0]!=t:
            q.append([t,[]])
        q[-1][1].append(fields)
    assert [r[0] for r in q[:10]]==[11,12,14,15,17,18,14,15,17,18]
    assert len(q)==12
    return plan,[r[1] for r in q]


def summarize(path,h):
    data=path.read_bytes()
    if sha3_512(data).hexdigest()!=h:
        raise ValueError(path)
    plan,q=blocks(data)
    row=dict(record=path.name,plan=plan)
    for i,k in enumerate(('arrival','c1','d1','c2','d2','c3')):
        cc,cv=q[2*i:2*i+2]
        q0,q1=cc[0],cc[-1]
        v0,v1=float(q0[5]),float(q1[5])
        z=dict(n=len(cc),t0=float(q0[0]),h=float(q1[2]),Ah=abs(float(q1[10])),V0=v0,V1=v1,
               count=int(q1[15]),hold_Ah=abs(float(cv[-1][10])),hold_h=float(cv[-1][2]))
        row.update({k+'_'+name:round(x,11) for name,x in z.items()})
    return row


def run(folder,calendar,out):
    inputs=list(find(folder,calendar))
    assert len(inputs)==355,(len(inputs),[k for k,path,h in inputs if not path.exists()])
    with out.open('w') as f:
        for j,(mode,path,h) in enumerate(inputs):
            try:
                row=dict(mode=mode,**summarize(path,h))
            except Exception:
                print(path)
                raise
            if not j:
                w=csv.DictWriter(f,fieldnames=row.keys(),lineterminator='\n')
                w.writeheader()
            w.writerow(row)
            if (j+1)%100==0:
                print(j+1,flush=True)


if __name__=='__main__':
    p=argparse.ArgumentParser()
    for name in ('folder','calendar','out'):
        p.add_argument(name,type=Path)
    args=p.parse_args()
    run(args.folder,args.calendar,args.out)
