"""Rebuild the F16 reference study from locally bundled window summaries."""
import csv
import io
from itertools import combinations, product
import json
from pathlib import Path
from statistics import mean

from separation import hull
from reference import (box, common_meter, decay_bound, estimate, hidden_stock,
                       minimax, range_of, tail_ratio, tails, two_modes)

HERE = Path(__file__).resolve().parent
SOFT = json.loads((HERE/'sazhin.json').read_text())
MCCOY = json.loads((HERE/'mccoy.json').read_text())
HARD = json.loads((HERE/'sturm.json').read_text())
V = 4.19
REFERENCE = '990'
CONDITIONS = ('555', '990', '3227', 'open')
LABEL = {k: 0.0 if k == 'open' else 1000/int(k) for k in CONDITIONS}
THRESHOLD = LABEL['3227']/2
TESTS = tuple(k for k in CONDITIONS if k != REFERENCE)
VOLTAGE = SOFT['fig5_mV']
CURRENT = SOFT['fig6_mA']
SHIFTS = SOFT['time_shifts_s']


def at(k, t, chart=CURRENT):
    return chart[k]['median'][str(t)]


def pair(k, t=600, chart=CURRENT):
    return at(k, t//2, chart), at(k, t, chart)


def coefficient(ref=REFERENCE, t=600):
    return tail_ratio(pair(ref, t), LABEL[ref], V)


def goals(k, g):
    return dict(run=k, nominal_mS=LABEL[k], estimate_mS=g, error_mS=g-LABEL[k],
                positive=int(g >= THRESHOLD), matches=int((g >= THRESHOLD) == (k != 'open')))


def current_rows():
    for t in (300, 600, 1200, 1800, 3600, 4200):
        for k in TESTS:
            direct = at(k, t)/V
            signed = direct - at(REFERENCE, t)/V + LABEL[REFERENCE]
            for method, val in [('direct', direct), ('add', signed)]:
                for clip in (False, True):
                    yield dict(end_s=t, method=method + ('_clip' if clip else ''),
                               **goals(k, max(0., val) if clip else val))
    for k in TESTS:
        yield dict(end_s=600, method='shape', **goals(k, estimate(pair(k), coefficient(), V)))
        g = LABEL[REFERENCE] + (4*(at(k, 600)-at(REFERENCE, 600))-(at(k, 240)-at(REFERENCE, 240)))/(3*V)
        yield dict(end_s=600, method='third', **goals(k, g))
        yield dict(end_s=600, method='half', **goals(k, estimate(pair(k), .5, V)))
        y = decay_bound(*(at(k, t) for t in (300, 450, 600)))
        yield dict(end_s=600, method='single_exp', **goals(k, y/V))


def swaps():
    for t in (480, 600, 900, 1200, 1800, 2400, 3600):
        optimum, fitted = minimax([(*pair(k, t), LABEL[k], V) for k in CONDITIONS])
        variants = [(k, coefficient(k, t)) for k in CONDITIONS]
        for ref, h in variants + [('half', .5), ('oracle', fitted)]:
            errors = [estimate(pair(k, t), h, V)-LABEL[k] for k in CONDITIONS]
            active = [e for e, k in zip(errors, CONDITIONS) if k != ref]
            if ref == 'oracle' and abs(optimum-max(map(abs, active))) > 1e-9:
                raise ValueError('minimax mismatch')
            yield dict(start_read_s=t//2, end_read_s=t, reference=ref, h=h,
                       mae_ex_ref_mS=mean(map(abs, active)), worst_mS=max(map(abs, active)),
                       **{'err_'+k+'_mS': e for k, e in zip(CONDITIONS, errors)})


def transfer():
    """Scaled shape residuals outside the two defining times. Positive = above model."""
    x, y = pair(REFERENCE)
    for k in TESTS:
        a, b = pair(k)
        mu = (b-a)/(y-x)
        for t in sorted(map(int, CURRENT[k]['median'])):
            pred = a + mu*(at(REFERENCE, t)-x)
            yield dict(run=k, mu=mu, end_s=t, measured_mA=at(k, t), predicted_mA=pred,
                       residual_mS=(at(k, t)-pred)/V)


def dual():
    """Two-known-history contrast. Test only the other two labels."""
    for r, s in combinations(CONDITIONS, 2):
        def residual(k, t):
            return at(k, t)-V*LABEL[k]

        x, y = (residual(r, t)-residual(s, t) for t in (240, 600))
        h = y/(x-y)

        def project(k):
            return estimate((at(k, 240), at(k, 600)), h, V)

        for k in CONDITIONS:
            if k not in (r, s):
                yield dict(first=r, second=s, denominator_mA=x-y, h=h,
                           **goals(k, LABEL[r]+project(k)-project(r)))


def aged():
    a, b = pair('blue', 600, SOFT['fig3_mA'])
    third = V*LABEL[REFERENCE] + (4*(b-at(REFERENCE, 600))-(at('blue', 240, SOFT['fig3_mA'])-at(REFERENCE, 240)))/3
    for method, v in [('direct', b), ('third', third), ('add', b-at(REFERENCE, 600)+V*LABEL[REFERENCE]),
                      ('half', b+.5*(b-a)), ('shape', b+coefficient()*(b-a)),
                      ('late4200', at('blue', 4200, SOFT['fig3_mA'])),
                      ('eq2_paper', .448), ('eq3_paper', .456)]:
        yield dict(method=method, estimate_uA=1000*v, relative_to_432_uA=1000*v-432)


def options(k, seconds, first=300):
    x = CURRENT[k]
    return [(x['shift_'+str(first)][i], x['shift_600'][i]) for i, d in enumerate(SHIFTS) if abs(d) <= seconds]


def robust(seconds, error, method='shape', vr=.0001, rr=.01):
    """Per-run median errors, shared time shift within a trace, independent across traces."""
    v = (V-vr, V+vr)
    g = (LABEL[REFERENCE]/(1+rr), LABEL[REFERENCE]/(1-rr))
    if method in ('add', 'third'):
        h = (0.,) if method == 'add' else (1/3,)
        def projected(k):
            return box(options(k, seconds, 240), error, v, h)
        a, b = projected(REFERENCE)
        return {k: (lo-b+g[0], hi-a+g[1]) for k in TESTS for lo, hi in [projected(k)]}
    if method != 'shape':
        raise ValueError('unknown estimator')
    h = tails(options(REFERENCE, seconds), error, v, g)
    return {k: box(options(k, seconds), error, v, h) for k in TESTS}


def decision(k, lo, hi):
    return 'pass' if (hi < THRESHOLD if k == 'open' else lo >= THRESHOLD) else 'unresolved'


def error_limit(seconds, method='shape'):
    low, high = 0., 1.
    for _ in range(38):
        m = (low+high)/2
        if all(decision(k, *r) == 'pass' for k, r in robust(seconds, m, method).items()):
            low = m
        else:
            high = m
    return low


def stress():
    for seconds, method in product((0, 1, 3, 5, 10), ('shape', 'third', 'add')):
        cap = error_limit(seconds, method)
        for err in (0, .02, .05, .1, 1.491*15/92.77):
            for k, (lo, hi) in robust(seconds, err, method).items():
                yield dict(method=method, shift_s=seconds, error_mA=err, run=k, low_mS=lo, high_mS=hi,
                           decision=decision(k, lo, hi), all_limit_mA=cap)
    # This row isolates a *common* meter, with exact V and reference R.
    for k in TESTS:
        lo, hi = range_of(common_meter(pair(k), pair(REFERENCE), LABEL[REFERENCE], V, g, offset)
                          for g, offset in product((.9995, 1.0005), (-.1, .1)))
        yield dict(method='shape', shift_s=0, error_mA='common_0.1', run=k, low_mS=lo, high_mS=hi,
                   decision=decision(k, lo, hi), all_limit_mA='')


def burden():
    """Optimistic offset, gain and burden arithmetic at the nominal median reads."""
    for method, first in [('shape', 300), ('third', 240), ('add', 600)]:
        peak = max(abs(at(k, t)) for t in (first, 600) for k in CONDITIONS)
        allowed = error_limit(3, method)
        # uV / mA gives milliohms. Treat a 1 uV error as independently signed.
        rmin = 1/(allowed-.0005*peak)
        rmax = 100/peak
        yield dict(method=method, peak_median_mA=peak, tolerated_uA=allowed*1000,
                   min_mOhm=rmin, max_mOhm=rmax, nonempty=int(rmin < rmax))


def voltage_rows():
    def mv(k, t):
        return at(k, t, VOLTAGE)

    def z(k, t):
        return mv('open', t)/mv(k, t)-1

    def delta(k, t):
        return mv(k, 290)/mv(k, t)-1

    for t in sorted(map(int, VOLTAGE['555']['median'])):
        prior = t < 300
        cal_t = 600 if prior else t
        for k in TESTS:
            if k == 'open':
                if prior:
                    continue
                methods = {}
            else:
                methods = dict(raw=z(k, t)/z(REFERENCE, cal_t),
                               offset=(z(k, t)-z(k, 290))/(z(REFERENCE, cal_t)-z(REFERENCE, 290)))
            if not prior:
                methods['no_blank'] = delta(k, t)/delta(REFERENCE, t)
            for method, val in methods.items():
                label = 'open' if prior else k
                yield dict(trace=k, end_s=t, method=method, **goals(label, val*LABEL[REFERENCE]))


def jump():
    # Post hoc four-window extrapolation across the nominal switch. Spacing is
    # nominal, timestamps rounded to the integer grid as listed in replay.py.
    def contrasts(k, switch, step):
        a, b, c, d = VOLTAGE[k]['local_windows'][f'{switch}_{step}']
        return (b-c, 1.5*(b-c)+.5*(d-a), 2*b-c-a, b-2*c+d)

    for step in (61, 65, 70, 75):
        r = contrasts(REFERENCE, 300, step)
        for switch in (150, 300):
            for k in (CONDITIONS if switch == 150 else TESTS):
                signed = [LABEL[REFERENCE]*n/d for n, d in zip(contrasts(k, switch, step), r)]
                yield dict(spacing_s=step, event_s=switch, trace=k,
                           nominal_mS=LABEL[k] if switch == 300 else 0,
                           pair_mS=signed[0], joint_mS=signed[1], pre_mS=signed[2], post_mS=signed[3])


def voltage_box(k, shift, err, correction=True):
    """Coordinate extrema at corners once the calibration denominator stays positive.

    With open (o), standard (r) and test (s), the ratio of offset-corrected
    z's is (o2/s2-o1/s1)/(o2/r2-o1/r1). Same two blank readings top/bottom.
    """
    def choices(key):
        z = VOLTAGE[key]
        return list({(z['shift_290'][i]+a, z['shift_600'][i]+b)
                     for i, d in enumerate(SHIFTS) if abs(d) <= shift
                     for a, b in product((-err, err), repeat=2)})

    # Collapse the numerator over test corners before looping over standards.
    # This preserves the shared blank. For a fixed blank numerator and denominator
    # can independently attain all their extrema.
    test, ref, blank = map(choices, (k, REFERENCE, 'open'))
    vals = []
    for u, w in blank:
        def z(q):
            a, b = q
            return w/b - (u/a if correction else 1)
        n = range_of(map(z, test))
        d = range_of(map(z, ref))
        if d[0] <= 0:
            raise ValueError('uncertain voltage denominator')
        vals.extend(LABEL[REFERENCE]*x/y/r for x, y, r in product(n, d, (.99, 1.01)))
    return range_of(vals)


def voltage_stress():
    for shift, err in product((0, 3), (0., .01, .852*3/96.125, .05, .1)):
        for k, corr in product(('555', '3227'), (False, True)):
            lo, hi = voltage_box(k, shift, err, corr)
            yield dict(shift_s=shift, error_mV=err, run=k, offset=int(corr), low_mS=lo,
                       high_mS=hi, decision=decision(k, lo, hi))


def inverse():
    for k in CONDITIONS:
        y = [at(k, t) for t in (300, 450, 600)]
        lower = decay_bound(*y)
        for role, plateau in [('external_only', V*LABEL[k]), ('external_plus_weak', V*(LABEL[k]+LABEL['3227']))]:
            (w0, q0), (w1, q1) = two_modes(*y, plateau, .2)
            later = plateau - w0*q0**4 - w1*q1**4
            yield dict(run=k, lower_mA=lower, alternative=role, plateau_mA=plateau,
                       w0_mA=w0, q0=q0, w1_mA=w1, q1=q1,
                       pred_900_mA=later, actual_900_mA=at(k, 900))


def stock():
    for seconds in (359, 600, 4200):
        for err in (.005, .02, .05, .1, 1.491*15/92.77):
            d = V*LABEL['3227']
            tau, q = hidden_stock(d, err, seconds)
            yield dict(T_s=seconds, hidden_mA=d, mismatch_mA=err, tau_s=tau, mAh=q,
                       rated_pct=q*100/1250, equiv_F_at_4p3mV=q*3.6/.0043)


# Resistance in mOhm, initial capacity in mAh, peak current in A, Table III.
HARD_MAP = [('P1#7', 500, 26.9, 4.9635), ('P1#6', 50, 24.5, 9.2152),
            ('P1#10', 5, 25.6, 10.0822), ('P1#5', None, 23.3, 9.9496)]


def grant():
    """Bounds on cell 4 vs any normal cell in US10295606B2, Fig. 2."""
    for name, first, end, h in [('direct', t, t, 0.) for t in (240, 300, 600, 840)] + [
            ('shape_weight', 300, 600, coefficient()), ('third_weight', 240, 600, 1/3)]:
        final, prior = MCCOY[str(end)], MCCOY[str(first)]
        gap = (1+h)*(final['loaded_low']-final['normal_high']) - h*prior['loaded_high']
        # Every median may differ independently by 0.16 mA (~3 vertical pixels).
        # Any shared reference or fixed offset cancels from this ranking.
        yield dict(method=name, first_s=first, end_s=end, gap_mA=gap,
                   guarded_gap_mA=gap-2*.16*(1+2*h),
                   extra_error_mA=gap/(2*(1+2*h))-.16)


def extreme():
    if (len(HARD['a']), len(HARD['c'])) != (4, 6):
        raise ValueError('archive segment order changed')
    for (cell, r, q, peak), current, voltage in zip(HARD_MAP, HARD['a'], HARD['c'][2:]):
        peak_A = current['peak']*q/1000
        if abs(peak_A-peak) > .0001:
            raise ValueError('unexpected peak current')
        for j, t in enumerate(HARD['window_start_s']):
            amps = current['0'][j]*q/1000
            vm = voltage['0'][j]*1000
            lo, hi = range_of(voltage[str(lag)][j]*1000/amps for lag in HARD['voltage_lags_s'])
            yield dict(cell=cell, nominal_mOhm=r if r else '0V_clamp', start_s=t, peak_A=peak_A,
                       median_A=amps, median_mV=vm, apparent_mOhm=vm/amps,
                       ratio_to_label=vm/(amps*r) if r else '', lag_low_mOhm=lo, lag_high_mOhm=hi)


REPORTS = (current_rows, swaps, dual, hull, transfer, aged, stress, burden, voltage_rows, jump, voltage_stress,
           inverse, stock, grant, extreme)


def tabulate(rows):
    buf = io.StringIO()
    writer = csv.DictWriter(buf, list(rows[0]), lineterminator='\n')
    writer.writeheader()
    for row in rows:
        writer.writerow({k: round(v, 8) if isinstance(v, float) else v for k, v in row.items()})
    return buf.getvalue()


if __name__ == '__main__':
    for report in REPORTS:
        rows = list(report())
        (HERE/(report.__name__+'.csv')).write_text(tabulate(rows))
        print(report.__name__, len(rows))
