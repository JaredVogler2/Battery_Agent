"""Decision-time replay. Inputs are completed messages or a verified pending status."""
import argparse
import csv
from pathlib import Path
from fractions import Fraction as F
from functools import lru_cache
from random import Random

from deadline import K,W,LAG,optimum,rule,seconds
from records import check,save
from span_replay import crossing,anchors,old_data

U=rule.u


def finish_interval(lo,hi):
    check(lo-U<=hi+U,"incompatible observations")
    return lo-U,hi+U


def message(x,j,s,packet):
    """Necessary limits on the *trim* at T. None means verified no report."""
    if packet is None:
        return (s+x-j)/W.A-max(0,s),rule.Q
    p=packet
    check(p.arrival<=s+rule.rho,'result after snapshot')
    early=max(p.stamp-rule.eta,p.arrival-rule.rho)
    late=min(p.stamp+rule.eta,p.arrival)
    check(early<=late,'stamp and lag disagree')
    least=max(0,p.reading-rule.D/2,(early+x-j)/W.A)
    most=min(rule.Q,p.reading+rule.D/2,(late+x+j)/W.B)
    check(least<=most,'meter and end disagree')
    upper_time=min(late,-x+j+W.A*least)
    lower_time=max(early,-x-j+W.B*most)
    return least-max(0,upper_time),most+max(0,-lower_time)


def decide(band,xs,j,s,messages):
    """Return the visible reference interval, untrimmed."""
    lo,hi=band
    check(-W.d<=s<=W.d-W.D,'horizon outside proof')
    for x,p in zip(xs,messages,strict=True):
        new_low,new_high=message(x,j,s,p)
        lo=max(lo,new_low)
        hi=min(hi,new_high)
    low,high=finish_interval(lo,hi)
    check(high-low<=F('0.100'),'no certificate')
    return low,high


@lru_cache(None)
def fixed(tick,n):
    ans=optimum(tick,n)
    if ans is None:
        raise ValueError("No schedule for these settings")
    delta,ages,_=ans
    s=(seconds(delta)-LAG)/7200
    return tuple(K-t/7200 for t in ages),s


def snapshot(path):
    """50-test example. Each row describes status at exactly 173.290... s after T."""
    with path.open() as f:
        rows=list(csv.DictReader(f))
    xs,s=fixed(1,50)
    messages=[]
    for x,r in zip(xs,rows,strict=True):
        check(7200*(K-x)==F(r['command_s']),'wrong probe')
        if r['status']=='verified_pending':
            check(not (r['mAh'] or r['end_age_s'] or r['receipt_age_s']),'outcome leaked')
            messages.append(None)
        else:
            check(r['status']=='received','unknown channel status')
            messages.append(rule.Packet(F(r['mAh'])/1000,F(r['end_age_s'])/7200-K,
                                        F(r['receipt_age_s'])/7200-K))
    band=decide((W.a,W.b),xs,W.j,s,messages)
    return [float(v*1000) for v in band]


def synthetic(case,xs,prior,mode):
    rng=Random(467111+case)
    t=W.a-U+(W.b-W.a+2*U)*F(case%11,10)
    slope=F((case//11)%3,2)
    def edge(z):
        return rng.choice((-z,z,z*F(rng.randint(-8,8),8)))
    for x in xs:
        start=F(rule.command(x),7200)+edge(W.j)
        rate=(W.A+W.B+edge(W.A-W.B))/2
        shift=edge(U)
        if mode=='latest':
            start=F(rule.command(x),7200)+W.j
            rate=W.A
            shift=U
        q=crossing(prior,t,slope,start,rate,shift)
        end=start+rate*q
        check(crossing(prior,t,slope,end,0,shift)==q,'root')
        p=rule.Packet(q+edge(rule.D/2),end-K+edge(rule.eta),
                      end-K+rule.rho if mode=='latest' else end-K+(rule.rho+edge(rule.rho))/2)
        yield t,p


def evaluate(xs,s,case,prior,mode):
    items=list(synthetic(case,xs,prior,mode))
    observed=[p if p.arrival<=s+rule.rho else None for _,p in items]
    low,high=decide((W.a,W.b),xs,W.j,s,observed)
    t=items[0][0]
    check(low<=t<=high,'target excluded')
    return t,observed,low,high


def simulation(prior):
    yield ['tick_s','max_probes','n_probes','cases','pending','decisions_with_pending',
           'all_pending','largest_width_mAh','largest_case']
    for tick,n in ((1,50),(1,55),(1,100),(1,None),(10,55),(30,68)):
        xs,s=fixed(tick,n)
        partial=total=all_missing=0
        largest=(-1,None)
        for case in range(33):
            for mode in ('mixed','latest'):
                _,obs,l,h=evaluate(xs,s,case,prior,mode)
                num=obs.count(None)
                total+=num
                partial+=num>0
                all_missing+=num==len(obs)
                largest=max(largest,(1000*(h-l),str(case)+'_'+mode))
        yield [tick,n or 'any',len(xs),66,total,partial,all_missing,
               f'{float(largest[0]):.9f}',largest[1]]


def demo(prior):
    xs,s=fixed(1,50)
    case=16
    t,obs,l,h=evaluate(xs,s,case,prior,'mixed')
    yield ['command_s','status','mAh','end_age_s','receipt_age_s']
    for x,p in zip(xs,obs):
        time=7200*(K-x)
        if p is None:
            yield [time,'verified_pending','','','']
        else:
            yield [time,'received',1000*p.reading,7200*(p.stamp+K),7200*(p.arrival+K)]


def run(write=False):
    prior=anchors(list(old_data()))
    save('packets',simulation(prior),write)
    save('synthetic_snapshot',demo(prior),write)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--write',action='store_true')
    cli.add_argument('--snapshot',type=Path)
    args=cli.parse_args()
    if args.snapshot:
        print('Reference range in mAh',snapshot(args.snapshot))
    else:
        run(args.write)
