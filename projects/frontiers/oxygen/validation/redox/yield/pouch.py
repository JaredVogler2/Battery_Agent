"""Independent pouch readout. Energies in mWh from mAh on the *upper* axis."""
from collections import defaultdict
from profiles import read,center,bounds,discharge,area,rows
from retrieve import PGEOM
from inventory import maximum

MINV=1.5
MAXV=4.4
ACTIVE=.924*.99*.60
SI=.300*.99*7/11
LI=.300*.99/11
FILMS=.924+.300
C={'E1':.1,'F01':.1,'F02':.2,'F0333':.333,'F05':.5}
Y=maximum()[0]


def profiles():
    pts=defaultdict(list)
    for r in read('pouch_profiles.csv'):
        key=r['panel']
        x0,x150,_,y45,y15=PGEOM[key]
        v=MINV+3*(y15-float(r['y_px']))/(y15-y45)
        q=(float(r['x_px'])-x0)*150/(x150-x0)
        pts[key].append((v,q))
    return pts


def widths(key,scale):
    x0,x150,_,y45,y15=PGEOM[key]
    return 5*scale*150/(x150-x0),2*scale*3/(y15-y45)


def curves():
    for key,pts in profiles().items():
        q,e,_=discharge(center(pts,MINV,MAXV),cut=MINV)
        x0,x150,x250,_,_=PGEOM[key]
        dual=(x250-x0)*150/(250*(x150-x0))
        for scale in (1,2):
            b=bounds(pts,*widths(key,scale),MINV,MAXV)
            yield dict(panel=key,stress=scale,C=C[key],Q_mAh=q,E_mWh=e,Vbar=e/q,
                       Q_specific_lower_axis=q/dual,mass_from_axes_g=dual,
                       Q_specific_film_basis=q/ACTIVE,per_active_Whkg=e/(ACTIVE+SI),
                       with_Li_Whkg=e/(ACTIVE+SI+LI),two_films_Whkg=e/FILMS,
                       denominator_if_543_g=e/543,incoming_oxide_Whkg=e*Y/ACTIVE,
                       power_mW_at_film_mass=e/q*C[key]*200*ACTIVE,
                       Q_lo=b['q_lo'],Q_hi=b['q_hi'],E_lo=b['E_lo'],E_hi=b['E_hi'],
                       avg_lo=b['avg_lo'],avg_hi=b['avg_hi'])


def head_tail(curve,fraction):
    if not 0<fraction<=1:
        raise ValueError('fraction')
    q,E,_=discharge(curve,cut=MINV)
    if fraction==1:
        return E/q,E/q
    _,most,_=discharge(curve,stop=q*fraction,cut=MINV)
    _,lost,_=discharge(curve,stop=q*(1-fraction),cut=MINV)
    return (E-lost)/q,most/q


def coupled(pts,dx,dv,lo,hi,f):
    """Upper bound on retained work and lower bound on needed voltage gain.

    Bound head and tail separately, both per mAh retained. The capacity variable
    in the head term is relaxed down and that in the tail term up. See pouch.md.
    """
    if not (0<f<=1 and 0<lo<=hi):
        raise ValueError('retention')
    def A(q,high):
        return area(pts,dx,dv,q,high,MINV,MAXV)
    H=MINV+A(lo*f,True)/(lo*f)
    T=MINV*(1/f-1)+(A(hi,False)-A(hi*f,False))/(hi*f)
    return H/(H+T),max(0,.8*T-.2*H)


def need_fraction(curve):
    lo,hi=0.,1.
    _,E,_=discharge(curve,cut=MINV)
    for _ in range(45):
        f=(lo+hi)/2
        if head_tail(curve,f)[1]*curve[-1][1]<.8*E:
            lo=f
        else:
            hi=f
    return hi


def transfer(scale=1):
    """Normalize Fig. 5F shape to first S29 capacity before removing any capacity."""
    key='F0333'
    pts=profiles()[key]
    c=center(pts,MINV,MAXV)
    dx,dv=widths(key,scale)
    b=bounds(pts,dx,dv,MINV,MAXV)
    q,e,_=discharge(c,cut=MINV)
    V=e/q
    data=[float(r['Q_mAh']) for r in read('pouch_cycles.csv')]
    first=data[0]
    # ±1.5 mAh includes >5 SI pixels. Do not treat this as a confidence interval.
    err=1.5*scale
    for n,Q in enumerate(data,1):
        f=Q/first
        worst,best=head_tail(c,f)
        fhi=min(1,(Q+err)/(first-err))
        # Upper head work divided by initial full work. Independent interval relaxation.
        head_q=fhi*b['q_hi']
        top=MINV*head_q+area(pts,dx,dv,head_q,True,MINV,MAXV)
        ratio=min(1,top/b['E_lo'])
        gain=max(0,.8*b['E_lo']-top)/head_q
        ratio2,gain2=coupled(pts,dx,dv,b['q_lo'],b['q_hi'],fhi)
        yield dict(stress=scale,cycle=n,Q_mAh=Q,f=f,scaled_mWh=Q*V,
                   remove_high_mWh=first*worst,remove_low_mWh=first*best,
                   best_retained=best/V,need_V_for_80=.8*V/f,
                   uplift_for_80_above_best_V=max(0,.8*V-best)/f,
                   relaxed_best_retained=ratio,relaxed_min_uplift_for_80_V=gain,
                   relaxed_min_need_V_for_80=.8*b['avg_lo']/fhi,
                   coupled_best_retained=ratio2,coupled_min_uplift_for_80_V=gain2)


def summary(by_scale):
    for scale in (1,2,3,4):
        data=by_scale[scale]
        first,last=data[0],data[-1]
        def tot(k):
            return sum(r[k] for r in data)/1000
        def falling(k):
            below=[r['cycle'] for r in data if r[k]<.8]
            return min(below) if below else None
        ah=tot('Q_mAh')
        fstar=need_fraction(center(profiles()['F0333'],MINV,MAXV))
        yield dict(stress=scale,total_Ah=ah,scaled_Wh=tot('scaled_mWh'),
                   remove_high_Wh=tot('remove_high_mWh'),remove_low_Wh=tot('remove_low_mWh'),
                   Vonly_Wh_low=MINV*ah,Vonly_Wh_high=MAXV*ah,
                   scaled_kWhkg_oxide=Y*tot('scaled_mWh')/ACTIVE,
                   scaled_kWhkg_films=tot('scaled_mWh')/FILMS,
                   scaled_first_mWh=first['scaled_mWh'],scaled_final_mWh=last['scaled_mWh'],
                   first_below_80_scaled=falling('f'),first_below_80_best=falling('best_retained'),
                   first_below_80_relaxed=falling('relaxed_best_retained'),
                   last_best_retained=last['best_retained'],last_relaxed_best=last['relaxed_best_retained'],
                   min_uplift_last_V=last['uplift_for_80_above_best_V'],
                   relaxed_min_uplift_last_V=last['relaxed_min_uplift_for_80_V'],
                   first_below_80_coupled=falling('coupled_best_retained'),
                   last_coupled_best=last['coupled_best_retained'],
                   min_uplift_coupled_V=last['coupled_min_uplift_for_80_V'],
                   fstar=fstar,Qstar_mAh=first['Q_mAh']*fstar)


def shape_check():
    data=read('pouch_cycles.csv')
    first=float(data[0]['Q_mAh'])
    f=float(data[-1]['Q_mAh'])/first
    for key,pts in profiles().items():
        curve=center(pts,MINV,MAXV)
        q,e,_=discharge(curve,cut=MINV)
        v=e/q
        low,high=head_tail(curve,f)
        star=need_fraction(curve)
        yield dict(panel=key,initial_V=v,worst_retained=low/v,best_retained=high/v,
                   needed_gain_V=(.8*v-high)/f,fstar=star,
                   minimum_mAh_80=first*star,mean_only_bound=1-MINV*(1-f)/v)


def subset(curve,Q1,Qend):
    """Any first subset Q1, from which any Qend survives. Exact fixed-curve bound."""
    q,e,_=discharge(curve,cut=MINV)
    if not 0<Qend<Q1<=q:
        raise ValueError('incompatible subset')
    hot=discharge(curve,Qend,cut=MINV)[1]
    cold=e-discharge(curve,q-(Q1-Qend),cut=MINV)[1]
    return hot,cold


def nested():
    key='F0333'
    pts=profiles()[key]
    data=read('pouch_cycles.csv')
    first=float(data[0]['Q_mAh'])
    last=float(data[-1]['Q_mAh'])
    for scale in (0,1,2,3,4):
        k=last+1.5*scale
        s=first-1.5*scale-k
        if scale:
            dx,dv=widths(key,scale)
            m=pts[-1][1]+dx
            if not 0<k<k+s<=m:
                raise ValueError('subset')
            def A(x,up):
                return area(pts,dx,dv,x,up,MINV,MAXV)
            hot=MINV*k+A(k,True)
            cold=MINV*s+A(m,False)-A(m-s,False)
        else:
            hot,cold=subset(center(pts,MINV,MAXV),first,last)
        debt=.8*cold-.2*hot
        yield dict(stress=scale,retained_mAh=k,lost_mAh=s,head_mWh=hot,tail_mWh=cold,
                   max_retained=hot/(hot+cold),
                   min_gain_V=max(0.,debt/k),max_shape_error_V=max(0.,debt/(.2*k+.8*s)),
                   min_gain_after_100mV_V=max(0.,(debt-.1*(.2*k+.8*s))/k))


def outputs():
    by_scale={s:list(transfer(s)) for s in (1,2,3,4)}
    return {'nested.csv':rows(nested()),'pouch_integrated.csv':rows(curves()),'pouch_shapes.csv':rows(shape_check()),
            'pouch_stress.csv':rows(d for group in by_scale.values() for d in group),
            'pouch_total.csv':rows(summary(by_scale))}
