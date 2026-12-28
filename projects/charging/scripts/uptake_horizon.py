"""C45. Certified finite-horizon discrimination of two C41 spherical mixtures."""
import csv
from decimal import Decimal as D, localcontext
from fractions import Fraction as Q
import io
from pathlib import Path
import sys

from uptake_amplitude import CONTACTS, SEEDS, SCALE, jet, derivative, global_check

OUTPUT = Path(__file__).resolve().parents[1]/'results/uptake_horizon.csv'
P = D('9.8696044010893586188344909998761511353137')
HORIZONS = ('.025','.05','.075','.1','.15','.2','.25','.3','.4','.5','.6','.75','1','1.5','2')
TARGETS = ('.001','.005','.01','.02')


def as_decimal(x):
    return D(x.numerator)/x.denominator


def solve(matrix):
    """Small linear solve for proposals only."""
    for i in range(len(matrix)):
        j = max(range(i,len(matrix)),key=lambda k:abs(matrix[k][i]))
        matrix[j],matrix[i] = matrix[i],matrix[j]
        row = [x/matrix[i][i] for x in matrix[i]]
        for j in range(len(matrix)):
            if i!=j:
                matrix[j] = [x-y*matrix[j][i] for x,y in zip(matrix[j],row)]
        matrix[i] = row
    return [r[-1] for r in matrix]


def shape(z):
    """Approximate G and the first two ordinary derivatives for Newton updates."""
    if z<D('1e-5'):
        raise ValueError('series proposal too close to zero')
    first = second = deficit = D(0)
    q = (-z).exp()
    x,y = q,q**3
    n = 1
    while x>D('1e-45'):
        deficit += x/(n*n)
        first += x
        second -= n*n*x
        x,y = x*y,y*q*q
        n += 1
    return 1-6*deficit/P,6*first/P,6*second/P


def evaluate(a,b,t,r,g):
    A,B,H = shape(t/a),shape(t/b),shape(t*r)
    m,p,c = [(A[i]/a**i+B[i]/b**i)/2 for i in range(3)]
    return m-g*H[0],p-g*r*H[1],c-g*r*r*H[2],H


def start(a,b,off,h,seed):
    """Blend contact times from the short-time and full-curve limits."""
    u,v,_,_ = map(D,seed.split())
    s = D('.25') if off else D(3)-2*D(2).sqrt()
    x = s*h*u/(s*h+u)
    y = D('.96')*h*v/(h+v)
    mu = (1/a.sqrt()+1/b.sqrt())/2
    nu = (1/a+1/b)/2
    r,g = (nu/mu)**2,mu*mu/nu
    # Align residuals before allowing the extrema to move.
    d = D(0)
    for _ in range(12):
        rows = []
        for t,sign in ((x,1),(y,-1),(h,1)):
            err,_,_,G = evaluate(a,b,t,r,g)
            rows.append([g*t*G[1],G[0],D(off+sign),err-(off+sign)*d])
        dr,dg,dd = solve(rows)
        r,g,d = r+dr,g+dg,d+dd
        if max(abs(dr),abs(dg))<D('1e-33'):
            break
    return x,y,r,g,d,h


def newton(a,b,off,guess,target=None):
    """Propose an alternating fit. Hold either the terminal time or d fixed."""
    x,y,r,g,d,h = guess
    if target is not None:
        d = target
    zero = D(0)
    for _ in range(45):
        matrix = []
        for j,(t,sign) in enumerate(((x,1),(y,-1),(h,1))):
            value,first,second,G = evaluate(a,b,t,r,g)
            last = D(off+sign) if target is None else (-first if j==2 else zero)
            matrix.append([-first if j==0 else zero,-first if j==1 else zero,
                           g*t*G[1],G[0],last,value-(off+sign)*d])
            if j<2:
                matrix.append([-second if j==0 else zero,-second if j==1 else zero,
                               g*(G[1]+r*t*G[2]),r*G[1],zero,first])
        dx,dy,dr,dg,dlast = solve(matrix)
        f = D(1)
        while f>D('1e-15'):
            X,Y,R,G = x+f*dx,y+f*dy,r+f*dr,g+f*dg
            H = h if target is None else h+f*dlast
            if 0<X<Y<H and R>0 and G>0:
                break
            f /= 2
        else:
            raise ArithmeticError('step outside support')
        x,y,r,g,h = X,Y,R,G,H
        if target is None:
            d += f*dlast
        if max(map(abs,(dx,dy,dr,dg,dlast)))<D('1e-24'):
            return x,y,r,g,d,h
    raise ArithmeticError('proposal did not converge')


PLO = Q(P)-Q(1,10**39)
PHI = Q(P)+Q(1,10**39)


def check_pi():
    def atan(n):
        p = sum(Q((-1)**j,(2*j+1)*n**(2*j+1)) for j in range(34))
        return p,p+Q(1,69*n**69)
    a,b = atan(5)
    c,d = atan(239)
    if not PLO<(16*a-4*d)**2<(16*b-4*c)**2<PHI:
        raise ArithmeticError('pi squared bracket')


def unit(z):
    lo,hi,_,_ = jet(z)
    return 1-6*hi/(SCALE*PLO),1-6*lo/(SCALE*PHI)


def bounds(a,b,off,T,x,y,r,g,d):
    """Exact-rational alternation lower bound and whole-interval upper bound.

    x and y are in z units. T is in t units. Use the C44 stationary-point
    count and enclose changes inside each derivative bracket by Taylor's theorem.
    """
    if not all(isinstance(q,Q) for q in (a,b,T,x,y,r,g,d)):
        raise TypeError('expected fractions')
    w = Q(1,10**9)
    if (not 0<a<b or off not in (0,1) or not 0<x*(1+w)<y*(1-w) or
            not y*(1+w)<PLO*T or min(r,g,d)<=0):
        raise ValueError('invalid fit or contacts')

    def interval(l,h):
        return ((unit(l/a)[0]+unit(l/b)[0])/2-off*d-g*unit(r*h)[1],
                (unit(h/a)[1]+unit(h/b)[1])/2-off*d-g*unit(r*l)[0])

    low,high = interval(PLO*T,PHI*T)
    if off:
        low,high = min(low,d),max(high,d)
    for sign,z in ((1,x),(-1,y)):
        delta = w*z
        l,h = z-delta,z+delta
        if (min(sign*v for v in derivative(a,b,r,g,l))<=0 or
                max(sign*v for v in derivative(a,b,r,g,h))>=0):
            raise ArithmeticError('stationary point not isolated')
        slope = max(map(abs,derivative(a,b,r,g,z)))  # ignores factor 6/pi² < 1
        move = delta*slope+(1+g)*delta**2/(2*l*l)
        err = interval(z,z)
        low = min(low, min(sign*v for v in err))
        high = max(high, max(map(abs,err))+move)
    if not 0<low<=high:
        raise ArithmeticError('alternation failed')
    return low,high


def outward(q,up=False):
    s = 10**18
    n = -((-q*s)//1) if up else q*s//1
    return f'{n//s}.{n%s:018d}'


def row(label,off,t,fit,kind='horizon',target=''):
    a,b = SEEDS[label][:2]
    T = Q(t)
    proposal = [round(z,23) for z in fit[:5]]
    x,y,r,g,d = proposal
    lo,hi = bounds(a,b,off,T,*map(Q,proposal))
    lower,upper = outward(lo/2),outward(hi/2,True)
    if Q(upper)-Q(lower)>Q(3,10**18):
        raise ArithmeticError('loose bound')
    if ((kind=='below' and Q(upper)>=Q(target)) or
            (kind=='above' and Q(lower)<=Q(target))):
        raise ArithmeticError('crossing not certified')
    return dict(match=label,free_offset=off,a=as_decimal(a),b=as_decimal(b),
                kind=kind,target=target,horizon=t,z1=x,z2=y,
                time_1=round(x/P,12),time_2=round(y/P,12),
                rate=r,gain=g,offset=off*d,trial_d=d,
                tolerance_lower=lower,tolerance_upper=upper)


def results():
    check_pi()
    with localcontext() as ctx:
        ctx.prec = 47
        for (label,off),seed in CONTACTS.items():
            a,b = SEEDS[label][:2]
            floor,ceiling = global_check(a,b,off,*map(Q,seed.split()))
            a,b = as_decimal(a),as_decimal(b)
            fits = []
            for time in HORIZONS:
                t = D(time)
                fit = newton(a,b,off,start(a,b,off,t*P,seed))
                fits.append(fit)
                yield row(label,off,t,fit)
            for target in TARGETS:
                d = 2*D(target)
                if Q(d)>ceiling:
                    # The C44 full-curve upper certificate excludes this target.
                    continue
                if Q(d)>=floor:
                    raise ArithmeticError('target too close to full limit')
                guess = min(fits,key=lambda f:abs(f[4]-d))
                root = newton(a,b,off,guess,d)
                T = round(root[-1]/P,8)
                for kind,shift in (('below',-1),('above',1)):
                    t = T+D('1e-8')*shift
                    trial = newton(a,b,off,root[:5]+(t*P,))
                    yield row(label,off,t,trial,kind,target)
    jet.cache_clear()


def run(write=False):
    rows = list(results())
    buf = io.StringIO()
    out = csv.DictWriter(buf,fieldnames=rows[0],lineterminator='\n')
    out.writeheader()
    out.writerows(rows)
    if write:
        OUTPUT.write_text(buf.getvalue())
    elif OUTPUT.read_text()!=buf.getvalue():
        raise ValueError('stale C45 result')
    print('Verified',len(rows),'finite-horizon brackets including both sides of each crossing.')


if __name__=='__main__':
    run('--write' in sys.argv)
