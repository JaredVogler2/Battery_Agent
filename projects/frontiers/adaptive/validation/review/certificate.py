"""Small independent lower and upper certificates for the 3+3 Zhang result.

Use the existing physical projection onto start h and two *reference*
targets. No analytic X,Y formulas are used by conflict_window or vertices.
"""
from fractions import Fraction as R
import csv
from io import StringIO
from batches import HERE, prepend, maps, ev, plan, fixed_width
from replay import setup
from crosscheck import pairs

GOAL = R(".10690508")
TOP = R(".10690510")


def conflict_window(g, low, high):
    """Open interval of starts separating this pair, for these examples only."""
    parts=[]
    for poly in pairs(g):
        left,right=g.meter.drift,None
        for (c,h,v,y),_ in poly:
            fixed=c+v*low+y*high
            if h>0:
                left=max(left,-fixed/h)
            elif h<0:
                r=-fixed/h
                right=min(right,r) if right is not None else r
            elif fixed<0:
                break
        else:
            if right is None or right>=left:
                parts.append((left,right))
    united=[]
    for left,right in sorted(parts,key=lambda x:x[0]):
        if not united or (united[-1][1] is not None and united[-1][1]<left):
            united.append((left,right))
        elif united[-1][1] is not None:
            united[-1]=(united[-1][0],None if right is None else max(united[-1][1],right))
    if len(united)!=2 or united[0][0]!=g.meter.drift or united[-1][1] is not None:
        raise ValueError("Expected exactly one interior separating interval")
    return united[0][1],united[-1][0]


def propose(g,a,b,k,m,d):
    """Find k+1 child target pairs costing too much after k preassigned starts."""
    v,y=a+g.mismatch,b-g.mismatch
    core=d-2*g.mismatch
    base=((R(0),core),(y-core,y))
    reach=prepend(g,base,m)
    step,_=maps(g,reach)
    eps=R(1,10**10 if m else 10**16)
    for _ in range(k+1):
        yield v-g.mismatch,ev(reach,v)+g.mismatch+eps
        v=ev(step,v)+100*eps


def records():
    g,a,b,*_=setup()
    for k in range(1,6):
        m=6-k
        for j,(lo,hi) in enumerate(propose(g,a,b,k,m,GOAL)):
            yield k,0,j,lo,hi,*conflict_window(g,lo,hi)
            for t,(x,y) in enumerate(propose(g,lo,hi,m,0,GOAL)):
                yield k,j+1,t,x,y,*conflict_window(g,x,y)


def verify_lower(rows):
    """Check proposed pairs without using reach, update or parallel algorithms."""
    g,a,b,*_=setup()
    book={}
    for k,parent,j,x,y,l,r in rows:
        if (k,parent,j) in book or conflict_window(g,x,y)!=(l,r) or l>=r:
            raise ValueError("Bad separating window")
        book[k,parent,j]=x,y,l,r
    for k in range(1,6):
        for parent in range(k+2):
            if parent==0:
                lower,upper,count=a,b,k
            else:
                lower,upper,*_=book[k,0,parent-1]
                count=6-k
            windows=[]
            for j in range(count+1):
                x,y,l,r=book[k,parent,j]
                if not lower<=x<y<=upper or y-x<=GOAL:
                    raise ValueError("Invalid pair")
                windows.append((l,r))
            data=sorted(windows)
            if any(right>left for (_,right),(left,_) in zip(data,data[1:])):
                raise ValueError("One start could cover two obligations")


def clip(poly, c, v, y):
    if not poly:
        return ()
    out=[]
    x0,y0=poly[-1]
    r=c+v*x0+y*y0
    for x1,y1 in poly:
        s=c+v*x1+y*y1
        if s*r<0:
            f=r/(r-s)
            out.append((x0+(x1-x0)*f,y0+(y1-y0)*f))
        if s>=0:
            out.append((x1,y1))
        x0,y0,r=x1,y1,s
    return tuple(dict.fromkeys(out))


def vertices(g,a,b,starts):
    """Union of polygons of possible shared endpoint pairs after a batch."""
    active={((a,a),(a,b),(b,b))}
    for t in starts:
        new=set()
        for triangle in active:
            for cone in pairs(g):
                polygon=triangle
                for (c,h,v,y),_ in cone:
                    polygon=clip(polygon,c+h*t,v,y)
                    if not polygon:
                        break
                if polygon:
                    new.add(polygon)
        active=new
    return set().union(*active)


def verify_upper():
    g,a,b,*_=setup()
    proposal=plan(g,a,b,(3,3),TOP)
    p=vertices(g,a,b,proposal.starts)
    # At this goal every core gap is above the gate. The final fixed batch
    # condition at a fixed goal is affine on this triangle. Check vertices.
    if not proposal.passes or not p or max(fixed_width(g,x,y,3) for x,y in p)>TOP:
        raise ValueError("First-batch guarantee failed")
    return p


def dump():
    out=StringIO()
    w=csv.writer(out,lineterminator="\n")
    w.writerow("first_n parent_id pair_zero low_Ah high_Ah from_h_open to_h_open".split())
    w.writerows(records())
    return out.getvalue()


def load():
    with (HERE/"conflicts.csv").open() as f:
        rows=csv.reader(f)
        next(rows)
        return [(*map(int,r[:3]),*map(R,r[3:])) for r in rows]


if __name__=="__main__":
    import sys
    if "--write" in sys.argv:
        (HERE/"conflicts.csv").write_text(dump())
    rows=load()
    verify_lower(rows)
    print(len(rows),"target pairs,",len(verify_upper()),"upper vertices")
