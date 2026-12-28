"""Matched-process comparison using the separate 4/6/8 % panels."""
from collections import defaultdict
from statistics import mean
from profiles import read,rows,center,discharge,area,VLO,VHI,cap_error,capacities
from inventory import maximum

DX=4*300/(821-47.6)
DV=2*2.4/(647.5-49.5)


def curves():
    profiles=defaultdict(list)
    for r in read('dose_curves.csv'):
        q=(float(r['x_px'])-47.6)*300/(821-47.6)
        v=2.2+(647.5-float(r['y_px']))*2.4/(647.5-49.5)
        profiles[int(r['wt_pct'])].append((v,q))
    return profiles


def tracks():
    track=defaultdict(dict)
    for r in read('dose_track.csv'):
        track[int(r['wt_pct'])][int(r['cycle'])]=float(r['q_mAh_g'])
    return track


def prefix_max(c,qty):
    """Known initial shape. No upward voltage shifts within shared support."""
    shared=min(c[-1][1],qty)
    return discharge(c,stop=shared)[1]+(qty-shared)*VHI


def generous(pts,qty,scale):
    """Outer limit for the same assumption with registration and coordinate stress."""
    dx=DX*scale
    dv=DV*scale
    shared=min(qty,pts[-1][1]-dx)
    return VLO*shared+area(pts,dx,dv,shared,True)+(qty-shared)*VHI


def crosscheck():
    q=capacities()
    for d,t in tracks().items():
        c=center(curves()[d])
        q0,e0,_=discharge(c)
        diff=[v-q['YW',n] for n,v in t.items()]
        yield dict(S15_label=d,Q_initial=q0,E_initial=e0,V_initial=e0/q0,
                   avg_Q_40_200=mean(t.values()),sum_Q_Ah_g=sum(t.values())/1000,
                   avg_gap_vs_YW=mean(diff),max_abs_gap_vs_YW=max(map(abs,diff)),
                   mean_abs_gap_vs_YW=mean(map(abs,diff)))


def limits(data):
    y=maximum()[0]
    for d,track in tracks().items():
        if d==6:
            continue
        for p in (4,8):
            pts=curves()[p]
            c=center(pts)
            Q=sum(track.values())/1000
            for s in (0,1,2):
                YW=data['core',max(1,s),'YW']
                E6=YW['interval_lo'] if s else YW['kWh_kg']
                eps=cap_error('YW',s)
                qhi=Q+len(track)*eps/1000
                if s:
                    Emax=sum(generous(pts,q+eps,s) for q in track.values())/1000
                else:
                    Emax=sum(prefix_max(c,q) for q in track.values())/1000
                yield dict(S15B_track=d,S15A_reference=p,stress=s,Q_allow_Ah_g=qhi,
                           E6_reference=E6,V_needed_equal_output=E6/qhi,
                           E_ceiling=Emax,V_at_ceiling=Emax/qhi,
                           critical_yield6_over_other=Emax/E6,
                           other_yield_to_tie_if_nominal6=y*E6/Emax,
                           need_gain_V_if_nominal6_other1=(y*E6-Emax)/qhi,
                           need_gain_V_if_nominal6_other1p05=(y*E6/1.05-Emax)/qhi)


def outputs(data):
    return {'dose_comparison.csv':rows(crosscheck()),'dose_gate.csv':rows(limits(data))}
