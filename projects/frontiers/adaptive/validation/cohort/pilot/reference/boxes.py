"""Independent enumeration of packet polygons for the pilot decoder."""
from fractions import Fraction as F
from itertools import combinations
from random import Random
import sys

from files import HERE
from audit import A,B,T,j,D

eta=F(30,7200)
rho=j
cap=F("3.4")


def vertices(x,m,stamp,arrival=None):
    """List polygon vertices in (charge, scaled end), plus the t=0 section."""
    # Each entry represents a*q + b*t <= c.
    sides=[(1,0,min(cap,m+D/2)),(-1,0,-max(0,m-D/2)),
           (0,1,stamp+eta),(0,-1,-stamp+eta),
           (B,-1,x+j),(-A,1,-x+j)]
    if arrival is not None:
        sides.extend(((0,1,arrival),(0,-1,rho-arrival)))
    for (a,b,c),(f,g,h) in combinations(sides+[(0,1,F(0))],2):
        det=a*g-b*f
        if det:
            q=F(c*g-b*h,det)
            t=F(a*h-c*f,det)
            if all(k*q+l*t<=r for k,l,r in sides):
                yield q,t


def envelope(pts):
    values=list(pts)
    return min(q-max(0,t) for q,t in values),max(q+max(0,-t) for q,t in values)


def verify(n=90):
    path=list(sys.path)
    try:
        sys.path.insert(0,str(HERE.parent))
        import decision,gate
    finally:
        sys.path[:]=path
    rng=Random(923)
    clipped=0
    for i in range(n):
        # End near target. Include exact edges of each independent error box.
        q=F(rng.randrange(250,980),1000)
        r=(A,B,(A+B)/2)[i%3]
        x=r*q+F(rng.randrange(-45,46),7200)
        t=-x+r*q+(j,-j,F(0))[(i//3)%3]
        m=q+(F(0),D/2,-D/2)[(i//5)%3]
        stamp=t+(-eta,F(0),eta,rng.randint(-9,9)*eta/10)[i%4]
        arrival=t+(rho,F(0),rho/2)[(i//4)%3]
        snapshot=arrival-rho
        packet=decision.rule.Packet(m,stamp,arrival)
        # At receipt, the packet is admissible. The immediately preceding
        # snapshot must treat the same packet as unavailable.
        seen=decision.message(x,j,snapshot,packet)
        if seen!=envelope(vertices(x,m,stamp,arrival)):
            raise ValueError("Bad arrival update")
        old=decision.message(x,j,snapshot-F(1,7200000),None)
        if old[0]>q or old[1]<q:
            raise ValueError("Unsafe pending bound")
        a=gate.box(dict(zip(gate.FIELDS,[str(i),T-7200*x,60,F("673.2"),
                    F("686.8"),T+7200*stamp,30,1000*m,10])))
        before=(a.lo/1000-max(0,(a.t_lo-T)/7200),
                a.hi/1000+max(0,(T-a.t_hi)/7200))
        if before!=envelope(vertices(x,m,stamp)):
            raise ValueError("Bad standalone charge/stop box")
        if not before[0]<=seen[0]<=seen[1]<=before[1]:
            raise ValueError("Receipt weakened a bound")
        clipped+=seen!=before
    return n,clipped


if __name__=="__main__":
    print("Boxes tested and strictly tightened",*verify())
