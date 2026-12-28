"""Energy, charge and time bounds for 12 published alkaline discharge traces.

Floating point with explicit, much larger reading stress. Output in mWh,
mAh, mV and hours. Does not model an electrode mechanism.
"""
from dataclasses import dataclass
from io import StringIO
from math import ceil, fsum
from itertools import permutations
from pathlib import Path
import argparse
import csv

from read import HERE,STEP,DUTY,ON


@dataclass(frozen=True)
class Reading:
    name: str
    step: int
    mv: int
    energy: float
    table: bool=False


SETTINGS=(Reading("plotted",5,0,0),Reading("bins10",10,0,0),
          Reading("bins20",20,0,0),Reading("stress",5,5,1),
          Reading("broad",10,10,3),Reading("table",5,5,1,True))


def curves():
    with (HERE/"envelopes.csv").open() as f:
        raw=list(csv.reader(f))[1:]
    with (HERE/"endpoint.csv").open() as f:
        heads=list(csv.reader(f))[1:]
    for r,s,table,graph,*_ in heads:
        bins=[tuple(map(int,x[2:])) for x in raw if x[0]==r and x[1]==s]
        if [k[0] for k in bins]!=list(range(0,ceil(float(graph)),STEP)):
            raise ValueError("Missing energy interval")
        yield int(r),float(s),float(table),float(graph),bins


@dataclass(frozen=True)
class Trace:
    ratio: int
    pulse: float
    elo: float
    ehi: float
    tlo: float
    thi: float
    qlo: float
    qhi: float
    envelopes: tuple

    @property
    def label(self):
        return f"{self.ratio}-"+(f"{self.pulse:g}s" if self.pulse else "steady")

    def inverse(self,q,late):
        """Return energy through q mAh, saturating at the respective endpoint.

        late=True maximizes energy for fixed q by taking high voltage. For
        a tail lower bound this clips at the *largest* energy endpoint.
        """
        if q<0:
            raise ValueError("Negative charge")
        stop=self.ehi if late else self.elo
        for x,y,lo,hi in self.envelopes:
            v=(hi if late else lo)/1000
            take=(min(y,stop)-x)/v
            if q<=take:
                return x+q*v
            if y>=stop:
                return stop
            q-=take
        return stop


def integrate(source,scenario):
    r,s,table,graph,bins=source
    d=scenario.energy
    if scenario.step<STEP or scenario.step%STEP or d<0 or scenario.mv<0:
        raise ValueError("Unsupported reading stress")
    a,b=graph-d,graph+d
    if scenario.table:
        # Include reported precision literally, even one decimal in Wh.
        radius=50 if table%100==0 else (5 if table%10==0 else .5)
        a,b=min(a,table-radius),max(b,table+radius)
    data=[]
    for x in range(0,ceil(b),scenario.step):
        y=min(x+scenario.step,b)
        i=max(0,int((x-d)//STEP))
        j=min(len(bins),ceil((y+d)/STEP))
        if y>graph and i>=j:
            lo,hi=900,1700
        else:
            lo=min(t[1] for t in bins[i:j])-scenario.mv
            hi=max(t[2] for t in bins[i:j])+scenario.mv
            if y>graph:
                lo,hi=min(lo,900),max(hi,1700)
        if not (lo>0 and hi>=lo):
            raise ValueError("Bad voltage bounds")
        data.append((x,y,lo,hi))
    qlo=fsum((min(y,a)-x)*1000/hi for x,y,_,hi in data if x<a)
    qhi=fsum((y-x)*1000/lo for x,y,lo,_ in data)
    power=40/(r+1) if s else {1:20,2:13.3,4:8}[r]
    return Trace(r,s,a,b,a/power-r*s/3600,b/power,qlo,qhi,tuple(data))


def comparison(c,p):
    """Assume steady c versus pulsed p. Positive sign favors steady."""
    energy=c.elo-p.ehi,c.ehi-p.elo
    capacity=c.qlo-p.qhi,c.qhi-p.qlo
    extra=max(0,c.elo-c.inverse(p.qhi,True))
    possible=max(0,c.ehi-c.inverse(p.qlo,False))
    # Broad, independent division avoids a denominator convention at a tie.
    lower=extra/energy[1] if energy[0]>0 else None
    gap=(c.elo/c.qhi-p.ehi/p.qlo)*1000,(c.ehi/c.qlo-p.elo/p.qhi)*1000
    shared=(min(c.elo,c.inverse(p.qlo,False))-p.ehi,
            min(c.ehi,c.inverse(p.qhi,True))-p.elo)
    return (*energy,*capacity,*gap,extra,possible,lower,*shared)


def violations(ts):
    """Strictly earlier stops only. Negative differences require no mismatch."""
    for i,j in permutations(ts,2):
        if i.thi>=j.tlo:
            continue
        yield (i.label,j.label,j.tlo-i.thi,(i.elo-j.ehi)/2,(i.qlo-j.qhi)/2,
               (i.qlo-j.qhi)/(i.qlo+j.qhi))


def generate():
    outputs={}
    def add(key,header):
        out=StringIO()
        outputs[key+".csv"]=out
        writer=csv.writer(out,lineterminator="\n")
        writer.writerow(header.split())
        def append(*row):
            if len(row)!=len(header.split()):
                raise ValueError("Invalid table")
            writer.writerow([f"{x:.7f}" if type(x)==float else x for x in row])
        return append
    obs=add("ranges","case trace e_min_mWh e_max_mWh t_min_h t_max_h q_min_mAh q_max_mAh")
    gap=add("tail","case trace de_min_mWh de_max_mWh dq_min_mAh dq_max_mAh "
            "average_min_mV average_max_mV tail_min_mWh tail_max_mWh tail_fraction_min "
            "through_pulse_charge_min_mWh through_pulse_charge_max_mWh")
    bad=add("inversions","case first second separation_h energy_min_deviation_mWh "
            "charge_min_deviation_mAh charge_relative_threshold")
    source=list(curves())
    for sc in SETTINGS:
        ts=[integrate(raw,sc) for raw in source]
        if [(z.ratio,z.pulse) for z in ts]!=[(r,s) for r in DUTY for s in ON]:
            raise ValueError("Check series order")
        for p in ts:
            obs(sc.name,p.label,p.elo,p.ehi,p.tlo,p.thi,p.qlo,p.qhi)
            if p.pulse:
                c=next(z for z in ts if z.ratio==p.ratio and not z.pulse)
                gap(sc.name,p.label,*comparison(c,p))
        for x in violations(ts):
            if max(x[3],x[4])>0:
                bad(sc.name,x[0],x[1],x[2],*(max(0,v) for v in x[3:]))
    return {k:v.getvalue() for k,v in outputs.items()}


def verify(write=False):
    for name,text in generate().items():
        path=HERE/name
        if write:
            path.write_text(text)
        if path.read_text()!=text:
            raise ValueError("Different bounds at "+name)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write",action="store_true")
    verify(parser.parse_args().write)
