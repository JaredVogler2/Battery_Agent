"""Composition feasibility under pure transition-metal substitution."""
from itertools import product
from util import read,rows

F,C,P=[{k:float(v) for k,v in r.items() if k!='stage'} for r in read('../../wash_icp.csv')]
M=F['Mn']
STAGES={'coated':C,'washed':P}
SITES={'Mn':('Mn',),'Co':('Co',),'Ni':('Ni',),'mixed':('Mn','Ni','Co')}
ERRORS=(0,.005,.01,.015,.02,.025,.03,.04,.05)


def box(r,key,eps,rounding):
    z=r[key]
    d=0. if key=='Mn' else eps*z+rounding*(.00005 if key=='W' else .0005)
    return z-d,z+d


def constraints(t,p,sites,g,eps,rounding):
    """Affine constraints at t. Require every emitted number <= 0.

    Expressions are deliberately left unsimplified to keep line identities
    fixed when evaluating at two values of t. See balance.md.
    """
    n=1+t/M
    wl,wh=box(p,'W',eps,rounding)
    yield -t
    yield t-wh
    if 'Mn' not in sites:
        yield t
    def metal(k):
        flo,fhi=box(F,k,eps,rounding)
        plo,phi=box(p,k,eps,rounding)
        lo=[0.,n*flo-phi]
        hi=[n*fhi-plo]
        if k not in sites:
            hi.append(0.)
        return lo,hi
    Nlo,Nhi=metal('Ni')
    Clo,Chi=metal('Co')
    for low,high in ((Nlo,Nhi),(Clo,Chi)):
        for a,b in product(low,high):
            yield a-b
    for a,b in product(Nlo,Clo):
        yield a+b+t-wh
    fl,fh=box(F,'Li',eps,rounding)
    pl,ph=box(p,'Li',eps,rounding)
    # Total Li in product cannot exceed that initially present.
    yield pl-n*fh
    # Maximum Li return, minimal host substitutions, fill remaining W with salt.
    for N,D in product(Nlo,Clo):
        yield pl-(n*fh-g*(2*t+4*N+3*D)+2*(wh-t-N-D))
    # Minimum Li return, maximal host substitutions. Prefer Ni to Co.
    Tmax=[wh-t]+[a+b for a,b in product(Nhi,Chi)]
    Nstar=Nhi+[t0-d for t0,d in product(Tmax,Clo)]
    smin=[0.]+[wl-t-v for v in Tmax]
    for T,N,s in product(Tmax,Nstar,smin):
        yield n*fl-g*(2*t+3*T+N)+2*s-ph
        # If all salt Li came from these very vacancies, at least one
        # feasible allocation must cover the salt, even before fitting Li.
        yield 2*s-g*(2*t+3*T+N)


def allowed(p,name,g,eps,rounding=0):
    if not (0<=g<=1 and 0<=eps<=.1 and rounding in (0,1)):
        raise ValueError('invalid stress')
    site=SITES[name]
    a,b=0.,box(p,'W',eps,rounding)[1]
    for c,v in zip(*(constraints(t,p,site,g,eps,rounding) for t in (0.,.01)),strict=True):
        slope=(v-c)/.01
        if slope>1e-12:
            b=min(b,-c/slope)
        elif slope < -1e-12:
            a=max(a,-c/slope)
        elif c>1e-12:
            return None
    if a>b+1e-12:
        return None
    return max(0.,a),max(0.,b)


def minimum(p,name,g,rounding=0):
    lo,hi=0.,.1
    if allowed(p,name,g,lo,rounding) is not None:
        return lo
    if allowed(p,name,g,hi,rounding) is None:
        raise ValueError('infeasible at search limit')
    for _ in range(42):
        mid=(lo+hi)/2
        if allowed(p,name,g,mid,rounding) is None:
            lo=mid
        else:
            hi=mid
    return hi


def pure():
    for phase,p in STAGES.items():
        w=p['W']
        for f,g in product((0.,.25,.5,.75,1.),(0.,1.)):
            t=w*f
            s=w-t
            n=1+t/M
            li=n*F['Li']-2*g*t+2*s
            yield dict(target=phase,host_fraction=f,vacancy_share=g,
                       t_Mn=t,s_salt=s,initial_units=n,Li_calc=li,
                       extra_Li_loss=li-p['Li'],Ni_calc=n*F['Ni'],Ni_gap=p['Ni']-n*F['Ni'],
                       Co_calc=n*F['Co'],Co_gap=p['Co']-n*F['Co'],
                       vacancy_if_sole_Li_loss=n*F['Li']-p['Li']+2*s,
                       formal_vacancy=2*g*t,reduction_e=2*(1-g)*t,
                       salt_Li_unfunded=max(0.,2*s-2*g*t))


def thresholds():
    for (stage,p),name,r in product(STAGES.items(),SITES,(0,1)):
        for g in (0.,.5,1.):
            eps=minimum(p,name,g,r)
            a,b=allowed(p,name,g,eps+1e-9,r)
            yield dict(target=stage,host_sites=name,vacancy_share=g,rounding=r,
                       minimum_ratio_error=eps,near_threshold_Mn_min=a,near_threshold_Mn_max=b)


def intervals():
    for (stage,p),name,g,eps in product(STAGES.items(),('Mn','mixed'),(0.,.5,1.),ERRORS):
        ab=allowed(p,name,g,eps)
        a,b=ab if ab else (None,None)
        yield dict(target=stage,host_sites=name,vacancy_share=g,relative_error=eps,
                   feasible=int(ab is not None),min_Mn_substitution=a,max_Mn_substitution=b)


def outputs():
    return {'pure.csv':rows(pure()),'thresholds.csv':rows(thresholds()),
            'intervals.csv':rows(intervals())}
