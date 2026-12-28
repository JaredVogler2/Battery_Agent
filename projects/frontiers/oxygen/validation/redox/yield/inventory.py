"""Necessary mass-balance constraints, not structural assignments."""
from itertools import product
from profiles import rows
from retrieve import read

M={'Li':6.94,'Mn':54.938,'Co':58.933,'Ni':58.693,'W':183.84,
   'O':15.999,'N':14.007,'H':1.008}
HOST=('Li','Mn','Co','Ni')
BASE={'Li':1.2,'Mn':.54,'Co':.13,'Ni':.13}
F,C,P=({k:float(v) for k,v in r.items() if k!='stage'} for r in read('../wash_icp.csv'))


def mass(coeff,o=2):
    return o*M['O']+sum(M[k]*x for k,x in coeff.items())


APT=10*M['N']+42*M['H']+12*M['W']+42*M['O']
LWO=2*M['Li']+M['W']+4*M['O']


def intervals(x,eps,rounding):
    return {k:((v,v) if k=='Mn' or not v else
               (v*(1-eps)-(.00005 if k=='W' else .0005)*rounding,
                v*(1+eps)+(.00005 if k=='W' else .0005)*rounding))
            for k,v in x.items()}


def maximum(eps=0,rounding=0,Oerr=0,chain=True):
    """Sharp maximum product dry mass per starting oxide mass on the cation boxes.

    No added non-W cations. W feed is nominal APT charge and not binding on this
    grid. No assumption on a lower survival fraction. See derivation in mass.md.
    """
    if not (0<=eps<=.05 and rounding in (0,1) and 0<=Oerr<=.1):
        raise ValueError('outside validated range')
    f,c,p=[intervals(x,eps,rounding) for x in (F,C if chain else P,P)]
    if any(p[k][0]>c[k][0] or p[k][1]>c[k][1] for k in HOST+('W',)):
        raise ValueError('unsupported order')
    feedLo=mass({k:x[0] for k,x in f.items()},2-Oerr)
    if c['W'][1]>feedLo*.06*12/APT:
        raise ValueError('W may bind')
    ceiling=min(f[k][1]/c[k][0] for k in HOST)
    points={ceiling}
    for k in HOST:
        for u in [*p[k],*c[k]]:
            for v in f[k]:
                if 0<v/u<=ceiling:
                    points.add(v/u)
    best=None
    for a in sorted(points):
        # Enumerate every bend of each elemental piecewise affine relationship.
        possible=[]
        for k in HOST:
            x=a*p[k][0]
            y=min(a*p[k][1],f[k][1])
            z=max(f[k][0],a*c[k][0])
            possible.append(sorted({x,y,max(x,min(y,z))}))
        for ns in product(*possible):
            active=dict(zip(HOST,ns))
            raw={k:max(f[k][0],a*c[k][0],active[k]) for k in HOST}
            active['W']=a*p['W'][1]
            Y=mass(active,(2+Oerr)*a)/mass(raw,2-Oerr)
            if best is None or Y>best[0]:
                best=(Y,a,raw,active)
    return best


def ying():
    for chain,eps,r,oxy in product((True,False),(0,.005,.01,.02,.03,.05),(0,1),(0,.05)):
        y,a,f,p=maximum(eps,r,oxy,chain)
        yield dict(intermediate=int(chain),ratio_error=eps,rounding=r,O_error=oxy,Y_cap=y,
                   a_at_cap=a,feed_g=mass(f,2-oxy),output_g=mass(p,a*(2+oxy)),
                   W_utilization=p['W']*APT/(12*.06*mass(f,2-oxy)),
                   **{'feed_'+k:v for k,v in f.items()},**{'output_'+k:v for k,v in p.items()})


def stages():
    # Central readings only. One formula on the incoming Mn-normalized basis.
    for name,d in [('coated',C),('washed',P)]:
        for k in HOST:
            e=max(0,d[k]-F[k])
            yield dict(stage=name,element=k,feed_per_unit=F[k],product_per_unit=d[k],
                       max_units_from_element=F[k]/d[k],new_g_if_all_Mn_retained=e*M[k],
                       if_only_from_APT_pct=100*e*M[k]/(.06*mass(F)))


def kong():
    # Table S1 3a and 3b, normalized to one O2. Nominal feed with reference choice.
    layered={'Li':.993+.207,'Mn':.51,'W':.03,'Co':.13,'Ni':.007+.123}
    m0=mass(BASE)
    for label,w in [('5g_per100LRMO',.05*m0/LWO),
                    ('5g_per100blend',.05/.95*m0/LWO),
                    ('5mol_per100LRMO',.05),
                    ('5mol_per100blend',.05/.95),
                    ('needed_for_one_no_shell',.03)]:
        for shell in (0,.25):
            avail=w*(1-shell)
            n=min(1.,avail/.03)
            yield dict(basis=label,W_held_for_other_fraction=shell,
                       nominal_oxide_g=m0,mol_LWO=w,LWO_g_per100oxide=100*w*LWO/m0,
                       W_at_max_layered=n*.03,max_layered_units=n,max_Ni_in_layered_fraction=n,
                       max_layered_mass_per_oxide=n*mass(layered)/m0,
                       min_Mn_elsewhere_mol=.54-.51*n,
                       LWO_plus_oxide_per_oxide=1+w*LWO/m0)


def feed_limit(recipe,eps=0,rounding=0,Oerr=0):
    """Per 0.8 mole total Mn+Co+Ni. The fixed denominator is nominal LRMO."""
    if recipe=='nominal':
        budget={**BASE,'Li':1.26}
    elif recipe=='carbonate':
        budget={'Mn':.8*4/6,'Co':.8/6,'Ni':.8/6,'Li':1.26}
    else:
        raise ValueError('recipe')
    f,c,p=[intervals(x,eps,rounding) for x in (F,C,P)]
    h=min(budget[k]/f[k][0] for k in HOST)
    raw={k:min(budget[k],h*f[k][1]) for k in HOST}
    a=min(raw[k]/c[k][0] for k in HOST)
    active={k:min(raw[k],a*p[k][1]) for k in HOST}
    active['W']=a*p['W'][1]
    if a*c['W'][1]>.06*mass(raw,h*(2-Oerr))*12/APT:
        raise ValueError('W may bind')
    return mass(active,a*(2+Oerr))/mass(BASE),h,a,raw,active


def matched(data):
    for recipe,eps,r,o in product(('nominal','carbonate'),(0,.005,.01,.02,.05),(0,1),(0,.05)):
        y,h,a,raw,active=feed_limit(recipe,eps,r,o)
        y6=data['core',1,'YW']
        kw=data['core',1,'KW']
        yield dict(recipe=recipe,ratio_error=eps,rounding=r,O_error=o,
                   h=h,a=a,oxide_equivalent_Y_cap=y,YW_work_cap=y*y6['kWh_kg'],
                   critical_K_yield=y*y6['kWh_kg']/kw['kWh_kg'],
                   critical_K_yield_alt=y*y6['E_interp']/kw['E_interp'],
                   critical_K_yield_envelope_hi=y*y6['interval_hi']/kw['interval_lo'],
                   **{'feed_'+k:v for k,v in raw.items()},**{'output_'+k:v for k,v in active.items()})


def outputs():
    return {'route.csv':rows(ying()),'stage.csv':rows(stages()),'kong_basis.csv':rows(kong())}
