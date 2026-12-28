"""Optional extraction from the Lancaster author manuscript, Figure 9."""
import argparse
from hashlib import sha256
from pathlib import Path
from math import floor,ceil
import csv
from io import StringIO

HERE=Path(__file__).resolve().parent
DIGEST="54e1cd6178759a6f03abf76b2ad2998f59ec07b5dac97fbdc04eff4cb2aefda4"
PDF="https://eprints.lancs.ac.uk/id/eprint/79841/1/HH084_2016_TODAES_On_Battery_Recovery_Effect_in_Wireless_Sensor_Nodes.pdf"
STEP=5
DUTY=(1,2,4)
ON=(50,5,0.5,0)
TABLE=((1430,1440,1490,1500),(1460,1480,1486,1530),(1480,1490,1487,1600))


def points(drawings,panel,line):
    x0,x1=[drawings[i]["rect"].x0 for i in (117,125)]
    r=drawings[(30,80,135)[panel]]["rect"]
    start=145+panel*23+7*line
    size=2 if line==3 else 7
    trace=[]
    for path in drawings[start:start+size]:
        color=tuple(round(255*c) for c in path["color"])
        expected=((0,0,0),(0,0,255),(7,188,116),(255,0,0))[line]
        if max(abs(x-y) for x,y in zip(color,expected))>1:
            raise ValueError("Unexpected stroke color")
        for op,*values in path["items"]:
            if op=="qu":
                values=list(values[0])
                if max(p.x for p in values)!=min(p.x for p in values):
                    raise ValueError("Unexpected nonvertical quad")
            elif op!="l":
                raise ValueError("Unexpected stroke")
            for p in values:
                e=1600*(p.x-x0)/(x1-x0)
                mv=900+700*(r.y1-p.y)/(r.y1-r.y0)
                if trace and e<trace[-1][0]-1e-6:
                    raise ValueError("Energy runs backward")
                if not trace or (e,mv)!=trace[-1]:
                    trace.append((e,mv))
    if abs(trace[0][0])>.01 or abs(min(v for x,v in trace)-900)>2:
        raise ValueError("Unexpected start or cutoff")
    return trace


def summarize(points):
    n=ceil(points[-1][0]/STEP)
    bins=[[None,None] for _ in range(n)]
    for (x,u),(y,v) in zip(points,points[1:]):
        # Include both endpoint voltages in every touched bin, allowing
        # either path along a vertical excursion or a simplified segment.
        for i in range(max(0,ceil(x/STEP)-1),min(n,floor(y/STEP)+1)):
            low,high=bins[i]
            m,M=floor(min(u,v)),ceil(max(u,v))
            bins[i]=[m if low is None else min(m,low),M if high is None else max(M,high)]
    if any(low is None for low,high in bins):
        raise ValueError("Uncovered bin")
    return bins


def outputs(source):
    import fitz
    if sha256(source.read_bytes()).hexdigest()!=DIGEST:
        raise ValueError("Author file changed")
    with fitz.open(source) as d:
        draws=d[14].get_drawings()
    box,book=StringIO(),StringIO()
    w,t=[csv.writer(f,lineterminator="\n") for f in (box,book)]
    w.writerow(("idle_on","on_s","interval_from_mWh","min_mV","max_mV"))
    t.writerow(("idle_on","on_s","table_mWh","graph_mWh","last_mV","min_mV","vertices","max_step_mWh"))
    for i,r in enumerate(DUTY):
        for j,s in enumerate(ON):
            trace=points(draws,i,j)
            last=trace[-1]
            step=max(p[0]-q[0] for q,p in zip(trace,trace[1:]))
            t.writerow((r,s,TABLE[i][j],f"{last[0]:.4f}",f"{last[1]:.4f}",f"{min(v for x,v in trace):.4f}",len(trace),f"{step:.4f}"))
            for k,(low,high) in enumerate(summarize(trace)):
                w.writerow((r,s,k*STEP,low,high))
    return {"envelopes.csv":box.getvalue(),"endpoint.csv":book.getvalue()}


def verify(source,write=False):
    for name,raw in outputs(source).items():
        p=HERE/name
        if write:
            p.write_text(raw)
        if p.read_text()!=raw:
            raise ValueError("Numerical summaries changed at "+name)


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("pdf",type=Path)
    cli.add_argument("--write",action="store_true")
    cmd=cli.parse_args()
    verify(cmd.pdf,cmd.write)
