"""A46–50. Audit every Samsung rate file, including interrupted and drive-block tests."""
import argparse
from concurrent.futures import ProcessPoolExecutor
import csv
from datetime import datetime
from hashlib import sha256
from pathlib import Path
import re

import numpy as np

import duque_source
import duque_rates_source
from cycling_energy import artifact
from voltage import table


def parse(path,archive):
    from duque_extract import CASES
    cell = CASES[int(archive)]
    folder = int(path.parent.name.removeprefix('Cycle '))
    match = re.fullmatch(r'(.{14})_(\w+)_protocol_(halfC_0.5C_dchg_\(([ab][12]?)\)|'
                         r'OneC_1C_dchg|TwoC_2C_dchg)_IN21700_30T_cycle_#(\d+)',path.stem)
    if not match or match[2]!=cell:
        raise ValueError('unexpected filename '+str(path))
    role = match[4] or ('one' if match[3].startswith('One') else 'two')
    amps = {'one':3.,'two':6.}.get(role,1.5)
    return cell,folder,role,amps,int(match[5])


def read(job):
    from scipy.io import loadmat
    from duque_extract import clocks
    path,archive = job
    cell,folder,role,amps,cycle = parse(path,archive)
    data = loadmat(path,simplify_cells=True)['meas']
    if int(re.search(r'(\d+)$',data['description'])[1])!=cycle:
        raise ValueError('description '+path.name)
    keys = ('Time','Current','Voltage','Power','Ah','Wh','Battery_temp_DegC')
    t,i,v,p,q,w,temp = values = [np.asarray(data[k],dtype=float) for k in keys]
    if (t.ndim!=1 or len(t)<2 or t[0]!=0 or any(x.shape!=t.shape for x in values)
            or len(t)!=len(data['TimeStamp']) or not np.isfinite(values[:-1]).all()
            or v.min()!=v[-1] or v.min()<=0 or i.max()>0):
        raise ValueError('coverage '+path.name)
    # Date-only stamps at midnight omit 12:00:00 AM.
    labels = [z.strip() for z in data['TimeStamp']]
    dates = sum(' ' not in z for z in labels)
    labels = [z if ' ' in z else z+' 12:00:00 AM' for z in labels]
    times = clocks(labels,t,datetime.strptime(path.name[:14],'%m-%d-%y_%H.%M'))
    dt = np.diff(t)
    dev = abs(i+amps)
    bad = []
    for fail,reason in ((dt.min()<=0,'elapsed'),(dt.max()>2,'interval'),
                        (times['wall_max_error_s']>60,'wall'),(dev.max()>.024,'current'),
                        (abs(v[-1]-2.5)>.002,'cutoff'),(v[0]<3.7,'start'),
                        (np.any(np.diff(q)>0) or np.any(np.diff(w)>0),'counter')):
        if fail:
            bad.append(reason)
    h = dt/3600
    j = -i
    right_q,right_w = (float(np.sum(h*x[1:])) for x in (j,j*v))
    trap_q,trap_w = (float(np.sum(h*(x[1:]+x[:-1])/2)) for x in (j,j*v))
    count_q,count_w = float(q[0]-q[-1]),float(w[0]-w[-1])
    if (max(abs(x-count_q) for x in (right_q,trap_q))>.015 or
            max(abs(x-count_w) for x in (right_w,trap_w))>.054):
        bad.append('meter')
    digest = sha256(np.asarray([t,i,v],dtype='<f8').tobytes()).hexdigest()
    a = dict(cell=cell,folder=folder,role=role,cycle=cycle,record=path.name,
             trace_sha256=digest,**times,excluded='|'.join(bad),duplicate_of='',
             date_only=dates,description=data['description'],samples=len(t),duration_s=float(t[-1]),
             min_dt_s=float(dt.min()),max_dt_s=float(dt.max()),nominal_A=amps,
             max_delta_A=float(dev.max()),max_A=float(i.max()),off_samples=int(sum(dev>.024)),
             power_error_W=float(np.max(abs(p-i*v))),first_V=float(v[0]),last_V=float(v[-1]),
             max_V=float(v.max()),start_C=float(temp[0]) if np.isfinite(temp[0]) else '',
             end_C=float(temp[-1]) if np.isfinite(temp[-1]) else '',
             bad_temp=int(np.sum(~np.isfinite(temp)|(temp<5)|(temp>50))),
             right_Ah=right_q,right_Wh=right_w,right_Vh=float(np.sum(h*v[1:])),
             trapezoid_Ah=trap_q,trapezoid_Wh=trap_w,counter_Ah=count_q,counter_Wh=count_w)
    if bad or role.startswith('b'):
        return a,None
    return a,np.stack([h,j[1:],v[1:],temp[1:]])


def load(raw):
    paths = []
    for module in (duque_source,duque_rates_source):
        module.fetch(raw,offline=True)
        with module.MANIFEST.open() as stream:
            paths.extend((raw/r['archive']/r['name'],r['archive']) for r in csv.DictReader(stream,delimiter='\t'))
    if len(set(p.name for p,_ in paths))!=1713:
        raise ValueError('duplicate names')
    with ProcessPoolExecutor(4) as pool:
        rows = list(pool.map(read,sorted(paths),chunksize=8))
    first = {}
    audit,curves = [],{}
    previous = {}
    original = {r['record']:r for r in table('duque_audit')}
    for r,d in sorted(rows,key=lambda x:(x[0]['cell'],x[0]['start'],x[0]['role'])):
        k = r['trace_sha256']
        cell = r['cell']
        audit.append(r)
        if k in first:
            if any(r[z]!=first[k][z] for z in ('cell','cycle','start','end','folder','nominal_A')):
                raise ValueError('identity mismatch')
            r['duplicate_of'] = first[k]['record']
            continue
        first[k] = r
        if previous.get(cell,'')>=r['start']:
            raise ValueError('overlap '+r['record'])
        previous[cell] = r['end']
        if r['role']=='one':
            old = original.pop(r['record'])
            if k!=old['trace_sha256'] or any(abs(r[z]-float(old[z]))>1e-8 for z in ('right_Ah','right_Wh')):
                raise ValueError('A42 mismatch')
        if d is not None:
            curves[r['record']] = d
    if original or len(first)!=1712:
        raise ValueError('inventory changed')
    return audit,curves

def pair(a,b,curves):
    """Energy difference on shared delivered charge and on the remaining tail."""
    def path(r):
        h,j,v,_ = curves[r['record']]
        return np.cumsum(h*j),np.cumsum(h*j*v)
    q0,w0 = path(a)
    q1,w1 = path(b)
    common = min(q0[-1],q1[-1])
    w = float(np.interp(common,q0,w0)-np.interp(common,q1,w1))
    return float(common),w,float(w0[-1]-w1[-1]-w)


def decomposition(audit,curves):
    from rate_visits import cohorts
    for name,cell,batch in cohorts(audit):
        if name!='primary':
            continue
        baseline = batch[0][1]
        for _,v in batch:
            row = dict(cell=cell,folder=v['one']['folder'],cycle=v['one']['cycle'])
            for tag,a,b in (('rates',v['half'],v['two']),('half',baseline['half'],v['half']),
                            ('two',baseline['two'],v['two'])):
                x,w,t = pair(a,b,curves)
                row.update({tag+'_x_Ah':x,tag+'_shared_Wh':w,tag+'_tail_Wh':t})
            yield row


def reports(audit,curves,write):
    from charge_prefix import prefixes
    artifact('audit',audit,write,'rates')
    artifact('parts',list(decomposition(audit,curves)),write,'rates')
    result = []
    for r in audit:
        if r['record'] in curves:
            for row in prefixes(curves[r['record']]):
                result.append(dict(cell=r['cell'],folder=r['folder'],role=r['role'],
                                   record=r['record'],**row))
    artifact('prefix',result,write,'rates')
    print('Verified',len(audit),'exports and',len(result),'fixed-charge prefix rows.')


if __name__=='__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--raw',required=True,type=Path)
    p.add_argument('--write',action='store_true')
    args = p.parse_args()
    reports(*load(args.raw),args.write)
