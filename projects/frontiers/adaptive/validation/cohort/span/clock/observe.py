"""Decision replay on recorded delays or synthetic tests. No equipment control."""
from dataclasses import dataclass
from fractions import Fraction as F
from steps import program,query,check,GAPS,A,B,a,b,d,D,u,j,rho,K,eta
from continuous import optimum,left
from functools import lru_cache

FINAL=d-D+rho
MAXQ=F('3.4')*7200


@dataclass(frozen=True)
class Packet:
    # All fields in scaled seconds, stamps relative to the target of this cell.
    reading:F
    stamp:F
    arrival:F


def extend(x,p):
    lo=max(0,p.reading-D/2,(p.stamp-eta+x-j)/A)
    hi=min(MAXQ,p.reading+D/2,(p.stamp+eta+x+j)/B)
    if lo>hi or p.stamp-eta>p.arrival or p.stamp+eta<p.arrival-rho:
        raise ValueError('incompatible clock or reading')
    s1=min(p.stamp+eta,-x+j+A*lo)
    s2=max(p.stamp-eta,-x-j+B*hi)
    return lo-max(0,s1),hi+max(0,-s2)


@lru_cache(None)
def continuous():
    return optimum()


def costs(k,y,ticks):
    if k==4:
        return y-d,None
    if ticks:
        v=query(program()[k],y)
        return v.need,v.lead
    layers,_,_=continuous()
    return layers[k](y),left(layers[k+1])(y)


def design(ticks):
    if ticks:
        return program()[0],GAPS
    _,commands,gaps=continuous()
    return commands,gaps


def update(k,band,leads,packets,ticks=True):
    """Only query through present deadlines. None means known still pending.

    A late packet is ignored once its channel's group closes. Known-pending
    status assumes correct channel operation through the latest snapshot.
    """
    if not 0<=k<4 or len(leads)!=len(packets) or len(leads)!=(2 if k==0 else 1):
        raise ValueError('incorrect group')
    lo,hi=band
    _,gaps=design(ticks)
    log=[]
    while True:
        if hi-lo<=d:
            raise ValueError('already certified')
        old=hi
        s=FINAL-rho if k==3 else gaps[k]-costs(k+1,hi,ticks)[1]-j-rho
        returned=0
        for x,p in zip(leads,packets):
            if p is not None and p.arrival<=s+rho:
                l,h=extend(x,p)
                lo,hi=max(lo,l),min(hi,h)
                returned+=1
            else:
                lo=max(lo,(x+s-j)/A-max(0,s))
        log.append((s+rho,returned))
        if hi+u<lo-u:
            raise ValueError('no reference interval')
        if hi-lo<=d or hi==old or k==3:
            break
        check(len(log)<=len(packets),'moving deadline did not settle')
    if hi-lo>d:
        check(k<3 and lo>=costs(k+1,hi,ticks)[0],'unprotected branch')
    return (lo,hi),log


def replay(trial,origins,ticks=True,processing=0):
    """Call trial(index, lead_in_seconds) only when a simulated test is needed.

    Origins are measured cutoffs. Nominal commands are relative to each
    specimen's cutoff. Validate the gaps before attempting any readout.
    """
    commands,gaps=design(ticks)
    if len(origins)!=5 or processing<0:
        raise ValueError('five origin times and nonnegative overhead required')
    last=(max(origins[:2]),*origins[2:4])
    if any(now-previous<gap+processing for now,previous,gap in zip(origins[2:],last,gaps)):
        raise ValueError('insufficient origin gaps')
    bounds=a,b
    log=[]
    deadline=None
    for k in range(4):
        leads=commands if k==0 else (costs(k,bounds[1],ticks)[1],)
        idx=(0,1) if k==0 else (k+1,)
        all_packets=[]
        for i,x in zip(idx,leads):
            check(not ticks or int(x)==x,'fractional command')
            if deadline is not None:
                check(deadline+processing<=origins[i]+K-x-j,'too late')
            all_packets.append(trial(i,x))
        bounds,window=update(k,bounds,leads,all_packets,ticks)
        deadline=max(origins[i] for i in idx)+K+window[-1][0]
        # The decision check uses only the scheduled observation horizon.
        log.append((leads,window,bounds,deadline))
        if bounds[1]-bounds[0]<=d:
            break
    check(bounds[1]-bounds[0]<=d,'uncertified')
    return (bounds[0]-u,bounds[1]+u),log
