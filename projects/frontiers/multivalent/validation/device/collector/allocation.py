"""Repeated demand, uniform Mg preload and current redistribution under cycling.

Linear reaction model. The terminal resistance controls both the delivery penalty
and a worst-case local depletion bound. No measured device performance inferred.
"""
import argparse
from math import log
from typing import NamedTuple
from study import (L,W,BUS,BUS_MASS,S_CU,CU,BP,TA,R_BP,MG,MG_DENSITY,RHO,
                   menu,scaled,DATA,peak,cost,encode,verify)
from transport import Layer,Zone
from joint import stock_opt,constant_min
from sparse import sparse

S33=DATA['S33b']
LOAD=.0058                 # g/CuS per cm²
J=50*LOAD*10                # A/m²
U=1.                         # V, illustrative reaction-only discharge voltage
COMMON=40.                  # mg/cm² other mass, illustrative
RC=1.e-7                    # Ω m², test hypothesis
CONTROL=24.2                # nΩ m


class Pattern(NamedTuple):
    count:int=120
    tip_um:float=5.
    base_um:float=40.
    thickness_nm:float=1700.
    edges:int=1
    taps:int=1

    @property
    def nm(self):
        return (self.tip_um+self.base_um)*.5e-6*self.count/W*self.thickness_nm


class Terms(NamedTuple):
    axial:float
    sideways:float
    contact:float
    wire:float
    entry:float


def trial(shape=Pattern(),r=CONTROL,R=R_BP,rc=RC,rho=RHO):
    """Conserving two-sheet test flow with exterior sheet buses."""
    n,tip,base,t,k,m=shape
    if (k not in (1,2) or min(m,n,t,tip,r,R,rho)<=0 or rc<0 or
            n%(2*m)!=0 or not tip<=base<=W*1e6/n):
        raise ValueError('invalid geometry')
    pitch=W/n
    a,b=tip*1.e-6/pitch,base*1.e-6/pitch
    D=b-a
    resistance=r/t
    ell,bus=L/k,BUS/k
    inv=log(b/a)/D if D else 1/a
    moment=1/(3*a)
    # Integral s²/f = (D/2 - a + a² integral(1/f))/D².
    if D:
        if D<1.e-5*a:
            raise ValueError('near-degenerate taper')
        moment=(D*.5-a+a*a*inv)/(D*D)
    span=W/(2*m)
    axial=resistance*ell**2*moment/rho
    sideways=pitch**2/(12*rho)*(R*(1-a-b+(a*a+a*b+b*b)/3)
                               +resistance*D**2*moment)
    wire=S_CU*ell/(rho*bus)*(span**2/3+pitch**2*(1-b)/6)
    entry=S_CU*ell*bus/(3*rho*b)
    return Terms(axial,sideways,rc*inv/rho,wire,entry)


def history(eta=.99,eps=.01,load=LOAD):
    """(cycle, B, F) with B=sum(d)-sum(p), F=B+eps sum(p), in Mg mass."""
    if (not 0<=eta<=1 or not 0<=eps<=.021 or load<=0 or
            eps>S33['min_relative_demand']):
        raise ValueError('case not covered by S33b prefix certificate')
    for k,q,C in [(1,S33['first'],0.),(50,S33['last'],S33['past_last'])]:
        p=eta*C
        b=q+(1-eta)*C
        yield k,b*load/MG,(b+eps*p)*load/MG


def reserve(records,excess):
    return max((b+f*excess,k) for k,b,f in records)


def threshold(fn,a,b,iterations=47):
    if fn(a)>0:
        return None
    if fn(b)<0:
        return None
    for _ in range(iterations):
        m=.5*(a+b)
        if fn(m)<=0:
            a=m
        else:
            b=m
    return a


def regular_bound(records,k=1,r=CONTROL,R=R_BP,rho=RHO):
    """A lower mass for every regular pattern, granting perfect contact and outlets."""
    D=(L/k)**2*r/rho
    def bound(b,f):
        t,v=constant_min(b,D*f/b,r/R)
        return v,t
    return max((*bound(b,f),i) for i,b,f in records)


def actual_regular(records,k,n,w=20.,t=1000.,r=18.,R=R_BP,rho=RHO):
    """Sufficient stock under identical uncertainty, analytic series tail included."""
    u,_=sparse(L/k,W/n,w*1e-6,1/R,t/r,rho,N=512)
    return reserve(records,1/u-1)[0]+CU*t*w*n*1e-6/W


def test(shape=Pattern(),eta=.99,eps=.01,load=LOAD,r=CONTROL,R=R_BP,rc=RC,rho=RHO,
         film=BP,regular_r=CONTROL):
    records=list(history(eta,eps,load))
    lower=regular_bound(records,shape.edges,regular_r,R,rho)
    terms=trial(shape,r,R,rc,rho)
    g=1+sum(terms)
    fixed=BUS_MASS+film
    mg,cycle=reserve(records,g-1)
    total=mg+shape.nm*CU+fixed
    control=lower[0]+fixed
    foil=25*MG_DENSITY
    dV=rho*50*load*10*(g-1)
    mass=min(foil,control)
    return dict(**shape._asdict(),eta=eta,eps=eps,load_mg=load*1000,cu_nOhm_m=r,
                R_BP=R,rc=rc,area_ohm_cm2=1.e4*rho,film=film,regular_nOhm_m=regular_r,
                nm=shape.nm,**terms._asdict(),excess=g-1,peak_limit=g,
                min_util=1/g,loss_mV=dV*1000,binding=cycle,stock_upper=mg,
                total_upper=total,regular_lower=control,regular_nm_at_bound=lower[1],
                regular_cycle=lower[2],mass_margin=mass-total,
                foil_margin=foil-total,max_extras=U*(mass-total)/dV-mass,
                margin_mV_at_40=1e3*(U*(mass-total)/(mass+COMMON)-dV))


def controls():
    shape=Pattern()
    for e in (0.,.005,.01,.02):
        for eta in (.95,.97,.98,.99,.995,.999,1.):
            for p in (shape,shape._replace(taps=2),Pattern(108,5.,21.,1700.,2)):
                yield test(p,eta,e)


def stresses():
    shape=Pattern()
    for key,values in (
            ('r',(18.,20.,24.2,25.,26.,27.,28.,29.,31.,40.)),
            ('R',(.01,.1,1.,10.,100.,457.,1000.,2000.,3940.,1.e4)),
            ('rc',(0.,1.e-9,1.e-8,1.e-7,2.e-7,5.e-7,1.e-6,2.e-6,1.e-5)),
            ('rho',(.0005,.001,.00135,RHO,.002,.004,.01)),
            ('load',(.001,.002,.003,.004,.005,.0058,.006,.007,.008,.01)),
            ('regular_r',(16.8,18.,19.,20.,21.,22.,23.,24.2,31.)),
            ('film',(BP,1.,1.5,2.,2.4))):
        for x in values:
            yield dict(changed=key,**test(shape,**{key:x}))


def cases():
    """Exact single-strip menu and repeated robust menu gap in the ideal bus model."""
    for rho in (.001,RHO,.002):
        for k in (1,2):
            for e,eta in ((0.,1.),(.01,.99),(.02,.97)):
                for case in ('S33b','MgSS1'):
                    if case=='MgSS1' and e:
                        continue
                    rec=[(1,3.02876/MG,3.02876/MG)] if case=='MgSS1' else list(history(eta,e))
                    def joint(kid,b,f):
                        opt=stock_opt([Layer(t,l*f/b/k**2) for t,l in menu(rho)],b)
                        z=scaled(opt.design,b/f)
                        return opt.lower*CU+TA,kid,z
                    lb,bind,z=max(joint(*v) for v in rec)
                    ub=reserve(rec,peak(z)-1)[0]+cost(z)*CU+TA
                    def name(z,n):
                        return L*1.e3/k*sum(p.length for p in z if p.film.cost==n)
                    row=dict(profile=case,eta=eta,eps=e,edges=k,area_ohm_cm2=1.e4*rho,
                             lower=lb,upper=ub,cycle=bind,g=peak(z),Cu_nm=cost(z),
                             mm_27=name(z,27),mm_57=name(z,57),mm_118=name(z,118),
                             total_inc_BP_bus=ub+BUS_MASS+BP)
                    for r in (18,20,24.2,31):
                        row['reg_lower_'+str(r)]=regular_bound(rec,k,r,R_BP,rho)[0]
                    row.update(regular_18_example=actual_regular(rec,k,175//k,rho=rho),
                               same_r_example=actual_regular(rec,k,120//k,20.,1700.,24.2,rho=rho))
                    yield row


def limits():
    base=Pattern()
    for metric in ('mass_margin','margin_mV_at_40'):
        def crossing(key,lo,hi,sign):
            def val(x):
                return sign*test(base,**{key:x})[metric]
            return threshold(val,lo,hi)
        for key,lo,hi,sign in [('rc',0.,1e-4,-1),('R',.01,457.,1),('R',457.,1e5,-1),
                               ('regular_r',15.,31.,1),('r',18.,40.,-1),
                               ('rho',.0001,RHO,1),('rho',RHO,.02,-1),
                               ('eta',.94,.99,1),('eta',.99,1.,-1),
                               ('load',.0001,LOAD,1),('load',LOAD,.02,-1),
                               ('film',BP,2.4,-1)]:
            value=crossing(key,lo,hi,sign)
            yield dict(metric=metric,parameter=key,low=lo,high=hi,
                       orientation='rising' if sign==1 else 'falling',zero=value,
                       low_value=test(base,**{key:lo})[metric],
                       high_value=test(base,**{key:hi})[metric])


def choices():
    """Post hoc discrete width/pitch search. Also compare alternative process assumptions."""
    for eta,e in ((.99,.01),(1.,0.)):
        for k in (1,2):
            rec=list(history(eta,e))
            for t,r in ((1000.,18.),(1000.,31.),(1700.,24.2),(5000.,20.),(12000.,18.)):
                best=float('inf')
                for n in range(4,321,4):
                    for w in range(6, min(101,30000//n+1)):
                        shape=Pattern(n,5.,float(w),t,k)
                        g=1+sum(trial(shape,r))
                        val=CU*shape.nm+reserve(rec,g-1)[0]
                        if val<best:
                            best,taper=val,shape
                yield test(taper,eta,e,r=r,regular_r=r)


def tapered_lower(shape,records,R=R_BP,r=CONTROL,rho=RHO,N=2048):
    """Average across width and give each slice its largest width. Contacted rim."""
    n,tip,base,t,k,m=shape
    layers=[]
    for j in range(1,N+1):
        w=tip+(base-tip)*j/N
        G=1/R+(w*1.e-6*n/W)*t/r
        layers.append(Zone(1/N,Layer(0,(L/k)**2/(G*rho))))
    return max(b*peak(scaled(layers,f/b)) for _,b,f in records)+shape.nm*CU


def recharge():
    """Assume a constant returned fraction of charge, no extra source."""
    for r in DATA['charges']:
        b=r['final_B']*LOAD/MG
        f=r['final_F']*LOAD/MG
        for pattern in (Pattern(),Pattern(76,20.,20.,1700.,2)):
            loss=sum(trial(pattern))
            total=BP+BUS_MASS+CU*pattern.nm+b+f*loss
            low=BP+BUS_MASS+regular_bound([(50,b,f)],pattern.edges)[0]
            yield dict(shift=r['shift'],max_alpha=r['alpha'],binding=r['binding_recharge'],
                       minimum_input_ratio=r['min_input_over_draw'],
                       ideal_Mg_mg=b,required_extra_at_alpha99=r['extra_for_alpha99']*LOAD/MG,
                       edges=pattern.edges,uniform_Mg_upper=b+f*loss,total_upper=total,
                       class_lower=low,margin_mV_at_40=1.e3*(U*(low-total)/(COMMON+low)-loss*RHO*J))


def transferred():
    for row in DATA['interface']:
        r=row['bulk_ohm_cm']/.00073
        rc=row['interface_ohm_cm2']*1.e-4
        for use_sheet in (0,1):
            yield dict(**row,use_sheet=use_sheet,**test(rc=rc,R=r if use_sheet else R_BP))


def imbalance():
    """Mirror-symmetric dual-edge control with equal and opposite outlet offsets."""
    eta,e=.99,.01
    rec=list(history(eta,e))
    shape=Pattern()
    lower1=tapered_lower(shape,rec)+BP+BUS_MASS
    one=test(shape)
    # Ordinary straight lines. Count selected after exploratory calculations.
    two=test(Pattern(76,20.,20.,1700.,2))
    base=regular_bound(rec,2)[0]+BP+BUS_MASS
    b=rec[-1][1]
    p=eta*S33['past_last']*LOAD/MG
    assert regular_bound(rec,2)[2]==50
    for delta in (0.,1.,2.,3.,4.,5.,6.,7.,8.,9.,10.,11.,12.,15.,20.):
        h=delta*1.e-6/(2*RHO*J)
        # Worst discharges and worst deposits at the same collecting point.
        extra_low=(b+p*(2-e))*h
        extra_high=(b+p*(2+e))*h
        low2=base+extra_low
        up2=two['total_upper']+extra_high
        # Voltage trial upper-bounds the dissipation of an odd outlet mode.
        G=1/R_BP+76*20.e-6*1700/W/CONTROL
        odd_loss=(delta*.5e-6)**2*(4*G/L**2+1/(3*RHO))/J
        def mass_margin_at_40(lo,up):
            return (lo-up['total_upper'])*1.e3*U/(COMMON+lo)-up['loss_mV']
        yield dict(offset_uV=delta,one_lower=lower1,one_upper=one['total_upper'],
                   regular_two_lower=low2,witness_two_upper=up2,
                   one_advantage=min(low2,one['regular_lower'])-one['total_upper'],
                   two_advantage=lower1-up2,
                   two_voltage_adv_mV=mass_margin_at_40(lower1,dict(two,total_upper=up2))-odd_loss*1.e3,
                   one_voltage_adv_mV=mass_margin_at_40(min(low2,one['regular_lower']),one))


def report():
    return {fn.__name__+'.csv':encode(fn()) for fn in (controls,stresses,cases,limits,choices,imbalance,transferred,recharge)}


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--write',action='store_true')
    verify(report(),p.parse_args().write)
