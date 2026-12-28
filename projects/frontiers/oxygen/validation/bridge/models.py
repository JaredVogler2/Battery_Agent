"""Offline static operating-point calculations. No controller or hardware interface."""
from bisect import bisect_left
from collections import defaultdict
from functools import lru_cache
from evidence import read


@lru_cache(None)
def curves():
    out = defaultdict(lambda: defaultdict(list))
    for r in read('knots.csv'):
        out[r['model'], r['measure']][int(r['Vin'])].append(
            (float(r['current_A']), float(r['value'])))
    return dict(out)


def interp(points, x):
    """No out-of-map values, including at low currents."""
    if not points[0][0] <= x <= points[-1][0]:
        raise ValueError("out of current support")
    i = max(1, bisect_left(points, (x,)))
    a, b = points[i-1], points[i]
    return a[1]+(b[1]-a[1])*(x-a[0])/(b[0]-a[0])


def line(model, measure, v):
    """Piecewise-linear chart at fixed line voltage."""
    cc = curves()[model,measure]
    lv = sorted(cc)
    if not lv[0] <= v <= lv[-1]:
        raise ValueError("out of line support")
    if v in cc:
        return lambda j: interp(cc[v], j)
    idx = bisect_left(lv,v)
    a,b = lv[idx-1],lv[idx]
    z = (v-a)/(b-a)
    return lambda j: (1-z)*interp(cc[a],j)+z*interp(cc[b],j)


def settle(power, target, lower, upper):
    """Power increases across the declared brackets. Refuse to extend them."""
    if not power(lower) <= target <= power(upper):
        raise ValueError(f"unbracketed target: {target}")
    for _ in range(32):
        m = .5*(lower+upper)
        if power(m) < target:
            lower = m
        else:
            upper = m
    return .5*(lower+upper)


# selector name, nominal output, full-load trim, rated A, load line, p7 enabled
# no-load max W, worst specified soft-start s, nominal ripple p-p in V.
SPECS = {
    "fixed18": ("DCM24",18.,13.4,1.2631,11.5,.250,.738),
    "trim9": ("DCM15",9.,21.4,.7895,7.,.120,.555),
}


def trim(route, v):
    return 18. if route == "fixed18" else min(16.5,max(9.,49.06-v))


def rise(route,v,j):
    _, _, rated, slope, *_ = SPECS[route]
    if j < .1*rated or j > rated:
        raise ValueError("outside loaded output law")
    return trim(route,v)+slope*(1-j/rated)


def series(route, v, i, measure="eta_pct"):
    """Return (bus A, V lift, module heat W) for prescribed source current."""
    model = SPECS[route][0]
    m = line(model,measure,v)
    if measure == "eta_pct":
        p = lambda j: j*(v + rise(route,v,j)*100/m(j))
    else:
        p = lambda j: j*(v + rise(route,v,j)) + m(j)
    j = settle(p, v*i, 5., 13.)
    lift = rise(route,v,j)
    if j*lift > 320:
        raise ValueError("rated power exceeded")
    return j, lift, v*i - (v+lift)*j


def regulator(v,i,measure="eta_pct"):
    """Fully regulated i9C at exactly 48 V."""
    m = line("i9C48",measure,v)
    if measure == "eta_pct":
        p = lambda j: 48*j*100/m(j)
    else:
        p = lambda j: 48*j+m(j)
    j = settle(p, v*i, 5., 14.2 if v < 48 else 20.)
    return j, v*i - 48*j


def pass48(i,measure="eta_pct"):
    val = line("i9Cpass",measure,48)(i)
    return 48*i*(1-val/100) if measure == "eta_pct" else val


def startup(route,i):
    """Conditional intersection of fixed trim and instantaneous path exchange.

    Logic is for the alternative in which a step reaches the bus directly.
    """
    model, base, rated, slope, idle, soft, ripple = SPECS[route]
    light_load = 4.29 if route == "fixed18" else 1.89
    j, lift, _ = series(route,49.06,i)
    end_j,end_lift,_ = series(route,32.,i)
    step = 49.06 + 1.02*(base+slope) + light_load
    low = 32.-.24+.98*end_lift
    # At final Vin even an idle output cannot enhance trim by more than slope
    # on the >10% load branch. This gives a necessary lower bound.
    lower = (48-32+.24)/.98 - slope*.90
    upper = (70-49.06-light_load)/1.02 - slope
    # 1 mF, 18V step puts 18 mC on the bus. Excludes any buffer help.
    return dict(route=route,input_A=i,entry_j_A=j,entry_lift_V=lift,
        end_j_A=end_j,end_lift_V=end_lift,no_load_possible_V=step,
        necessary_fixed_trim_min_V=lower,necessary_fixed_trim_max_V=upper,
        end_low_V=low,end_ripple_stress_V=low-ripple,
        min_linear_ms=lift/j, min_cubic_ms=1.5*lift/j,
        min_halfload_cubic_ms=3*lift/j,
        startup_accounting_ms=1000*(.040+.0002+soft))
