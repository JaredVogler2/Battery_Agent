"""Reconstruct output ceilings and compare reported converter operating maps to battery traces."""
import argparse
import csv
import io
import math
import sys
from itertools import pairwise
from pathlib import Path

from boards import interpolate, load

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'extension'))
import source
from voltage_profile import GAUSS3, segments, reduce_profile

RESERVE_FACTOR = .98


def integrate_power(points, current, cap, bus=3., eta=1.):
    """Available Wh after a hard power cap, excess, and ideal upstream queue (output Wh)."""
    if not (current > 0 and cap > 0 and 0 < eta <= 1):
        raise ValueError("bad current, capacity or efficiency")
    out = peak = pending = excess = active = 0.
    for dq, a, b in segments(points, (bus, cap/(16*current*eta))):
        v = (a+b)/2
        if v >= bus:
            continue
        dt = dq/current
        power = 16*current*eta*v
        active += dt
        out += min(cap, power)*dt
        excess += max(0., power-cap)*dt
        pending = max(0., pending + (power-cap)*dt)
        peak = max(peak, pending)
    return out, excess, peak, pending, active


def required_rating(points, current, target, tail, bus):
    """Minimum W allowing a given energy fraction with zero conversion loss and no buffer."""
    if not 0 < target <= 1 or tail <= 0:
        raise ValueError("bad target")
    # Integrate positive pieces exactly, including a segment straddling the trial rating.
    spans = [(dq/current, 16*current*min(a, b), 16*current*max(a, b))
             for dq, a, b in segments(points, (bus,)) if (a+b)/2 < bus]
    lo, hi = 0., 16*current*bus
    for _ in range(45):
        c = (hi+lo)/2
        out = math.fsum(t*(c if c <= a else (a+b)/2 if c >= b
                         else c-(c-a)**2/(2*(b-a))) for t, a, b in spans)
        if out < target*tail:
            lo = c
        else:
            hi = c
    return hi


def reference(points, current, bus=3.):
    """16 matched cells. Retain the earlier instrument stress model and direct benchmarks."""
    s = reduce_profile(points, bus)
    h, t = 16*s['high'], 16*s['tail']
    active, hours = s['tail_capacity']/current, points[-1][0]/current
    crossings = sum((a < bus) != (b < bus) for (_, a), (_, b) in pairwise(points))
    extras = .5*hours + .8*active + .002*current*current*hours + .05*crossings/3600
    loss = 16*.15*s['stage_in']
    budget = loss + extras/RESERVE_FACTOR
    direct = 0.
    for dq, x, y in segments(points, (bus,)):
        if (x+y)/2 < bus:
            break
        direct += 8*dq*(x+y)
    return dict(source_A=current, floor_V=16*bus, high_Wh=h, tail_Wh=t,
                hours=hours, active_h=active, crossings=crossings,
                direct_prefix_Wh=RESERVE_FACTOR*direct, direct_resuming_Wh=RESERVE_FACTOR*h,
                series_loss_Wh=loss, extra_series_Wh=extras,
                series_out_Wh=RESERVE_FACTOR*(h+t-budget),
                parity_eff_pct=100*(1-budget/t), parity_loss_W=budget/active)


def clipping(key, pts, amps, dc, bus, rating, offset=0.):
    pts = [(q, v+offset) for q,v in pts]
    ref = reference(pts, amps, bus)
    t = ref['tail_Wh']
    out, excess, _, _, active = integrate_power(pts, amps, rating, bus)
    _, _, peak, end, _ = integrate_power(pts, amps, rating, bus, .95)
    c95 = required_rating(pts, amps, .95, t, bus)
    c98 = required_rating(pts, amps, .98, t, bus)
    # Condition on the specified full-load loss reference only, no partial-load prediction.
    l10 = math.fsum(dq/amps*interpolate(dc.loss, 8*(x+y))
                    for dq, x, y in segments(pts, (bus, *(x/16 for x, _ in dc.loss)))
                    if (x+y)/2 < bus) / active
    return dict(**key, source_A=amps, floor_V=16*bus, rating_W=rating, cell_bias_mV=offset*1000, hours=active,
                tail_Wh=t, cap_out_Wh=out, lost_min_Wh=excess, ceiling_pct=100*out/t,
                storage_ceiling_pct=100*min(1., active*rating/t),
                ideal_min_W95=c95, ideal_min_W98=c98,
                max_A95_fixed_shape=amps*rating/c95, max_A98_fixed_shape=amps*rating/c98,
                ideal_peak_buffer95_Wh=peak, end_buffer95_Wh=end, extra_s95=3600*end/rating,
                full_load_ref_loss_W=l10, aggregate_loss_limit_W=ref['parity_loss_W'],
                parity_loss_over_full_load=ref['parity_loss_W']/l10)


def lm_limits(board, amps, bias, shape, output):
    """Find VIN range with output current in 0.4 to 11.8 A on the plot."""
    def margin(v, j):
        return v*amps*(board.node(v, j)+bias+(interpolate(board.delta, v) if shape else 0.))-output*j/5
    def cut(j):
        lo, hi = 8., 12.
        if margin(lo, j) >= 0:
            return lo
        if margin(hi, j) < 0:
            return hi
        for _ in range(50):
            mid = (lo+hi)/2
            if margin(mid, j) >= 0:
                hi = mid
            else:
                lo = mid
        return hi
    return cut(2), cut(59)


def scaled(key, pts, amps, board, label='base', bias=0., shape=False,
           output=12., bus=3., nodes=GAUSS3):
    ref = reference(pts, amps, bus)
    t, h = ref['tail_Wh'], ref['high_Wh']
    lo, hi = lm_limits(board, amps, bias, shape, output)
    cuts = [bus, lo/4, hi/4]
    if shape:
        cuts.extend(v/4 for v, _ in board.delta)
    known = converted = 0.
    low, high, peak_loss = math.inf, 0., 0.
    for dq, a, b in segments(pts, cuts):
        m = (a+b)/2
        if m >= bus or not lo <= 4*m <= hi:
            continue
        known += dq*16*m
        for x, weight in nodes:
            v = 4*(m+x*(b-a)/2)
            io, eta = board.solve(v, amps, bias, shape, output)
            low, high = min(low, io), max(high, io)
            peak_loss = max(peak_loss, v*amps*(1-eta))
            converted += 4*dq*weight*v*eta
    if known <= 0:
        raise ValueError("no covered region")
    unknown = max(0., t-known)
    floor_out = RESERVE_FACTOR*(h+converted)
    top_out = floor_out+RESERVE_FACTOR*unknown
    return dict(**key, scenario=label, source_A=amps, module_Vout=output, module_floor_V=4*bus,
                min_supported_Vin=lo, max_supported_Vin=hi, module_min_Aout=low,
                module_max_Aout=high, module_peak_loss_W=peak_loss,
                tail_Wh=t, unmapped_Wh=unknown, covered_eff_pct=100*converted/known,
                tail_eff_lo_pct=100*converted/t, tail_eff_hi_pct=100*(converted+unknown)/t,
                conventional_min_Wh=floor_out, conventional_max_Wh=top_out,
                series_minus_conv_min_Wh=ref['series_out_Wh']-top_out,
                series_minus_conv_max_Wh=ref['series_out_Wh']-floor_out,
                parity_loss_W=ref['parity_loss_W'], parity_eff_pct=ref['parity_eff_pct'])


def large(key, pts, amps, pmp):
    """The negative-to-positive reference needs a relaxed bus and separately isolated bypass."""
    bus = 47/16
    ref = reference(pts, amps, bus)
    t, h = ref['tail_Wh'], ref['high_Wh']
    known = out = alt = low = high = 0.
    # At fixed input current all loss surfaces are affine in input V on this interval.
    def delivered(v,field):
        return v-pmp.sample(v, amps, field)/amps
    for dq, a, b in segments(pts, (bus, 36/16)):
        v = 8*(a+b)
        if 36 <= v < 47:
            known += v*dq
            out += dq*delivered(v,"loss")
            low += dq*delivered(v,"high")
            high += dq*delivered(v,"low")
            for x, weight in GAUSS3:
                node = v + 8*x*(b-a)
                alt += dq*weight*node*pmp.sample(node, amps,"eta")
    unknown = t-known
    vs = [pmp.sample(v, amps, "voltage") for v in (36, 47)]
    return dict(**key, source_A=amps, relaxed_floor_V=47, tail_Wh=t, mapped_Wh=known,
                below36_Wh=unknown, min_out_V=min(vs), max_out_V=max(vs),
                loss_interp_pct=100*out/known, eta_interp_pct=100*alt/known,
                no_overshoot_min_pct=100*low/known, no_overshoot_max_pct=100*high/known,
                mapped_out_Wh=out, optimistic_out_Wh=out+unknown,
                direct_resuming_Wh=ref['direct_resuming_Wh'],
                stop36_out_Wh=RESERVE_FACTOR*(h+out),
                ideal_extension_out_Wh=RESERVE_FACTOR*(h+out+unknown))


def mean_bound(mean, m, floor=3., top=4.3):
    """Worst retained fraction using a support maximum and cumulative E/Q."""
    if not 0 < m <= 1 or not 0 < mean <= top or not 0 < floor < top:
        raise ValueError("invalid bound")
    return m+(1-m)*max(0., top*(mean-floor)/((top-floor)*mean))


def certificate(ratio, rating, amps, mass, scale, minimum=.90):
    """Sufficient cumulative E/Q under the stated operating guarantee. No mean inferred."""
    m = min(minimum, rating/(48*amps))
    net = RESERVE_FACTOR*ratio*(1-scale)/(1+scale)/(1+mass)
    target = 1.05/net
    if target <= m:
        status, threshold = 'energy_only', ''
    elif target > 1:
        status, threshold = 'insufficient_even_ideal_path', ''
    else:
        status = 'need_mean'
        threshold = 4.3*3/(4.3-1.3*(target-m)/(1-m))
    return dict(deep_over_shallow=ratio, rating_W=rating, source_A=amps, minimum_unclipped=minimum,
                mass_penalty_pct=100*mass, adverse_scale_pct=100*scale,
                route_floor=m, energy_only_gain_pct=100*(net*m-1),
                required_retention=target, status=status, needed_mean_V=threshold)


def paired(key, deep, shallow, amps, rating=480.):
    """Only matched sampled cycles. Absolute Wh. No normalization via positive mass."""
    e = 16*source.terminal(deep)
    shallow_e = 16*source.terminal(shallow)
    h = 16*reduce_profile(deep)['high']
    ceiling = RESERVE_FACTOR*(h + integrate_power(deep,amps,rating)[0])
    hypothetical = RESERVE_FACTOR*(h + integrate_power(deep,amps,rating,eta=.90)[0])
    mean = e/(16*deep[-1][0])
    m = min(.90, rating/(48*amps))
    bound = mean_bound(mean,m)
    return dict(**key, mean_V=mean, terminal_Wh=e, ideal_shallow_Wh=shallow_e, high_Wh=h,
                capped_ceiling_Wh=ceiling, max_gain_pct=100*(ceiling/shallow_e-1),
                max_mass_penalty_pct_at_5=100*(ceiling/(1.05*shallow_e)-1),
                required_tail_pct_at_5=100*(1.05*shallow_e/RESERVE_FACTOR-h)/(e-h),
                conditional_90_Wh=hypothetical, conditional_mean_bound_Wh=RESERVE_FACTOR*e*bound)


def checks(lm, pmp, dc):
    implicit = [loss*e/(1-e) for _, e, loss in lm.check]
    pp = [100*d for _, d in lm.delta]
    yield dict(report="SNVU547", quantity="peak_current_grid_error_A", value=lm.x_error)
    for lab, val in [('Vin_sweep_inferred_min_W', min(implicit)), ('Vin_sweep_inferred_max_W', max(implicit)),
                     ('sweep_minus_chord_min_pp', min(pp)), ('sweep_minus_chord_max_pp',max(pp))]:
        yield dict(report="SNVU547", quantity=lab, value=val)
    for nominal, rows in pmp.rows.items():
        for label, val in [('no_load_input_W', rows[0][4]), ('no_load_loss_column_W',rows[0][6]),
                           ('loaded_loss_error_max_W',max(abs(r[4]-r[5]-r[6]) for r in rows[1:]))]:
            yield dict(report="TIDT133", quantity=f"{nominal}V_{label}", value=val)
    for current in (.7,11.7):
        error = pmp.sample(48,current,omit48=True)-pmp.sample(48,current)
        yield dict(report="TIDT133",quantity=f"{current}A_held_out_loss_error_W",value=error)
    diffs = [480*(1/e-1)-interpolate(dc.loss, v) for v, e in dc.eta if 32 <= v <= 48]
    for lab, val in [('nominal_match_at_11p7A_V',dc.balance(11.7)[0]),
                     ('max_loss_discrepancy_W',max(map(abs,diffs))),
                     ('eta_at_nominal_48Vin_pct',100*interpolate(dc.eta,48))]:
        yield dict(report="UG1355", quantity=lab, value=val)


def results(batteries, directory, fetch=False):
    source.sources(batteries,fetch)
    lm, pmp, dc = load(directory,fetch)
    tables = dict(audit=list(checks(lm,pmp,dc)), reference=[], rating=[], scaled=[], inverting=[])
    tables.update(paired=[], cumulative=[])
    curves = [(study,cycle,mode,d) for study,cycle,mode,unit,_,d,_ in source.profiles(batteries)
              if unit == 'Wh']
    shallow = {cycle:d for _,cycle,mode,d in curves if mode == '4330'}
    for study, cycle, mode, d in curves:
        if mode == '4330':
            continue
        key = dict(study=study, cycle=cycle, protocol=mode)
        amps = 11.7 if study == 'Song40' else .7
        tables['reference'].append(dict(**key,**reference(d, amps)))
        for bus, rating in [(3.,480.), (3.,489.6),(3.,470.4),(47/16,480.)]:
            tables['rating'].append(clipping(key,d,amps,dc,bus,rating))
        if study == 'Song40':
            tables['paired'].append(paired(key,d,shallow[cycle],amps))
            tables['rating'].append(clipping(key,d,.33*40.9,dc,3.,480.))
            for bias in (-.005, .005):
                tables['rating'].append(clipping(key,d,amps,dc,3.,480.,bias))
        for label, options in [('base',{}),('minus1pp',dict(bias=-.01)),('plus1pp',dict(bias=.01)),
                               ('floor2pct',dict(output=11.76,bus=2.94))]:
            tables['scaled'].append(scaled(key,d,amps,lm,label,**options))
        if study == 'Song40':
            tables['scaled'].append(scaled(key,d,amps,lm,'sweep_shape',shape=True))
            tables['scaled'].append(scaled(key,d,.33*40.9,lm,'alternate_A'))
        tables['inverting'].append(large(key,d,amps,pmp))
    base = next(row for row in source.throughput(batteries)
                if row['protocol']=='4320' and row['cycles']==400)
    ratio = base['positive_kWh_per_kg']/base['shallow_kWh_per_kg']
    for mass in (0.,.02,.05,.10):
        for error in (0.,.03):
            for cap, amps in ((480.,11.7),(470.4,11.7),(480.,13.497)):
                tables['cumulative'].append(certificate(ratio,cap,amps,mass,error))
    return tables


def serialize(rows):
    buf = io.StringIO()
    writer = csv.DictWriter(buf,fieldnames=rows[0].keys(),lineterminator='\n')
    writer.writeheader()
    for r in rows:
        writer.writerow({k:f'{v:.6f}' if isinstance(v,float) else v for k,v in r.items()})
    return buf.getvalue()


def verify(tables,write=False):
    for name, rows in tables.items():
        path = HERE/(name+'.csv')
        data = serialize(rows)
        if write:
            path.write_text(data)
        elif path.read_text() != data:
            raise ValueError(f"reproduction failed for {name}")
        print(f"{name}: {len(rows)} rows")


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('battery_cache',type=Path)
    parser.add_argument('board_cache',type=Path)
    parser.add_argument('--fetch',action='store_true')
    parser.add_argument('--write',action='store_true')
    args = parser.parse_args()
    verify(results(args.battery_cache,args.board_cache,args.fetch),args.write)
