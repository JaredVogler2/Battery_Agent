"""Recreate program, branch limits and independent timing tests."""
from argparse import ArgumentParser
from csv import DictReader,writer
from fractions import Fraction as F
from itertools import product
from io import StringIO
from math import ceil
from random import Random
from steps import (HERE,program,lower_prices,check,GAPS,a,b,D,K,A,B,j,rho,u,eta)
from observe import Packet,replay,design,FINAL
from continuous import lower_layers,partitions,restriction
from span_replay import anchors,crossing,old_data

OBSERVED=HERE.parents[1]/'pilot'/'times.csv'
PLAN=(5460,5520,5460)
OVERHEAD=10


def schedule():
    first,*t=program()
    yield ('lo_exclusive','hi_inclusive','min1','age1_s','min2','age2_s','min3','age3_s')
    for rr in zip(*t,strict=True):
        check(all((z.left,z.right)==(rr[0].left,rr[0].right) for z in rr),'joint steps')
        yield (rr[0].left,rr[0].right,*(w for z in rr for w in (z.need,int(K-z.lead))))


def partitions_table():
    yield ('counts','required_lower_free','time_bound_s','minutes')
    for sequence in partitions():
        h=lower_layers(sequence)[0]
        x=restriction(sequence)
        yield ('/'.join(map(str,sequence)),h(b),x if x is not None else '',
               f'{float(x/60):.10f}' if x is not None else '')


def prices():
    yield ('upper_lead2_s','candidates','min_s','gap0_s','gap1_s','gap2_s','lead1_s','lead3_s')
    group={}
    for row in lower_prices():
        group.setdefault(row[5],[]).append(row)
    for p,v in sorted(group.items()):
        secs,g0,g1,g2,p1,_,p3=min(v)
        yield (p,len(v),secs,g0,g1,g2,p1,p3)


def starts(gaps):
    return (0,0,gaps[0],sum(gaps[:2]),sum(gaps))


def timing():
    yield ('planning','cycle','plan','span_s','spare1_s','spare2_s','spare3_s','fits')
    with OBSERVED.open() as f:
        v=[F(row['duration_s']) for row in DictReader(f)]
    check(len(v)==20,'source')
    previous=[s-t for t,s in zip(v,v[1:])]
    plans={'original':(PLAN,(5313,5371,5296)),'retest':(PLAN,GAPS),
           'whole_minute':(tuple(60*ceil((z+130)/60) for z in GAPS),GAPS)}
    for forecast,errors in [('equal',v),('previous',previous)]:
        for i in range(len(errors)-4):
            for name,(p,g) in plans.items():
                r=[s+t for s,t in zip(starts(p),errors[i:i+5])]
                check(max(r[:2])<r[2]<r[3]<r[4],'order of real durations')
                spare=[q-t-x-OVERHEAD for q,t,x in zip(r[2:],(max(r[:2]),*r[2:4]),g)]
                yield (forecast,i+(forecast=='previous')+1,name,sum(p),
                       *(f'{float(z):.4f}' for z in spare),int(min(spare)>=0))


def example(k,ticks,prior):
    rng=Random(755024+k)
    ref=a-u+(b-a+2*u)*F(k%23,22)
    slope=F(k//23%3,2)
    _,gaps=design(ticks)
    def jitter(m):
        return rng.choice([-m,m,F(rng.randint(-30,30),30)*m])
    def test(i,x):
        alpha=(A+B+jitter(A-B))/2
        start=K-x+jitter(j)
        shift=jitter(u)
        q=crossing(prior,ref/7200,slope,start/7200,alpha,shift/7200)*7200
        stop=start+alpha*q
        check(crossing(prior,ref/7200,slope,stop/7200,0,shift/7200)*7200==q,
              'true stop')
        return Packet(q+jitter(D/2),stop-K+jitter(eta),stop-K+(rho+jitter(rho))/2)
    band,log=replay(test,starts(gaps),ticks)
    check(band[0]<=ref<=band[1] and band[1]-band[0]<=720,'target or width')
    check(log[-1][-1]<=sum(gaps)+K+FINAL,'late decision')
    return band,log


def synthetic():
    samples=tuple(old_data())
    prior=anchors(samples)
    yield ('clock','cases','trials','windows','extensions','extra_packets','pending',
           'last_still_pending','max_width_mAh','latest_decision_s','corner_checks')
    for ticks in [False,True]:
        totals=[0]*6
        width=latest=0
        n=276
        checked=0
        for k in range(n):
            band,log=example(k,ticks,prior)
            width=max(width,(band[1]-band[0])*1000/7200)
            latest=max(latest,log[-1][-1])
            for i,(leads,hist,_,decision) in enumerate(log):
                pending=len(leads)-hist[-1][1]
                for col,v in enumerate((len(leads),len(hist),len(hist)-1,hist[-1][1]-hist[0][1],
                                        pending,int(i==3 and pending))):
                    totals[col]+=v
                if i and ticks and k<69:
                    x0=starts(GAPS)
                    x1=starts(tuple(g+130 for g in GAPS))
                    for deviations in product((-60,60),repeat=5):
                        times=[z+t for z,t in zip(x1,deviations)]
                        now=times[i+1]+K-leads[0]-j
                        before=log[i-1][-1]-x0[i]+(
                            max(times[:2]) if i==1 else times[i])
                        check(now>=before+OVERHEAD,'corner timing')
                        checked+=1
        yield ('seconds' if ticks else 'continuous',n,*totals,f'{float(width):.8f}',
               f'{float(latest):.8f}',checked)


def verify(write=False):
    for name,fn in [('policy',schedule),('groups',partitions_table),('limits',prices),
                    ('observed',timing),('replay',synthetic)]:
        f=StringIO()
        writer(f,lineterminator='\n').writerows(fn())
        out=HERE/(name+'.csv')
        if write:
            out.write_text(f.getvalue())
        check(f.getvalue()==out.read_text(),'stale '+name)


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('--write',action='store_true')
    verify(p.parse_args().write)
