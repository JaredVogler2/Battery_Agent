"""F09 independent joint optimization and check against Fig. 1c."""
import argparse
import csv
from math import comb
from pathlib import Path

import numpy as np
from scipy.optimize import linprog
from scipy.sparse import csr_matrix

from voltage import HERE, verify_pdf
from balance import read, SHARE
from extract import verify as verify_markers

NOMINAL = (.55, .34)
OUTPUT = HERE/"crosscheck.csv"


def fig1(pdf):
    import pymupdf
    verify_pdf(pdf)  # checks pinned hash before using other paths
    verify_markers(pdf)
    with pymupdf.open(pdf) as doc:
        p = doc[1].get_drawings()
        p2 = doc[2].get_drawings()
    base,top = [p[j]["rect"].y0 for j in (25,31)]
    curves = []
    for j,count,key in [(41,290,48),(33,284,44)]:
        items = p[j]["items"]
        if len(items)!=count or p[j]["color"]!=p[key]["color"]:
            raise ValueError("Fig. 1c legend or path count")
        curves.append(sample(items,base,top,1))
    # Separate denominator check from the Fig. 2 load-curve axes.
    widths = [p2[i]["items"][first][1].x-p2[i]["items"][-1][-1].x
              for i,first in [(23,284),(53,257)]]
    capacities = [w*span/(p2[end]["rect"].x0-p2[start]["rect"].x0)
                  for w,(start,end,span) in zip(widths,[(9,14,250),(40,44,200)])]
    unit = 96485.33212/(3.6*85.284)
    return curves,tuple(e*unit/c for e,c in zip((.48,.22),capacities))


def fig2():
    with (HERE/"paths.csv").open() as f:
        data = list(csv.DictReader(f))
    curves = []
    for c in ("2","100"):
        rows = [r for r in data if r["cycle"]==c]
        items = [(r["kind"],*[(float(r["x"+str(i)]),float(r["y"+str(i)]))
                               for i in range(4 if r["kind"]=="c" else 2)]) for r in rows]
        curves.append(sample(items,float(rows[0]["two_V_y"]),float(rows[0]["five_V_y"]),-1))
    return curves


def sample(items,base,top,direction):
    points = []
    last = None
    t = np.linspace(0,1,129)[:,None]
    for kind,*pts in items:
        if last is not None and last!=pts[0]:
            raise ValueError("broken plot")
        last = pts[-1]
        arr = np.array(pts,float)
        n = {"c":3,"l":1}[kind]
        if np.any(np.diff(arr,axis=0)*[direction,1]<0):
            raise ValueError("plot reverses")
        points.append(sum(comb(n,i)*t**i*(1-t)**(n-i)*a for i,a in enumerate(arr)))
    x,y = np.vstack(points).T
    q = np.maximum.accumulate((x-x[0])/(x[-1]-x[0]))
    return q,2+3*(base-y)/(base-top)


def solve(c,eq,rhs,bounds,rows=None,limits=None):
    A = None if rows is None else csr_matrix(rows)
    res = linprog(c,A,limits,csr_matrix(eq),rhs,bounds=bounds)
    if not res.success:
        raise ArithmeticError(res.message)
    return res.fun


def joint(volts,f,spectral):
    """Minimize a common ceiling on both declines, with both allocations free."""
    n = len(volts[0])
    m = 2*n+5  # 2n oxygen amounts, two offset/gain pairs, common ceiling
    rows,limits,eq = [],[],[]
    for i,cycle in enumerate((2,100)):
        z = np.zeros(m)
        z[i*n:(i+1)*n] = 1
        eq.append(z)
        if spectral:
            y,up,down,_ = read(cycle)
            for j in range(5):
                z = np.zeros(m)
                z[i*n:i*n+j*n//4] = 1
                z[2*n+2*i] = -1
                z[2*n+2*i+1] = max(0.,float(y[j]-down[j]))
                rows.append(z.copy())
                z[2*n+2*i+1] = float(y[j]+up[j])
                rows.append(-z)
                limits.extend([0.,0.])
    a,b = f
    v,w = volts
    rows.extend([np.r_[v/a,-w/b,0,0,0,0,-1],np.r_[-v/(1-a),w/(1-b),0,0,0,0,-1]])
    limits.extend([0,w.mean()/(1-b)-v.mean()/(1-a)])
    bounds = [(0,1/n)]*(2*n)+[(0,None)]*4+[(None,None)]
    return solve(np.r_[np.zeros(m-1),1],eq,f,bounds,rows,limits)


def opposition(v,f,R):
    """Signed oxygen charge = ordinary allocation plus excess minus reversal."""
    n = len(v)
    if max(abs(v-3.4))>1.41:
        raise ArithmeticError("voltage radius")
    bound = (f*(R-3.4)-np.maximum(v-3.4,0).mean())/1.41
    lp = solve(np.r_[np.zeros(n),np.ones(2*n)],
               [np.r_[v,v,-v],np.r_[np.ones(2*n),-np.ones(n)]],[f*R,f],
               [(0,1/n)]*n+[(0,None)]*(2*n))
    if lp<bound-1e-7:
        raise ArithmeticError("signed bound violated")
    return bound,lp


def audit(label,curves,f,n):
    volts = [np.interp((np.arange(n)+.5)/n,*trace) for trace in curves]
    m,w = (v.mean() for v in volts)
    R = m+(1-f[0])*(m-w)/(f[0]-f[1])
    record = dict(source=label,bins=n,share2=f[0],share100=f[1],mean2_V=m,mean100_V=w,
                  shares_mV=1000*joint(volts,f,False),one_span_mV=1000*joint(volts,f,True))
    for cycle,v,share in zip((2,100),volts,f):
        b,s = opposition(v,share,R)
        record[f"bound{cycle}_pct"] = 100*b
        record[f"signed_lp{cycle}_pct"] = 100*s
    return record


def fine_figure(curves):
    """Apply the main rearrangement formula to a finer Fig. 1c quadrature grid."""
    from constraints import extreme
    n = 1_000_000
    q = np.arange(n+1)/n
    volts = [np.interp(q[:-1]+.5/n,*trace) for trace in curves]
    m,w = (v.mean() for v in volts)
    R = m+(1-NOMINAL[0])*(m-w)/.21
    record = dict(source="fig1c_quadrature",bins=n,share2=.55,share100=.34,
                  mean2_V=m,mean100_V=w)
    for spectral,key in [(False,"shares_mV"),(True,"one_span_mV")]:
        gaps = []
        for cycle,v,f in zip((2,100),volts,NOMINAL):
            c = np.r_[0,v.cumsum()/n]
            nodes = extreme(cycle,SHARE[cycle],1,False,True)[0] if spectral else (0,f)
            start = np.arange(len(nodes)-1)/(len(nodes)-1)
            stop = start+np.diff(np.asarray(nodes,float))
            E = sum(np.interp(stop,q,c)-np.interp(start,q,c))
            gaps.append((E-f*v.mean())/(f*(1-f)))
        record[key] = 1000*(m-w-.21*min(gaps))
    for cycle,v,f in zip((2,100),volts,NOMINAL):
        record[f"bound{cycle}_pct"] = 100*(f*(R-3.4)-np.maximum(v-3.4,0).mean())/1.41
        record[f"signed_lp{cycle}_pct"] = ""
    return record


def check(pdf=None,write=False):
    inputs = [("fig2",fig2(),NOMINAL)]
    if pdf:
        paths,shares = fig1(pdf)
        inputs.extend([("fig1c",paths,NOMINAL),("fig2_electrons",inputs[0][1],shares)])
    elif write:
        raise ValueError("supply the PDF for complete regeneration")
    rows = [audit(*args,n) for args in inputs for n in (2000,8000)]
    if pdf:
        rows.append(fine_figure(paths))
    if write:
        with OUTPUT.open("w") as out:
            writer = csv.DictWriter(out,fieldnames=list(rows[0]),lineterminator="\n")
            writer.writeheader()
            for r in rows:
                writer.writerow({k:v if isinstance(v,(str,int)) else round(v,8)
                                 for k,v in r.items()})
    with OUTPUT.open() as data:
        table = list(csv.DictReader(data))
    if len(table)!=7:
        raise ValueError("missing comparison")
    for row,stored in zip(rows,table):
        if row["source"]!=stored["source"] or row.keys()!=stored.keys():
            raise ValueError("mismatched data")
        for k in row.keys()-{"source"}:
            if row[k]==stored[k]=="":
                continue
            np.testing.assert_allclose(row[k],float(stored[k]),rtol=0,atol=1e-6)
    print("Verified",len(rows),"crosschecks")


if __name__=="__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("pdf",nargs="?",type=Path)
    parser.add_argument("--write",action="store_true")
    args = parser.parse_args()
    check(args.pdf,args.write)
