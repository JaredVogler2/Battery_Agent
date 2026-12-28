"""Post hoc bounds on the historical peak and audit against simple cutoffs."""
from statistics import median
from math import fsum
import argparse
from intervals import solve,minimum_capacity
from extract import check
from study import records,bounds,pairs
from schedule import cui_steps,cui_data


def peak_prefix(steps,cap):
    """Smallest upper envelope of *variable* extra conductance permitting
    every prefix inventory. A zero minimum loss at each step is allowed.
    """
    if minimum_capacity(steps,0.)>cap:
        raise ValueError('inconsistent even with no extra load')
    peak=0.
    for right in range(1,len(steps)+1):
        q,v=-cap,0.
        for left in reversed(range(right)):
            x=steps[left]
            q+=x.low-x.sink
            v+=x.vmax
            if v<=0:
                raise ValueError('need positive voltage-time exposure')
            peak=max(peak,q/v)
        yield peak


def score(source,cell,pos,group,steps,cap,bulk,per_pair,nominal=None):
    curve=list(peak_prefix(steps,cap))
    if abs(curve[-1]-solve(steps,cap).low)>1.e-6:
        raise ValueError('peak vs forward discrepancy')
    result=dict(source=source,cell=cell,pos=pos,group=group,steps=len(steps),
                full_meter_mS=bulk,largest_pair_mS=max(per_pair),
                history_peak_floor_mS=curve[-1],peak_at_18_mS=None,
                peak_at_26_mS=None,first_11_episode=None,first_11_leg=None,
                first_excess_episode=None,maximum_prefix_excess_mS=None)
    if nominal is not None:
        # The cycle's label is active on both legs.
        if len(curve)!=56 or len(nominal)!=28:
            raise ValueError('full Cui history only')
        result.update(peak_at_18_mS=curve[35],peak_at_26_mS=curve[51])
        j=next((k for k,value in enumerate(curve) if value>11.),None)
        if j is not None:
            result.update(first_11_episode=j//2+1,first_11_leg='charge' if j%2==0 else 'discharge')
        discrepancy=[value-max(nominal[:k//2+1]) for k,value in enumerate(curve)]
        result['maximum_prefix_excess_mS']=max(discrepancy)
        result['first_excess_episode']=next((k//2+1 for k,r in enumerate(discrepancy) if r>1.e-7),None)
    return result


def tables():
    summary=[]
    for meta,rows,a in records():
        if meta['eligible']:
            steps=[bounds(r) for r in rows]
            bulk=fsum(r['charge']-r['discharge'] for r in rows)/fsum(r['Vh'] for r in rows)
            indiv=[p['meter_mS'] for p in pairs(rows,steps)]
            summary.append(score('CALCE',meta['cell'],meta['pos'],'type_'+meta['series'],steps,1320.,bulk,indiv))
    for cell,rr in sorted(cui_data().items()):
        if len(rr)!=28:
            continue
        code=rr[0]['group']
        cap=1.2*(2400 if '523' in code else 2700)
        s=[x for x,c in cui_steps(rr,'anonymous')]
        nominal=[1000/int(r['slot']) if int(r['shunt']) else 0. for r in rr]
        net=[float(r['net_mAh']) for r in rr]
        volt=[float(r['volt_hours']) for r in rr]
        summary.append(score('Cui',cell,'',code,s,cap,fsum(net)/fsum(volt),
                             [x/y for x,y in zip(net,volt)],nominal))
    yield 'peaks',summary
    # This optimistic comparison uses all 63 CALCE labels to pick thresholds.
    # No inference on new sites follows from these counts.
    controls=[r for r in summary if r['source']=='CALCE']
    labeled=[r for r in summary if r['source']=='Cui']
    grouped=[]
    for key in ('full_meter_mS','largest_pair_mS','history_peak_floor_mS'):
        cut=max(r[key] for r in controls)
        for label,value in [('ordinary_max',cut),('fixed_11',11.)]:
            grouped.append(dict(method=key,cutoff=label,value_mS=value,
                  ordinary_total=len(controls),ordinary_above=sum(r[key]>value for r in controls),
                  alternate_total=len(labeled),alternate_above=sum(r[key]>value for r in labeled),
                  min_alternate_mS=min(r[key] for r in labeled),median_alternate_mS=median(r[key] for r in labeled)))
    yield 'cutoffs',grouped


def verify(write=False):
    for name,rows in tables():
        check(name,rows,write)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--write',action='store_true')
    verify(p.parse_args().write)
