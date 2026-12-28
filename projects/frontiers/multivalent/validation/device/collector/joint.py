"""Exact minimum of mean deposited-metal thickness plus charge reserve in a menu."""
from math import sqrt,asinh,fsum,inf,sinh,tanh
from transport import Zone,Optimum,cost,peak,uniform

UNIT=.000896  # mg/cm2 per nm copper


def parts(layers,M):
    """Lower envelope of cost_i + M A_i I^2."""
    points={0.,1.}
    for i,(m,a) in enumerate(layers):
        for n,b in layers[i+1:]:
            if a>b and 0<n-m<M*(a-b):
                points.add(sqrt((n-m)/(M*(a-b))))
    x=sorted(points)
    ans=[]
    for l,r in zip(x,x[1:]):
        active=min(layers,key=lambda z:z.cost+M*z.a*((l+r)/2)**2)
        if ans and ans[-1][2]==active:
            l=ans.pop()[0]
        ans.append((l,r,active))
    return ans


def stock_opt(layers,m0):
    """Minimize Cu nm + ideal Mg nm-equivalent * current concentration."""
    if m0<=0 or not layers or any(min(x.cost,x.a)<0 for x in layers):
        raise ValueError('invalid joint design')
    M=m0/UNIT
    layers=sorted(layers)
    intervals=parts(layers,M)
    def segments(price):
        zones=[]
        bound=-price
        for a,b,kind in intervals:
            k=sqrt(kind.a)
            c=(price+kind.cost)/M
            if c<=0:
                raise ArithmeticError('price floor reached')
            if k:
                ds=(asinh(k*b/sqrt(c))-asinh(k*a/sqrt(c)))/k
            else:
                ds=(b-a)/sqrt(c)
            bound+=M*(b*sqrt(c+(k*b)**2)-a*sqrt(c+(k*a)**2)+c*ds)
            zones.append(Zone(ds,kind))
        return tuple(zones),bound
    lo,hi=-layers[0].cost,M+layers[-1].cost+1
    for _ in range(80):
        mid=(lo+hi)/2
        if mid==lo or mid==hi:
            break
        z,b=segments(mid)
        if fsum(q.length for q in z)>1:
            lo=mid
        else:
            hi=mid
    z,b=segments(hi)
    if abs(cost(z)+M*peak(z)-b)>1e-5:
        raise ArithmeticError('dual failure')
    return Optimum(hi,b,z)


def constant_min(m0,D,offset=0.):
    """Sharp infimum for a uniform longitudinal sheet, D=L²*r(nΩm)/rho in nm."""
    if min(m0,D)<=0 or offset<0:
        raise ValueError('invalid bounds')
    def slope(t):
        u=t+offset
        if u==0:
            return -inf
        x=sqrt(D/u)
        c=1/tanh(x)
        return UNIT-m0*x/(2*u)*(c-(x/sinh(x)**2 if x<350 else 0.))
    low,high=0.,100.
    while slope(high)<0:
        high*=2.
    for _ in range(72):
        m=(low+high)/2
        if slope(m)<0:
            low=m
        else:
            high=m
    t=(low+high)/2
    return t,t*UNIT+m0*uniform(D/(t+offset))
