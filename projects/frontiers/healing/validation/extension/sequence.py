"""Difference of net input across three cycles. Restricted counterfactual only."""
from common import records
from inventory import WANG_CAM, plotted, CS, ALPHA, fraction_limit


def measures(x):
    # Midpoint and outer bounds. The direct charge axis is also retained.
    origin = float(x["x0"])
    span = float(x["x250"])-origin
    c, d = (float(x[k])-origin for k in ("x_charge", "x_discharge"))
    e = float(x["CE_percent"])/100
    # Verify at least one common-scale realization of the printed efficiency.
    if abs(c*e-d) > 3+3*e:
        raise ValueError("CE and activation profile do not agree")
    for direction in (0, -1, 1):
        scale = 250 / (span-2*direction)
        q, ret = (c+direction*4)*scale, (d+direction*4)*scale
        if not direction:
            implied = ret/e
            if abs(implied-c*scale)>3*scale:
                raise ValueError("center incompatible with plot")
            within = ret
        else:
            # Use common axis corners. To compute a positive net extreme
            # use the same charge extreme and the opposite CE extreme.
            choose = min if direction > 0 else max
            implied = choose(q, ret/(e-direction*.00005))
            within = choose(ret, q*(e+direction*.00005))
            if not (abs(implied/scale-c-direction) <= 3+1e-9 and
                    abs(implied*(e-direction*.00005)/scale-d-direction) <= 3+1e-9):
                raise ValueError("need constrained corner")
        # Return extrema are separately attainable and need not coincide
        # with the net-input extrema. The first two columns ignore CE.
        yield (q, ret, implied, implied*(1-e+direction*.00005), within)


def centers():
    return {(x["anode"], int(x["cycle"])): tuple(measures(x))
            for x in records("activation_readings")}


def path(method="CE", direction=0):
    """Leg and cumulative intervals. Sum *paired* charge minus return per cycle."""
    data = centers()
    diff = 0.
    idx, jdx = (0, 0) if not direction else ((1, 2) if direction < 0 else (2, 1))
    for cycle in (1, 2, 3):
        # Quantities in mAh/g of NCM83
        a = data["Si", cycle]
        b = data["treated", cycle]
        charge = 2 if method == "CE" else 0
        x = a[idx][charge]-b[jdx][charge]
        ret = 4 if method == "CE" else 1
        y = b[idx][ret]-a[jdx][ret]
        net = a[idx][3]-b[jdx][3] if method == "CE" else x+y
        yield 2*cycle-1, x, diff+x
        diff += net
        yield 2*cycle, y, diff


def trajectory():
    yield ("method", "bound", "cycle", "phase", "signed_step_mAh_gCAM",
           "D_mAh_gCAM", "D_mAh_cm2", "D_mAh_gSi_if_085", "D_mAh_gSi_if_0773")
    for method in ("CE", "direct"):
        for bound in (0, -1, 1):
            for t, step, d in path(method, bound):
                q = d * WANG_CAM / 1000
                yield (method, bound, (t+1)//2, "charge" if t%2 else "discharge",
                       step, d, q, 1000*q/.85, 1100*q/.85)


def discrepancy(series, stock, no_refill=False):
    """L∞ distance in cumulative mAh to [0, stock] or to nondecreasing such paths."""
    if stock < 0 or not series:
        raise ValueError("invalid trajectory")
    error, peak = 0., 0.
    for d in series:
        error = max(error, -d, d-stock)
        if no_refill:
            error = max(error, (peak-d)/2)
        peak = max(peak, d)
    return error


def checks():
    yield ("basis", "mgSi_cm2", "stock_mAh_cm2", "max_D", "D3_low", "D3_high",
           "min_total_refill", "min_endpoint_error", "min_no_refill_error",
           "min_no_refill_error_under_plot_stress")
    for m in (.85, .85/1.1):
        for basis, available in [("half_text", .57/1.5), ("half_plot", plotted()/1.5),
                                 ("5nm_crystal", CS*fraction_limit(1., 5., ALPHA)),
                                 ("5nm_no_expansion", CS*fraction_limit(1., 5., 1.))]:
            scale = WANG_CAM/1000
            ds, lo, hi = [[scale*d for t, step, d in path("CE", z)]
                          for z in (0, -1, 1)]
            stock = m*available
            refill = sum(max(0., -step)*scale for t, step, d in path("CE", 1))
            # Lower bound on distance with uncertain readings. At any downward
            # step we can also use its marginal upper, which removes earlier terms.
            bad = max([0., max(lo)-stock, -min(hi)] +
                      [-step*scale/2 for t, step, d in path("CE", 1)] +
                      [(max(lo[:k+1])-x)/2 for k, x in enumerate(hi)])
            yield (basis, m, stock, max(ds), lo[-1], hi[-1], refill,
                   discrepancy(ds, stock), discrepancy(ds, stock, True), bad)


def scenarios():
    # Inward room on the initial charge to treated Si, independent witness
    # for outward stock. No deduction for early irreversible losses.
    for label, sign in (("central", 0), ("outer", 1)):
        peak = max(d for _, _, d in path("CE", sign))
        data = centers()["treated", 1][0 if not sign else 2]
        q = data[2]
        yield label, q * WANG_CAM/1000, peak * WANG_CAM/1000
