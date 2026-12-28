"""Recover monotone discharge curves and integrate the plotted Bezier paths."""
from bisect import bisect_left
import csv
from fractions import Fraction as Q
from hashlib import sha256
from io import StringIO
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from extract import PDF_HASH


def recover(path):
    import pymupdf

    if sha256(path.read_bytes()).hexdigest() != PDF_HASH:
        raise ValueError("unexpected Marie et al. source PDF")
    with pymupdf.open(path) as doc:
        paths = doc[2].get_drawings()
    output = StringIO()
    writer = csv.writer(output, lineterminator="\n")
    writer.writerow(["cycle","segment","two_V_y","five_V_y","kind","x0","y0",
                     "x1","y1","x2","y2","x3","y3"])
    # Vector indices 23 and 53 on printed page 820, zero-based.
    for cycle,ix,first in ((2,23,284),(100,53,257)):
        items = paths[ix]["items"]
        if first != 1+min(range(len(items)),key=lambda j: items[j][-1].y):
            raise ValueError("discharge start")
        tick = [paths[ix-j]["rect"].y0 for j in [4,1]]
        for n,(kind,*points) in enumerate(items[first:],1):
            if kind not in ("l","c"):
                raise ValueError("shape")
            coords = [f"{v:.3f}" for point in points for v in point]
            writer.writerow([cycle,n,*[f"{y:.3f}" for y in tick],kind,
                             *coords,*([""]*(8-len(coords)))])
    return output.getvalue()


def verify_pdf(path,write=False):
    data = recover(path)
    if write:
        (HERE/"paths.csv").write_text(data)
    if data != (HERE/"paths.csv").read_text():
        raise ValueError("discharge paths changed")
    print("Verified",len(data.splitlines())-1,"segments from Fig. 2a,d")


def power(points):
    """Bernstein control points to increasing power coefficients."""
    if len(points)==2:
        return (points[0],points[1]-points[0])
    a,b,c,d = points
    return (a,3*(b-a),3*(a-2*b+c),d-3*c+3*b-a)


def evaluate(coef,t):
    val = Q(0)
    for a in reversed(coef):
        val = val*t+a
    return val


def primitive(x,y):
    """Polynomial primitive of y(t) dx(t), zero constant."""
    out = [Q(0)]*(len(x)+len(y)-1)
    for i,a in enumerate(x[1:],1):
        for j,b in enumerate(y):
            out[i+j] += i*a*b/(i+j)
    return tuple(out)


class Discharge:
    def __init__(self,cycle):
        with (HERE/"paths.csv").open() as f:
            rows = [r for r in csv.DictReader(f) if int(r["cycle"])==cycle]
        if len(rows)!={2:291,100:285}[cycle]:
            raise ValueError("path count")
        x0 = Q(rows[0]["x0"])
        end = Q(rows[-1]["x3"] or rows[-1]["x1"])
        self.segments = []
        self.xs = [Q(0)]
        self.integral = [Q(0)]
        last = None
        for index,row in enumerate(rows,1):
            n = {"l":2,"c":4}[row["kind"]]
            y0,y1 = map(Q,(row["two_V_y"],row["five_V_y"]))
            x = [(x0-Q(row[f"x{i}"]))/(x0-end) for i in range(n)]
            y = [2+3*(y0-Q(row[f"y{i}"]))/(y0-y1) for i in range(n)]
            if (int(row["segment"])!=index or x[0]!=self.xs[-1] or
                    (last is not None and last!=y[0]) or x!=sorted(x) or
                    y!=sorted(y,reverse=True) or min(y)<Q("1.99") or max(y)>5):
                raise ValueError("discontinuity or nonmonotone trace")
            xx,yy = power(x),power(y)
            antiderivative = primitive(xx,yy)
            self.segments.append((xx,yy,antiderivative))
            self.xs.append(x[-1])
            self.integral.append(self.integral[-1]+sum(antiderivative))
            last = y[-1]
        self.mean = self.integral[-1]

    def prefix(self,q):
        """Enclose the area through normalized discharge q by monotone inversion."""
        if not 0<=q<=1:
            raise ValueError("outside discharge")
        i = bisect_left(self.xs,q)
        if self.xs[i]==q:
            return self.integral[i],self.integral[i]
        xx,_,area = self.segments[i-1]
        lo,hi = Q(0),Q(1)
        for _ in range(45):
            mid = (lo+hi)/2
            if evaluate(xx,mid)<q:
                lo = mid
            else:
                hi = mid
        low,high = (self.integral[i-1]+evaluate(area,t) for t in (lo,hi))
        if not 0<=high-low<Q("1e-12"):
            raise ArithmeticError("area tolerance")
        return low,high

    def window(self,left,right):
        if right<left:
            raise ValueError("reversed interval")
        a,b = self.prefix(left)
        c,d = self.prefix(right)
        return c-b,d-a


if __name__=="__main__":
    verify_pdf(Path(sys.argv[1]),"--write" in sys.argv)
    for cycle in (2,100):
        print(cycle,float(Discharge(cycle).mean))
