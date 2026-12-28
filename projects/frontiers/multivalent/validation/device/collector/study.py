"""Offline conditional tests of the graded backing. SI unless units indicated."""
import csv,io,json,argparse
from math import sqrt,fsum
from pathlib import Path

from transport import Layer,Zone,minimum,uniform,peak,cost,local
from sparse import sparse,optimistic

HERE=Path(__file__).resolve().parent
L,W,BUS=.04,.03,.001
S_CU=.0015
R_BP=457.
TARGET=.90
RHO=.0013863385
VT=.02569258
MG=2*96485.33212/(3.6*24.305)/1000
MG_DENSITY=.174       # mg/cm² per μm
CU=.000896            # mg/cm² per nm
TA=.00501             # 3 nm at assumed 16.7 g/cc
BP=.5/.9
BUS_MASS=12000*CU*BUS/L
STOCK=(27,57,118)
EXAMPLES={'step':(8,12,20),'guarded':(5,10,25)}
DATA=json.loads((HERE/'measured.json').read_text())


def copper(row,temp=298.15,dy=0):
    return 24.4*temp/(row['k_W_mK']-dy*600/362)  # nΩ m, invert 4-pp conversion


def measurements():
    for r in DATA['films']:
        n=r['nm']
        for T,dy in ((293,-4),(298.15,0),(303,4)):
            z=copper(r,T,dy)
            yield dict(nm=n,method='PVD_EP' if n==44 else 'PVD',T_K=T,dy=dy,
                       rho_nOhm_m=z,sheet_ohm=z/n,uniform_util=1/uniform(L*L*z/n/RHO))


def menu(rho=RHO,hot=False,G0=0.,factor=1.):
    if rho<=0 or G0<0 or factor<=0:
        raise ValueError('invalid transport scale')
    temp,dy=(303.,4) if hot else (298.15,0)
    return [Layer(n,L*L/(rho*(G0+n/(factor*copper(r,temp,dy))))) for r in DATA['films']
            for n in (r['nm'],) if n in STOCK]


def scaled(zones,factor):
    return tuple(Zone(z.length,Layer(z.film.cost,z.film.a*factor)) for z in zones)


def layout(layers,name='step'):
    if name.startswith('fixed'):
        return (Zone(1.,next(k for k in layers if k.cost==int(name[5:]))),)
    if name=='reverse':
        return tuple(reversed(layout(layers)))
    return tuple(Zone(mm/40.,k) for mm,k in zip(EXAMPLES[name],layers,strict=True))


def curvature(j,rho=RHO,h=TARGET):
    return sqrt(1+(j*rho/(VT*h))**2)


def bus_area(mode):
    # Max sheet-potential variation per mean source current density.
    # Repeating collection cells of equal width assumed for two ideal tied tabs.
    multiplier={'ideal':0.,'end':1.,'center':.25,'two':.0625}[mode]
    return multiplier*S_CU*W*W*L/BUS


def guard(zones,j,rho=RHO,h=TARGET,mode='center'):
    c=curvature(j,rho,h)
    return h*(peak(scaled(zones,c))+bus_area(mode)*c/rho)


def ceiling(zones,rho=RHO,h=TARGET,mode='center'):
    if guard(zones,0,rho,h,mode)>1.:
        return 0.
    lo,hi=0.,200.
    if guard(zones,hi,rho,h,mode)<1:
        raise ValueError('extend current range')
    for _ in range(60):
        m=(lo+hi)*.5
        if guard(zones,m,rho,h,mode)>1:
            hi=m
        else:
            lo=m
    return lo


def frontier():
    for rho in (.0005,.001,.00135,RHO,.002,.004,.01):
        for hot in (False,True):
            for h in (.6,.7,.8,.85,.9,.95):
                for j,mode in ((0.,'ideal'),(9.,'ideal'),(9.,'center'),(9.,'two')):
                    c=curvature(j,rho,h)
                    wanted=1/h-bus_area(mode)*c/rho
                    layers=[Layer(v.cost,v.a*c) for v in menu(rho,hot)]
                    opt=minimum(layers,1/wanted) if wanted>1 else None
                    fixed=min((x.cost for x in layers if uniform(x.a)<=wanted),default=None)
                    out=dict(area_ohm_cm2=rho*1e4,high_R=int(hot),target=h,J_A_m2=j,bus=mode,
                             best_fixed_nm=fixed,mean_nm=None,lower_nm=None,price=None,
                             mm_27=None,mm_57=None,mm_118=None)
                    if opt:
                        out.update(mean_nm=cost(opt.design),lower_nm=opt.lower,price=opt.price)
                        for n in STOCK:
                            out['mm_'+str(n)]=40*fsum(z.length for z in opt.design if z.film.cost==n)
                    yield out


def certificates():
    for rho in (.0005,.001,.00135,RHO,.002,.004,.01):
        for mode in ('ideal','center','two','end'):
            for hot in (False,True):
                for name in ('fixed27','fixed57','fixed118','step','guarded','reverse'):
                    z=layout(menu(rho,hot),name)
                    c=curvature(9.,rho)
                    speed=ceiling(z,rho,mode=mode)
                    yield dict(area_ohm_cm2=rho*1e4,high_R=int(hot),design=name,bus=mode,
                               nm=cost(z),linear_util_ideal=1/peak(z),
                               linear_peak_ideal=peak(z),linear_min_ideal=local(z,[0.])[0][0],
                               guarded_ratio_at_9=guard(z,9,rho,mode=mode),
                               max_mA_cm2=speed/10,
                               max_bus_mV_at_9=9*bus_area(mode)*1000,
                               guard_excess_mV_at_9=(peak(scaled(z,c))-1)*9*rho*1000)


def regular():
    """Success at central linear state. Candidates use perfect contact and one full edge."""
    for R in (457.,100.,10.,.1,3940.):
        for t,w,r in ((12,100,18),(12,20,18),(12,5,18),(1,20,18),(1,100,18),
                      (.3,20,53.7),(1,20,31),(1.7,20,24.2),(5,20,20)):
            for n in range(1,int(W*1e6/w)+1):
                pitch=W/n
                args=(L,pitch,w*1e-6,1/R,t*1000/r,RHO)
                u1,u2=optimistic(*args)
                if min(u1,u2)<TARGET and not (t==12 and w==100 and n==6):
                    continue
                lo,hi=sparse(*args,N=512)
                if (t==12 and w==100 and n==6) or lo>=TARGET:
                    yield dict(R_BP=R,t_um=t,width_um=w,rho_nOhm_m=r,n=n,
                               Cu_nm=n*w*t/30,axial_limit=u1,gap_limit=u2,
                               U_low=lo,U_high=hi,first_pass=int(lo>=TARGET))
                if lo<TARGET<=hi:
                    raise ArithmeticError('unresolved grid')
                if lo>=TARGET:
                    if t!=12 or w!=100 or n>=6:
                        break
                    # Also show six even when one or fewer suffice, avoiding other passing rows.
                    args=(L,W/6,w*1e-6,1/R,t*1000/r,RHO)
                    lo,hi=sparse(*args,N=512)
                    u1,u2=optimistic(*args)
                    yield dict(R_BP=R,t_um=t,width_um=w,rho_nOhm_m=r,n=6,
                               Cu_nm=6*w*t/30,axial_limit=u1,gap_limit=u2,
                               U_low=lo,U_high=hi,first_pass=0)
                    break


def damage():
    """Change the support resistance, or remove only a transverse Cu strip."""
    for R in (.1,10.,100.,457.,3940.):
        for name in ('step','guarded','fixed118'):
            for factor in (1.,1.2,2.,10.):
                z=layout(menu(G0=1/R,factor=factor),name)
                for loc,um in [('intact',0),('bus',10),('bus',100),('far',100)]:
                    a=um/40000
                    loss=Zone(a,Layer(0,L**2*R/RHO))
                    if loc=='far':
                        s=(loss,Zone(z[0].length-a,z[0].film),*z[1:])
                    elif loc=='bus':
                        s=(*z[:-1],Zone(z[-1].length-a,z[-1].film),loss)
                    else:
                        s=z
                    yield dict(R_BP=R,design=name,multiplier=factor,defect=loc,gap_um=um,
                               linear_util=1/peak(s),guarded_ratio_at_9=guard(s,9),
                               center_max_mA_cm2=ceiling(s))


def dense_budget():
    """Interrogate only the amount of Mg needed before local depletion."""
    for name in ('step','guarded','fixed27','fixed57','fixed118','sparse6','sparse15',
                 'fine96','full_Cu','edge','ideal'):
        if name in ('sparse6','sparse15','fine96'):
            n,w,t={'sparse6':(6,100,12),'sparse15':(15,100,12),'fine96':(96,20,1)}[name]
            lo,u=sparse(L,W/n,w*1e-6,1/R_BP,t/.018,RHO,N=512)
            g=1/lo
            film=n*w*t/30*CU
        elif name=='full_Cu':
            film=12000*CU
            g=uniform(L**2*S_CU/RHO)
        elif name=='edge':
            film=0.
            g=uniform(L**2*R_BP/RHO)
        elif name=='ideal':
            film=0.
            g=1.
        else:
            z=layout(menu(),name)
            film=cost(z)*CU+TA
            g=peak(z)
        yield name,film,g


def budgets():
    """Gross inventory and charge sensitivity. No capacity or efficiency forecast."""
    caps={'F_BP_0.5':(.5,5.)}
    with (HERE.parent/'profiles.csv').open() as f:
        for r in csv.DictReader(f):
            if r['profile'] in ('MgSS1','MgSS2','MgFast1'):
                caps[r['profile']]=(float(r['q_discharge'])*.0058,float(r['rate_mA_g'])*.058)
    for basis,(q,j) in caps.items():
        for n in (0,10,40):
            loss=next(r['lost_equiv'] for r in DATA['recovery'] if r['n']==n and
                      r['arm']=='F_BP') if n else 0.
            need=q*(1+loss)
            for name,film,g in dense_budget():
                inactive=film+BP+BUS_MASS
                stock=g*need/MG
                total=stock+inactive
                for target in (25.,50.,2.2/MG_DENSITY):
                    foil=target*MG_DENSITY
                    eta=1-((foil-inactive)*MG/g/q-1)/n if n else None
                    yield dict(profile=basis,recharges=n,q_mAh_cm2=q,j_mA_cm2=j/10,
                               design=name,film_mg_cm2=film,linear_peak=g,
                               reserve_mAh_cm2=need,min_Mg_mg_cm2=stock,
                               dry_negative_mg_cm2=total,foil_um=target,
                               margin_mg_cm2=foil-total,mean_CE_for_mass=eta,
                               foil_CE_for_stock=1-(foil*MG/q-1)/n if n else None,
                               gain_if_bias_matches=stock-need/MG)


def encode(data):
    rows=list(data)
    f=io.StringIO()
    w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
    w.writeheader()
    for row in rows:
        w.writerow({k:round(v,10) if isinstance(v,float) else v for k,v in row.items()})
    return f.getvalue()


def report():
    return {fn.__name__+'.csv':encode(fn()) for fn in
            (measurements,frontier,certificates,regular,damage,budgets)}


def verify(outputs,write):
    for name,text in outputs.items():
        if write:
            (HERE/name).write_text(text)
        elif text!=(HERE/name).read_text():
            raise ValueError('changed '+name)


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--write',action='store_true')
    verify(report(),p.parse_args().write)
