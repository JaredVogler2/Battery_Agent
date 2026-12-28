"""Optional cross-check of A24–A26 using cumulative instead of step meters."""
import contextlib
import io
import csv
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import sys
import independent

def measure(path):
    fp=io.StringIO()
    with contextlib.redirect_stdout(fp):
        independent.measure(path)
    line=fp.getvalue().strip().split(',')
    if len(line)!=45:
        raise ValueError((line[0],len(line)))
    return line[0], [float(line[i]) for i in (10,11,12,13,43)]


def rows(name):
    with (Path(sys.argv[1])/'projects/ageing/results'/(name+'.csv')).open() as f:
        return list(csv.DictReader(f))


if __name__=='__main__':
    tests=rows('chemistry_tests')
    scores={(r['model'],r['chamber'],r['serial'],r['method']):float(r['mae_Wh'])
            for r in rows('chemistry_cells') if r['subset']=='all'}
    gaps={(r['model'],r['chamber'],r['cell']):float(r['gap_Wh'])
          for r in rows('plateau_bounds') if r['subset']=='all' and
          r['temperature_C']=='unused' and r['voltage_mV']=='0' and r['monotone']=='False'}
    files=[Path(sys.argv[2])/line.split('\t')[-1] for line in
           (Path(sys.argv[1])/'projects/ageing/chemistry.tsv').read_text().splitlines()]
    assert len(tests)==len(files)==len(gaps)==48
    with ProcessPoolExecutor(max_workers=3) as pool:
        checked=dict(pool.map(measure,files))
    differences=[]
    for t in tests:
        k=t['model'],t['chamber'],t['cell']
        values=[scores[(*k,m)] for m in ('slow','stair','ratio','extrapolated')]+[gaps[k]]
        diff=[abs(x-y) for x,y in zip(values,checked[t['record']],strict=True)]
        differences.append(diff)
    print('Largest discrepancies in four MAEs and exact voltage gap across 48 files, Wh')
    for method,col in zip(('slow','stair','ratio','extrapolation','gap'),zip(*differences)):
        print(method, max(col))
    assert max(map(max,differences))<1e-5
