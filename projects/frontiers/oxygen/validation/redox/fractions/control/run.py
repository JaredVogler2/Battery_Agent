"""Recompute all analysis tables. Offline, pure Python 3.10+."""
import csv
from math import isfinite
from endpoint import Liquor, Dilution, repeated_assess
from statistics import fmean
from endpoint import (assess, witness, Calibration, Inconsistent, pair_lower, check_prefix, three_lower)
from sources import read, lines, verify
import evidence

T_FEED=200.0  # proposed independent upper bound on µmol W/g, not a measured value
GRID=(5,10,15)


def roundrow(row):
    return [round(x,9) if isinstance(x,float) and isfinite(x) else x for x in row]


def stress_dataset():
    for c in (70,90):
        v={int(r['nominal_min']):float(r['Li_mM']) for r in read('../hartmann_kinetics.csv')
           if r['temp_C']==str(c)}
        for h in (60,240):
            for err in (0,1,2,5):
                yield 'Hartmann_mM',c,h,err,2600.,v
    for c in (160,200,220):
        v={int(r['min']):float(r['Li_uptake_mg_g']) for r in read('xu.csv')
           if r['C']==str(c) and r['min']!='0'}
        for err in (0,.05,.1,.25):
            for cap in (10.,100.):
                yield 'Xu_mg_g',c,240,err,cap,v


def fitted_second(prefix,horizon):
    # OLS in transformed t/q space, excludes t=0, no historic equilibrium input.
    t=[x for x,y in prefix]
    u=[x/y for x,y in prefix]
    b=sum((x-fmean(t))*(y-fmean(u)) for x,y in zip(t,u))/sum((x-fmean(t))**2 for x in t)
    a=fmean(u)-b*fmean(t)
    yhat=[a+x*b for x in t]
    r2=1-sum((y-p)**2 for y,p in zip(u,yhat))/sum((y-fmean(u))**2 for y in u)
    if b<=0 or a<0:
        return None,r2
    # Compare measured current to forecast, not fitted current.
    return prefix[-1][1]*(a+b*horizon)/horizon,r2


def checks():
    out=[['source','C','H_min','abs_error','T_cap','minute','pair_min_share','pair_eligible',
          'prefix_guard','pair_and_guard','three_min_share','three_sharp','PSO_nominal_share',
          'PSO_t_over_q_R2','observed_share','observed_lo','observed_hi']]
    for name,c,h,err,T,v in stress_dataset():
        history=[]
        for t,y in v.items():
            if t>=h:
                continue
            history.append((t,y))
            if len(history)<2:
                continue
            boxes=[(m,z-err,z+err) for m,z in history]
            s,a0,a1=boxes[-2]
            try:
                val=pair_lower(s,t,h,T,(a0,a1),(y-err,y+err))[0]
            except Inconsistent:
                val=None
            guard=check_prefix(boxes)
            flag=int(val is not None and val>=.95)
            tri=tight=None
            if t%3==0 and h%(t//3)==0 and all(m in v for m in (t//3,2*t//3)):
                # Use additive error bounds via conservative common relative radius.
                xyz=[v[m] for m in (t//3,2*t//3,t)]
                try:
                    b,tight=three_lower(T,xyz,Calibration(err/min(xyz)),h//(t//3))
                    tri=float(b)
                except Inconsistent:
                    tri='abstain'
            fit,r2=fitted_second(history,h)
            out.append(roundrow([name,c,h,err,T,t,val,flag,guard,int(flag and guard=='pass'),
                                 tri,tight,fit,r2,y/v[h],(y-err)/(v[h]+err),(y+err)/(v[h]-err)]))
    return lines(out)


def simulated(front_first,W3,W12,x):
    """Build two-rate + immobile examples matching the same synthetic F1,F3,F12."""
    A=front_first
    def point(y):
        v=(W3-A*(1+x+x*x))/(y+y*y-x-x*x)
        u=A-v
        m,n=u/(1-x),v/(1-y)
        return u*(1+x)+v*(1+y),m*(1-x**12)+n*(1-y**12),m,n
    lo,hi=.14,.99999
    if not x<lo or not point(lo)[1]<=W12<=point(hi)[1]:
        raise ValueError('bad synthetic rate bracket')
    for _ in range(70):
        y=(lo+hi)/2
        if point(y)[1]>W12:
            hi=y
        else:
            lo=y
    B,total,m,n=point(y)
    if min(m,n,T_FEED-m-n)<0 or abs(total-W12)>1e-7:
        raise ValueError('simulated mobile inventory')
    return B,y,m,n


def examples():
    # Treat the published-design NET amounts as hypothetical single-bath endpoints.
    d=[r for r in read('../streams.csv') if r['scenario']=='70_front']
    A,D,E=[float(r['W_net_umol']) for r in d]
    L15=sum(float(r['Li_net_umol']) for r in d[:2])
    for x in (.05,.10,.12,.125,.13):
        B,y,m,n=simulated(A,A+D,A+D+E,x)
        yield (x,y,m,n),(A,B,A+D),A+D+E,L15


def witnesses():
    out=[['case','fast_remaining','slow_remaining','fast_mass','slow_mass','immobile',
          'W5','W10','W15','W60','W15_share','two_lower_from_5_and_15']]
    for (x,y,m,n),abc,z,L in examples():
        A,B,C=abc
        pair=pair_lower(5,15,60,T_FEED,(A,A),(C,C))[0]
        out.append(roundrow(['designed',x,y,m,n,T_FEED-m-n,A,B,C,z,C/z,pair]))
        (x,m),(y,n)=witness(T_FEED,abc)
        D=m*(1-x**12)+n*(1-y**12)
        out.append(roundrow(['indistinguishable',x,y,m,n,0,A,B,C,D,C/D,pair]))
    return lines(out)


def monitor():
    out=[['fast_remaining','W10','W_reading_relative_error','shared_gain_error','blank_umol_g',
          'Li_relative_error','delay_min','W_min_share','bound_sharp','L_minus_2W_max_at_stop',
          'share_pass','Li_pass','eligible']]
    for (x,y,m,n),abc,z,L in examples():
        for err in (0,.0001,.0005,.001,.002,.005,.01,.05):
            for gain,blank in ((0,0),(.02,.05)):
                for delay in (0,.5,1):
                    we=Calibration(err,gain,blank)
                    le=Calibration(.005,gain,blank)
                    share,tight,r,eligible=assess(GRID,abc,L,T_FEED,we,le,60,delay,qualified=True)
                    out.append(roundrow([x,abc[1],err,gain,blank,.005,delay,float(share),tight,float(r),
                                         int(share>=.95),int(r<=100),int(eligible)]))
    return lines(out)


def thresholds():
    out=[['fast_remaining','W10','shared_gain_error','blank_umol_g',
          'max_error_qualified','last_pass_relative_err','first_fail_relative_err',
          'R15_upper_exact_W','latency_budget_min_from_Li']]
    for (x,y,m,n),abc,z,L in examples():
        for gain,blank in ((0,0),(.02,.05)):
            le=Calibration(.005,gain,blank)
            def test(err):
                return assess(GRID,abc,L,T_FEED,Calibration(err,gain,blank),le,60,0,qualified=True)
            low,high=0,500000
            _,_,r,ok=test(0)
            if ok:
                while high-low>1:
                    mid=(low+high)//2
                    if test(mid/1e7)[3]:
                        low=mid
                    else:
                        high=mid
                low,high=low/1e7,high/1e7
                qualified=test(low)[1] and test(high)[1]
            else:
                low=high=qualified=None
            L_high=max(x[0] for x in le.corrected_corners([L]))
            out.append(roundrow([x,abc[1],gain,blank,qualified,low,high,float(r),
                                 float(15*(100-r)/L_high)]))
    return lines(out)


def stages():
    """Synthetic repeated-stage redesign with equal times and water at each stage."""
    out=[['fast_remaining','mode','fresh_error','hold_error','tracer_each_error',
          'W_each_error','W1_mM','W2_mM','W3_mM','Li1_mM','Li2_mM','Li3_mM','W_min_share',
          'tight_for_assumed_boxes','R_upper','eligible']]
    first=float(read('../streams.csv')[0]['Li_net_umol'])
    for (x,y,m,n),abc,z,L in list(examples())[-2:]:
        for mode,k in [('known', Liquor()),('nominal_weigh',Liquor(5,.25,.02,.05)),
                       ('fine_weigh',Liquor(5,.25,.002,.002)),
                       *[('dilution',Dilution(5,.25,.02,0,t)) for t in (.001,.005,.01,.02)]]:
            W=k.report(abc)
            Li=k.report([first,(first+L)/2,L])
            for eps in (0,.005,.01,.02,.05):
                if mode=='dilution' and (eps!=.01 and getattr(k,'tau')!=.01 or x!=.13):
                    continue
                share,tight,r,ok=repeated_assess(W,Li,k,T_FEED,
                                      Calibration(eps,.02,.01),Calibration(.005,.02,.01),qualified=True)
                out.append(roundrow([x,mode,k.fresh_error,k.held_error,getattr(k,'tau',None),eps,
                                     *map(float,W),*map(float,Li),float(share),tight,float(r),int(ok)]))
    return lines(out)


def summary():
    data=checks().strip().splitlines()
    replay=list(csv.DictReader(data))
    rows=[['source','C','H_min','abs_error','T_cap','pair_only','pair_guarded','PSO',
           'first_central','first_low','PSO_at_last_without_5min','R2_last_without_5min']]
    for name,c,h,e,cap,v in stress_dataset():
        subset=[r for r in replay if r['source']==name and int(r['C'])==c
                and int(r['H_min'])==h and float(r['abs_error'])==e and float(r['T_cap'])==cap]
        def first(key):
            return next((int(r['minute']) for r in subset if r[key] and float(r[key])>=.95),None)
        fit,r2=fitted_second([(t,q) for t,q in v.items() if 5<t<h],h)
        rows.append(roundrow([name,c,h,e,cap,*[first(k) for k in ('pair_eligible','pair_and_guard',
                              'PSO_nominal_share','observed_share','observed_lo')],fit,r2]))
    return lines(rows)


def challenge():
    rows=[['H_min','T_mM','pair_compatible_from','pair_pass_until','triplet_reject_below',
           'quartet_reject_below','pair_at_1_28','moment_residual_1_28']]
    values=[float(r['Li_mM']) for r in read('../hartmann_kinetics.csv') if r['temp_C']=='90'][:4]
    start=(values[2]-values[3])/2
    def boxes(d):
        return [(5*j,v-d,v+d) for j,v in enumerate(values,1)]
    def last(predicate):
        l,r=start,5.
        for _ in range(60):
            m=(l+r)/2
            if predicate(m):
                l=m
            else:
                r=m
        return l
    triple=last(lambda d:check_prefix(boxes(d)[1:])!='pass')
    quartet=last(lambda d:check_prefix(boxes(d))!='pass')
    for h in (60,240):
        for cap in (178.,184.,200.,2600.):
            def calc(d):
                p=boxes(d)
                return pair_lower(15,20,h,cap,p[2][1:],p[3][1:])[0]
            b=boxes(1.28)
            residual=(b[2][1]-b[1][2])**2-b[1][2]*(b[3][2]-b[2][1])
            rows.append(roundrow([h,cap,start,last(lambda d:calc(d)>=.95),triple,quartet,
                                  calc(1.28),residual]))
    return lines(rows)


def cake():
    # Conditional design comparison only. The five Oda rows are filtered cake
    # examples from a different chemistry, not a repeatability distribution.
    water=[float(r['water_cake_pct']) for r in read('oda.csv')]
    table=[['x','hold_mode','extra_pp','w_lo','w_hi','h_basis_lo','h_basis_hi','h_test_center',
            'h_test_radius','W_each_err','W3_mg_L','W_min_share','tight','R_upper','eligible']]
    first=float(read('../streams.csv')[0]['Li_net_umol'])
    center=.05/.95
    for (x,y,m,n),abc,z,L in list(examples())[-2:]:
        for extra in (0,.25,.5,1):
            a,b=(min(water)-.05-extra)/100,(max(water)+.05+extra)/100
            low=.96*a/1.02
            hi=1.01*b/(1-b)/(.99*.98)
            radius=max(center-low,hi-center)
            for mode,h in [('low',center),('original',.25)]:
                if x!=.13 and mode=='original':
                    continue
                k=Liquor(5,h,.02,radius)
                W=k.report(abc)
                Li=k.report([first,(first+L)/2,L])
                for e in ((.01,.02) if mode=='low' and extra==0 else (.01,)):
                    share,tight,r,ok=repeated_assess(W,Li,k,T_FEED,
                                       Calibration(e,.02,.01),Calibration(.005,.02,.01),qualified=True)
                    table.append(roundrow([x,mode,extra,a,b,low,hi,h,radius,e,float(W[2])*183.84,
                                           float(share),tight,float(r),int(ok)]))
    return lines(table)


def outputs():
    return dict(evidence.outputs(),**{'replay.csv':checks(),'twins.csv':witnesses(),
                'monitor.csv':monitor(),'precision.csv':thresholds(),'stages.csv':stages(),'challenge.csv':challenge(),'summary.csv':summary(),'cake.csv':cake()})


if __name__=='__main__':
    verify(outputs(),True)
