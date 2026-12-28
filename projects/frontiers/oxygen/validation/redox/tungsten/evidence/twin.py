"""Common-assay witnesses with localized charge compensation.

Unlike defect.py these models allow a different host composition and a
separate spinel. Neither assumes serial synthesis or the starting phase purity.
"""
from itertools import product
from defect import P,C,box,STAGES
from util import rows

MASS={'Li':6.94,'Mn':54.938,'Co':58.933,'Ni':58.693,'W':183.84,'O':15.999}
Q={'Li':1.,'Ni':2.,'Co':3.,'Mn':4.,'W':6.}
YING=100.302  # refined layered hexagonal cell volume, A^3


def mass(p):
    return sum(MASS[k]*v for k,v in p.items())


def charge(p):
    return sum(Q[k]*v for k,v in p.items())


def free(p):
    return charge(p)/2-sum(p.values())


def minimum_salt(p):
    return max(0.,(5*p['W']-free(p))/4)


def range_r(p,s):
    if not 0<=s<p['W']:
        raise ValueError('salt amount')
    h=p['W']-s
    return 2*h,2*(free(p)-s-2*h)/3


def witness(p,s,r,e,a=8.1):
    """s mol salt, r total Mn(III), e host Mn(III), Li_xMn2O4 in shell."""
    h=p['W']-s
    if not 0<=s<p['W'] or not 0<=e<=2*h or not 0<=r<=p['Mn']:
        raise ValueError('outside atom budget')
    z=(free(p)-s+.5*r-2*h)/2
    if z<=0 or r<e or r-e>z+1e-12:
        raise ValueError('outside spinel capacity')
    x=(r-e)/z
    oxygen=(charge(p)-r)/2
    O=oxygen-4*s-4*z
    core={**p,'Li':p['Li']-2*s-x*z,'Mn':p['Mn']-2*z,'W':h}
    vacancies=O-sum(core.values())
    if min(core.values())<0 or O<=0 or e>core['Mn'] or vacancies< -1e-12:
        raise ValueError('invalid core')
    if abs(charge(core)-e-2*O)>1e-10 or abs(vacancies-(2*h-e))>1e-10:
        raise ValueError('charge closure')
    whole=mass({**p,'O':oxygen})
    salt=mass({'W':s,'Li':2*s,'O':4*s})
    spinel=mass({'Mn':2*z,'Li':x*z,'O':4*z})
    # Illustrative equivalent shell thickness, ignoring the separate salt.
    Vspin=z*a**3/8
    Vcore=O/2*YING/3
    fraction=Vspin/(Vcore+Vspin)
    w=1-(1-fraction)**(1/3)
    return dict(salt=s,W_salt_share=s/p['W'],host_W=h,all_MnIII=r,host_MnIII=e,
                host_vacancies=max(0.,vacancies),O_total=oxygen,spinel_units=z,x=x,
                mean_Mn=4-r/p['Mn'],mean_Mn_host=4-e/core['Mn'],mean_Mn_spinel=4-x/2,
                host_O=O,**{'host_'+k:v for k,v in core.items() if k!='W'},
                total_g=whole,salt_wt_pct=100*salt/whole,spinel_wt_pct=100*spinel/whole,
                spinel_Li_mg_per_g=1000*MASS['Li']*x*z/whole,
                spinel_Mn_share=2*z/p['Mn'],spinel_volume_fraction=fraction,
                shell_300nm_nm=w*150,shell_500nm_nm=w*250)


def limits():
    for (name,p),eps,rd in product(STAGES.items(),(0,.0025,.005,.01,.015,.02,.03,.04),(0,1)):
        vals=[]
        for li,co,w in product(*(box(p,k,eps,rd) for k in ('Li','Co','W'))):
            t={**p,'Li':li,'Co':co,'W':w}
            vals.append(minimum_salt(t)/w)
        yield dict(stage=name,relative=eps,rounding=rd,
                   min_of_required_share=min(vals),max_of_required_share=max(vals))


def witness_rows():
    for share,r in ((.35,.01625),(.5,.015),(.75,.012)):
        for f in (0.,.5,1.):
            s=P['W']*share
            yield witness(P,s,r,2*(P['W']-s)*f)


def sensitivity():
    for w in witness_rows():
        if w['W_salt_share']!=.5:
            continue
        for dv,dl,dw,ds in ((.005,.0015,.00025,.001),(.01,.0015,.00025,.001),
                            (.005,.0015,.00025,.002),(.005,.0025,.00025,.001)):
            h=w['host_W']
            A=w['total_g']
            dr=P['Mn']*dv
            E=dr+dl+dw+ds
            D=w['host_MnIII']-h
            yield dict(e=w['host_MnIII'],host_W=h,Mn_error=dv,spinel_Li_error=dl,
                       W_error=dw,salt_W_error=ds,Li_mgg=1000*dl*MASS['Li']/A,
                       total_W_mgg=1000*dw*MASS['W']/A,salt_W_mgg=1000*ds*MASS['W']/A,
                       score=D,radius=E,lower=D-E,upper=D+E,max_Mn_error=(h-dl-dw-ds)/P['Mn'],
                       uncompensated_Ni_valence=h/P['Ni'],uncompensated_Co_valence=h/P['Co'],
                       uncompensated_O=h/2,uncompensated_H_ppm=h*1.008/A*1e6)


def site_signal():
    # R-3m layered indexing only. 3a at z=0 (Li), 3b at z=1/2 (TM).
    for w in witness_rows():
        if w['W_salt_share']!=.5 or w['host_MnIII']>0:
            continue
        per_formula=w['host_W']/(w['host_O']/2)
        for u in (0.,.25,.5,.75,1.):
            yield dict(W_per_O2=per_formula,W_share_on_3b=u,
                       even_deltaF_per_cell_per_deltaf=3*per_formula,
                       odd_deltaF_per_cell_per_deltaf=3*per_formula*(1-2*u),
                       signed_ratio=1-2*u)


def outputs():
    return {'bench.csv':rows(sensitivity()),'resonant.csv':rows(site_signal()),
            'witness.csv':rows(witness_rows()),'salt_limit.csv':rows(limits())}
