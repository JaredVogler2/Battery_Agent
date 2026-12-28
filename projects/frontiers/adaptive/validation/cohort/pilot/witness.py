"""Construct indistinguishable real-valued histories one millisecond too early."""
from dataclasses import dataclass,replace
from fractions import Fraction as F
from math import floor,ceil

import deadline as d
from deadline import W,K,LAG,BAND,DATA
from histories import Paths
from records import save,check

EPS=F(1,1000)
STEP=F(1,7200)


@dataclass(frozen=True)
class Witness(Paths):
    s: F=F(0)

    @property
    def lower(self):
        return W.A*(self.v+max(0,self.s))+W.j-self.s

    @property
    def cutoff(self):
        # Last report visible at the final potentially useful commitment.
        return W.age(self.lower+W.j)-self.lag

    @property
    def horizon(self):
        return W.g.target+self.s/W.g.L

    def silence(self,age):
        m=W.g.meter
        start=age+m.drift
        check(W.lead(age)<self.lower and start>self.cutoff,'late classification')
        result=[]
        for i in (1,2):
            q=self.specimen(i,start,m.slow)
            end=start+q/m.slow
            check(end>self.horizon and q==self.specimen(i,end),'would have arrived')
            result.append(end)
        return result


def construct(s,v0):
    """Disjoint grid interval beyond the previous closed right reach."""
    last=ceil(W.age(W.X(v0))*3600)
    next_x=K-(last-1)*STEP
    room=min(next_x-W.X(v0),W.b-W.d-v0)
    check(room>0,'no gap left')
    v=v0+room/4
    w=replace(W,d=W.d+room/4)
    pair=Witness(w,BAND,W.a,v,LAG/3600,s)
    check(w.X(v)<next_x and pair.y<W.b,'failed to keep endpoints')
    lo=last
    hi=floor(W.age(pair.lower)*3600)
    return pair,lo,hi


def pack(limit):
    optimum=d.seconds(d.optimum(1,limit)[0])
    s=(optimum-EPS-LAG)/7200
    edge=W.a
    prev=None
    for i in range(1,1001):
        pair,lo,hi=construct(s,edge)
        check(prev is None or hi<prev,'overlap')
        if limit:
            yield i,pair,lo,hi
            if i>limit:
                return
        if hi<lo:
            check(limit is None,'an easier obstruction exists')
            yield i,pair,lo,hi
            return
        prev=lo
        edge=(K-lo*STEP-W.j+s)/W.A-max(0,s)
        check(pair.v<=edge<d.GOAL,'failed packing')
    raise ArithmeticError("Unexpected count")


def check_pair(pair,lo,hi,exhaustive=False):
    old=tuple(pair.old(DATA))
    check(len(old)==18,'old reports')
    p=pair.horizon
    check(pair.specimen(1,p)==pair.v+max(0,pair.s),'clipping')
    for age in (lo-1,hi+1):
        if age<lo:
            check(W.lead(F(age,3600))>pair.w.X(pair.v),'early boundary')
        else:
            check(W.lead(F(age,3600))<pair.lower,'late boundary')
    if exhaustive:
        times=range(60,ceil((p+pair.lag)*3600)+62)
    else:
        times={60,lo-2,lo-1,hi+1,hi+2,18000,19800,20400}
    count=0
    for t in times:
        if lo<=t<=hi:
            continue
        h=F(t,3600)
        if t<lo:
            mode,base,left,right=pair.play(h)
            check(mode!='late' and left.end==right.end and left.report==right.report,'common end')
            if min(base.end,left.end)<=pair.cutoff:
                check(base.end==left.end and base.report==left.report,'early leak')
        else:
            pair.silence(h)
        count+=1
    return count


def rows():
    yield ['budget','interval','low_Ah','high_Ah','reference_gap_mAh',
           'earliest_possible_start_s','latest_possible_start_s','integer_hits']
    for n in (50,None):
        for i,pair,lo,hi in pack(n):
            check_pair(pair,lo,hi)
            def fmt(v):
                return f'{float(v):.13f}'
            yield [n or 'any',i,fmt(pair.v-W.g.mismatch),fmt(pair.y+W.g.mismatch),
                   fmt(1000*(pair.w.d+2*W.g.mismatch)),lo,hi,max(0,hi-lo+1)]


if __name__=='__main__':
    from argparse import ArgumentParser
    p=ArgumentParser(description=__doc__)
    p.add_argument('--write',action='store_true')
    p.add_argument('--full',action='store_true',help='Replay every age for the empty interval')
    args=p.parse_args()
    save('witnesses',rows(),args.write)
    if args.full:
        _,w,l,h=next(pack(None))
        print(check_pair(w,l,h,True),'separate integer start checks')
