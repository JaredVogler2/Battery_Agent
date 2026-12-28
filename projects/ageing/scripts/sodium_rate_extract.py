"""A60–63. Fixed recorded spans from the sodium-ion discharge tests and slow charge."""
import argparse
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha3_512
from pathlib import Path

import numpy as np

from availability import inventory
from cycling_energy import artifact, stamp
from voltage import table

ROLES = ('first','second','charge','slow')
LINES = (17,17,54,56)


def read(job):
    folder,ref = job
    raw = (folder/ref['record']).read_bytes()
    if sha3_512(raw).hexdigest()!=ref['sha3_512']:
        raise ValueError('source checksum '+ref['record'])
    prefix,header,body = raw.decode('latin1').partition('~Time[h]')
    meta = dict(row.lstrip('~').split(':',1) for row in prefix.splitlines() if ':' in row)
    serial = meta['Battery serial'].strip().replace('_','')
    heading,_,body = (header+body).partition('\n')
    names = heading.strip().split('\t')
    if ('MJBRe'+serial.removeprefix('MJBRe')!=ref['cell'] or stamp(meta['Start of Test'].strip())!=ref['start'] or
            meta['Testchannel'].strip()!=ref['channel'] or
            [names[k] for k in (2,3,4,5,6,10,13,14,16)]!=
            ['t-Step[h]','Line','Command','U[V]','I[A]','Ah-Step','Wh-Step','T1[°C]','State']):
        raise ValueError('metadata or units '+ref['record'])
    steps,blocks = [],[]
    for row in body.splitlines():
        if not row:
            continue
        fields = row.split('\t',4)
        n = int(fields[3])
        if not steps or steps[-1]!=n:
            steps.append(n)
            if n in LINES:
                blocks.append([])
        if n in LINES:
            f = fields[4].split('\t')
            if f[0]!=('Charge' if n==54 else 'Discharge'):
                raise ValueError('command')
            blocks[-1].append((fields[0],fields[2],f[1],f[2],f[6],f[9],f[10],fields[1],f[12]))
    if steps[-1] in (29,54,56):
        # Keep completed parts and explicitly flag unfinished or missing steps.
        if steps[-1] in (54,56):
            blocks.pop()
            steps.pop()
        while len(blocks)<len(ROLES):
            blocks.append([])
        if [n for n in steps if n in LINES]!=list(LINES[:sum(bool(b) for b in blocks)]):
            raise ValueError('unexpected incomplete steps')
        return [np.array(block,dtype=float).T for block in blocks]
    selected = [n for n in steps if n in LINES]
    if selected!=list(LINES) or any(steps[j-1]!=x-1 or j+1==len(steps) or steps[j+1]!=x+1
                                    for j,x in enumerate(steps) if x in LINES):
        raise ValueError(('unexpected steps',ref['record'],steps))
    return [np.array(block,dtype=float).T for block in blocks]


def integrate(data,role):
    if data.size==0:
        return dict(reason='incomplete'),None
    wall,t,v,i,q,w,temp,ids,state = data
    sign = 1 if role=='charge' else -1
    h = np.diff(t,prepend=0.)
    j = i*sign
    dq = h*j
    dw = v*dq
    if (not np.isfinite(data).all() or min(q[-1]*sign,w[-1]*sign)<=0 or
            v.min()<=0 or wall[0]<0):
        raise ValueError('invalid trace')
    error = 100*max(abs(dq.sum()/q[-1]-sign),abs(dw.sum()/w[-1]-sign))
    clock = abs((wall-wall[0])-(t-t[0])).max()*3600
    target = .625 if role in ('first','second') else .0625
    duration = h.max()*3600
    reasons = []
    for condition,label in ((error>.5,'meter'),(clock>1 or h.min()<0,'clock'),
                            (duration>21,'gap'),(dq.min()<0,'reverse'),
                            (abs(np.median(j)/target-1)>.01,'rate'),
                            (abs(v[-1]-(3.8 if role=='charge' else 1.5))>.02,'endpoint')):
        if condition:
            reasons.append(label)
    row = dict(samples=len(t),Ah=float(dq.sum()),Wh=float(dw.sum()),step_Ah=float(sign*q[-1]),
               step_Wh=float(sign*w[-1]),error_pct=float(error),median_A=float(np.median(j)),
               reverse_mAh=float(-1000*dq[dq<0].sum()),max_step_s=float(duration),
               wall_error_s=float(clock),min_step_s=float(h.min()*3600),
               start_h=float(wall[0]),stop_h=float(wall[-1]),start_C=float(temp[0]),
               end_C=float(temp[-1]),start_V=float(v[0]),end_V=float(v[-1]),reason='|'.join(reasons))
    # Retain the largest signed counter reversal and both neighboring rows.
    reversals = -1000*sign*np.diff(q)
    k = int(np.argmax(reversals))
    row.update(repeated=int((np.diff(ids)==0).sum()),back_mAh=float(max(0,reversals[k])),
               back_step=int(k+1),before_id=int(ids[k]),after_id=int(ids[k+1]),
               before_state=int(state[k]),after_state=int(state[k+1]),
               before_V=float(v[k]),after_V=float(v[k+1]),
               before_A=float(i[k]),after_A=float(i[k+1]),
               before_Ah=float(sign*q[k]),after_Ah=float(sign*q[k+1]),dt_s=float(3600*h[k+1]))
    if reasons:
        return row,None
    # Traverse charge increments from the top. Keep each voltage attached
    # to its own interval, including on the time-reversed slow charge.
    if role=='charge':
        dq,dw = dq[::-1],dw[::-1]
    mask = dq>0
    return row,(np.r_[0.,np.cumsum(dq[mask])],np.r_[0.,np.cumsum(dw[mask])])


def process(ref,data):
    from shift_window import windows
    rows,bounds = [],[]
    end = -1
    for role,step in zip(ROLES,data,strict=True):
        root = dict(record=ref['record'],role=role)
        audit,curve = integrate(step,role)
        if step.size:
            if audit['start_h']<end:
                raise ValueError('overlapping steps')
            end = audit['stop_h']
        rows.append(dict(**root,**audit))
        if curve is not None:
            bounds.extend(dict(**root,**r) for r in windows(curve))
    return rows,bounds


def parse(job):
    return process(job[1],read(job))


def save(results,write):
    old = {(r['record'],r['arm']):r for r in table('sodium_window_audit')}
    rows,bounds = [],[]
    for group,values in results:
        for r in group:
            z = old[r['record'],'1']
            if r['role'] in ('first','second'):
                src = old[r['record'],str(1+int(r['role']=='second'))]
                if abs(r['end_V']-float(src['cutoff_V']))>1e-7:
                    raise ValueError('A39 endpoint disagreement')
            rows.append(dict(cell=z['cell'],protocol=z['protocol'],start=z['start'],channel=z['channel'],
                             paired_exclusion=z['excluded_pair'],**r))
        bounds.extend(values)
    if len(rows)!=4*818:
        raise ValueError('incomplete audit')
    artifact('audit',rows,write,'sodium_rate')
    artifact('windows',bounds,write,'sodium_rate')
    print('Checked',len(rows),'trace slots and',len(bounds),'windows.')


def run(folder,write):
    refs = sorted(inventory()[1],key=lambda r:(r['cell'],r['start']))
    with ProcessPoolExecutor(max_workers=4) as pool:
        save(pool.map(parse,((folder,r) for r in refs),chunksize=3),write)


if __name__=='__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--raw',type=Path,required=True)
    p.add_argument('--write',action='store_true')
    args = p.parse_args()
    run(args.raw,args.write)
