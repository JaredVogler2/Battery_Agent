"""First-stop inversion for every positive demand rate, including r <= L."""
from dataclasses import dataclass
from fractions import Fraction as R
from planner import tolerance
from inverse import Reading, Family, Incompatible, parts


@dataclass(frozen=True)
class Shifted:
    """Dual representation for the parent's prefix and roof inequalities.

    h is the intercept of the elevated demand line, not a physical start.
    The demand for an upper witness rises by u. Lower thresholds fall by u.
    """
    original: Reading
    u: R

    @property
    def h(self):
        return self.original.h-self.u/self.rate

    @property
    def rate(self):
        return self.original.rate

    @property
    def low(self):
        return self.original.low-self.u

    @property
    def high(self):
        x=self.original.high
        return None if x is None else x+self.u

    def demand(self,t):
        return self.original.demand(t)+self.u

    def end(self):
        return self.original.end()

    def floor(self,t,speed):
        return self.original.floor(t,speed)-self.u

    def permits(self,t,y,speed):
        return self.original.permits(t,y+self.u,speed)


class Population(Family):
    """One parent and arbitrarily many separately perturbed fresh specimens."""
    def __init__(self, readings, tolerances, speed, cap=100):
        self.speed=tolerance(speed)
        self.cap=tolerance(cap)
        self.data=tuple(Shifted(r,tolerance(u)) for r,u in zip(readings,tolerances,strict=True))
        self.stops=[]
        for i,r in enumerate(self.data):
            if r.original.low>self.cap:
                raise Incompatible("Reading exceeds cap")
            if r.high is not None:
                feasible=tuple(parts(r,self.data,self.speed,self.cap+r.u))
                if not feasible:
                    raise Incompatible(f"No permissible stop for row {i+1}")
                self.stops.append((r,feasible))

    def replay(self,t,y):
        """Return the parent upper anchors and a witness for every specimen."""
        anchors=self.witness(t,y)
        ceilings=iter(anchors[1:])
        samples=[]
        for r in self.data:
            curve=tuple((s,q+r.u) for s,q in anchors)
            if r.high is not None:
                s,z=next(ceilings)
                curve += ((s,z-r.u),)
            charge=self.simulate(curve,r.original)
            if charge<r.original.low or (r.high is not None and charge>r.original.high):
                raise ArithmeticError("Bad first stop")
            samples.append((curve,charge))
        return anchors,samples
