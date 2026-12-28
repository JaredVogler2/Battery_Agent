"""Score the frozen duration forecasts. Test the command clock on actual gaps."""
import argparse
import csv
from decimal import Decimal as D
from math import ceil
from statistics import mean,median

from records import HERE,RULES,EXTRA,save,label,check

PLAN=(5460,5520,5460)
VIRTUAL=(5313,5371,5296)
PROCESSING=10


def read(name):
    with (HERE/(name+'.csv')).open() as f:
        return list(csv.DictReader(f))


def difference(t):
    return [b-a for a,b in zip(t,t[1:])]


def variants(rows):
    for v in RULES+EXTRA:
        key=label(v) if v!=24400 else 'duration_s'
        yield key, ('planned' if v in RULES else 'sensitivity'), [D(r[key]) for r in rows]
    for key in rows[0]:
        if key.startswith('duration_') and key!='duration_s':
            yield key,'sensitivity',[D(r[key]) for r in rows]


def forecasts(rows):
    yield ['predictor','analysis','n','avg_abs_s','median_abs_s','worst_abs_s',
           'cycle_worst','gt_60s','gt_180s','gt_300s','lead_91min','min_lead_s',
           'max_lead_s','within60_and_lead91','best_fixed_radius_s']
    for key,status,t in variants(rows):
        e=list(map(abs,difference(t)))
        yield [key,status,len(e),round(mean(e),5),median(e),max(e),e.index(max(e))+2,
               *(sum(z>h for z in e) for h in (60,180,300)),sum(z>=5460 for z in t[1:]),
               min(t[1:]),max(t[1:]),sum(x<=60 and z>=5460 for x,z in zip(e,t[1:])),
               (max(t)-min(t))/2]


def wires(rows):
    quantities=[(key,t) for key,status,t in variants(rows) if status=='planned']
    yield ['cycle','prior_s','measured_s',*('measured_minus_forecast_'+k for k,t in quantities)]
    duration=quantities[0][1]
    for i in range(1,len(rows)):
        yield [i+1,duration[i-1],duration[i],*(t[i]-t[i-1] for k,t in quantities)]


def stream(times,processing=PROCESSING):
    """Earliest feasible origin selection for the prescribed stage gaps.

    Times in seconds must arrive in chronological order. Stop after five
    origins. Refer only to measured cutoffs, without looking at capacities.
    """
    if processing<0:
        raise ValueError("Negative decision time")
    used=[]
    previous=None
    for i,t in enumerate(times):
        if previous is not None and t<previous:
            raise ValueError("Out-of-order cutoff")
        previous=t
        if len(used)<2 or t-used[-1][1]>=VIRTUAL[len(used)-2]+processing:
            used.append((i,t))
        if len(used)==5:
            break
    return tuple(used)


def gap_residuals(r):
    return r[2]-max(r[:2]),r[3]-r[2],r[4]-r[3]


def windows(rows):
    t=[D(r['duration_s']) for r in rows]
    for design,errors in [('equal',t),('previous',difference(t))]:
        for i in range(len(errors)-4):
            start=i+1+int(design=='previous')
            r=errors[i:i+5]
            o=[D(0),D(0),D(PLAN[0]),D(sum(PLAN[:2])),D(sum(PLAN))]
            observed=sorted(a+b for a,b in zip(o,r))
            slack=tuple(t0+e-v-PROCESSING for t0,e,v in zip(PLAN,gap_residuals(r),VIRTUAL))
            accepted=len(stream(observed))==5
            # In this trace sorting never swaps between different groups.
            check(accepted==(min(slack)>=0),'order')
            yield design,start,r,observed,slack,accepted


def asynchronous(rows):
    yield ['plan','from_cycle','to_cycle','observed_span_s','within_60s_absolute',
           'reserve1_s','reserve2_s','reserve3_s','sufficient']
    for design,start,r,o,slack,success in windows(rows):
        # Equal-duration planning is allowed its best constant center,
        # even using all the data from this particular window.
        radius=max(map(abs,r)) if design=='previous' else (max(r)-min(r))/2
        yield [design,start,start+4,o[-1]-o[0],int(radius<=60),*slack,int(success)]


def fitted(rows):
    yield ['plan','count','success_274','worst_shortfall_s','same_gaps_min',
           'min1_min','min2_min','min3_min','min_total_min','uniform_274']
    for design in ('equal','previous'):
        samples=[z for z in windows(rows) if z[0]==design]
        cushion=[min(s[4][i] for s in samples) for i in range(3)]
        limits=[ceil((p-s)/60) for p,s in zip(PLAN,cushion)]
        # The 274-minute total can't have three identical whole-minute
        # gaps. The final column uses equal fractional-minute gaps.
        uniform=sum(all(gap_residuals(r)[i]+D(sum(PLAN))/3>=v+PROCESSING
                        for i,v in enumerate(VIRTUAL)) for _,_,r,_,_,_ in samples)
        yield [design,len(samples),sum(z[5] for z in samples),max(0,-min(cushion)),
               max(limits),*limits,sum(limits),uniform]


def shares():
    rows=[r for r in read('plateaus') if not int(r['omitted_repeat'])]
    q=[D(r['fresh_first_share']) for r in rows]
    yield ['hypothetical_total_Ah','group_means','low_share','high_share',
           'projected_spread_mAh','n_compatible_64mAh','n_compatible_84mAh',
           'all_within64_if_Ah_below']
    for level in (D('2.5'),D('3.0'),D('3.4')):
        s=sorted(x*1000*level for x in q)
        def best(cap):
            return max(sum(t<=v<=t+cap for v in s) for t in s)
        yield [level,len(q),min(q),max(q),max(s)-min(s),best(64),best(84),
               round(D('.064')/(max(q)-min(q)),7)]


def run(write=False):
    rows=read('times')
    for k,fn in [('predictions',forecasts),('errors',wires),('cohorts',asynchronous),
                 ('stress',fitted)]:
        save(k,fn(rows),write)
    save('shares',shares(),write)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--write',action='store_true')
    run(cli.parse_args().write)
