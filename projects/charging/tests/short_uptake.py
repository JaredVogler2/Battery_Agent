"""Independent C45 full-series short-horizon check, standard library only."""
from decimal import Decimal as D, localcontext
from functools import lru_cache

CASES = (('0.5','1.5'), ('0.25','2.25'))
Q_VALUES = (10, 20, 80, 320, 1000)


def circle(precision):
    """Gauss–Legendre iteration, separate from the main Machin series."""
    a, b, t, k = D(1), D('.5').sqrt(), D('.25'), 1
    for _ in range(precision.bit_length()+1):
        mid = (a+b)/2
        t -= k*(a-mid)**2
        a,b,k = mid,(a*b).sqrt(),2*k
    return (a+b)**2/(4*t)


def fit(case, free, q, extra=0):
    """Exchange alternating contacts in v=sqrt(t/T) by scalar updates.

    Direct eigenfunction sums at increased precision retain the exponentially
    small residuals. This numerical control does not certify error intervals.
    """
    a,b = map(D,case)
    with localcontext() as ctx:
        ctx.prec = (435*q)//1000 + 45 + extra
        pi = circle(ctx.prec)
        pi2 = pi*pi
        tiny = D(10)**(-ctx.prec)
        T = a/q

        @lru_cache(maxsize=100)
        def sphere(z):
            # G, z G', z^2 G''. The ratio of successive exponential terms
            # changes by the constant factor exp(-2z) at every mode.
            if z<=0:
                raise ValueError('argument')
            term = (-z).exp()
            ratio, factor = term**3, term**2
            deficit = first = second = D(0)
            n = 1
            while term > tiny:
                deficit += term/(n*n)
                first += term
                second -= term*(n*n)
                term,ratio = term*ratio,ratio*factor
                n += 1
            return (1-6*deficit/pi2,6*z*first/pi2,6*z*z*second/pi2)

        def target(v):
            w = pi2*T*v*v
            return tuple((i+j)/2 for i,j in zip(sphere(w/a),sphere(w/b)))

        # Seed rate matches the square-root and linear terms only.
        rate = ((1/a+1/b)/(1/a.sqrt()+1/b.sqrt()))**2
        x,y = D('.3'),1-D(q).ln()/(2*q)
        for iteration in range(16):
            if not 0<x<y<1 or rate<=0:
                raise ArithmeticError('unordered exchange')
            points = x,y,D(1)
            mix = [target(v) for v in points]
            trial = [sphere(pi2*T*rate*v*v) for v in points]

            # At alternation, the gain from endpoints 1 and x must equal
            # the gain at y (free baseline) or the gain from x+y (fixed).
            def ratios(rows,k):
                u,v,w = (row[k] for row in rows)
                return w-u, v if free else u+v

            left,right = ratios(mix,0)
            l,r = ratios(trial,0)
            dl,dr = ratios(trial,1)
            gain = right/r
            d = (mix[0][0]-gain*trial[0][0])/(1+int(free))
            mismatch = left-gain*l
            shifts = []
            slopes = []
            for v,m,p in zip(points[:2],mix,trial):
                slope = m[1]-gain*p[1]
                curve = m[2]-gain*p[2]
                shifts.append(-v*slope/(slope+2*curve))
                slopes.append(slope)
            if max(map(abs,(mismatch,*slopes))) < d*D('1e-21'):
                break
            # One Newton step for the scalar gain-ratio condition and
            # separate Newton steps for both stationary locations.
            rate -= rate*(left*r-right*l)/(left*dr-right*dl)
            if iteration>1:
                x,y = x+shifts[0], y+shifts[1]
        else:
            raise ArithmeticError('exchange failed')

        if not (d>0 and gain>0 and 1/b<rate<1/a):
            raise ArithmeticError('nonphysical trial')
        for i,(m,p) in enumerate(zip(mix,trial)):
            residual = m[0]-gain*p[0]-int(free)*d
            if abs(residual-(-1)**i*d)>D('1e-19')*d:
                raise ArithmeticError('alternation')
        for v,side in ((x,1),(y,-1)):
            for direction in (-1,1):
                u = v+direction*D('1e-9')
                slope = target(u)[1]-gain*sphere(pi2*T*rate*u*u)[1]
                if side*direction*slope >= 0:
                    raise ArithmeticError('derivative sign')
        # Equal weights put half the mass at the fastest diffusion time.
        leading = 3*(-D(q)).exp()/(4*pi.sqrt()*q*D(q).sqrt())
        C = D(2) if free else 1/(2-D(2).sqrt())
        expansion = 1-(D('1.5')+C*(1+(q/C).ln()))/q
        return d/2, (d/2)/leading, expansion


if __name__ == '__main__':
    print('a b free q tolerance ratio_to_leading first_correction_ratio q_times_difference')
    for case in CASES:
        for free in (False,True):
            for q in Q_VALUES:
                tol,ratio,pred = fit(case,free,q)
                print(*case,int(free),q,f'{tol:.9E}',f'{ratio:.10f}',f'{pred:.10f}',
                      f'{q*(ratio-pred):.7f}')
