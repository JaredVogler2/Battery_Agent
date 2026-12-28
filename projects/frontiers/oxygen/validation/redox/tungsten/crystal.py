"""Monoclinic Li2MnO3 host from Lee et al., COD 1514066, revision 176808."""
from dataclasses import dataclass
from hashlib import sha256
from itertools import combinations, product
from math import cos, floor, radians, sin, sqrt
from pathlib import Path

HERE = Path(__file__).resolve().parent
COD_SHA = 'cf667f03cef88bd6762a5ead6f4390d809b24cda0bce2e2ace009fd80b63bfd1'
# COD records conventional C-centered fractional coordinates and multiplicity.
SITES = (('Mn1',4,0.,.1661,0.), ('Li1',2,0.,.5,0.), ('Li2',2,0.,0.,.5),
         ('Li3',4,0.,.6617,.5), ('O1',4,.2190,0.,.2260), ('O2',8,.2533,.3238,.2231))
CELL = 4.9166, 8.5065, 5.0117, 109.376


def check_cif(p):
    data = Path(p).read_bytes()
    if sha256(data).hexdigest()!=COD_SHA:
        raise ValueError('unexpected COD 1514066 bytes')
    lines=[x.split() for x in data.decode().splitlines()]
    def val(s):
        return float(s.split('(')[0])
    for key,x in zip(('length_a','length_b','length_c','angle_beta'), CELL):
        actual, = [val(r[1]) for r in lines if r and r[0]=='_cell_'+key]
        if actual != x:
            raise ValueError(key)
    for key,n,*xyz in SITES:
        r, = [r for r in lines if r and r[0]==key]
        if int(r[2])!=n or list(map(val,r[4:7]))!=xyz or val(r[7])!=1.:
            raise ValueError(key)


def lattice(size=2):
    a,b,c,beta=CELL
    tri=((a,0.,0.),(a/2,b/2,0.),(c*cos(radians(beta)),0.,c*sin(radians(beta))))
    return tuple(tuple(size*x for x in row) for row in tri)


def vector(frac, axes):
    return tuple(sum(x*row[j] for x,row in zip(frac,axes)) for j in range(3))


def mod1(x):
    y = round(x-floor(x),10)
    return 0. if y==1. else y


@dataclass(frozen=True)
class Atom:
    index: int       # one-based before replacement and vacancy creation
    site: str
    frac: tuple
    sub: int

    @property
    def element(self):
        return self.site[:-1]


def expand(size=2, inter=-1):
    """C-centered conventional → primitive (a, (a+b)/2, c), then repeat."""
    result=[]
    for name,n,x,y,z in SITES:
        points=set()
        for rot, mirror in product((1,-1), repeat=2):
            # Coordinates in a primitive cell. C-centering adds a lattice vector.
            p=tuple(mod1(t) for t in (rot*x-mirror*y,2*mirror*y,rot*z))
            points.add(p)
        if len(points)!=n//2:
            raise ValueError('wrong multiplicity')
        for r in product(range(size), repeat=3):
            for p in sorted(points):
                q=tuple((i+t)/size for i,t in zip(r,p))
                sub=0
                if name=='Mn1':
                    sub=(1 if p[1]<.5 else -1)*(inter**r[2])
                result.append(Atom(len(result)+1,name,q,sub))
    return tuple(result)


def distance(a,b,axes=None):
    if axes is None:
        axes=lattice()
    diff=[x-y for x,y in zip(a.frac,b.frac)]
    return sqrt(min(sum(t*t for t in vector([x+j for x,j in zip(diff,r)],axes))
                    for r in product((-1,0,1), repeat=3)))


def planes():
    atoms=expand()
    origin=atoms[0]
    for p in atoms:
        if p.element=='Li':
            yield p.index, p.site, round(distance(origin,p),6), p.frac


if __name__=='__main__':
    for x in planes():
        print(*x)
