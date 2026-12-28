"""Earliest guaranteed final decision with grid commands and missing reports."""
import argparse
from fractions import Fraction as F
from math import ceil, lcm
from pathlib import Path
import sys

from records import check, save

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'pathcheck'))
sys.path.insert(0,str(HERE.parent/'span'))
from grid import zhang
import span_upper as rule

W,BAND,DATA=zhang()
X0,Y0=W.X(0),W.Y(0)
K=W.lead(0)
BASE=K/W.g.L*3600
LAST=W.Y(W.b-W.d)
LAG=F(60)
TURN=(1-W.A)*(W.d-W.D)
MAX=TURN+W.d
GOAL=W.b-W.d


def frontier(tick,delta,limit=None,strict=False):
    """Greedy sequence at delta, or the limit immediately above (strict).

    Return (complete, nominal ages in seconds). At the strict limit the
    initial lead is unchanged and every transfer and terminal test is strict.
    """
    if not (tick>0 and 0<=delta<=MAX):
        raise ValueError("Invalid clock or shift")
    tick=F(tick)
    step=tick/7200
    first=ceil((K-min(W.X(W.a),K-W.j))/step)
    slope=W.B/W.A
    intercept=(K-X0-slope*(K-Y0-delta))/step
    # Age index goes down as leads grow. Round the next age up to a tick.
    scale=lcm(slope.denominator,intercept.denominator)
    m,c=int(slope*scale),int(intercept*scale)
    bound=(K-LAST-delta)/step
    stop=ceil(bound)-1 if strict else bound//1
    indices=[first]
    while indices[-1]>stop:
        if limit is not None and len(indices)>=limit:
            return False,tuple(i*tick for i in indices)
        v=m*indices[-1]+c
        nxt=v//scale+1 if strict else -((-v)//scale)
        if nxt>=indices[-1]:
            return False,tuple(i*tick for i in indices)
        indices.append(nxt)
    return True,tuple(i*tick for i in indices)


def capacities(ages):
    """Maximum common extra lower-lead shift for each adjacent connection."""
    x=[K-t/7200 for t in ages]
    check(W.j>=0 and x[0]<=W.X(W.a) and x[-1]<=K-W.j,'first and last leads')
    check(all(v<u for v,u in zip(x,x[1:])),'lead order')
    return tuple(v-W.Y((u-X0)/W.B) for v,u in zip(x,x[1:]))+(x[-1]-LAST,)


def optimum(tick=1,limit=None):
    """Exact attainable shift. Failure on the right-hand limit certifies it."""
    if not frontier(tick,0,limit)[0]:
        return None
    lo,hi=F(0),MAX
    for _ in range(70):
        mid=(lo+hi)/2
        ok,path=frontier(tick,mid,limit)
        if ok:
            lo=mid
        else:
            hi=mid
    path=frontier(tick,lo,limit)[1]
    best=min(MAX,*capacities(path))
    ok,path=frontier(tick,best,limit)
    check(ok and best<MAX and best>=0,'interior deadline required for this proof')
    lost,after=frontier(tick,best,limit,strict=True)
    check(not lost and min(capacities(path))==best,'uncertified deadline')
    return best,path,after


def seconds(delta):
    s=TURN-delta
    return LAG+7200*(s if s<=0 else s/(1-W.A))


def deadline_rows():
    yield ['tick_s','budget','used','seconds_after_target','seconds_num','seconds_den',
           'age_s_ceiling','max_start_age_s','min_start_age_s','strict_count_before_failure']
    for tick,limit in ((1,49),(1,50),(1,51),(1,55),(1,75),(1,100),(1,214),(1,None),
                       (10,55),(10,None),(30,68),(30,None),(60,None)):
        n=limit or 'any'
        answer=optimum(tick,limit)
        if answer is None:
            yield [tick,n,'impossible']+['']*7
            continue
        delta,path,short=answer
        t=seconds(delta)
        yield [tick,n,len(path),f'{float(t):.9f}',t.numerator,t.denominator,ceil(BASE+t),
               path[0],path[-1],len(short)]


def action_rows():
    answer=optimum(1,50)
    delta,path,_=answer
    yield ['probe','start_age_s','low_v_Ah','high_v_Ah','next_intersection_uAh']
    for n,(t,z) in enumerate(zip(path,capacities(path)),1):
        x=K-t/7200
        l,h=(x-X0)/W.B,(x-Y0-delta)/W.A
        yield [n,t,f'{float(l):.10f}',f'{float(h):.10f}',f'{float(10**6*(z-delta)/W.A):.9f}']


def check_last():
    """All posterior endpoints in the final one-probe stage."""
    check(rule.d==W.d and rule.D==W.D and W.A==rule.A,'incompatible units')
    s=rule.d-rule.D
    for y in (rule.a+rule.d,rule.b):
        x=rule.lead(3,y)
        check((x+s-rule.j)/rule.A-s==y-rule.d,'pending endpoint')
    return BASE+LAG+7200*s


def eventual(x,y,j=rule.j):
    """Upper bound for actual receipt relative to the recovery origin."""
    # For post-target stops the specimen lies below y + 2u + s.
    late=max(F(0),(rule.A*(y+2*rule.u)-x+j)/(1-rule.A))
    cap=rule.A*rule.Q-x+j
    return BASE+LAG+7200*min(late,cap)


def latest_group():
    """All reports, including any ignored while pending in earlier groups."""
    first=rule.first()[0]
    times=[max(eventual(x,rule.b) for x in first)]
    for i in (1,2,3):
        # Maximum of the increasing-in-y expression when the lead slope
        # is <= A, or its decreasing counterpart, ignoring the capacity cap.
        leads=[rule.lead(i,y) for y in (rule.a+rule.d,rule.b)]
        check(rule.Y(rule.AFTER[i]).m>0,'increasing lead')
        values=[max(F(0),(rule.A*(y+2*rule.u)-x+rule.j)/(1-rule.A))
                for x,y in zip(leads,(rule.a+rule.d,rule.b))]
        times.append(BASE+LAG+7200*max(values))
    return times


def run(write=False):
    check_last()
    check(W.base(F(LAG,3600))==W.a and W.a==rule.a and W.b==rule.b,'lower path')
    save('horizons',deadline_rows(),write)
    save('commands',action_rows(),write)


if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('--write',action='store_true')
    run(a.parse_args().write)
    print('Five specimens, last sufficient age (s)',float(check_last()))
    print('All packets (min)',*[round(float(t/60),4) for t in latest_group()])
