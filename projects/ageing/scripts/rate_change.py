"""A20. Two fixed energy scalings for the A19 rested 1C targets."""
import argparse
import csv
import math
from itertools import groupby
from pathlib import Path
from statistics import median

from cycling_energy import artifact, metrics
from intermittent import CELLS, files
from voltage import table

PRIMARY = (20, 30, 35)
SECONDARY = (10, 25, 45)
ALL = PRIMARY + SECONDARY
PEERS = ('lookup', 'slow', 'stair')
METHODS = ('ratio', 'extrapolated')
KEYS = {(cell, t) for t in ALL for cell in CELLS}


def reference(path, cell, chamber):
    """Second conditioning discharge, prior to the slow line-25 curve."""
    identity = None
    with path.open(encoding='latin1') as stream:
        for line in stream:
            if line.startswith('~Battery serial:'):
                identity = line.partition(':')[2].strip()
            if line.startswith('~Time['):
                columns = line.strip().split('\t')
                break
        if identity != cell:
            raise ValueError('serial mismatch')
        labels = ['~Time[h]', 't-Step[h]', 'U[V]', 'I[A]', 'Ah-Step', 'Wh-Step', 'Ah[Ah]', 'Wh[Wh]']
        idx = [columns.index(k) for k in labels]
        groups = groupby(csv.reader(stream, delimiter='\t'), key=lambda r: int(r[columns.index('Line')]))
        layout, selected = [], {}
        for n, rows in groups:
            layout.append(n)
            if n == 25:
                slow_start = float(next(rows)[idx[0]])
                break
            if n not in (15, 16, 17):
                continue
            if n in (16, 17) and layout.count(n) != 2:
                continue
            if n == 15:
                previous = list(rows)[-1]
                continue
            values = []
            for row in rows:
                if row[columns.index('Command')].lower() != 'discharge':
                    raise ValueError('unexpected conditioning command')
                values.append([float(row[i]) for i in idx])
            selected[n] = values
    if (layout[-19:] != [12, 13, 14, 15, 16, 17]*2 + list(range(19, 26))
            or layout.count(16) != 2 or layout.count(17) != 2):
        raise ValueError('conditioning layout '+path.name)
    t_prev = float(previous[idx[0]])
    start = selected[16][0][0]
    iah, iwh = [], []
    for rows in (selected[16], selected[17]):
        elapsed = 0.
        for row in rows:
            t, step, v, current = row[:4]
            if not all(map(math.isfinite, row)) or step < elapsed or t < t_prev:
                raise ValueError('conditioning time or value')
            iah.append(-(step-elapsed)*current)
            iwh.append(-(step-elapsed)*current*v)
            t_prev, elapsed = t, step
    main, hold = selected[16][-1], selected[17][-1]
    return dict(cell=cell, chamber=chamber, record=path.name, start_h=start, end_h=hold[0],
                slow_start_h=slow_start, median_A=median(r[3] for r in selected[16]),
                cc_end_V=main[2], hold_end_V=hold[2], hold_end_A=hold[3],
                cc_Ah=-main[4], hold_Ah=-hold[4], cc_Wh=-main[5], hold_Wh=-hold[5],
                half_Ah=-main[4]-hold[4], half_Wh=-main[5]-hold[5],
                counter_Ah=float(previous[idx[6]])-hold[6],
                counter_Wh=float(previous[idx[7]])-hold[7],
                integral_Ah=math.fsum(iah), integral_Wh=math.fsum(iwh))


def factors(reference_row, slow, integrated=False):
    if (reference_row['record'] != slow['record'] or
            not 0 < float(reference_row['start_h']) < float(reference_row['end_h'])
            < float(reference_row['slow_start_h']) < float(slow['prior_end_h'])):
        raise ValueError('prior reference identity or timing')
    for unit in ('Ah', 'Wh'):
        main, hold, total, counter, integral = (
            float(reference_row[k+'_'+unit]) for k in ('cc', 'hold', 'half', 'counter', 'integral'))
        slow_total = float(slow['slow_'+unit])
        if not (main > 0 and hold > 0 and abs(total-main-hold) < 2e-8 and
                abs(total-counter) < 1e-6 and abs(integral/total-1) <= .005 and
                slow_total > 0 and abs(float(slow['integral_'+unit])/slow_total-1) <= .005):
            raise ValueError('reference sign or meter discrepancy '+unit)
    # Sensitivity only. Replace the two total energies in r while leaving
    # the voltage curve, peer predictions and pulse outcomes unchanged.
    if integrated:
        r = float(reference_row['integral_Wh'])/float(slow['integral_Wh'])
    else:
        r = float(reference_row['half_Wh'])/float(slow['slow_Wh'])
    return r, 1+(1-.05)*(r-1)/(.5-.05)


def indexed(rows):
    out = {(r['cell'], int(r['chamber'])): r for r in rows}
    if set(out) != KEYS or len(out) != len(rows):
        raise ValueError('expected four cells at each of six temperatures')
    return out


def predict(integrated=False):
    refs = indexed(table('rate_change_reference'))
    tests = indexed(table('intermittent_tests'))
    scales = {key: factors(row, tests[key], integrated) for key, row in refs.items()}
    seen = dict.fromkeys(KEYS, 0)
    for r in table('intermittent_predictions'):
        if r['rate'] != '1C':
            continue
        cell, temp, pulse = r['cell'], int(r['chamber']), int(r['pulse'])
        key = cell, temp
        seen[key] += 1
        if seen[key] != pulse or r['record'] != f'{cell}_{temp}_1C_{pulse}':
            raise ValueError('target mismatch')
        ratio, extra = scales[key]
        values = {k:float(r[k]) for k in ('actual', 'last_V', *PEERS)}
        if not all(map(math.isfinite, values.values())) or values['actual'] <= 0:
            raise ValueError('target sign or value')
        yield dict(cell=cell, chamber=temp, pulse=pulse, record=r['record'], **values,
                   ratio_factor=ratio, extrapolated_factor=extra,
                   ratio=ratio*values['slow'], extrapolated=extra*values['slow'])
    if min(seen.values()) < 3:
        raise ValueError('missing 1C series')


def passes(score, scores):
    return (score['cells'] == 4 and score['mae_Wh'] < .1 and score['max_over_Wh'] <= .25
            and all(score['mae_Wh'] <= .8*scores[k]['mae_Wh'] for k in PEERS))


def compare(rows):
    summary, cells, decision = [], [], []
    for chamber in ALL:
        full = [r for r in rows if r['chamber'] == chamber]
        by_cell = {c:[r for r in full if r['cell'] == c] for c in CELLS}
        middle = [r for group in by_cell.values() for r in group[1:-1]]
        for subset, sample in [('all', full), ('interior', middle)]:
            context = dict(chamber=chamber, primary=chamber in PRIMARY, subset=subset)
            scores, errors = {}, {}
            for model in (*PEERS, *METHODS):
                scores[model], errors[model] = metrics(sample, model)
                for c in CELLS:
                    own = [r for r in sample if r['cell'] == c]
                    stat, _ = metrics(own, model)
                    cells.append(dict(**context, cell=c, model=model, **stat))
            for model, stats in scores.items():
                decision_flag = passes(stats, scores) if model in METHODS else None
                wins = {}
                for peer in PEERS:
                    wins['wins_'+peer] = sum(errors[model][c] < errors[peer][c] for c in CELLS)
                wins['wins_all'] = sum(all(errors[model][c] < errors[p][c] for p in PEERS)
                                       for c in CELLS)
                positive = sum(r[model] > r['actual'] for r in sample)
                worst_abs = max(sample, key=lambda r:abs(r[model]-r['actual']))
                summary.append(dict(**context, model=model, **stats, positive=positive,
                                    max_abs_record=worst_abs['record'], **wins, passes=decision_flag))
    for model in METHODS:
        for subset in ('all', 'interior'):
            selected = [r for r in summary if r['subset'] == subset and r['model'] == model]
            primary = [r for r in selected if r['primary']]
            decision.append(dict(model=model, subset=subset, primary_passes=sum(r['passes'] for r in primary),
                                 secondary_passes=sum(r['passes'] for r in selected if not r['primary']),
                                 all_three=all(r['passes'] for r in primary)))
    return summary, cells, decision


def run(folder=None, write=False):
    if folder:
        refs = [reference(path, cell, chamber) for path, cell, chamber in files(folder, False)]
        indexed(refs)
        artifact('reference', refs, write, 'rate_change')
    predictions = list(predict())
    summary, cells, decision = compare(predictions)
    sensitivity, _, _ = compare(list(predict(integrated=True)))
    sensitivity = [s for s in sensitivity if s['model'] in METHODS]
    for name, rows in [('predictions', predictions), ('summary', summary),
                       ('cells', cells), ('decision', decision), ('meter', sensitivity)]:
        artifact(name, rows, write, 'rate_change')
    print('Checked A20 on', len(predictions), '1C targets in', len(KEYS), 'files.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--raw', type=Path)
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args()
    run(args.raw, args.write)
