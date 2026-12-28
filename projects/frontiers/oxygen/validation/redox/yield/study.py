"""Survey actual plotted cycles separately from reconstructed intervals."""
import argparse
import dose
import inventory
import pouch
import profiles
from inventory import C,P,mass,maximum
from profiles import (GEOM,VLO,VHI,I,area,center,discharge,cap_error,metrics,
                      prediction,rows,read,widths)
from retrieve import verify


def sums(key,first,last,m,q,file='core',scale=1):
    anchors=GEOM[key][-1]
    if not anchors[0]<=first<=last<=anchors[-1]:
        raise ValueError('extrapolation')
    def xy(field):
        return [(n,m[key,n][field]) for n in anchors]
    obs=[n for n in anchors if first<=n<=last]
    if not obs:
        raise ValueError('no observations')
    err=cap_error(key,scale)
    C=E=alt=El=Eh=freeLo=freeHi=0.
    for n in range(first,last+1):
        qty=q[key,n]
        C+=qty
        E+=qty*prediction(xy('avg'),n)
        alt+=prediction(xy('E'),n)
        # Conditional envelope, no overshoot beyond adjacent profile readings.
        pair=max(j for j in anchors if j<=n),min(j for j in anchors if j>=n)
        lo=min(m[key,i]['avg_lo'] for i in pair)
        hi=max(m[key,i]['avg_hi'] for i in pair)
        El+=(qty-err)*lo
        Eh+=(qty+err)*hi
        freeLo+=(qty-err)*(lo if n in obs else VLO)
        freeHi+=(qty+err)*(hi if n in obs else VHI)
    count=last-first+1
    def actual(field):
        return sum(m[key,n][field] for n in obs)/1000
    return dict(reading=file,stress=scale,panel=key,first=first,last=last,
                n_profiles=len(obs),profile_sum=actual('E'),profile_lo=actual('E_lo'),
                profile_hi=actual('E_hi'),profile_sum_Ah_g=actual('q'),
                track_sum_Ah_g=C/1000,discharge_h=C/I,kWh_kg=E/1000,Vavg=E/C,
                W_kg=I*E/C,E_interp=alt/1000,interval_lo=El/1000,interval_hi=Eh/1000,
                free_lo=freeLo/1000,free_hi=freeHi/1000,Q_lo=(C-count*err)/1000,
                Q_hi=(C+count*err)/1000)


def throughput(file='core',scale=1):
    m=metrics(file,scale)
    q=profiles.capacities(file)
    for key in GEOM:
        yield sums(key,40,200,m,q,file,scale)
        if key[0]=='K':
            yield sums(key,1,500,m,q,file,scale)


def scenarios(data):
    y=data['core',1,'YW']
    Y=maximum()[0]
    for comparator in ('YB','KW'):
        ref=data['core',1,comparator]
        for yY in (.80,.90,Y,maximum(.01)[0],1.):
            for kY in ((1.,) if comparator=='YB' else (.95,1.,1.05,1.12)):
                for offset in (0,.62):
                    def net(r):
                        return r['kWh_kg']-offset*r['track_sum_Ah_g']
                    def power(r):
                        return r['W_kg']-offset*I
                    Ew=yY*net(y)
                    Er=kY*net(ref)
                    Pw=yY*power(y)
                    Pr=kY*power(ref)
                    yield dict(comparator=comparator,offset_V=offset,YW_yield=yY,ref_yield=kY,
                               kWhkg_YW=Ew,kWhkg_ref=Er,ratio=Ew/Er,
                               Wkg_YW=Pw,Wkg_ref=Pr,power_ratio=Pw/Pr,
                               critical_yield_YW=Er/net(y),critical_yield_ref=Ew/net(ref),
                               critical_relative_factor_YW=Er/Ew,
                               critical_ref_mean_shift_V=(Ew-Er)/(kY*ref['track_sum_Ah_g']),
                               inherited_current_YW_mAg=I/yY,inherited_current_ref_mAg=I/kY,
                               matched_rate_current_YW_mAcm2=.764*yY,
                               matched_rate_current_ref_mAcm2=.764*kY)


def ratios(data):
    for file,scale in (('core',1),('core',2),('variant',1)):
        for k,l in [('YW','YB'),('YW','KW'),('KW','KB')]:
            y,r=(data[file,scale,key] for key in (k,l))
            yield dict(reading=file,stress=scale,pair=k+'_'+l,
                       E_ratio=y['kWh_kg']/r['kWh_kg'],E_alt_ratio=y['E_interp']/r['E_interp'],
                       critical_yield_ratio=r['kWh_kg']/y['kWh_kg'],
                       critical_yield_ratio_min=r['interval_lo']/y['interval_hi'],
                       critical_yield_ratio_max=r['interval_hi']/y['interval_lo'],
                       free_min=r['free_lo']/y['free_hi'],free_max=r['free_hi']/y['free_lo'],
                       power_ratio=y['W_kg']/r['W_kg'],
                       Q_ratio=y['track_sum_Ah_g']/r['track_sum_Ah_g'])


def wash(data):
    m={r['series']:r for r in read('../wash_bracket.csv')
       if int(r['omit_hidden']) and float(r['x_allowance'])==5}
    y=data['core',1,'YW']
    for f in (.85,.90,.95,.98,mass(P)/mass(C),1.):
        def val(k,t):
            return float(m[k][t])
        yield dict(wash_yield=f,first_E_net_Whkg=f*val('W16','E_Whkg')-val('C16','E_Whkg'),
                   first_lo=f*val('W16','E_low')-val('C16','E_high'),
                   first_hi=f*val('W16','E_high')-val('C16','E_low'),
                   break_even_C_cumulative_kWhkg=f*y['kWh_kg'],
                   conservative_C_ceiling=f*y['interval_lo'],
                   break_even_C_mean_mAhg_if_same_V=f*y['track_sum_Ah_g']*1000/161,
                   break_even_C_mean_mAhg_at_3p5=f*y['kWh_kg']*1000/161/3.5,
                   break_even_C_Wkg=f*y['W_kg'])


def conditional_work(curve,track_q,cut):
    """Extremes under arbitrary deletion from plotted discharge or bounded insertion."""
    q=curve[-1][1]
    if not track_q>0:
        raise ValueError('track')
    u,e,_=discharge(curve,cut=cut)
    delta=track_q-q
    if delta>=0:
        return e+delta*(VLO if cut==VLO else 0),e+delta*VHI
    lost=discharge(curve,stop=-delta,cut=cut)[1]
    best=discharge(curve,stop=track_q,cut=cut)[1]
    return e-lost,best


def cut_bounds(pts,key,cut,scale=1):
    dx,dv=widths(key,scale)
    lo,hi=pts[-1][1]-dx,pts[-1][1]+dx
    ql=lo if cut==VLO else max([0]+[q-dx for v,q in pts if v-dv>=cut])
    qh=min([hi]+[q+dx for v,q in pts if v+dv<=cut])
    return (ql*cut+area(pts,dx,dv,hi,False,cut),
            qh*cut+area(pts,dx,dv,hi,True,cut))


def service():
    pts=profiles.profiles()
    track=profiles.capacities()
    for index,p in pts.items():
        key,n=index
        curve=center(p)
        qty=track[index]
        for cut in (VLO,3.5,3.65,3.7):
            q,E,_=discharge(curve,cut=cut)
            lo,hi=conditional_work(curve,qty,cut)
            el,eh=cut_bounds(p,key,cut)
            yield dict(panel=key,cycle=n,cut=cut,q=q,E=E,E_lo=el,E_hi=eh,
                       E_rescaled=E*qty/curve[-1][1],E_edit_lo=lo,E_edit_hi=hi)


def outputs():
    ts=[x for f,s in (('core',1),('core',2),('variant',1)) for x in throughput(f,s)]
    data={(r['reading'],r['stress'],r['panel']):r for r in ts if r['first']==40}
    return {**dose.outputs(data),**profiles.curve_outputs(),**inventory.outputs(),**pouch.outputs(),
            'equivalent.csv':rows(inventory.matched(data)),'throughput.csv':rows(ts),'cases.csv':rows(scenarios(data)),
            'ratios.csv':rows(ratios(data)),'wash_gate.csv':rows(wash(data)),
            'service.csv':rows(service())}


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write',action='store_true')
    verify(outputs(),parser.parse_args().write)
