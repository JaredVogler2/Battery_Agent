"""Separate measured energy differences from a charge-balance sensitivity."""
from statistics import mean
import csv
import sys
from pathlib import Path
from compare import write
from extract import extract, FIELDS
from fetch import traces


def prefix_energy(curve, target):
    if target < 0:
        return None
    if target == 0:
        return 0.
    for (a, x), (b, y) in zip(curve, curve[1:]):
        if a < target <= b:
            return x + (target-a)*(y-x)/(b-a)
    raise ValueError("target beyond charge")


def calculate(first, second, curve):
    i, o, q, d = first
    j, p, r, e = second
    extra = (q-d)-(r-e)
    trim = prefix_energy(curve, extra)
    return dict(input_drop_mWh=1000*(i-j), output_drop_mWh=1000*(o-p),
                imbalance_change_mAh=1000*extra,
                gain_pp=100*(p/j-o/i), shared_input_gap_pp=100*(p-o)/j,
                prefix_mWh=None if trim is None else 1000*trim,
                trimmed_gap_pp=None if trim is None else 100*(p/j-o/(i-trim)))


def summarize(rows):
    result = []
    for temp, model in sorted({(r['temp_C'], r['model']) for r in rows}):
        group = [r for r in rows if r['temp_C']==temp and r['model']==model]
        assert len({(r['cell'],r['rate']) for r in group}) == 20
        avg = lambda col: mean(r[col] for r in group)
        ratio = sum(abs(r['shared_input_gap_pp']) for r in group)/sum(abs(r['gain_pp']) for r in group)
        trimmed = [r['trimmed_gap_pp'] for r in group if r['trimmed_gap_pp'] is not None]
        result.append(dict(temp_C=temp, model=model, gain_pp=avg('gain_pp'),
                           shared_gap_pp=avg('shared_input_gap_pp'), absolute_ratio=ratio,
                           lower_output_count=sum(r['output_drop_mWh']>0 for r in group),
                           input_drop_mWh=avg('input_drop_mWh'), output_drop_mWh=avg('output_drop_mWh'),
                           trimmed_count=len(trimmed), mean_abs_trimmed_gap_pp=mean(map(abs,trimmed)) if trimmed else None,
                           gate=(avg('gain_pp')>.5 and ratio<.5) if temp==10 and model!='LFP' else 'NA'))
    return result


def main(folder):
    records = []
    cold = []
    for temp in (25,10):
        for path in traces(folder, cold=temp==10):
            curves = []
            data = list(extract(path, curves))
            if temp==10:
                cold.extend(data)
            assert len(curves)==5
            for k,curve in enumerate(curves):
                cc1,cc2,a,b = data[4*k:4*k+4]
                assert [r[3] for r in (cc1,cc2,a,b)] == ['CC','CC','CP','CP']
                assert cc1[4]==cc2[4]==a[4]==b[4]
                assert curve[-1]==(a[10],a[8])
                records.append(dict(temp_C=temp,model=a[0],cell=a[1],rate=a[4],
                                    **calculate(a[8:12], b[8:12], curve)))
    with Path('results/cold_cycles.csv').open('w', newline='') as file:
        writer = csv.writer(file,lineterminator='\n')
        writer.writerow(FIELDS)
        writer.writerows(cold)
    write('boundary.csv', records)
    write('boundary_summary.csv', summarize(records))


if __name__=='__main__':
    main(sys.argv[1])
