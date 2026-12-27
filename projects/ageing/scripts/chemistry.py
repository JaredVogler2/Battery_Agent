"""A24–A25. Apply the frozen A20 comparison to two other cell models."""
import argparse
from bisect import bisect_left
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from math import isfinite
from pathlib import Path
from statistics import mean, median
from tempfile import TemporaryDirectory

from cycling_energy import artifact, metrics
from intermittent import exports, interpolator, observe, read_blocks, RATES
from rate_change import ALL, PRIMARY, METHODS, reference, factors
from voltage import table

MODELS = {'HAKADI': ('Sh_Zh_18650E-1500', 1.5), 'HAIDI': ('HAIDI_LFP18650-1800', 1.8)}
PEERS = ('slow', 'stair')
HEADER = b'~Resultfile from Basytec Battery Test System'


def repeated_prefix(raw):
    """Permit a repeated header only when all preceding bytes recur exactly."""
    if not raw.startswith(HEADER):
        raise ValueError('unknown tester header')
    i = raw.find(HEADER, 1)
    if i < 0:
        return 0
    if raw.find(HEADER, i+1) >= 0 or raw[:i] != raw[i:2*i]:
        raise ValueError('conflicting tester fragments')
    return i


def brackets(curve):
    """Store only the two neighboring knots needed to replay each slow lookup."""
    bins = defaultdict(list)
    for v, w in curve:
        bins[v].append(w)
    xs = sorted(bins)
    if len(xs) < 2:
        raise ValueError('short reference curve')

    def pair(v):
        k = bisect_left(xs, v)
        a, b = xs[max(0, k-1)], xs[min(len(xs)-1, k)]
        return dict(low_V=a, high_V=b, low_Wh=mean(bins[a]), high_Wh=mean(bins[b]),
                    low_count=len(bins[a]), high_count=len(bins[b]))
    return pair


def interpolate(r):
    lo, hi, v = (float(r[k]) for k in ('low_V', 'high_V', 'last_V'))
    a, b = float(r['low_Wh']), float(r['high_Wh'])
    if hi < lo or (lo != hi and not lo <= v <= hi) or (lo == hi and a != b):
        raise ValueError('invalid interpolation bracket')
    return a if lo == hi else a+(b-a)*(v-lo)/(hi-lo)


def extract(path):
    raw = path.read_bytes()
    prefix = repeated_prefix(raw)
    meta = {}
    for line in raw[prefix:prefix+4096].decode('latin1').splitlines():
        if line.startswith('~Time['):
            break
        key, _, val = line[1:].partition(':')
        meta[key] = val.strip()
    cell = meta['Battery serial']
    model, = [m for m,(start,_) in MODELS.items() if path.name.startswith(start+'_')]
    chamber, = [t for t in ALL if path.name.endswith(f'_{t}Cel.txt')]
    nominal = float(meta['Nominal battery capacity [Ah]'])
    if (not meta['Battery name'].startswith(model) or nominal != MODELS[model][1] or
            not cell or '_'+cell.lower()+'_gitt' not in path.name.lower()):
        raise ValueError('cell metadata '+path.name)
    with TemporaryDirectory() as tmp:
        source = path
        if prefix:
            source = Path(tmp)/path.name
            source.write_bytes(raw[prefix:])
        ref = reference(source, cell, chamber)
        curve, blocks, start = read_blocks(source, cell)
    slow = blocks[0]
    info = dict(model=model, cell=cell, chamber=chamber, record=path.name,
                start=start, trimmed_bytes=prefix, nominal_Ah=nominal,
                prior_end_h=slow['t'], slow_Wh=slow['wh'], slow_Ah=slow['ah'],
                slow_A=slow['median_A'], end_V=slow['v'],
                integral_Wh=slow['iwh'], integral_Ah=slow['iah'])
    pair = brackets(curve)
    lookup = interpolator(curve)
    rows = []
    for rate in RATES:
        for row in observe(blocks, cell, chamber, rate):
            values = pair(row['last_V'])
            if abs(interpolate(dict(**values, last_V=row['last_V']))-lookup(row['last_V'])) > 1e-9:
                raise ArithmeticError('interpolation mismatch')
            # Keep distinct instrument voltages distinct even on an LFP plateau.
            row['last_V'] = str(float(row['last_V']))
            for k in ('low_V','high_V'):
                values[k] = str(float(values[k]))
            rows.append(dict(model=model, **row, **values))
    return info, ref, rows


def predictions(tests, refs, pulses):
    groups = defaultdict(list)
    for r in pulses:
        groups[r['model'],int(r['chamber']),r['cell'],r['rate']].append(r)
    references = {r['record']:r for r in refs}
    if (len(references) != len(refs) or len(refs) != 48 or
            {r['record'] for r in tests} != set(references) or
            Counter((r['model'], int(r['chamber'])) for r in tests)
            != Counter({(m,t):4 for m in MODELS for t in ALL})):
        raise ValueError('incomplete file grid')
    for info in tests:
        model, t, cell = info['model'], int(info['chamber']), info['cell']
        ref = references[info['record']]
        if (ref['cell'], int(ref['chamber'])) != (cell, t):
            raise ValueError('wrong reference identity')
        c = float(info['nominal_Ah'])
        ratio, extrapolated = factors(ref, info)
        end = float(info['prior_end_h'])
        series = []
        currents = [float(ref['median_A']), float(info['slow_A'])]
        for rate in RATES:
            seq = groups.pop((model, t, cell, rate))
            if len(seq) < 3:
                raise ValueError('short sequence')
            for j, r in enumerate(seq, 1):
                if (float(r['time_h']) <= end or int(r['pulse']) != j or
                        float(r['error_pct']) > .5 or not .95 <= float(r['pause_h']) <= 1.05
                        or float(r['pause_mAh']) > .01 or float(r['pulse_Wh']) <= 0):
                    raise ValueError('review pulse eligibility '+info['record'])
                end = float(r['time_h'])
            currents.append(median(float(r['main_median_A']) for r in seq))
            series.append(seq)
        # Instrument check around nominal current, not a performance tuning parameter.
        if c != MODELS[model][1] or any(abs(-v/c/k-1) > .01
                                      for v, k in zip(currents, (.5, .05, .1, 1.))):
            raise ValueError('review nominal current '+info['record'])
        prior, target = series
        staircase = interpolator((float(r['last_V']), float(r['actual'])) for r in prior)
        for j,r in enumerate(target):
            slow = interpolate(r)
            v = float(r['last_V'])
            actual = float(r['actual'])
            values = dict(slow=slow, stair=staircase(v), ratio=slow*ratio,
                          extrapolated=slow*extrapolated)
            if not all(map(isfinite, (v,actual,*values.values()))) or actual <= 0:
                raise ValueError('invalid test point')
            yield dict(model=model, chamber=t, cell=cell, pulse=j+1, interior=0<j<len(target)-1,
                       record=f'{model}_{cell}_{t}_{j+1}', last_V=r['last_V'], actual=actual,
                       repaired=int(info['trimmed_bytes'])>0,
                       full_Wh=float(info['slow_Wh']), ratio_factor=ratio,
                       extrapolated_factor=extrapolated, **values)
    if groups:
        raise ValueError('unused pulse data')


def score(rows, method):
    stats, losses = metrics(rows, method)
    scale = {r['cell']: r['full_Wh'] for r in rows}
    worst = max(rows, key=lambda r:abs(r[method]-r['actual']))
    return dict(**stats, positive=sum(r[method]>r['actual'] for r in rows),
                mae_pct_slow=100*mean(losses[c]/scale[c] for c in losses),
                worst_absolute=worst['record']), losses


def summarize(rows):
    scores, cells = [], []
    for model in MODELS:
        for t in ALL:
            matching = [r for r in rows if r['model']==model and r['chamber']==t]
            for subset, items in [('all',matching), ('interior',[r for r in matching if r['interior']])]:
                context = dict(model=model, chamber=t, primary=t in PRIMARY, subset=subset)
                measures = {m:score(items, m) for m in (*PEERS,*METHODS)}
                for m,(stats, losses) in measures.items():
                    wins = 0
                    for cell in sorted(losses):
                        group = [r for r in items if r['cell']==cell]
                        desc, _ = score(group, m)
                        better = all(losses[cell] < measures[p][1][cell] for p in PEERS)
                        wins += better
                        cells.append(dict(**context, method=m, serial=cell, **desc,
                                          beats_both=better if m in METHODS else ''))
                    eligible = not any(r['repaired'] for r in items)
                    passes = (eligible and stats['cells']==4 and stats['mae_Wh'] < .1
                              and stats['max_over_Wh'] <= .25
                              and all(stats['mae_Wh'] <= .8*measures[p][0]['mae_Wh'] for p in PEERS))
                    scores.append(dict(**context, method=m, **stats, eligible=eligible,
                                       wins=wins if m in METHODS else '',
                                       passes=passes if m in METHODS else ''))
    return scores, cells


def run(folder=None, fetch=False, write=False):
    if folder:
        paths = [p for p,_ in exports(folder, fetch, 'chemistry.tsv')]
        if len(paths) != 48 or len(set(paths)) != 48:
            raise ValueError('expected 48 distinct files')
        with ProcessPoolExecutor(max_workers=3) as pool:
            tests, refs, groups = zip(*pool.map(extract, paths))
        pulses = [r for group in groups for r in group]
        for name, rows in [('tests',tests), ('reference',refs), ('inputs',pulses)]:
            artifact(name, rows, write, 'chemistry')
    rows = list(predictions(*(table('chemistry_'+key) for key in ('tests','reference','inputs'))))
    scores, cells = summarize(rows)
    for name, values in [('predictions',rows), ('summary',scores), ('cells',cells)]:
        artifact(name, values, write, 'chemistry')
    print('Checked', len(rows), '1C readings on 48 OCV histories across two cell models.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--raw', type=Path)
    parser.add_argument('--fetch', action='store_true')
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args()
    if args.fetch and not args.raw:
        parser.error('--fetch requires --raw DIRECTORY')
    run(args.raw, args.fetch, args.write)
