"""Local Mg-stock accounting for a stripping-first history.

No safety inference. Absolute losses use the nominal symmetric challenge only.
"""
from math import sqrt, tanh
from study import (RHO,L,DATA,TARGET,layout,menu,scaled,local,peak,Zone,Layer,
                   encode,verify,guard,ceiling)
import argparse

N=next(r['runs'] for r in DATA['symmetric'] if r['arm']=='BP_on_Cu' and r['start']==0)//2-1


def initial(distributions,returns):
    """Binwise smallest starting inventory for any strip-first alternating sequence."""
    if not distributions or len(returns)+1!=len(distributions):
        raise ValueError('expected one fewer intervening deposit')
    n=len(distributions[0])
    if not n or any(len(t)!=n or min(t)<0 for t in (*distributions,*returns)):
        raise ValueError('invalid bins')
    c=[0.]*n
    maximum=[0.]*n
    for k,d in enumerate(distributions):
        if k:
            c=[x-y for x,y in zip(c,returns[k-1])]
        c=[x+y for x,y in zip(c,d)]
        maximum=[max(x,m) for x,m in zip(c,maximum)]
    return maximum


def excess(z,strength,eta):
    """Integral of (strip - eta*deposit)_+ for proportional reaction scales."""
    if strength<=0 or not (0.<=eta<=1.):
        raise ValueError('invalid plating contrast')
    p=scaled(z,strength)
    def diff(x):
        a=local(z,[x])[0]
        b=local(p,[x])[0]
        return a[0]-eta*b[0],a[1]-eta*b[1]
    l,r=diff(0.)[0],diff(1.)[0]
    if l>=0 and r>=0:
        return 1.-eta
    if strength==1:
        return 1.-eta
    lo,hi=0.,1.
    for _ in range(60):
        mid=(lo+hi)/2
        # Relative deposit density increases toward the tab if strength>1.
        if (diff(mid)[0]>0)==(strength>1):
            lo=mid
        else:
            hi=mid
    d=diff((lo+hi)/2)[1]
    return max(1.-eta,d if strength>1 else 1.-eta-d)


def threshold(z,n=N,eta=1.,h=TARGET):
    """Positive strength increase that spends the stationary stock budget."""
    budget=(1./h-1)/n
    if 1.-eta>budget:
        return None
    a,b=0.,1.
    if excess(z,1+b,eta)<=budget:
        return None
    for _ in range(48):
        mid=(a+b)*.5
        if excess(z,1+mid,eta)<=budget:
            a=mid
        else:
            b=mid
    return a


def scenarios():
    for width,name in [(1.,'guarded'),(1.,'step'),(1.,'fixed57'),(1.,'fixed118'),
                       (.5,'fixed27'),(.5,'fixed57'),(.5,'fixed118'),(1.,'full_Cu')]:
        if name=='full_Cu':
            z=(Zone(1.,Layer(12000,L**2*.0015/RHO)),)
        else:
            z=scaled(layout(menu(),name),width**2)
        yield name,int(1/width),z


def matching():
    for name,edges,z in scenarios():
        for eta in (1.,.9999):
            limit=threshold(z,eta=eta)
            for change in (-.05,-.01,0.,.005,.01,.05,.1):
                e=excess(z,1+change,eta)
                cap=TARGET*(1+N*e)
                yield dict(name=name,edges=edges,eta=eta,change=change,
                           TV=excess(z,1+change,1.),positive_deficit=e,
                           required_mAh_cm2=cap,excess_over_initial=max(0.,cap-1.),
                           positive_tolerance=limit,ideal_peak=peak(z),
                           common_profile_min_eta=1-(1/(TARGET*peak(z))-1)/N)


def sensitivities():
    for q in (.8,.891,.9,.909):
        for n in (1,39,99,N):
            for b in (0.,.1,1.,2.144):
                budget=((1.+b)/q-1)/n
                yield dict(q_mAh_cm2=q,returns=n,extra_mAh_cm2=b,
                           max_variation=min(1.,budget),minimum_return=max(0.,1-budget))


def opposite():
    """Opposite bus geometry, two equal half-width centered outlets."""
    for nm in (27,57,118):
        for hot in (False,True):
            for rho in (.001,.00135,RHO,.002,.004):
                z=layout(menu(rho,hot),'fixed'+str(nm))
                a=z[0].film.a
                q=sqrt(a)
                J=9.
                # Uniform-sheet imbalance limit at ideal full edges.
                budget=(1/TARGET-1)/N
                dV=2*budget*q*rho*J/tanh(q/4)
                for edges in (1,2):
                    c=scaled(z,1./edges**2)
                    yield dict(nm=nm,edges=edges,high_R=int(hot),area_ohm_cm2=rho*1e4,
                               linear_util=1/peak(c),guarded_ratio_at_9=guard(c,J,rho),
                               max_mA_cm2=ceiling(c,rho)/10,
                               balance_limit_uV=dV*1e6 if edges==2 else None)


def report():
    return {fn.__name__+'.csv':encode(fn()) for fn in (matching,sensitivities,opposite)}


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--write',action='store_true')
    verify(report(),p.parse_args().write)
