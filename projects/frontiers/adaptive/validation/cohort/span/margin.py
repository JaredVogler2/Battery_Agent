"""Wall-clock slack for five assays with independently timed recovery origins."""
from fractions import Fraction as F
from itertools import product
from math import ceil
import argparse

import span_upper as rule
from span_replay import MINUTE, save, old_data, anchors, example

M=rule.minima()


def slack(gaps):
    """Smallest per-transition excess over the real-valued sufficient gaps."""
    if len(gaps)!=3:
        raise ValueError("Need three gaps")
    return min(F(a)-b for a,b in zip(gaps,M))


def allocate(total, grid=1):
    """Maximize the minimum reserve with a fixed span on a common grid."""
    if grid<=0 or total<0 or total%grid:
        raise ValueError("Bad span or time base")
    gaps=[ceil(m/grid)*grid for m in M]
    if sum(gaps)>total:
        raise ValueError("Not enough time")
    while sum(gaps)<total:
        idx=min(range(3),key=lambda i:gaps[i]-M[i])
        gaps[idx]+=grid
    s=slack(gaps)
    # Independent certificate. At the claimed optimum strictly more would
    # require at least the next available grid tick on every binding gap.
    if sum(grid*(1+(m+s)//grid) for m in M)<=total:
        raise ArithmeticError("Nonoptimal plan")
    return tuple(gaps)


def plan(origin,processing,grid=1):
    """Minimum per-stage planned gaps for this error envelope."""
    if min(origin,processing)<0 or grid<=0:
        raise ValueError("Bad timing bound")
    return tuple(grid*ceil((m+2*origin+processing)/grid) for m in M)


def reserve(gaps,origin,processing):
    if min(origin,processing)<0:
        raise ValueError("Bad timing bound")
    effective=tuple(F(t)-2*origin-processing for t in gaps)
    if slack(effective)<0:
        raise ValueError("Replan before using this tolerance")
    # Keep whole spare seconds for overruns rather than waiting longer.
    virtual=tuple(min(t,g) for t,g in zip(effective,rule.GAPS))
    rule.certificate(virtual)
    return virtual


def margins():
    yield ('schedule','span_s','first_s','second_s','third_s','min_slack_s',
           'max_abs_origin_error_s_no_overhead','max_abs_origin_error_s_10s_overhead',
           'fits_60s_origins_plus_10s')
    for label,gaps in [('seconds',rule.GAPS),('minutes',MINUTE),
                       ('same_budget',allocate(sum(MINUTE))),('four_and_half_hours',allocate(16200)),
                       ('bench',plan(60,10)),('bench_minute',plan(60,10,60)),
                       ('timing_trial',plan(180,10)),('wide',plan(300,30))]:
        span=sum(gaps)
        s=slack(gaps)
        fit=s>=130
        rule.certificate(tuple(t-s for t in gaps))
        yield label,span,*gaps,s,s/2,(s-10)/2 if s>=10 else '',int(fit)


def trials(gaps,origin,processing,count):
    """Test wall feasibility at all corners using full synthetic assay histories."""
    virtual=reserve(gaps,origin,processing)
    samples=list(old_data())
    prior=anchors(samples)
    least=None
    deadlines=extensions=complete=0
    for index in range(count):
        _,_,stages=example(index,prior,samples,virtual)
        actual=[]
        for i,(leads,steps,_) in enumerate(stages):
            if i:
                actual.append(min(map(rule.command,leads))-60)
            extensions+=len(steps)-1
        if len(stages)==4:
            complete+=1
        for err in product((-origin,origin),repeat=5):
            for i,t in enumerate(actual):
                # Each group can take its own timestamped snapshot at its
                # channel-relative deadline. Both channels in group 0 must
                # be available. Bound even a serial processor by its total.
                this=max(err[:2]) if i==0 else err[i+1]
                cutoff=stages[i][1][-1][0]
                need=this+7200*(rule.K+cutoff+rule.rho)+processing
                available=gaps[i]+err[i+2]+t
                if need>available:
                    raise ArithmeticError((index,i,err,float(available-need)))
                deadlines+=1
                least=available-need if least is None else min(least,available-need)
    return count,count*32,complete,extensions,deadlines,least


def replay(write=False):
    save('margin',margins(),write)
    rows=[('origin_error_s','per_group_processing_s','gap_grid_s','cases','clock_assignments',
           'cases_using_all_five','deadline_extensions','deadline_checks','min_spare_s')]
    for h,p,g in ((60,10,1),(60,10,60),(180,10,1)):
        rows.append((h,p,g,*trials(plan(h,p,g),h,p,69)))
    save('corners',rows,write)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--write',action='store_true')
    replay(p.parse_args().write)
    for row in margins():
        print(*[round(float(t),4) if isinstance(t,F) else t for t in row])
