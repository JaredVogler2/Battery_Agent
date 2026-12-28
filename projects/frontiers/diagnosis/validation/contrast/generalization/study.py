"""F16 pack transfer. Shared protocol constants and reproducible result tables."""
from pathlib import Path
from hashlib import sha256
from statistics import mean
import csv
from io import StringIO
import math

HERE = Path(__file__).resolve().parent
BLOCKS = (195,215,227,247,271,281,307,331,357,374,390)
PLAN = "a198e00536810ecfd79140729187f0e78367df781874ae8cc12e263289de6872"
ORIGINAL = "4a3cbd27570d66e82ba011af3e0679c314462fc5ebe98de3bc26072ea45241d6"
ANCHORS = (4.,3.5)
MODES = ("C","W","W_raw","C_to_W")


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def read(name,root=HERE):
    with (root/(name+".csv")).open() as f:
        return list(csv.DictReader(f))


def write(name,rows,replace=False,root=HERE):
    f = StringIO()
    rows = list(rows)
    w = csv.DictWriter(f,list(rows[0]),lineterminator="\n")
    w.writeheader()
    for row in rows:
        w.writerow({k:f"{v:.9f}" if type(v)==float else v for k,v in row.items()})
    path = root/(name+".csv")
    if replace:
        path.write_text(f.getvalue())
    elif path.read_text()!=f.getvalue():
        raise ValueError("Table drift in "+name)
    return digest(path)


def short_ratio(a,b,j,k):
    """Divide by exposure on the lower-charge side. Reverse sign on swap."""
    if min(j,k)<=0:
        raise ValueError("positive exposure needed")
    return (a-b)/(k if a>b else j)


def clocks(ma,h1,h2,j1,j2,t1,t2):
    return dict(clock=ma*(t1-t2)/(3.7*min(t1,t2)),
                two_time=ma*(h1-h2)/(3.7*min(h1,h2)),
                two_voltage=ma*short_ratio(h1,h2,j1,j2))


def pair(block,mode):
    return {"C":(block,block+1),"W":(block+2,block+3),
            "W_raw":(block+2,block+3),"C_to_W":(block+1,block+2)}[mode]


def label(q1,q2,r1,r2,j1,j2):
    """Second minus first excess over a given service charge, in mS."""
    return (q2-r2)/j2-(q1-r1)/j1


def statistics(pairs,truth):
    n = len(pairs)
    errors = [p-t for p,t in zip(pairs,truth,strict=True)]
    out = dict(n=n,mae=mean(map(abs,errors)),bias=mean(errors),
               worst=max(map(abs,errors)))
    for cut,suffix in ((10,"10"),(7.5,"75")):
        def big(x):
            return abs(x)>=cut
        out["positive"+suffix] = sum(map(big,truth))
        out["cross"+suffix] = sum(map(big,pairs))
        out["false"+suffix] = sum(big(p) and not big(t) for p,t in zip(pairs,truth))
        out["miss"+suffix] = sum(big(t) and (not big(p) or p*t<=0) for p,t in zip(pairs,truth))
    return out

