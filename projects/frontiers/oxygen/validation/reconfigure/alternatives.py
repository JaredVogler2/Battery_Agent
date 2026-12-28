"""Two contact assumptions to test the circuit-level loss/weight trade."""
from routing import COPPER, LIGHT, WEIGHTS, STATES, fit, balanced, RESERVE, I, DEVICE_G
from math import sqrt


def alternatives(cases):
    yield ("mode","N","cycle","Tj_C","contact_loss_pct","reference_g",
           "packages","contacts","weight_units","max_settled_drop_V",
           "energy_loss_Wh","overhead_Wh","vs98_best_Wh","vs99_best_Wh",
           "device_copper_g","room_at98_g","room_at99_g","max_extra_bus_uohm_99",
           "max_extra_W_98","max_extra_W_99","max_package_g_at98_with_0p5g_control_per_cell",
           "meter_limit_vs98_ppm","meter_limit_vs99_ppm")
    for k,n,x,e,t,peer in cases:
        for temp,r in ((25,1.5),(60,1.8),(100,2.2),(125,2.5)):
            # One-way is an on-state relaxation. No safety isolation claim.
            for mode,weights,poles,wiring in (("light",LIGHT,2,1.),("oneway",WEIGHTS,1,.7)):
                costs,w = balanced(n,weights)
                _,weighted = fit(n,x,weights)
                cnt = sum(w)*poles
                extra = (sum(x)/I*.50+.030)*n/120.
                loss = RESERVE*I*weighted*(poles*r+wiring)*.001
                V = max(costs)*(poles*r+wiring)*I*.001
                ref = n*345/120
                shared = n*750
                g = DEVICE_G*cnt+sum(w)*COPPER*.05**2/(wiring*.001)
                def gain(eta):
                    return n*RESERVE*peer*(1-eta)-extra-loss
                def room(eta):
                    return ref-g+gain(eta)*(ref+shared)/(n*RESERVE*(e-peer*(1-eta)))
                bus = RESERVE*I*sum(dq*(n/s)**2 for s,dq in zip(STATES[n],x))
                yield (mode,n,k,temp,100*loss/(n*e*RESERVE),ref,cnt,len(w),sum(w),V,loss,
                       extra,gain(.98),gain(.99),g,room(.98),room(.99),1e6*gain(.99)/bus,
                       gain(.98)*I/sum(x),gain(.99)*I/sum(x),DEVICE_G+(room(.98)-.5*n)/cnt,
                       1e6*gain(.98)/(2*(n*RESERVE*e-loss-extra)-gain(.98)),
                       1e6*gain(.99)/(2*(n*RESERVE*e-loss-extra)-gain(.99)))


def isolation(cases):
    """Optimistic differential bidirectional bus switch after rail taps.

    Minimize mass given a strictly positive energy gain over 99%. Bus bank
    is a relaxation of identical series-opposed pairs and an equivalent
    copper conductor. It cannot cure internal diode paths or commutation.
    """
    yield ("cycle","N","Tj_C","gain_no_isolation_Wh","resistance_limit_uohm",
           "min_added_bus_g","room_remaining_g")
    for k,n,x,e,t,peer in cases:
        if k!=5:
            continue
        bus = RESERVE*I*sum(dq*(n/s)**2 for s,dq in zip(STATES[n],x))
        ref = n*345/120.
        for a in list(alternatives([(k,n,x,e,t,peer)]))[1:]:
            if a[0]!="oneway":
                continue
            r = {25:1.5,60:1.8,100:2.2,125:2.5}[a[3]]
            maxR = a[17]*1e-6
            # a[17] equals 1e6 times gain / bus cost per ohm.
            if abs(a[13]-maxR*bus)>1e-6:
                raise ValueError("Unexpected gain")
            gmin = (sqrt(4*r*.001*DEVICE_G)+sqrt(COPPER)*.05)**2/maxR
            yield k,n,a[3],a[13],a[17],gmin,ref-a[14]-gmin
