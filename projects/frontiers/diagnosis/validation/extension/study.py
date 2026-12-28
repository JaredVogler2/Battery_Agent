"""F16 extension. Deterministic offline analysis on derived CALCE checkpoints."""
from collections import defaultdict
import csv
from math import fsum
from statistics import median
from source import HERE,manifest
from extract import check
from intervals import Step,solve,combine,minimum_capacity,first_exclusion,witness

THRESHOLDS=(5,10,20,50)
CASES=('primary','point','rated','wide','trapezoid','current_hull','voltage_range','offset_3')
CAP={'rated':1100.,'wide':1650.}


def records():
    history=defaultdict(list)
    audit={}
    for name in ('integrity','segments'):
        with (HERE/(name+'.csv')).open() as f:
            for r in csv.DictReader(f):
                key=int(r.pop('cell')),int(r.pop('pos'))
                row={k:float(u) if u else None for k,u in r.items()}
                if name=='integrity':
                    audit[key]=row
                else:
                    history[key].append(row)
    for r in manifest():
        key=int(r['cell']),int(r['pos'])
        info=audit[key]
        meta={k:r[k] for k in ('cell','pos','series','cohort')}
        meta['eligible']=int(info['blocks']==1 and info['invalid_blocks']==0)
        rows=history[key]
        if len(rows)!=info['legs']:
            raise ValueError('missing segment')
        yield meta,rows,info


def bounds(row,case='primary'):
    if case not in CASES:
        raise ValueError('unknown sensitivity')
    c=row['charge']
    d=row['discharge']
    h=row['hours']
    j=row['Vh']
    q=c-d
    im,iw=row['integral_mAh'],row['delta_mAh']
    lo=hi=q
    dq=.001*(c+d)+(3. if case=='offset_3' else 1.)*h
    dj=row['delta_Vh']+.003*h
    if case=='point':
        dq=dj=0.
    elif case=='trapezoid':
        lo=hi=im
    elif case=='current_hull':
        lo,hi=min(q,im-iw),max(q,im+iw)
    v0,v1=j-dj,j+dj
    if case=='voltage_range':
        v0,v1=min(v0,2.3*h),max(v1,4.35*h)
    return Step(lo-dq,hi+dq,v0,v1,.01*c+h,h)


def pairs(rows,steps):
    """Adjacent combined charge/discharge pairs, preserving partial edges."""
    matches=[]
    for j,(a,b) in enumerate(zip(rows,rows[1:])):
        if a['leg']==1 and b['leg']==-1:
            c=a['charge']+b['charge']
            d=a['discharge']+b['discharge']
            exp=a['Vh']+b['Vh']
            if min(exp,c,d)<=0:
                raise ValueError('bad charge/discharge pair')
            m=combine(steps[j:j+2])
            matches.append(dict(pair=len(matches)+1,start=j,end=j+2,hours=m.hours,
                                meter_mS=(c-d)/exp,loss_percent=100*(1-d/c),
                                single_upper_mS=(1320.+m.high)/m.vmin))
    return matches


def overview(rows,case):
    history=[bounds(x,case) for x in rows]
    cap=CAP.get(case,1320.)
    result=solve(history,cap)
    bulk=combine(history)
    pair=pairs(rows,history)
    start,elapsed=first_exclusion(history,10.,cap)
    full_high=(cap+bulk.high)/bulk.vmin
    valid=result.high>=0
    if valid and (result.high<10.)!=(start is not None):
        raise ValueError('first crossing disagreement')
    if result.high>full_high+1.e-6:
        raise ValueError('whole-history containment error')
    if abs(result.high)>1.e-6 and (minimum_capacity(history,0)<=cap)!=valid:
        raise ValueError('capacity and feasibility disagreement')
    high=result.high
    nominal_hours=bulk.hours
    blocked=minimum_capacity(history,10.)
    # Most adverse steady hidden supply in mA still ruled out by some interval.
    extra=0.
    p=0.
    for i in range(len(history)):
        p,h=-cap,0.
        for j in range(i,len(history)):
            x=history[j]
            p+=10*x.vmin-x.high
            h+=x.hours
            if h>0 and p>0:
                extra=max(extra,p/h)
    out=dict(case=case,capacity_mAh=cap,segments=len(rows),hours=nominal_hours,
             pairs=len(pair),pair_alerts=sum(x['meter_mS']>=10 for x in pair),
             interior_pairs=len(pair[1:-1]),interior_alerts=sum(x['meter_mS']>=10 for x in pair[1:-1]),
             direct_mS=fsum(r['charge']-r['discharge'] for r in rows)/fsum(r['Vh'] for r in rows),
             compatible=int(valid),whole_upper_mS=full_high,upper_mS=high,upper_span=witness(result.upper_witness),
             max_sink_lower_mS=result.low,lower_span=witness(result.lower_witness),
             max_sink_ok=int(result.feasible()),max_sink_zero=int(result.contains(0.)),
             capacity_at_10_mAh=blocked,additional_inflow_mA=extra,
             exclusion_10_leg=start if valid else None,exclusion_10_h=elapsed if valid else None)
    for target in THRESHOLDS:
        out['exclude_'+str(target)]=int(valid and high<target)
    return out


def groups(rows):
    yield 'all',rows
    for k in ('pilot','transfer'):
        yield k,[x for x in rows if x['cohort']==k]
    for series in range(1,7):
        yield 'type_'+str(series),[x for x in rows if int(x['series'])==series]
    for cell in sorted(set(int(x['cell']) for x in rows)):
        yield 'cell_'+str(cell),[x for x in rows if int(x['cell'])==cell]


def summarize(tag,rr,counts):
    good=[r for r in rr if r['compatible']]
    first=[r['exclusion_10_h'] for r in good if r['exclude_10']]
    def med(values):
        return median(values) if values else None
    def total(k):
        return sum(r[k] for r in rr)
    return dict(group=tag,scheduled=counts[tag],accepted=len(rr),compatible=len(good),
                pairs=total('pairs'),pair_alerts=total('pair_alerts'),
                interior=total('interior_pairs'),interior_alerts=total('interior_alerts'),
                flagged_histories=sum(bool(r['pair_alerts']) for r in rr),
                direct_alerts=sum(r['direct_mS']>=10 for r in rr),
                median_high=med([r['upper_mS'] for r in good]),
                median_whole=med([r['whole_upper_mS'] for r in good]),
                median_ratio=med([r['upper_mS']/r['whole_upper_mS'] for r in good if r['whole_upper_mS']>0]),
                extra_inflow_median=med([r['additional_inflow_mA'] for r in good if r['exclude_10']]),
                ceiling_ok=total('max_sink_ok'),ceiling_zero=total('max_sink_zero'),
                whole_exclude_10=sum(0<=r['whole_upper_mS']<10. for r in rr),
                exclude_5=total('exclude_5'),exclude_10=total('exclude_10'),
                exclude_20=total('exclude_20'),exclude_50=total('exclude_50'),
                time_10_median=med(first),
                alert_and_exclude=sum(r['pair_alerts']>0 and r['exclude_10'] for r in rr),
                individual_reversed=sum(r['pair_alerts'] for r in rr if r['exclude_10']))


def tables():
    cases=[]
    singles=[]
    full=list(records())
    counts={tag:len(r) for tag,r in groups([meta for meta,x,info in full])}
    for meta,rows,info in full:
        if not meta['eligible']:
            continue
        for case in CASES:
            cases.append(dict(**meta,**overview(rows,case)))
        ps=pairs(rows,list(map(bounds,rows)))
        for x in ps:
            singles.append(dict(**meta,**x,central=int(1<x['pair']<len(ps))))
    yield 'pairs',singles
    yield 'limits',[r for r in cases if r['case']=='primary']
    yield 'other_limits',[r for r in cases if r['case']!='primary']
    aggregate=[]
    for case in CASES:
        population=[r for r in cases if r['case']==case]
        for tag,rr in groups(population):
            if case=='primary' or tag in ('all','pilot','transfer'):
                aggregate.append(dict(case=case,**summarize(tag,rr,counts)))
    yield 'summary',aggregate


def verify(write=False):
    for name,rows in tables():
        check(name,rows,write)


if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--write',action='store_true')
    verify(p.parse_args().write)
