"""Five-assay origin obstruction. Exact calculations for the Zhang scenario."""
from dataclasses import dataclass
from fractions import Fraction as F
from functools import lru_cache

a, b = F(3809773,8500000), F("0.968788")
d, D = F(".036"), F(".020")
A, B = F(1250,1683), F(1250,1717)
j = rho = F(1,120)
C = F(".8")
K = F("2.75")                 # L*T
MINUTES = 120                 # Convert scaled clock to minutes
LIMIT = F(200, MINUTES)       # Starting hypothesis for contradiction


def check(ok):
    if not ok:
        raise ArithmeticError("Failed span identity")


def Y(v, y):
    return v-(1-A)*(y-D)+j


def X(v, y):
    return y-(1-B)*(v+D)-j


def E(c):
    return B*(c+D)+rho


def horizon(c, r):
    return r*E(c)+Y(c,c+d)+j


@dataclass(frozen=True)
class Line:
    m: F
    h: F

    def __call__(self, v):
        return self.m*v+self.h

    def inverse(self, w):
        return (w-self.h)/self.m

    def at_X(self):
        return Line(self.m-1+B,self.h-j-(1-B)*D)

    def at_Y(self):
        return Line(1-(1-A)*self.m,j-(1-A)*(self.h-D))

    def advance(self, v, k):
        for _ in range(k):
            v = self.at_Y().inverse(self.at_X()(v))
        return v


@lru_cache(None)
def oracle(n, rounds):
    """Affine overestimate of the best high endpoint given a low endpoint."""
    base = Line(F(1),d)
    if not n or not rounds:
        return base
    options = [oracle(n-k,rounds-1) for k in range(1,n+1)]
    def bound(v):
        candidates = [v+d]
        for k,G in enumerate(options,1):
            check(1-B<G.m<=1 and G(v)>=v+d and G.at_Y()(v)<=G.at_X()(v))
            candidates.append(G(G.advance(v,k)))
        return max(candidates)
    z = b-d
    p,q = bound(a),bound(z)
    m = (q-p)/(z-a)
    return Line(m,p-a*m)


def slots(k):
    """Necessary ordered first-batch lead bounds at C on the high family."""
    G = oracle(5-k,2)
    check(G(G.advance(C,k-1)) < b)
    if G(G.advance(C,k)) < b:
        return None
    forward, reverse = C, G.inverse(b)
    lo,hi = [],[]
    for _ in range(k):
        hi.append(G.at_X()(forward))
        forward = G.at_Y().inverse(hi[-1])
        lo.insert(0,G.at_Y()(reverse))
        reverse = G.at_X().inverse(lo[0])
    check(all(Y(C,b)<=l<=h<=X(C,b) for l,h in zip(lo,hi)))
    return tuple(lo),tuple(hi)


FIRST_MAX = oracle(4,4).at_X()(a)
PIVOT = oracle(4,2).at_Y()(oracle(4,2).inverse(b))


def common():
    check(oracle(4,4)(a)<b and FIRST_MAX+j+LIMIT<K)
    check(j*2>=B*D and D<d)
    check(FIRST_MAX+j+LIMIT < horizon(C,3))
    check(oracle(4,3)(C)<b)
    check([k for k in range(1,6) if slots(k)]==[1,2,3])


def conditions(k, rank, side):
    """Return an affine certificate for this interval of first leads.

    Rank is zero-based, ordered by increasing x, among the k commitments
    before E(C). Early and late describe the common answer selected for the
    first trial in the second family. A closed late upper end is a limit.
    """
    lo,hi = slots(k)
    left,right = lo[rank],min(hi[rank],FIRST_MAX)
    early = side=="early"
    if early:
        left = max(left,PIVOT)
    else:
        right = min(right,PIVOT)
    if left>=right:
        return None
    # Four-minus-k tests cannot complete this high-family continuation.
    G = oracle(4-k,2)
    check(G(C)<b and G.at_Y().m>0)
    wall = E(C)+G.at_Y()(C)
    gate = None
    if k>1:
        others = min(z for i,z in enumerate(lo) if i!=rank)
        # Round the critical lower target down. The strict inequality
        # excludes two commitments on the high transcript before E(gate).
        first_two = min(others,left)
        G = oracle(3,3)
        gate = F(int(1000*G.at_X().inverse(first_two)),1000)
        check(a<gate<C and G(gate)<b and G.at_X()(gate)<first_two)
        check(X(gate,b)>max(hi))
        wall = min(wall,E(gate)+others)
    # Check the minimum remaining span and any incompatible second origin.
    # Each branch is affine in the first lead x. Endpoint checks suffice.
    evaluated = []
    for x in (left,right):
        if early:
            G = oracle(4,3)
            c = G.at_X().inverse(x)
            check(a<c<b-d and oracle(3,3)(c)<G(c)<b)
            # Take c from the left and y strictly above G(c).
            cap = oracle(3,3).at_X()(c)
            groups = 3
            # If k=3 then two of the four remaining origins have to be
            # early enough for the C family. Compare with the other family.
            check(oracle(2,2)(c)<G(c))
            gap = wall-cap+E(c)+oracle(2,2).at_Y()(c) - E(C)-hi[-1]
        else:
            # y=b, latest slow common report. As x tends to PIVOT
            # from below the two-round obstruction becomes tight.
            c = x-j+(1-A)*(b-D)
            check(a<c<b-d and oracle(4,2)(c)<=b and oracle(2,2)(c)<b)
            cap = X(c,b)
            groups = 2
            gap = None
        check(wall>x)
        price = wall-x+horizon(c,groups)-j-cap
        evaluated.append((price,gap))
    need = min(z[0] for z in evaluated)
    gap = min(z[1] for z in evaluated) if early and k==3 else None
    return k,rank+1,side,left,right,gate,wall,need,gap


def cases():
    common()
    for k in (1,2,3):
        for rank in range(k):
            for side in ("late","early"):
                result = conditions(k,rank,side)
                if result is not None:
                    yield result


def lower():
    return min([LIMIT]+[p for *_,p,gap in cases() if gap is None or gap<=0])


if __name__=="__main__":
    for row in cases():
        print(*[float(t) if isinstance(t,F) else t for t in row[:-2]],
              "min",float(120*row[-2]),"collision",float(120*(row[-1] or 0)))
    print("Lower bound in minutes",float(120*lower()))
