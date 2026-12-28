"""Optional raw replay from Cranfield 10.17862/cranfield.rd.3507737, CC BY 4.0.

This script extracts full discharge totals, all subsequent charges and
distances between pairs of measured recoveries. No model is fitted.
"""
from argparse import ArgumentParser
from collections import defaultdict
from pathlib import Path
from time import sleep
from urllib.request import urlopen
import hashlib
import numpy as np
from scipy.io import loadmat

from files import HERE,digest,read,save

# Propp et al. 2016, Journal of Power Sources 328, Table 1 (in mAh).
REPORTED={10:(670,680),20:(2720,2790),30:(2830,2790),50:(3020,3030)}


def local(cache,meta,download):
    f=cache/meta["local"]
    if not f.exists() and download:
        if cache.resolve().is_relative_to(HERE.resolve()):
            raise ValueError("Choose an external cache")
        cache.mkdir(parents=True,exist_ok=True)
        if f.parent!=cache or not meta["url"].startswith("https://dspace.lib.cranfield.ac.uk/bitstreams/"):
            raise ValueError("Check file manifest")
        with urlopen(meta["url"],timeout=60) as resp:
            body=resp.read()
        if hashlib.sha256(body).hexdigest()!=meta["sha256"]:
            raise ValueError("Check download "+str(f))
        f.write_bytes(body)
        sleep(1)
    if digest(f)!=meta["sha256"]:
        raise ValueError("Check input "+str(f))
    return f


def remaining(t,i):
    """Remaining mAh from every row, discharge current positive in A."""
    x=i[:-1]*np.diff(t)/3.6
    y=i[1:]*np.diff(t)/3.6
    weights=np.stack([(x+y)/2,x,y,np.minimum(x,y),np.maximum(x,y)])
    return np.cumsum(weights[:,::-1],axis=1)[:,::-1]


def quantities(q):
    return dict(zip(("mAh","left","right","lo","hi"),map(float,q),strict=True))


def extract(path,temp,cell):
    data=loadmat(path)
    t,i,v=(data[k].ravel() for k in ("t","I","V"))
    i=-i
    if not (len(i)==len(t)==len(v) and np.all(np.isfinite((t,i,v)))
            and np.all(np.diff(t)>0) and np.all(i>=0)):
        raise ValueError("Unexpected waveform "+str(path))
    edges=np.diff(np.r_[False,i>.05,False].astype(int))
    start=np.flatnonzero(edges==1)
    end=np.flatnonzero(edges==-1)-1
    if not (len(start)==len(end) and len(start)%3==0
            and start[0]>0 and end[-1]<len(t)-1
            and np.all(i[i<=.05]==0) and abs(v[end[-1]]-1.5)<.001):
        raise ValueError("Check pulse and terminal status")
    levels=(.29,1.45,2.9)
    durations=t[end]-t[start]
    rest_duration=t[start[1:]-1]-t[end[:-1]+1]
    if not (np.all((durations[:-1]>29.8)&(durations[:-1]<=30.1))
            and durations[-1]>=5 and durations[-1]<=30.1
            and np.all(abs(rest_duration-600)<.1)):
        raise ValueError("Check rest and pulse durations")
    for k,(a,b) in enumerate(zip(start,end)):
        if np.max(np.abs(i[a:b+1]-levels[k%3]))>.01:
            raise ValueError("Wrong pulse program")
    q=remaining(t,i)
    keys=dict(temp=temp,cell=cell)
    totals=dict(**keys,rows=len(i),pulses=len(start),last_loaded_s=float(t[end[-1]]),
                last_loaded_V=float(v[end[-1]]),short_pulse_s=float(durations[-1]),
                pulse_rows=int(np.count_nonzero(i)),
                loaded_s=float(np.trapezoid((i>0).astype(float),t)),
                **quantities(q[:,0]),one_s=float(np.sum(i)/3.6),
                table_mAh=REPORTED[temp][cell-1])
    positions=[]
    traces=[]
    for k,n in enumerate(range(2,len(start),3),1):
        a,b,c=end[n-1]+1,start[n],end[n]+1
        # The voltage at row b-1 is the last measured resting value.
        # Endpoints are referred to measured transitions, not resampled.
        positions.append(dict(**keys,index=k,zero_s=float(t[a]),last_rest_s=float(t[b-1]),
                              rest_end_V=float(v[b-1]),**quantities(q[:,b-1])))
        ts=t[a:b]-t[a]
        ys=v[a:b]
        step=t[b:c]-t[b]
        volts=v[b:c]
        traces.append((np.interp(np.arange(600),ts,ys),ys[-1],
                       np.interp(np.arange(6),step,volts),ts,ys,step,volts))
    return totals,positions,traces


def continuous(a,b,c,d,finish):
    """Max difference on a closed interval of two piecewise linear records."""
    if not (a[0]==c[0]==0 and min(a[-1],c[-1])>=finish):
        raise ValueError("Incomplete coverage")
    grid=np.r_[a[a<=finish],c[c<=finish],finish]
    return np.max(np.abs(np.interp(grid,a,b)-np.interp(grid,c,d)))


def distances(temp,left,right):
    # Save half the sup difference, in nV for numerical replay. Sensor
    # accuracy is a separate assumption, not the printed number of digits.
    for i,(a,b,c,t,v,p,w) in enumerate(left,1):
        for k,(aa,bb,cc,tt,vv,pp,ww) in enumerate(right,1):
            one=abs(b-bb)
            full=np.max(np.abs(a-aa))
            loaded=max(full,np.max(np.abs(c-cc)))
            whole=max(one,continuous(t,v,tt,vv,599.98))
            load_all=max(whole,continuous(p,w,pp,ww,5.))
            z=dict(temp=temp,i=i,k=k)
            for method,gap in (("last",one),("rest",full),("loaded",loaded),
                               ("curve",whole),("curve_load",load_all)):
                z[method]=round(float(gap)*5e8)
            yield z


def run(cache,download=False,write=False):
    data=defaultdict(dict)
    stages=[]
    positions=[]
    for r in read("manifest"):
        t,c=int(r["temp"]),int(r["cell"])
        stage,pulses,trace=extract(local(cache,r,download),t,c)
        stages.append(stage)
        positions.extend(pulses)
        data[t][c]=trace
    # A signed difference trace for the same-index 20 °C collision.
    a,b=(data[20][c][37][0] for c in (1,2))
    save("difference",(dict(second=i,delta_mV=float(1000*v))
                       for i,v in enumerate(a-b)),write)
    save("totals",stages,write)
    save("windows",positions,write)
    save("radii",(p for t in sorted(data)
                  for p in distances(t,data[t][1],data[t][2])),write)


if __name__=="__main__":
    cli=ArgumentParser(description=__doc__)
    cli.add_argument("cache",type=Path)
    cli.add_argument("--download",action="store_true")
    cli.add_argument("--write",action="store_true")
    args=cli.parse_args()
    run(args.cache,args.download,args.write)
