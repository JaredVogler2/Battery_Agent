"""Voltage and energy tests on the Kitaba full-cell comparison."""
from pair import raw, shape, Curve

LOAD = 22.93  # mg/cm² positive
FULL_Q = 184.95 * LOAD/1000
UPPER_RESERVE = 195.9 * LOAD/1000 - FULL_Q
OUTCOMES = {"Si": 104.9, "sulfide": 112.2, "FG": 132.5}


def rescale(curve, axis, shift=0., factor=1., drop=0.):
    return Curve([(0., curve.sample(shift)[0]-drop)] +
                 [((q-shift)*axis*factor, v-drop) for q, v in zip(curve.x, curve.y)
                  if q > shift])


def discharge(p, n, cutoff):
    """Independent merge and exact root on each affine piece."""
    end = min(p.total, n.total)
    knots = sorted(x for x in set(p.x+n.x) if x <= end)
    first = p.y[0] - n.y[0]
    if first <= cutoff:
        raise ValueError("Below threshold at start")
    series = [(0.,first)]
    for q in knots[1:]:
        v = p.sample(q)[0]-n.sample(q)[0]
        if v <= cutoff:
            x, old = series[-1]
            stop = x + (q-x)*(old-cutoff)/(old-v)
            series.append((stop,cutoff))
            break
        series.append((q,v))
    return Curve(series)


def compare(anode, pos, neg):
    """External first-cycle check with the observed full-cell first input."""
    curves = raw()[0]
    p = curves["NMC"]
    n = shape(anode)
    if pos == "same":
        a = rescale(p, LOAD/1000)
    elif pos == "shifted":
        a = rescale(p, LOAD/1000, UPPER_RESERVE*1000/LOAD)
    elif pos == "scaled":
        a = rescale(p, LOAD/1000, factor=184.95/195.9)
    else:
        raise ValueError("Positive transfer model")
    if neg == "same":
        b = n
    elif neg == "shifted":
        b = rescale(n, 1., 6-FULL_Q)
    elif neg == "scaled":
        b = rescale(n, 1., factor=FULL_Q/6)
    else:
        raise ValueError("Negative transfer model")
    return discharge(a,b,2.4)


def error(reference, forecast):
    """Mean signed and absolute voltage difference over shared charge."""
    end = min(reference.total, forecast.total)
    knots = sorted(x for x in set(reference.x+forecast.x) if x <= end)
    mae = 0.
    samples = [(x, forecast.sample(x)[0]-reference.sample(x)[0]) for x in knots]
    for (x, a), (y, b) in zip(samples,samples[1:]):
        if a*b >= 0:
            area = (abs(a)+abs(b))/2
        else:
            area = (a*a+b*b)/(2*(abs(a)+abs(b)))
        mae += (y-x)*area
    bias = (forecast.sample(end)[1]-reference.sample(end)[1])/end
    return bias, mae/end


def tests():
    yield ("negative positive_transfer negative_transfer predicted_return_mAh_cm2 "
           "predicted_energy_mWh_cm2 FG_Fig7a_return FG_Fig7a_energy "
           "FG_mean_error_V FG_MAE_V compare_Fig7b_return")
    ref = rescale(raw()[0]["full_FG"], LOAD/1000)
    for name, measured in OUTCOMES.items():
        for a in ("same","shifted","scaled"):
            for b in ("same","shifted","scaled"):
                c = compare(name,a,b)
                measures = ((ref.total,ref.integral[-1],*error(ref,c)) if name == "FG"
                            else ("","","",""))
                yield (name,a,b,c.total,c.integral[-1],*measures,measured*LOAD/1000)


def transfer():
    yield ("negative positive_transfer negative_transfer charge_Fig7b_mAh_g "
           "charge_Fig7d_f_mAh_g energy_Fig7d_f_Wh_kg predicted_mAh_g "
           "predicted_Wh_kg relative_error_charge_b relative_error_energy_d_f "
           "nominal_Wh_kg_if_Fig7d_f_at_22p93")
    from pair import Model

    for name, measured in OUTCOMES.items():
        d = raw()[0]["rate_"+name]
        # Conditional mass comparison. No Li pre-dose for the NMC full cell.
        t = Model(name,"NMC",initial=FULL_Q,unit_input=184.95,cutoff=2.4)
        for a in ("same","shifted","scaled"):
            for b in ("same","shifted","scaled"):
                c = compare(name,a,b)
                q, e = c.total*1000/LOAD, c.integral[-1]*1000/LOAD
                yield (name,a,b,measured,d.total,d.integral[-1],q,e,q/measured-1,
                       e/d.integral[-1]-1,d.integral[-1]*LOAD/t.mass(LOAD))
