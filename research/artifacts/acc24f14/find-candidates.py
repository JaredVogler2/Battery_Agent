"""Recover the numerical candidates behind C95, C96 and C101.

Optional and independent of the rational proof. Requires mpmath.
Use python3 verify-example.py for the exact brackets.
"""
import mpmath as mp

mp.mp.dps = 55
q = mp.mpf('.001')


def F(k):
    return mp.exp(-4*k)-mp.exp(-5*k)


def G(k,s):
    return mp.exp((s-4)*k)-mp.exp(-4*k)


def pair(x,c,a,b,E,p):
    residual = lambda k:F(k)-c*G(k,x)
    h = lambda s:p*G(a,s)-(1-p)*G(b,s)
    return (residual(a)-E,residual(b)+E,mp.diff(residual,a),mp.diff(residual,b),
            h(x)-q,mp.diff(h,x))


def system(z):
    def eq(x,y,c,d,e,a,b,k,E,p,r):
        R = lambda t:F(t)-c*G(t,x)+d*G(t,y)-e*G(t,z)
        h = lambda j:p*G(a,j)-r*G(b,j)+(1-p-r)*G(k,j)
        return (R(a)-E,R(b)+E,R(k)-E,mp.diff(R,a),mp.diff(R,b),mp.diff(R,k),
                h(x)-q,h(y),h(z)-q if z else e,mp.diff(h,x),mp.diff(h,y))
    return eq


def report(label,values,fields):
    print(label)
    for field,value in zip(fields.split(),values,strict=True):
        print(' ',field,mp.nstr(value,37))


def show_solution(z,vals):
    x,y,c,d,e,a,b,k,E,p,r = vals
    others = []
    if z:
        def derivative(t):
            return mp.diff(lambda j:F(j)-c*G(j,x)+d*G(j,y)-e*G(j,z),t)
        step = mp.mpf('.02')
        u = k+step
        while derivative(u)<0 and u<100:
            u += step
        root = mp.findroot(derivative,(u-step,u))
        others.append(root)
    report(f'history {z} seconds' if z else 'three readings',list(vals)+others,
           'X Y C D e a b k E P R'+(' last' if z else ''))
    print('  candidate risk',mp.nstr(mp.mpf('.5')+1000*E+c+e,37))


if __name__=='__main__':
    vals = mp.findroot(pair,(.346,2.346,.11,.684,.00848,.4328))
    report('two readings',vals,'s c a b E p')
    x,c,a,b,E,p = vals
    print('  candidate cutoff',mp.nstr(mp.findroot(lambda s:p*G(a,s)-(1-p)*G(b,s),.663),37))
    guess = (.65,1.66,2.4,.39,0,.084,.457,1.338,.003,.371,.289)
    vals = tuple(mp.findroot(system(0),guess))
    show_solution(0,vals)
    for j in [2069]+list(range(2070,2301,5)):
        z = mp.mpf(j)/1000
        vals = tuple(mp.findroot(system(z),vals,tol=mp.mpf('1e-45'),maxsteps=50))
        if j in (2069,2300):
            show_solution(z,vals)
