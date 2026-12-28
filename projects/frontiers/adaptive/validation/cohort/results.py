"""Generate the causal planning tables and stress tests from source anchors."""
from dataclasses import replace
from fractions import Fraction as R
from io import StringIO
from itertools import product
from math import ceil, isqrt
import argparse
import csv

from elapsed import Pair,prices,plan,HERE
from general import simultaneous,probe_bound,short_edge,limited
from campaign import zhang,campaigns,order_name,shortest,simulate
from evaluate import scenarios


def cases():
    for name,s,g,a,b,k,_ in scenarios():
        if s!=0:
            continue
        yield name,Pair(g.L,g.target,g.cap,a,b,g.meter.slow,g.meter.fast,
                        g.mismatch),k,g.meter
    yield "slow",Pair(1,".2",1,0,1,10,10),100,None
    yield "tight",Pair(1,".1",1,0,1,10,10),100,None
    yield "uncertain",Pair(1,100,100,0,100,10,20),1,None


def exact():
    for name,g,k,m in cases():
        for lag in (0,30,60,180,600,1800,3600):
            case=replace(g,delay=R(lag,3600))
            z=prices(case)
            p=plan(case)
            yield (name,lag,g.low*k,g.high*k,*(k*v for v in vars(z).values()),
                   k*z.optimum,p.mode,
                   None if p.x is None else p.first_age*60,
                   None if p.x is None else p.fallback_age*60)


def locked():
    for name,g,k,m in cases():
        for scale in ("exact","prospective") if m else ("exact",):
            j,e=(m.drift,m.error) if scale=="prospective" else (0,0)
            for n in (1,2,3,4,5,6,7,8,9,10,11,12,20,30,48,49,50,100):
                p=simultaneous(g,n,j,e)
                yield (name,scale,n,p.floor*k,p.lower*k,p.fixed*k,
                       p.lock_lag*60,int(p.lower==p.fixed))


def pilots():
    for label,t in (("enough",R(".20")),("limited",R(".12"))):
        g=Pair(1,t,1,0,1,10,10)
        mid=short_edge(g)
        edge=(1-g.A)*mid
        limit=g.A*(1-edge)/(2-g.A)
        for n in (2,4,8,16,32,64,128,256,512,1024,4096):
            p=simultaneous(g,n)
            if mid==g.b:
                # Optimal integer m in this one-decision family, chosen
                # via the two adjacent integers around the continuous root.
                r=g.A/(2-g.A)+n+1
                m=max(1,isqrt(int((edge/g.A)**2+r*edge/g.A))-int(edge/g.A))
                v,k,h=min((probe_bound(g,n,m0),0,m0-1)
                          for m0 in range(max(1,m-1),min(n,m+2)+1))
            else:
                # Illustrative allocation, not an exhaustive optimization.
                r=g.A/(2-g.A)+n+1
                alpha=edge/(1-edge)
                m=max(1,isqrt(int(alpha**2+alpha*r))-int(alpha))
                choices=[(p.fixed,0,0)]
                for t in range(max(1,m-1),min(n,m+2)+1):
                    split=(r-t)*(1-mid)/(1-edge+edge/t)
                    for k0 in (int(split),ceil(split)):
                        if 1<=k0<=n-t:
                            choices.append((limited(g,n,k0,t)[0],k0,t-1))
                v,k,h=min(choices)
            if v>=p.fixed:
                v,k,h=p.fixed,0,0
            yield (label,n,g.T,mid,k,h,n-k-h,p.lower,v,p.fixed,
                   n*p.lower,n*v,limit)


def schedules():
    for lag in (0,60):
        necessary=zhang(0,lag)[0]
        for tick in (0,1):
            q=zhang(tick,lag)[0]
            for n in (5,6,7,8,9,10,11,12,20,30,40,48,49,50):
                possible=None
                for k in range(1,min(n,5)+1):
                    possible=shortest(q,n,k)
                    if possible is not None:
                        break
                cost,order,lo,hi=possible
                gap=R(0) if k==1 else q.origin_gap(hi)*60
                yield (lag,tick,n,necessary.necessary_span(n)*60,order_name(order),
                       lo*1000,hi*1000,gap,cost*60,ceil(gap)*(k-1))


def histories(count=66):
    for c in campaigns():
        summary=[]
        seen=[]
        for i in range(count):
            rows=simulate(c,i)
            summary.append((rows[-1][-1]-rows[-1][-2],i))
            seen.append(rows)
        loss,worst=max(summary)
        pending=sum(1-r[-3] for rows in seen for r in rows)
        commands=" ".join(str(v) for _,v in c.next_starts(0,c.prior))
        yield ((order_name(c.stages),c.seconds//60,c.lag_s,c.tick_s,c.current_mA,
                c.seconds//60*(len(c.stages)-1),c.decision_age*60,commands,count,
                sum(map(len,seen)),pending,worst,loss),seen[worst])


def fmt(v):
    if v is None:
        return ""
    return f"{float(v):.9f}" if type(v) is R else v


def encode(header,rows):
    out=StringIO()
    writer=csv.writer(out,lineterminator="\n")
    writer.writerow(header.split())
    for row in rows:
        if len(row)!=len(header.split()):
            raise ValueError("Bad table schema")
        writer.writerow([fmt(x) for x in row])
    return out.getvalue()


def tables():
    yield "pair",encode("scale lag_s low high prior one free ordered fixed ordinary pilot causal "
                        "mode first_min fallback_min",exact())
    yield "separation",encode("scale meter n floor path_lower fixed sufficient_lag_min "
                              "sharp_at_zero",locked())
    yield "availability",encode("scale n T cut k_high pilots other lower upper fixed "
                                "n_lower n_upper limit",pilots())
    yield "spacing",encode("lag_s command_s n necessary_span_min grouping "
                           "s_low_mAh s_high_mAh gap_min span_min rounded_span_min",schedules())
    data=list(histories())
    yield "campaigns",encode("order gap_min lag_s grid_s tolerance_mA span_min decision_age_min first_starts_s "
                             "cases trials pending largest_case largest_mAh",(s for s,_ in data))
    yield "replay",encode("case order gap_s grid_s tolerance_mA group replicate reference_mAh slope_A origin_s "
                          "start_s actual_s current_mA shift_mAh true_mAh reported_mAh "
                          "end_s stamp_s received_s decision_s used lower_mAh upper_mAh",
                          (row for _,batch in data for row in batch))


def verify(write=False):
    for name,text in tables():
        path=HERE/(name+".csv")
        if write:
            path.write_text(text)
        elif path.read_text()!=text:
            raise ValueError("Table differs at "+name)
        print(name,len(text.splitlines())-1,flush=True)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write",action="store_true")
    verify(parser.parse_args().write)
