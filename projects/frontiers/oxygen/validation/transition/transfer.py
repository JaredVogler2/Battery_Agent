"""Offline current-transfer feasibility calculation. No switching controller."""
from argparse import ArgumentParser
from itertools import product
from math import inf, exp, expm1
from replay_transition import bench, gates, TRANSFER
from evidence import save

SHARE = .00075
DWELL = .00025
LIFT = .002
LOAD_C = .001
TRANSIENT = .138


def load_current(v, amps, old, new, share, step, efficiency):
    """Kirchhoff balance with the incoming converters partly preloaded."""
    b = old*step
    delta = new*step
    standby = 1.2*(1-share)
    if efficiency is not None:
        return (v*amps*efficiency - delta*standby)/(v*efficiency+b+delta*share)
    curve=bench.line_curve(v)
    lo,hi=1.2, min(amps,12. if old else amps)
    if share>0:
        hi=min(hi,(12.-standby)/share)

    def battery(j):
        h=share*j+standby
        p=delta*h/bench.at_load(curve,max(1.2,min(12.,h)))
        if old:
            p+=b*j/bench.at_load(curve,j)
        return j+p/v

    if battery(lo)>amps or battery(hi)<amps:
        raise ValueError("unmapped share state")
    for _ in range(35):
        mid=(lo+hi)/2
        if battery(mid)>amps:
            hi=mid
        else:
            lo=mid
    return (lo+hi)/2


def event(v, amps, old, new, step=5., efficiency=None, drop=0., cap=LOAD_C, samples=1200):
    """Smooth share, old path opens at zero current, then smooth voltage lift."""
    delta=new*step
    u0=v+old*step-drop
    j1=load_current(v, amps, old, new, 1., step, efficiency)
    j0=load_current(v, amps, old, new, 0., step, efficiency)
    cap_limit=2*LIFT*j1/(3*delta)
    energy_in=amps*v*(SHARE+DWELL+LIFT)
    cap_J=.5*cap*((u0+delta)**2-u0**2)
    load_J=heat_J=reg_J=ready_J=drop_J=0.
    peak=0.
    for phase,duration in enumerate((SHARE,DWELL,LIFT)):
        dt=duration/samples
        for k in range(samples):
            x=(k+.5)/samples
            r=x*x*(3-2*x)
            share=r if phase==0 else 1.
            lift=delta*r if phase==2 else 0.
            ic=cap*delta*6*x*(1-x)/LIFT if phase==2 else 0.
            j=load_current(v, amps, old, new, share, step, efficiency) if phase==0 else j1
            pass_w=(delta-lift)*share*j
            load_J+=dt*(u0+lift)*(j-ic)
            heat_J+=dt*pass_w
            drop_J+=dt*drop*j
            ready_J+=dt*delta*1.2*(1-share)
            # Remaining input power converted into heat in the modules.
            reg_J+=dt*(v*(amps-j)-old*step*j-delta*(share*j+1.2*(1-share)))
            peak=max(peak,pass_w)
    residual=energy_in-load_J-cap_J-heat_J-drop_J-ready_J-reg_J
    return dict(initial_V=u0,final_V=u0+delta,min_load_A=min(j1-1.5*cap*delta/LIFT,j0),
                max_module_A=max(j0 if old else 0,j1), max_module_W=max(j0 if old else 0,j1)*step,
                final_A=j1, cap_limit_mF=1000*cap_limit,
                pass_peak_W=peak, pass_J=heat_J, cap_gain_J=cap_J,
                delivered_J=load_J, converter_J=reg_J, preload_J=ready_J, path_J=drop_J,
                input_J=energy_in, residual_uJ=residual*1e6)


def reverse_current(delta, delay, henries=100e-9):
    """Adversarial stuck path from rest. Zero resistance and stiff voltage."""
    if not (0<=delay<=LIFT and henries>0):
        raise ValueError("delay outside ramp")
    return delta/henries*delay**3/LIFT**2*(1-.5*delay/LIFT)


def tolerance(delta, henries, limit=.1):
    lo,hi=0.,LIFT
    if reverse_current(delta,hi,henries)<limit:
        return inf
    for _ in range(48):
        mid=(lo+hi)/2
        if reverse_current(delta,mid,henries)>limit:
            hi=mid
        else:
            lo=mid
    return lo


def lag_curve(v,amps,old,new,n=400):
    """Nominal input-current demand as the linear regulator takes the load."""
    return [amps-load_current(v,amps,old,new,x*x*(3-2*x),5.,None)
            for x in (k/n for k in range(n+1))]


def lag_error(curve,tau,share=SHARE):
    """First-order following of a linearly interpolated target. Exact per knot."""
    dt=share/(len(curve)-1)
    decay=exp(-dt/tau)
    factor=-expm1(-dt/tau)*tau/dt
    error=peak=0.
    for a,b in zip(curve,curve[1:]):
        error=error*decay+(b-a)*factor
        peak=max(peak,error)
    return peak


def allowable_tau(curve,share=SHARE,limit=.1):
    if curve[-1]-curve[0]<=limit:
        return inf
    lo,hi=0.,share*1e3
    for _ in range(45):
        mid=(lo+hi)/2
        if lag_error(curve, mid, share)>limit:
            hi=mid
        else:
            lo=mid
    return lo


def outputs():
    if abs(SHARE+DWELL+LIFT-TRANSFER)>1e-12:
        raise ValueError("timing mismatch")
    for amps in (11.7,13.497):
        levels=gates(amps)
        old=0
        for vin in dict.fromkeys(levels):
            added=levels.count(vin)
            base=event(vin,amps,old,added)
            # Sweeps of deliberately simultaneous extreme step levels.
            states=[event(vin+e,amps,old,added,b,eff,d,samples=100)
                    for e,b,eff,d in product((.08,-.32),(4.84-TRANSIENT,5.16+TRANSIENT),
                                             (.77,.91),(0.,.24))]
            curve=lag_curve(vin,amps,old,added)
            yield dict(source_A=amps,old=old,added=added,trigger_V=vin,**base,
                       vertex_floor_V=min(r["initial_V"] for r in states),
                       vertex_ceiling_V=max(r["final_V"] for r in states),
                       vertex_module_W=max(r["max_module_W"] for r in states),
                       vertex_cap_mF=min(r["cap_limit_mF"] for r in states),
                       vertex_min_load_A=min(r["min_load_A"] for r in states),
                       vertex_pass_W=max(r["pass_peak_W"] for r in states),
                       reverse_limit_us=1e6*tolerance(5.*added,100e-9),
                       branch_step_A=curve[-1]-curve[0],
                       lag100_peak_A=lag_error(curve,100e-6),
                       lag100_store_mJ=.1*vin*(curve[-1]-curve[0]),
                       allowable_lag_us=1e6*allowable_tau(curve),
                       long_share_lag_us=1e6*allowable_tau(curve,.00775))
            old+=added


if __name__=="__main__":
    p=ArgumentParser(description=__doc__)
    p.add_argument("--write",action="store_true")
    save("transfer.csv",outputs(),p.parse_args().write)
    print("Transfer study verified.")
