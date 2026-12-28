"""Use minimum feasible lift to price a continuously adjusted supply.
Also test the fixed-resistance path exchange under an explicit no-buffer model.
"""
import argparse
from pathlib import Path
import numpy as np
from evidence import save
from models import series
from bounds import phi
from pair import solve
from replay import profiles, segments, GAUSS3, GATE, AMPS, RESERVE


def allowed(v, w, eta, floor):
    """Best-case conversion losses. Minimum lift when inserted, perfect tracking."""
    return np.dot(w,phi(v,np.maximum(floor,48-v),eta))


def budget(v, w, eta, target, gate=None):
    """Largest allowable minimum lift for a monotone loss budget."""
    if allowed(v,w,eta,0.) > target:
        return None
    hi = 70-(max(v) if gate is None else gate)
    if allowed(v,w,eta,hi) <= target:
        return float(hi)
    lo = 0.
    for _ in range(44):
        mid = (lo+hi)/2
        if allowed(v,w,eta,mid) > target:
            hi = mid
        else:
            lo = mid
    return lo


def timing(n,profile):
    # Split at every 50 mV so max(floor,48-V) is resolved for unknown floors.
    # Known cases 5, 9, 14.4 V are on grid.
    samples = []
    cuts = [GATE]+[48-.05*i for i in range(321)]
    for dq,a,b in segments(profile,cuts):
        if (a+b)/2 < GATE:
            for x,wt in GAUSS3:
                v = (a+b+x*(b-a))/2
                samples.append((v,dq*wt*v))
    allv,allw = np.transpose(samples)
    t = float(allw[allv<48].sum())
    for gate in (48.,GATE):
        v,w = allv[allv<gate],allw[allv<gate]
        for eff in (.90,.92,.94,.96):
            gain = lambda floor: float(RESERVE*(.02*t-allowed(v,w,eff,floor)))
            yield dict(cycle=n,gate_V=gate,branch_eta_pct=100*eff,tail_Wh=t,
                       smooth_vs98_Wh=gain(0.), min5_vs98_Wh=gain(5.),
                       min9_vs98_Wh=gain(9.),min14p4_vs98_Wh=gain(14.4),
                       max_floor_V=budget(v,w,eff,.02*t,gate),
                       max_floor_1Wh_V=budget(v,w,eff,.02*t-1/RESERVE,gate),
                       max_floor_3Wh_V=budget(v,w,eff,.02*t-3/RESERVE,gate))


def contact():
    for i in AMPS:
        for route in ("fixed18","trim9","DCM5"):
            if route == "DCM5":
                j,lift,_ = solve(GATE,i,("DCM5",),0.,"eta_pct")
                least = .97*5
            else:
                j,lift,_ = series(route,GATE,i)
                least = .98*(18 if route=="fixed18" else 9)
            # Optimistic 25 C loaded minimum, neglect LL increase on readiness.
            # Direct path and source are ideal, no stored current relief.
            lower,upper = least/i, .24/j
            yield dict(route=route,input_A=i,loaded_lift_V=lift,
                       minimum_step_V=least,entry_R_min_ohm=lower,
                       on_R_max_ohm=upper,mismatch=lower/upper,
                       constant_current_gap_us=1000*(GATE-.24-48)/i,
                       precharge_j_A=j)


def replay(cache,write=False):
    save("contact.csv",contact(),write)
    save("floors.csv",(row for n,p in profiles(cache,False) for row in timing(n,p)),write)


if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cache",type=Path)
    parser.add_argument("--write",action="store_true")
    x=parser.parse_args()
    replay(x.cache,x.write)
    print("Guard, adjustable floor and exchange screens checked.")
