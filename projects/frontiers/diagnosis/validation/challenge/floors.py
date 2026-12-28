"""Exploratory lower-capacity requirement for nominal sustained-bypass labels.

Every row is one active discharge to the 3.50 V marker. No recharge
model. Labels are used only in evaluating whether a floor is tenable.
"""
import csv
from statistics import median
import io
import argparse
from study import HERE, label, read, calibrate, measurements, error, contrasts, minimax


def charge(r, g, scenario):
    if scenario in ('lower', 'upper'):
        tag = '_min' if scenario == 'lower' else '_max'
        return float(r['D'+tag]) + g * float(r['J'+tag])
    return (float(r['D3']) + scenario * float(r['right_delta3'])
            + g * float(r['J3']))


def directions(model):
    if model == 'trapezoid':
        return [0], [0]
    if model == 'holds':
        # Three alternatives for current integration, voltage held at trapezoids.
        return [-1, 0, 1], [-1, 0, 1]
    if model == 'box':
        return ['lower'], ['upper']
    raise ValueError(model)


def ceiling(records, model):
    """Maximum floor that preserves every nominal label, for all scenarios."""
    return min((charge(r, label(r), direction), int(r['cell']), int(r['cycle']))
               for r in records for direction in directions(model)[0])


def requirement(records, model, threshold=10.):
    """Floor must *exceed* this to force g > threshold in every scenario."""
    return max(min(charge(r, threshold, direction) for r in records)
               for direction in directions(model)[1])


def first(records, model, floor):
    need = set(directions(model)[1])
    for r in records:
        need = {s for s in need if charge(r, 10., s) >= floor}
        if not need:
            return int(r['cycle'])
    return ''


def profiles():
    training = read('training')
    life = [r for r in read('life') if r['cell'] != '66']
    ref = calibrate([(measurements(r), label(r)) for r in training])['ref']
    example = .90 * median(float(r['D3']) for r in training if not r['ohms'])
    training_floor = ceiling(training, 'trapezoid')[0]
    details, summary, diagnostic = [], [], []
    for n in (1, 20, 100, 400):
        raw = [r for r in life if int(r['cycle']) <= n]
        for model in ['trapezoid', 'holds', 'box']:
            valid = [r for r in raw if (r['D_min'] if model == 'box' else r['D3'])]
            maximum, witness_cell, witness_cycle = ceiling(valid, model)
            cells = sorted({int(r['cell']) for r in valid})
            rows = []
            for cell in cells:
                block = [r for r in valid if int(r['cell']) == cell]
                true = label(block[0])
                needed = requirement(block, model)
                limit, _, _ = ceiling(block, model)
                row = dict(n=n, model=model, cell=cell, truth=true,
                           retained=len(block), floor_cap_cell=limit,
                           need_above=needed, room=maximum-needed,
                           uniform_margin=(maximum-needed)/2,
                           first_oracle=first(block, model, maximum),
                           first_example=first(block, model, example))
                details.append(row)
                rows.append(row)
            summary.append(dict(
                n=n, model=model, records=len(valid), missing=len(raw)-len(valid),
                max_floor=maximum, cell=witness_cell, cycle=witness_cycle,
                possible=sum(r['room'] > 1.e-8 for r in rows),
                train_floor=training_floor,
                incompatible_train=sum(r['floor_cap_cell'] < training_floor for r in rows),
                incompatible_nameplate=sum(r['floor_cap_cell'] < 2700 for r in rows),
                example=example,
                incompatible_example=sum(r['floor_cap_cell'] < example for r in rows),
                true_above=sum(r['truth'] > 10 and r['need_above'] < example for r in rows),
                false_above=sum(r['truth'] <= 10 and r['need_above'] < example for r in rows)))
    for cell in sorted({int(r['cell']) for r in life}):
        block = [r for r in life if int(r['cell']) == cell and r['D3']]
        true = label(block[0])
        cases = [contrasts(measurements(r), ref) for r in block]
        # At zero, a strictly outward active contrast proves the unique optimum.
        max_zero = max(error(L, 0.) for L in cases)
        slopes = [(a, b, int(r['cycle']), ij)
                  for L, r in zip(cases, block)
                  for (a, b), ij in zip(L, ('12', '13', '23')) if abs(a) == max_zero]
        a, b, witness, pair = max(slopes, key=lambda item: item[0]*item[1])
        all_lines = [line for group in cases for line in group]
        least_squares = max(0., -sum(x*y for x,y in all_lines)/sum(y*y for x,y in all_lines))
        skip1, skip5, skip20 = (minimax(all_lines[3*k:])[0] for k in (1, 5, 20))
        diagnostic.append(dict(cell=cell, truth=true, records=len(block),
                               zero_no_worse=sum(error(L, 0.) <= error(L, true) for L in cases),
                               witness=witness, pair=pair, a=a, b=b, product=a*b,
                               zero_all=max_zero, at_label=max(error(L, true) for L in cases),
                               least_squares=least_squares, skip1=skip1, skip5=skip5,
                               skip20=skip20))
    return dict(floors=summary, requirements=details, witness=diagnostic)


def verify(write=False):
    for name, rows in profiles().items():
        def fmt(v):
            return f'{v:.11f}' if isinstance(v, float) else str(v)
        buffer = io.StringIO()
        writer = csv.writer(buffer, lineterminator='\n')
        writer.writerow(rows[0].keys())
        for row in rows:
            writer.writerow([fmt(x) for x in row.values()])
        path = HERE / (name+'.csv')
        if write:
            path.write_text(buffer.getvalue())
        elif path.read_text() != buffer.getvalue():
            raise ValueError('Mismatch ' + name)


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--write', action='store_true')
    verify(p.parse_args().write)
