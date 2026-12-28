"""Secondary consistency and blinded zero-bypass tests. Original labels are
used only for scheduled dose, never for the zero-load statistic.
"""
from collections import defaultdict
from statistics import median
from math import inf
import argparse
import csv
from extract import check
from source import HERE
from intervals import Step,solve,combine,minimum_capacity,witness
from study import records,bounds
from cui_source import original,PARENT


def cui_data():
    prev={**original(),**original('random_')}
    clocks={}
    for prefix in ('','random_'):
        with (PARENT/(prefix+'clocks.csv')).open() as f:
            for r in csv.DictReader(f):
                key=tuple(int(r[k]) for k in ('cell','slot','shunt'))
                clocks[key]=r
    result=defaultdict(list)
    with (HERE/'cui_legs.csv').open() as f:
        for r in csv.DictReader(f):
            key=tuple(int(r[k]) for k in ('cell','slot','shunt'))
            cr=prev[key]
            record={**cr,**r,**clocks[key]}
            result[key[0]].append(record)
    if sum(map(len,result.values()))!=len(prev):
        raise ValueError('missing repeated file')
    return result


def cui_steps(raw,dose=True,resistance=0.,added=0.):
    """Build (step, gross inflow) pairs from two anonymous phase integrals.
    dose=False removes all exposures. The value "anonymous" keeps voltage
    integrals with no reference to shunt labels.
    """
    steps=[]
    for r in raw:
        if dose=='anonymous':
            g=1.
        else:
            g=1000/int(r['slot']) if dose and int(r['shunt']) else 0.
        def real(k):
            return float(r[k])
        c=real('charge_mAh')
        vh=real('charge_Vh')
        hc=real('charge_h')
        for name,q,j,h in (('charge',c,vh,hc),
                ('load',real('net_mAh')-c,real('volt_hours')-vh,real('active_h')-hc)):
            gross=real(name+'_total_mAh')
            incoming=(gross+q)*.5
            if incoming<-.00001 or gross+.00001<abs(q):
                raise ValueError('inconsistent gross charge')
            incoming=max(0.,incoming)
            width=real(name+'_box_mAh')
            dq=.001*gross+1.001*width+h
            dj=real(name+'_delta_Vh')+.003*h
            # Stress allowance is for all unrecorded consumption including gaps.
            budget=.01*incoming+h+added/2
            step=Step(q-dq,q+dq,g*(j-dj)/(1+resistance),
                      g*(j+dj)/(1-resistance),budget,h)
            steps.append((step,incoming))
    return steps


def allowance(steps,capacity):
    """Smallest extra percent of charge throughput beyond the side current
    of 1 mA consistent with an unlabelled zero-bypass hypothesis.
    """
    if minimum_capacity([x for x,c in steps],0.)>capacity:
        return None
    best=0.
    for i in range(len(steps)):
        low=-capacity
        charge=0.
        for j in range(i,len(steps)):
            x,c=steps[j]
            low+=x.low-x.hours
            charge+=c
            if low>0:
                if charge==0:
                    return inf
                best=max(best,100*low/charge)
    return best


def cui_score(cell,raw,level,cap_factor,dr=0.,extra=0.):
    code=raw[0]['group']
    cap=(2400 if '523' in code else 2700)*cap_factor
    rows=cui_steps(raw,resistance=dr,added=extra)
    phases=[x for x,c in rows]
    if len(phases)!=56:
        raise ValueError('incomplete')
    hist=phases if level=='phase' else [combine(phases[i:i+2]) for i in range(0,56,2)]
    c=solve(hist,cap)
    return dict(cell=cell,group=code,grid=level,cap_factor=cap_factor,
                resistor_error=dr,extra_mAh=extra,high=c.high,high_span=witness(c.upper_witness),
                unlimited_ok=int(c.high>=0),unlimited_nominal=int(c.high>=1),
                need_at_one_mAh=minimum_capacity(hist,1.),
                low=c.low,low_span=witness(c.lower_witness),
                ceiling_ok=int(c.feasible()),ceiling_nominal=int(c.contains(1.)),
                ceiling_zero=int(c.contains(0.)))


def blind(meta,steps,cap):
    # Operates without conductance, slot order is the actual test chronology.
    if any(x.vmax for x,c in steps):
        raise ValueError('blinded test requires removal of exposures')
    required=allowance(steps,cap)
    c=solve([x for x,i in steps],cap)
    if required is not None and abs(required-1)>1e-6 and c.contains(0.)!=(required<=1.):
        raise ValueError('fractional check failed')
    return dict(**meta,capacity_mAh=cap,steps=len(steps),feasible=int(required is not None),
                min_consumption_pct=required,
                **{key:int(required is not None and required>threshold+1e-7)
                   for key,threshold in [('above_0',0),('above_half',.5),('above_1',1),('above_2',2)]})


def zero_exposure(x):
    return Step(x.low,x.high,0.,0.,x.sink,x.hours)


def tables():
    scores=[]
    detector=[]
    data=cui_data()
    for m,rows,a in records():
        if m['eligible']:
            meta=dict(source='CALCE',cell=m['cell'],pos=m['pos'],group='type_'+m['series'])
            detector.append(blind(meta,[(zero_exposure(bounds(x)),x['charge']) for x in rows],1320.))
    for cell,raw in sorted(data.items()):
        if len(raw)!=28:
            continue
        for level,scale,dr,extra in [('cycle',1.2,0.,0.),('phase',1.2,0.,0.),
                  ('phase',1.,0.,0.),('phase',1.5,0.,0.),('phase',1.2,.05,0.),
                  ('phase',1.2,0.,25.),('phase',1.2,0.,100.)]:
            scores.append(cui_score(cell,raw,level,scale,dr,extra))
        meta=dict(source='Cui',cell=cell,pos='',group=raw[0]['group'])
        cap=2880. if '523' in meta['group'] else 3240.
        detector.append(blind(meta,cui_steps(raw,dose=False),cap))
    yield 'schedule',scores
    yield 'blind',detector
    comparisons=[]
    for tag in ('CALCE','Cui'):
        rows=[r for r in detector if r['source']==tag]
        for group in ['all']+sorted(set(r['group'] for r in rows)):
            b=[r for r in rows if group=='all' or group==r['group']]
            valid=[r['min_consumption_pct'] for r in b if r['feasible']]
            counts={k:sum(r[k] for r in b) for k in ('above_0','above_half','above_1','above_2')}
            comparisons.append(dict(source=tag,group=group,n=len(b),valid=len(valid),**counts,
                  median_allowance_pct=median(valid) if valid else None,
                  max_allowance_pct=max(valid) if valid else None))
    yield 'blind_summary',comparisons
    grouped=defaultdict(list)
    for r in scores:
        k=tuple(r[j] for j in ('grid','cap_factor','resistor_error','extra_mAh'))
        grouped[k].append(r)
    summary=[]
    for k,rows in grouped.items():
        for group in ['all']+sorted(set(r['group'] for r in rows)):
            b=[r for r in rows if group=='all' or group==r['group']]
            counts={j:sum(r[j] for r in b) for j in ('unlimited_ok','unlimited_nominal',
                    'ceiling_ok','ceiling_nominal','ceiling_zero')}
            summary.append(dict(grid=k[0],cap_factor=k[1],resistor_error=k[2],
                   extra_mAh=k[3],group=group,n=len(b),**counts,
                   median_upper=median(r['high'] for r in b),
                   median_lower=median(r['low'] for r in b)))
    yield 'schedule_summary',summary


def verify(write=False):
    for key,rows in tables():
        check(key,rows,write)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write',action='store_true')
    verify(parser.parse_args().write)
