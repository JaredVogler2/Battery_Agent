"""Exploratory threshold search on the archived, discretely sampled voltages."""
from bisect import bisect_left
from decimal import Decimal as D
import argparse
from pathlib import Path
from records import read,trace,check,save
from timing import read as table


def discharges(data):
    for r in table("times"):
        k,l=int(r["row_start"])-2,int(r["row_end"])-2
        g=data[k:l+1]
        check(g[-1][0]-g[0][0]==D(r["duration_s"]),"window")
        keys,remaining=[],[]
        for t,v in g:
            if not keys or -v>keys[-1]:
                keys.append(-v)
                remaining.append(int(10000*(g[-1][0]-t)))
        yield keys,remaining


def bands(curves,v,r):
    # Read-error extrema at fixed terminal timestamps, in 0.1 mV units.
    return [(t[bisect_left(a,r-v)],t[bisect_left(a,-v-r)]) for a,t in curves]


def assess(b):
    e=[max(abs(y[1]-x[0]),abs(x[1]-y[0])) for x,y in zip(b,b[1:])]
    return max(e),e.index(max(e))+2,min(x for x,y in b[1:]),sum(x>600000 for x in e)


def row(mv,task,v,z):
    if v is None:
        return [mv,task,"","","","",""]
    error,cycle,lead,misses=z
    return [mv,task,D(v)/10000,D(error)/10000,cycle,D(lead)/10000,misses]


def longest(z):
    return min((v for v,q in z.items() if q[0]<=600000),
               key=lambda v:(-z[v][2],z[v][0],v),default=None)


def scan(curves):
    yield ["read_error_mV","task","threshold_V","max_error_s","cycle","min_lead_s","possible_misses_60s"]
    for mv in (0,1,2,5,10):
        radius=10*mv
        pairs={v:bands(curves,v,radius) for v in range(15500,24001)}
        scores={v:assess(b) for v,b in pairs.items()}
        v1=min((v for v,z in scores.items() if z[2]>=5460*10000),
               key=lambda v:(scores[v][0],-scores[v][2],v),default=None)
        for label,v in (("1.9 V",19000),("2.0 V",20000),("91 min warning",v1),
                        ("within 60 s",longest(scores))):
            yield row(mv,label,v,scores.get(v))
        # Choose on the first ten cycles only. Use cycle 10 as predecessor of 11.
        v=longest({v:assess(b[:10]) for v,b in pairs.items()})
        if v is None:
            yield row(mv,"late block",None,None)
        else:
            m,c,l,n=assess(pairs[v][9:])
            yield row(mv,"late block",v,(m,c+9,l,n))


def run(cache,write=False):
    curves=list(discharges(trace(read(cache,1))))
    check(len(curves)==20,"count")
    save("thresholds",scan(curves),write)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache",type=Path)
    p.add_argument("--write",action="store_true")
    a=p.parse_args()
    run(a.cache,a.write)
