"""Offline metrology scales, cancellation tests and indistinguishable counterexample."""
import json
import argparse
from pathlib import Path
from math import pi,sqrt,cos,asinh
from path_model import L,J,VT,N,Q,solve,infer,evaluate
from replay import SLOW,FAST,light_read

X0=.1303
K0=.06328
AMP=.0001


def hidden(s,eps=AMP,harmonic=4):
    """Lab-frame changes in potential and normalized outward current.

    Current density unit J, NOT the instantaneous rate rJ.
    """
    w=pi*harmonic
    u=cos(w*s)
    return K0*VT*eps*(cos(w)-u)/w**2,eps*u


def counterfeit(eps=AMP,signal=light_read):
    """Apply a fixed heterogeneous, increasing current-voltage law.

    No rests. Constant kinetic scale, detection uses the very same signals.
    Positive, signed, dimensionless electrode current means stripping.
    """
    d=solve(X0,K0)
    target=signal(d)
    ledger=hours=0.
    edge=d.local(1)
    records=[]
    for j in range(N):
        r=FAST if ledger>=0 else SLOW
        p=solve(X0,K0*r)
        hours+=1/r
        ledger+=target-signal(p)
        edge+=d.local(1)-p.local(1)
        records.append(edge)
    exposure=hours+N+1
    return dict(epsilon_ppm=eps*1e6,
                potential_swing_nV=hidden(.25,eps)[0]*1e9,
                max_equilibrium_shift_bound_uV=1e6*(hidden(.25,eps)[0]+VT*asinh(K0*eps/X0)),
                hidden_cycle_hours=exposure,
                final_edge_base_mAh_cm2=Q*edge,final_edge_changed_mAh_cm2=Q*(edge+eps*exposure),
                last_edge_failure_above_ppm=(1/Q-edge)/exposure*1e6,
                max_base_edge_mAh_cm2=Q*max(records+[d.local(1)]))


def compare():
    profile=solve(X0,K0)
    i,o=profile.observations()
    e=1.e-6/(2*L)
    n=4*K0*VT*(profile.primitive(.75+e)-profile.primitive(.25-e))
    # Full edge pair is not infinitesimal split perturbation.
    cumulative=sum((a*.5**(2*j+1)/(2*j+1)) for j,a in enumerate(profile.current_polynomial()))
    vmin=4*SLOW*.0628*VT*.875*.5
    # Signal biases in dimensionless t from -1 to +1 over a complete pass.
    # ABBA cancellation for piecewise constant plateaus, no settling terms.
    bus=[]
    for width in (.03,.001,.0001):
        current=2*L*J*width
        bus.append(dict(width_mm=width*1.e3,current_uA=current*1.e6,
                        spread_nV=.0015*current*width/(8*.0005)*1e9,
                        two_nA_ppm=.002/current))
    return dict(inner_mV=i*1e3,outer_mV=o*1e3,ratio=i/o,cdf_at_half=cumulative,
                cdf_proxy_error_ppm=(i/o-cumulative)*1e6,
                outer_lower_mV=vmin*1e3,per_signal_allowance_nV=vmin*5.e3/(1.501+5e-6),
                gain32_full_span_12ppm_nV=(5/32)*12.e3,
                residual_10uV_linear_AB_nV=-5000.,
                residual_10uV_linear_ABBA_nV=0.,
                residual_10uV_curvature_ABBA_nV=2500.,
                inner_tap_1um_ratio_ppm=(n-i)/o*1.e6,
                equivalent_peak_error_ppm=(sum(infer(n,o))-sum(infer(i,o)))*1.e6,
                bus=bus)


def offset(delta=1.e-5):
    """A fixed external terminal imbalance changes sign in reaction coordinates.

    Constant X,K, ideal returns and no change in the metal or in the kinetics.
    """
    secant=K0*VT/X0
    mean_edge=1+7*X0/24
    return dict(offset_uV=delta*1e6,
                mean_edge_floor=mean_edge,
                passive_stock_floor_mAh_cm2=Q*(mean_edge+(N+.5)*delta/secant),
                fails_above_uV=(1/Q-mean_edge)*secant/(N+.5)*1e6)


def report():
    return dict(signal=compare(),hidden=counterfeit(),outlet=offset(),
                absolute=counterfeit(signal=lambda p:sum(infer(*p.observations()))))


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--write',action='store_true')
    dest=Path(__file__).with_name('bench.json')
    data=json.dumps(report(),indent=2)+'\n'
    print(data,end='')
    if p.parse_args().write:
        dest.write_text(data)
    elif data!=dest.read_text():
        raise ValueError('changed scales')
