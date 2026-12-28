"""Exploratory current-error and trace-registration tests on the dynamic profiles."""
import argparse
from array import array
from blind import readout
from statistics import median
from extract import EVENTS, RUNS, ORIGIN, jumps, local, raw, report, stairs, uniform, verify
from pathlib import Path


def grids(paths):
    curves = {}
    prev = None
    for run, tag, start, length, rate in RUNS[2:]:
        if prev != tag:
            source = raw(paths[tag])
            prev = tag
        y, i = uniform(source, start, length, rate)
        cur, pair, joint = [array('d', [0.])*len(i) for _ in range(3)]
        for j in range(30, len(i)-30):
            a = i[j-30:j+31]
            cur[j] = max(a)-min(a)
            p, q = jumps(*local(y, j, 10), 10)
            pair[j], joint[j] = p*1000, q*1000
        curves[run] = dict(pair=pair, joint=joint, span=cur, i=i, y=y)
    return curves


def areas(run, n):
    # Each box is 61 samples centered on an author-reported edge.
    labels = array('b', [0])*n
    for _, close, opening in EVENTS[run]:
        for sign, t in ((1,close),(-1,opening)):
            k = round((t-ORIGIN[run])*10)
            for j in range(k-30, k+31):
                labels[j] = sign
    return labels


def reduce_area(curves, run, reference_shift, method, err_A):
    curve = curves[run]
    y = curve[method]
    n = len(y)
    labels = areas(run,n)
    template = curves['B4'] if reference_shift is not None else None
    certain = {k: -1e6 for k in set(labels) if k}
    opposite = {k: 0 for k in certain}
    bg, arg = 0., 0
    eligible = possible = 0
    peaks = []
    for j in range(30,n-30):
        span = curve['span'][j]
        score = y[j]
        if template:
            h = j + reference_shift
            if not 30 <= h < n-30:
                continue
            span = max(span, template['span'][h])
            score -= template[method][h]
        if span >= .1+2*err_A:
            continue
        possible += 1
        s = labels[j]
        if not s:
            if abs(score) > bg:
                bg, arg = abs(score), j
        else:
            opposite[s] = max(opposite[s], -s*score)
        if span >= .1-2*err_A:
            continue
        eligible += 1
        if s:
            certain[s] = max(certain[s], s*score)
        if abs(score) >= 1 and err_A == 0:
            peaks.append((j,score))
    retained = []
    suppress = bytearray(n)
    for j, v in sorted(peaks,key=lambda t:-abs(t[1])):
        if not suppress[j]:
            left, right = max(j-300,0), min(j+301,n)
            suppress[left:right] = bytes([1])*(right-left)
            retained.append((j,v))
    bounds = dict(run=run, reference_s='none' if template is None else reference_shift/10, method=method,
                  current_error_A=err_A, guaranteed=eligible, possible=possible, background_mV=bg,
                  time_s=arg/10, closure_mV=certain.get(1,''), removal_mV=certain.get(-1,''),
                  wrong_closure_mV=opposite.get(1,''), wrong_removal_mV=opposite.get(-1,''))
    if err_A == 0:
        for threshold in (1,2):
            hits = [(j,v) for j,v in retained if abs(v)>=threshold]
            bounds['hits_'+str(threshold)] = sum(v*labels[j] > 0 for j,v in hits)
            bounds['extras_'+str(threshold)] = sum(v*labels[j] <= 0 for j,v in hits)
    else:
        for key in ('hits_1','extras_1','hits_2','extras_2'):
            bounds[key] = ''
    return bounds, retained


def verify_bounds(rows):
    keys = ('method', 'reference_s', 'current_error_A')
    groups = {}
    for r in rows:
        groups.setdefault(tuple(r[k] for k in keys), []).append(r)
    for (method,ref,e), rs in groups.items():
        # Require a right-sign champion in each box exceeding both threshold
        # and every potential wrong-sign score in its box. Different boxes
        # are farther apart than the suppression radius.
        lip = (2 if method == 'pair' else 4.6)*(1 if ref=='none' else 2)
        bg = max(r['background_mV'] for r in rs)
        signals = [(r[name+'_mV'],r['wrong_'+name+'_mV']) for r in rs
                   if r['run'] != 'B4' for name in ('closure','removal')]
        weakest = min(z for z, _ in signals)
        angle = min((z-w)/2 for z,w in signals)
        shift = min(2-bg, weakest-2, angle)/lip
        opt = min((weakest-bg)/2, angle)/lip
        yield dict(method=method, reference_s=ref, current_error_A=e,
                   background_mV=bg, weakest_mV=weakest, sign_half_gap_mV=angle,
                   fixed_signed_margin_mV=shift, best_signed_margin_mV=opt,
                   hits_2=sum(r['hits_2'] for r in rs) if not e else '',
                   extras_2=sum(r['extras_2'] for r in rs) if not e else '')


def prospective_pulses(curves, run, peaks, method):
    y, i = curves[run]['y'], curves[run]['i']
    events = areas(run, len(y))
    steps = list(stairs(y, i, 10))
    for j, score in peaks:
        if abs(score) < 2:
            continue
        first = []
        for pulse in steps:
            if pulse['seconds'] < j/10-3:
                # All pulse medians precede the candidate grid time.
                vals = [pulse[n] for n in ('outer_before','inner_before','inner_after','outer_after')]
                dv = jumps(*vals,10)[method=='joint']
                first.append(1000*dv/pulse['delta_A'])
        if len(first) >= 5:
            _, b, c, _ = local(y, j, 10)
            z = median(first)
            estimate = 1000*score/(z*(b+c)/2)
        else:
            z = estimate = ''
        sign = events[j]
        nominal = sign*1000/EVENTS[run][0][0] if sign else 0
        yield dict(run=run, method=method, seconds=j/10, pulses=len(first), z_mOhm=z,
                   estimate_mS=estimate, nominal_mS=nominal, delta_mV=score)


def supplemental(paths):
    curves = grids(paths)
    bounds, pulses = [], []
    for ref in (None, 0, -1, 1, -10, 10):
        for method in ('pair','joint'):
            for e in (0, .005, .02):
                for run in (curves if ref is None else ['B3a','B3b']):
                    row, peaks = reduce_area(curves, run, ref, method, e)
                    bounds.append(row)
                    if ref is None and e==0:
                        pulses.extend(prospective_pulses(curves, run, peaks, method))
    blind = [dict(run=run,**r) for run,z in curves.items() for r in readout(z['y'],z['i'])]
    return {'envelopes':bounds, 'certificates':list(verify_bounds(bounds)), 'prior_pulses':pulses,
            'blind':blind}


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('folder', type=Path)
    ap.add_argument('--write', action='store_true')
    args = ap.parse_args()
    for name, table in supplemental(verify(args.folder,False)).items():
        report(name, table, args.write)
