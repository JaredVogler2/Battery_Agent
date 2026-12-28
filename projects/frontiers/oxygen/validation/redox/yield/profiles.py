"""Measured capacities and profile integrals. All energies on the positive-vs-Li axis."""
from collections import defaultdict
from math import isfinite
from retrieve import GEOM, read, writecsv, prediction

VLO=2.2
VHI=4.6
I=100.
COMMON_Q=80.


def profiles(file='core'):
    pts=defaultdict(list)
    for r in read(file+'_profiles.csv'):
        key=r['panel']
        x0,xmax,qmax,yref,vref,yend,_=GEOM[key]
        v=VLO+(yend-float(r['y_px']))*(vref-VLO)/(yend-yref)
        q=(float(r['x_px'])-x0)*qmax/(xmax-x0)
        pts[key,int(r['cycle'])].append((v,q))
    return pts


def capacities(file='core'):
    return {(r['panel'],int(r['cycle'])):float(r['q_mAh_g'])
            for r in read(file+'_capacity.csv')}


def widths(key,scale=1):
    x0,xmax,qmax,yref,vref,yend,_=GEOM[key]
    return scale*4*qmax/(xmax-x0),scale*1.5*(vref-VLO)/(yend-yref)


def cap_error(key,scale=1):
    # Combined visual, registration and centering stress on cycle panels, mAh/g.
    return (3.5 if key[0]=='Y' else 5.)*scale


def center(pts,bottom=VLO,top=VHI):
    out=[(top,0.)]
    for v,q in pts:
        if not (isfinite(q) and q>=0 and bottom<v<out[-1][0]):
            raise ValueError('profile order or range')
        out.append((v,max(out[-1][1],q)))
    if len(out)<3 or out[-1][1]<=0:
        raise ValueError('empty profile')
    return out+[(bottom,out[-1][1])]


def discharge(curve,stop=None,cut=VLO):
    """Direct trapezoids along Q with exact linear crossings."""
    if not curve[-1][0]<=cut<curve[0][0]:
        raise ValueError('cut')
    if stop is None:
        stop=curve[-1][1]
    if not 0<stop<=curve[-1][1]:
        raise ValueError('capacity target outside curve')
    E=0.
    for (v,q),(w,r) in zip(curve,curve[1:]):
        if w>v or r<q:
            raise ValueError('nonmonotone profile')
        z=1.
        if r>stop:
            z=(stop-q)/(r-q)
        if w<cut:
            z=min(z,(v-cut)/(v-w))
        v1=v+z*(w-v)
        q1=q+z*(r-q)
        E+=(q1-q)*(v+v1)/2
        if q1>=stop-1e-12 or v1<=cut+1e-12:
            return q1,E,v1
    raise ValueError('missing endpoint')


def area(pts,dx,dv,limit,upper,bottom=VLO,top=VHI):
    """Integral of the horizontal Q(V) staircase between the two voltage limits."""
    q=limit if upper else 0.
    v=bottom if upper else top
    result=0.
    for w,x in (reversed(pts) if upper else pts):
        if upper:
            z=max(bottom,min(top,w+dv))
            update=min(q,x+dx)
        else:
            z=max(bottom,min(top,w-dv))
            update=max(q,max(0,x-dx))
        result+=abs(z-v)*min(q,limit)
        q=update
        v=z
    return result+abs((top if upper else bottom)-v)*min(q,limit)


def bounds(pts,dx,dv,bottom=VLO,top=VHI):
    if dx<0 or dv<0:
        raise ValueError('width')
    q=pts[-1][1]
    lo,hi=q-dx,q+dx
    if lo<=COMMON_Q:
        raise ValueError('insufficient common support')
    lower=area(pts,dx,dv,hi,False,bottom,top)
    upper=area(pts,dx,dv,hi,True,bottom,top)
    mean_low=bottom+lower/hi
    mean_high=bottom+area(pts,dx,dv,lo,True,bottom,top)/lo
    mean80=[bottom+area(pts,dx,dv,COMMON_Q,side,bottom,top)/COMMON_Q for side in (False,True)]
    return dict(q_lo=lo,q_hi=hi,E_lo=bottom*lo+lower,E_hi=bottom*hi+upper,
                avg_lo=mean_low,avg_hi=mean_high,avg80_lo=mean80[0],avg80_hi=mean80[1])


def metrics(file='core',scale=1):
    results={}
    track=capacities(file)
    for index,pts in profiles(file).items():
        key,n=index
        curve=center(pts)
        q,E,_=discharge(curve)
        u,work,v=discharge(curve,COMMON_Q)
        q35,e35,_=discharge(curve,cut=3.5)
        cap=track[index]
        eps=cap_error(key,scale)
        b=bounds(pts,*widths(key,scale))
        results[index]=dict(q=q,E=E,avg=E/q,power=I*E/q,avg80=work/u,V80=v,
                            q35=q35,E35=e35,cycle_q=cap,gap=q-cap,
                            gap_lo=b['q_lo']-cap-eps,gap_hi=b['q_hi']-cap+eps,**b)
    return results


def fade(file='core'):
    sets=profiles(file)
    for key,geom in GEOM.items():
        first,last=geom[-1][0],geom[-1][-1]
        c0,c1=[center(sets[key,n]) for n in (first,last)]
        q0,e0,_=discharge(c0)
        q1,e1,_=discharge(c1)
        if q1>q0:
            raise ValueError('unexpected gain')
        _,same,_=discharge(c0,q1)
        _,a0,_=discharge(c0,COMMON_Q)
        _,a1,_=discharge(c1,COMMON_Q)
        raw=e0/q0-e1/q1
        at_new_q=(same-e1)/q1
        tail=same/q1-e0/q0
        factor=1000/(last-first)
        yield dict(panel=key,first=first,last=last,mean_fade_mV_cycle=raw*factor,
                   at_final_Q_mV_cycle=at_new_q*factor,tail_offset_mV_cycle=tail*factor,
                   at80_mV_cycle=(a0-a1)/COMMON_Q*factor,E_retained=e1/e0,q_retained=q1/q0,
                   mean_power_retained=(e1/q1)/(e0/q0),energy_loss=e0-e1,
                   initial_tail_loss=e0-same,common_capacity_loss=same-e1)


def rows(dicts):
    data=list(dicts)
    hdr=list(data[0])
    return writecsv([hdr,*[[round(d[k],8) if isinstance(d[k],float) else d[k] for k in hdr] for d in data]])


def survival():
    pts=profiles()
    for key,g in GEOM.items():
        first=g[-1][0]
        c=center(pts[key,first])
        q0,E0,_=discharge(c)
        for n in g[-1][1:]:
            later=center(pts[key,n])
            q,E,_=discharge(later)
            if q>=q0:
                raise ValueError('capacity gain')
            low=E0-discharge(c,q0-q)[1]
            high=discharge(c,q)[1]
            yield dict(panel=key,initial=first,cycle=n,q_ratio=q/q0,
                       measured_ratio=E/E0,lose_high_ratio=low/E0,lose_low_ratio=high/E0,
                       gap_above_low_V=(E-low)/q,gap_below_high_V=(high-E)/q)


def curve_outputs():
    results=[]
    for file,scale in (('core',1),('core',2),('variant',1)):
        for (k,n),d in metrics(file,scale).items():
            results.append(dict(reading=file,stress=scale,panel=k,cycle=n,**d))
    return {'integrated.csv':rows(results),'fade.csv':rows(fade()),'survival.csv':rows(survival())}
