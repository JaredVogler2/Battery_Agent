"""C103–105, C107. Exact finite-frequency tests of the large contact ratio.

Input is the normalized Niu S19 table. The optional source check regenerates
each fraction. No optimizer, frequency gridding or minimum mode rate.
"""
from argparse import ArgumentParser
from csv import reader, writer
from fractions import Fraction as Q
from functools import lru_cache
from io import StringIO
from math import comb, lcm
from pathlib import Path
from typing import NamedTuple


OUT=Path(__file__).resolve().parents[1]/'results'
TABLE=OUT/'contact_band_amplitudes.csv'
WEIGHTS=tuple(map(Q,('.07367971050745','.02378362836856','2.291319689643')))
H=Q(10)


class Case(NamedTuple):
    low: Q
    top: Q  # 0 denotes unrestricted
    rate: Q
    extra: Q
    beta0: Q
    beta1: Q
    price: Q = Q(0)  # extra penalty per unit of missing dispersion


CASES=tuple(Case(*map(Q,row)) for row in [
    ('.01',10,0,'4.4','.13','.184'),
    ('.005',10,0,'5.7','.03','.04'),
    ('.001',10,0,'6.15','.002','.002'),
    ('.001',100,0,'2.6','.002','.002'),
    ('.01',0,5,'4.3','.13','.18165'),
    ('.001',0,3,'6.25','.002','.002'),
    ('.001',0,4,'6.3','.002','.002'),
    ('.001',0,'2.5','6.125','.002','.002')
])


STRENGTH=(
    Case(*map(Q,('.001',0,0,'6.265','.002','.0015','.015'))),
    Case(*map(Q,('.001',0,0,'5.35','.002','.002','.01'))),
)


def require(ok,what):
    if not ok:
        raise ValueError(what)


def write_check(path,lines,write):
    s=StringIO()
    writer(s,lineterminator='\n').writerows(lines)
    if write:
        path.write_text(s.getvalue())
    require(path.read_text()==s.getvalue(),'stale '+path.name)


def source(path,write=False):
    from contact_phase import contact
    raw=contact(path)
    x0=max(r[1] for r in raw)
    y0=max(r[2] for r in raw)
    data=[('frequency_Hz','enhanced_over_peak','weak_over_peak')]
    data.extend((f,x/x0,y/y0) for f,x,y in raw)
    write_check(TABLE,data,write)


@lru_cache(None)
def amplitudes():
    with TABLE.open() as f:
        it=reader(f)
        next(it)
        rows=tuple(tuple(map(Q,r)) for r in it)
    require(len(rows)==16 and all(a[0]<b[0] for a,b in zip(rows,rows[1:])),'input')
    for k in (1,2):
        require(max(r[k] for r in rows)==1 and min(r[k] for r in rows)>0,'normalization')
    return rows


def contrast(e=Q('.05'),weights=WEIGHTS,indices=(9,11)):
    """Return d, f, enhanced-arm flag for the necessary squared contrasts."""
    z=amplitudes()
    xp,yp=(v-e for v in z[1][1:])
    require(min(weights)>0 and len(indices)+1==len(weights) and min(xp,yp)>0,'sign')
    dq=weights[-1]*((z[0][2]+e)/yp)**2
    terms=[(dq,z[0][0],False),(-weights[-1],z[1][0],False)]
    for i,w in zip(indices,weights[:-1],strict=True):
        terms.extend(((w,z[i][0],True),(-w*(xp/(z[i][1]+e))**2,z[1][0],True)))
    require(sum(d*f*f for d,f,x in terms if x)>0,'convexity')
    return terms


def multiply(a,b):
    out=[Q(0)]*(len(a)+len(b)-1)
    for i,x in enumerate(a):
        if x:
            for j,y in enumerate(b):
                out[i+j]+=x*y
    return out


def add(dest,src,w=1):
    for j,v in enumerate(src):
        if v:
            dest[j]+=w*v


def outer(dest,x,y,w=1):
    for row,a in zip(dest,x,strict=True):
        if a:
            add(row,y,w*a)


def kernel(case,inverse,terms=None):
    """Return numerator for g and matrix for N after clearing denominators.

    For case=None, use the unweighted total mass check for C75 instead.
    """
    if terms is None:
        terms=contrast()
    poles=sorted(set(f for d,f,x in terms)|({H,case.low} if case else set()))
    def denom(skip=None,decay=True):
        q=[H,1] if case and decay else [Q(1)]
        for f in poles:
            if f!=skip:
                q=multiply(q,[f*f,0,1])
        return q
    den=denom()
    n=len(den)-int(case is not None and not case.price)
    c=[Q(0)]*n
    b=c.copy()
    M=[c.copy() for _ in range(n)]
    A=C0=Q(0)
    for d,f,x in terms:
        v=f*inverse if x else f
        A+=d*v*v
        C0+=d
        q=denom(f)
        real=[f*f*y for y in q]+[Q(0)]*(n-len(q))
        imag=[Q(0)]+[f*y for y in q]+[Q(0)]*(n-1-len(q))
        add(c,real,d)
        add(b,imag,d*v)
        outer(M,real,real,d)
        outer(M,imag,imag,d)
    require(A<0,'weak curvature')
    outer(M,b,b,-1/A)
    if case is None:
        z=[v/Q('6.2169745') for v in den]
        outer(M,z,c)
        outer(M,c,z)
        outer(M,z,z,C0)
        return None,M
    L,T,k,m,p0,p1,price=case
    require(0<L<H and T>=0 and k>=0 and m>0 and price>=0,'invalid test')
    sigma=[Q(0)]*n
    add(sigma,denom(H),H*H/m)
    add(sigma,[0]+denom(H),k/m)
    add(sigma,denom(L),-(m+1+price)*L*L/m)
    if price:
        add(sigma,den,price/m)
    g=[-x for x in c]
    add(g,sigma,-C0/2)
    beta=p0 if not inverse else p1
    add(g,denom(decay=False),-H*beta)
    if price:
        add(g,[0]+denom(decay=False),-beta*3*price/(2*m))
    outer(M,sigma,g,-1)
    outer(M,g,sigma,-1)
    return g,M


def integer(M):
    scale=lcm(*(v.denominator for row in M for v in row))
    return [[int(x*scale) for x in row] for row in M]


def transform(row,T):
    # Rescale around the optical frequencies before subdivision. For T>0
    # map t=T*z/(50*T+z). A zero T means t=z/50 on the full half-line.
    n=len(row)-1
    if not T:
        return [x*50**(n-i) for i,x in enumerate(row)]
    v=[x*int(T)**i for i,x in enumerate(row)]
    return [(50*int(T))**(n-k)*sum(v[i]*comb(n-i,k-i) for i in range(k+1))
            for k in range(n+1)]


def split(p):
    n=len(p)-1
    a=[sum(p[i]*comb(n-i,k-i) for i in range(k+1))<<(n-k) for k in range(n+1)]
    b=[sum(p[i]*comb(i,k) for i in range(k,n+1))<<k for k in range(n+1)]
    return a,b


def negative(matrix,top=0,depth=52):
    """Check a tensor in one or two variables by exact substitutions."""
    require(top>=0 and int(top)==top,'integer endpoint')
    m=[transform(row,top) for row in integer(matrix)]
    if len(m)>1:
        m=[transform(col,top) for col in zip(*m)]
    def visit(data,d):
        if all(x<0 for row in data for x in row):
            return 1,d
        if d==depth or any(data[i][j]>=0 for i in (0,-1) for j in (0,-1)):
            raise ArithmeticError('sign not certified')
        a,b=zip(*(split(row) for row in data))
        if len(data)>1:
            a,b=list(zip(*a)),list(zip(*b))
        u,h=visit(a,d+1)
        v,k=visit(b,d+1)
        return u+v,max(h,k)
    return visit(m,0)


def certify(case):
    for inv in [Q(0),Q(1,20)]:
        g,N=kernel(case,inv)
        top=case.top if case else 0
        if g is not None:
            g_leaves,_=negative([[-v for v in g]],top)
        else:
            g_leaves=0
        leaves,depth=negative(N,top)
        yield inv,g_leaves,leaves,depth


def certificates():
    yield ('L_Hz','H_Hz','rate_limit_Hz','alpha_Hz','bound','X_over_Y','g_leaves','N_leaves','depth')
    for case in (None,*CASES):
        row=(case.low,H,case.top or 'unrestricted',case.rate,1+case.extra) if case else (
             0,'infinity','unrestricted',0,Q('7.2169745'))
        for proof in certify(case):
            yield (*row,*proof)


def strength():
    yield ('L_Hz','H_Hz','price','bound','X_over_Y','g_leaves','N_leaves','depth')
    for case in STRENGTH:
        for proof in certify(case):
            yield (case.low,H,case.price,1+case.extra,*proof)


def witnesses():
    # C75 one-mode example, an ideal pair of constant storage spectra,
    # and a member of the fast-mode sequence.
    delta=Q(15)-Q(39,19)
    yield 'C75',Q('2.783720254132'),Q(20),Q('.985767625355'),Q('1.256906363871'),(
        (Q('.628830119021'),Q('6.216974677665')),)
    yield 'constant',Q(15),Q('3.6'),Q('1.02'),Q('1.14'),()
    for t in (10**6,10**8):
        yield 'fast_'+str(t),Q(39,19),Q(20),Q('1.02'),Q('1.14'),((Q(t),t*delta),)


def values(f,modes):
    a=1+sum(w*f*f/(f*f+t*t) for t,w in modes)
    b=sum(w*t/(f*f+t*t) for t,w in modes)
    return a,b


def verify_fit(x,r,gx,gy,modes,e=Q('.05')):
    require(min(x,r,gx,gy)>0 and all(min(t,w)>0 for t,w in modes),'positive parameters')
    for f,u,v in amplitudes():
        j,h=values(f,modes)
        for R,g,y in ((x,gx,u),(r*x,gy,v)):
            den=j*j+f*f*(R+h)**2
            require(max(0,y-e)**2*den<=g*g<=(y+e)**2*den,'outside amplitude interval')


def examples():
    yield ('example','ratio','L_Hz','H_Hz','J_ratio','relaxation_over_JL',
           'three_Hz_sum')
    for name,x,r,gx,gy,modes in witnesses():
        verify_fit(x,r,gx,gy,modes)
        for L in (Q('.01'),Q('.005'),Q('.001')):
            j,h=values(H,modes)
            w,_=values(L,modes)
            yield (name,r,L,H,*(f'{float(z):.10f}' for z in
                   (j/w,h/w,(j+3*h)/w)))


def verify(write=False):
    write_check(OUT/'contact_band.csv',certificates(),write)
    write_check(OUT/'contact_band_examples.csv',examples(),write)
    write_check(OUT/'contact_band_strength.csv',strength(),write)


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('--source',type=Path)
    p.add_argument('--write',action='store_true')
    args=p.parse_args()
    if args.source:
        source(args.source,args.write)
    verify(args.write)
