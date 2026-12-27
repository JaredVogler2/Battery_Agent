"""A18–A19. Transfer a voltage lookup to four external intermittent histories."""
import argparse
import csv
from collections import defaultdict
from hashlib import sha256
from itertools import groupby
from pathlib import Path
from statistics import mean
from urllib.request import Request, urlopen

import numpy as np

from audit import ROOT
from cycling_energy import artifact, metrics, stamp
from voltage import table, voltage_models

BASE = ('https://dataserv.ub.tum.de/public.php/dav/files/m1762675/'
        'Corresponding%20Data%20for%20Rehm%20(2025)/')
CELLS = ('MJBRe056','MJBRe060','PJ010','PJ011')
RATES = ('0.1C','1C')
CHAMBERS = (25,10,45,20,30,35)


def exports(folder, fetch, manifest):
    for line in (ROOT.parent/manifest).read_text().splitlines():
        digest, size, source = line.split('\t')
        path = folder/source
        if fetch and not path.exists():
            path.parent.mkdir(parents=True, exist_ok=True)
            request = Request(BASE+source,headers={'X-Requested-With':'XMLHttpRequest'})
            with urlopen(request,timeout=180) as stream:
                content = stream.read()
            if len(content)!=int(size) or sha256(content).hexdigest()!=digest:
                raise ValueError('source changed '+source)
            path.write_bytes(content)
        if path.stat().st_size!=int(size) or sha256(path.read_bytes()).hexdigest()!=digest:
            raise ValueError(path)
        yield path,source


def files(folder, fetch):
    seen = set()
    for path,source in exports(folder, fetch, 'intermittent.tsv'):
        cell, = [c for c in CELLS if '_'+c+'_' in source]
        chamber, = [t for t in CHAMBERS if source.endswith('_'+str(t)+'Cel.txt')]
        if (cell,chamber) in seen:
            raise ValueError('duplicate OCV file')
        seen.add((cell,chamber))
        yield path,cell,chamber
    if len(seen)!=24:
        raise ValueError('missing OCV file')


def read_blocks(path, cell):
    with path.open(encoding='latin1') as f:
        meta = {}
        for line in f:
            if line.startswith('~Time['):
                columns = line.strip().split('\t')
                break
            key,_,value = line[1:].partition(':')
            meta[key] = value.strip()
        if meta['Battery serial']!=cell:
            raise ValueError('identity '+path.name)
        labels = ['~Time[h]','t-Step[h]','U[V]','I[A]','Ah[Ah]','Ah-Step','Wh[Wh]','Wh-Step','T1[°C]']
        idx = [columns.index(c) for c in labels]
        steps = groupby(csv.reader(f,delimiter='\t'),key=lambda r:int(r[columns.index('Line')]))
        blocks = []
        previous = 0
        for n, rows in steps:
            if n!=25 and not (38<=n<=48 or 64<=n<=76):
                continue
            values = []
            for row in rows:
                if row[columns.index('Command')].lower() not in ('discharge','pause'):
                    raise ValueError((path,n))
                values.append([float(row[j]) for j in idx])
            x = np.asarray(values)
            t,s,v,i,q,dq,e,de,temp = x.T
            if (not np.isfinite(x).all() or t[0]<previous or np.any(np.diff(t)<0)
                    or np.any(np.diff(s)<0) or s[0]<0 or s[-1]<=0):
                raise ValueError(('time or values',path,n))
            previous = t[-1]
            ds = np.diff(s,prepend=0)
            blocks.append(dict(n=n,dt=s[-1],v=v[-1],i=i[-1],temp=temp[-1],
                               ah=-dq[-1],wh=-de[-1],absolute_mAh=1000*(ds@abs(i)),
                               iah=-ds@i,iwh=-ds@(i*v),q=q[-1],e=e[-1],
                               t=t[-1],median_A=float(np.median(i))))
            if n==25:
                curve = list(zip(v,de-de[-1]))
        if blocks[0]['n']!=25 or len(curve)<100:
            raise ValueError('missing previous slow discharge')
        return curve,blocks,stamp(meta['Start of Test'])


def split_series(blocks,rate):
    # Start with the high-state pause and its first discharge. Later pulses
    # include brief setup steps before each main block and its terminal taper.
    if rate=='0.1C':
        items = [b for b in blocks if 38<=b['n']<=48]
        first, second, init, core, middle = [38],[40],[41],[44,45,46],[47,48]
    else:
        items = [b for b in blocks if 64<=b['n']<=76]
        first, second, init, core, middle = [64,65],[67,68],[69],[72,73,74],[75,76]
    index = 0

    def take(expected):
        nonlocal index
        parts = items[index:index+len(expected)]
        if [b['n'] for b in parts]!=expected:
            raise ValueError(('step order',expected, [b['n'] for b in parts]))
        index += len(parts)
        return parts

    yield take(first),take([first[-1]+1])
    yield take(second),take(init+core)
    while index<len(items):
        yield take(middle),take(core)


def observe(blocks,cell,chamber,rate):
    pairs = list(split_series(blocks,rate))
    end = pairs[-1][1][-1]
    totals = {k:sum(x[k] for _,group in pairs for x in group) for k in ('ah','wh')}
    for j,(pause,group) in enumerate(pairs):
        rest = pause[-1]
        dt = sum(b['dt'] for b in pause)
        idle = sum(b['absolute_mAh'] for b in pause)
        if dt<.95 or dt>1.05 or idle>.01 or sum(b['wh'] for b in group)<=0:
            raise ValueError(('pause or sign',cell,chamber,rate,j,dt,idle))
        future = [x for _,part in pairs[j:] for x in part]
        sums = {k:sum(x[k] for x in future) for k in ('ah','wh','iah','iwh')}
        mismatch = max(100*abs(sums[k]-sums['i'+k])/totals[k] for k in totals)
        # Cumulative counters include later pauses. Check that any difference is negligible.
        if max(abs(sums['wh']-(rest['e']-end['e'])),abs(sums['ah']-(rest['q']-end['q'])))>1e-5:
            raise ValueError(('counter discontinuity',cell,chamber,rate,j))
        yield dict(cell=cell,chamber=chamber,rate=rate,pulse=j+1,prior_line=rest['n'],
                   time_h=rest['t'],pause_h=dt,pause_mAh=idle,last_V=rest['v'],temp_C=rest['temp'],
                   pulse_Wh=sum(b['wh'] for b in group),main_median_A=group[-1]['median_A'],
                   pulse_end_V=group[-1]['v'],end_A=group[-1]['i'],
                   actual=sums['wh'],integral_Wh=sums['iwh'],remaining_Ah=sums['ah'],
                   integral_Ah=sums['iah'],error_pct=mismatch)


def extract(folder,fetch,write):
    observations, curves, tests = [], [], []
    for path,cell,temp in files(folder, fetch):
        curve,blocks,start = read_blocks(path,cell)
        tests.append(dict(cell=cell,chamber=temp,record=path.name,start=start,prior_end_h=blocks[0]['t'],
                          slow_Wh=blocks[0]['wh'],slow_Ah=blocks[0]['ah'],end_V=blocks[0]['v'],
                          slow_A=blocks[0]['median_A'],integral_Wh=blocks[0]['iwh'],
                          integral_Ah=blocks[0]['iah']))
        curves.extend(dict(cell=cell,chamber=temp,V=v,Wh=w) for v,w in curve)
        for rate in RATES:
            observations.extend(observe(blocks,cell,temp,rate))
    for key,rows in [('tests',tests),('curves',curves),('inputs',observations)]:
        artifact(key,rows,write,'intermittent')


def interpolator(points):
    bins = defaultdict(list)
    for voltage, energy in points:
        bins[voltage].append(energy)
    xs = sorted(bins)
    if len(xs)<2:
        raise ValueError('insufficient voltage variation')
    ys = [mean(bins[x]) for x in xs]
    return lambda v: float(np.interp(v, xs, ys))


def predict():
    train = [r for r in table('voltage_inputs') if r['visit']=='1' and not r['excluded']]
    if len(train)!=24 or set(CELLS) & {r['cell'] for r in table('folds')+train+table('arrival_cells')}:
        raise ValueError('unexpected calibration or overlapping serials')
    lines = defaultdict(list)
    observed = defaultdict(list)
    for row in table('intermittent_curves'):
        lines[row['cell'],int(row['chamber'])].append((float(row['V']),float(row['Wh'])))
    for row in table('intermittent_inputs'):
        if float(row['error_pct'])>.5:
            raise ValueError('review integration failure')
        observed[row['cell'],int(row['chamber']),row['rate']].append(row)
    tests = table('intermittent_tests')
    for cell in CELLS:
        starts = sorted((r['start'], int(r['chamber'])) for r in tests if r['cell']==cell)
        if [t for _, t in starts] != [45,35,30,20,10,25] or len({d for d,t in starts}) != 6:
            raise ValueError('review chamber sequence')
    for test in tests:
        cell, chamber = test['cell'], int(test['chamber'])
        for unit in ('Ah','Wh'):
            if abs(float(test['integral_'+unit])/float(test['slow_'+unit])-1)>.005:
                raise ValueError('slow reference discrepancy')
        slow = interpolator(lines[cell,chamber])
        prior = None
        end = float(test['prior_end_h'])
        for rate in RATES:
            records = observed[cell,chamber,rate]
            if not records or float(records[0]['time_h'])<=end:
                raise ValueError('prior must precede targets')
            for j,r in enumerate(records,1):
                v = float(r['last_V'])
                if int(r['pulse'])!=j or float(r['time_h'])<=end:
                    raise ValueError('pulse order')
                end = float(r['time_h'])
                yield dict(cell=cell,chamber=chamber,rate=rate,pulse=j,
                           record=f'{cell}_{chamber}_{rate}_{j}',last_V=v,
                           actual=float(r['actual']),integral_Wh=float(r['integral_Wh']),
                           **voltage_models(train,r),slow=slow(v),stair=prior(v) if prior else None)
            prior = interpolator((float(r['last_V']),float(r['actual'])) for r in records)


def report(rows):
    for chamber in CHAMBERS:
        for rate in RATES:
            tests = [r for r in rows if r['chamber']==chamber and r['rate']==rate]
            subsets = dict(all=tests,inside=[r for r in tests if not r['clipped']],
                           outside=[r for r in tests if r['clipped']],
                           after_discharge=[r for r in tests if r['pulse']>1],
                           high=[r for r in tests if r['pulse']==1],
                           integral=[dict(r,actual=r['integral_Wh']) for r in tests])
            for c in CELLS:
                subsets[c] = [r for r in tests if r['cell']==c]
            for name, keep in subsets.items():
                methods = ['lookup','linear','median','slow']+(['stair'] if rate=='1C' else [])
                stats = {key:metrics(keep,key)[0] for key in methods}
                for key, score in stats.items():
                    decision = None
                    if key in ('lookup','slow','stair') and name in ('all','integral'):
                        refs = ['linear','median'] if key=='lookup' else ['lookup']
                        decision = (score['cells']==4 and score['mae_Wh']<.1 and score['max_over_Wh']<=.25
                                    and all(score['mae_Wh']<=.8*stats[k]['mae_Wh'] for k in refs))
                    yield dict(chamber=chamber,rate=rate,subset=name,method=key,**score,passes=decision)


def run(folder=None,fetch=False,write=False):
    if folder:
        extract(folder,fetch,write)
    predictions = list(predict())
    artifact('predictions',predictions,write,'intermittent')
    artifact('summary',list(report(predictions)),write,'intermittent')
    print('Checked',len(predictions),'rested discharge forecasts in 24 OCV exports.')


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--raw',type=Path)
    parser.add_argument('--fetch',action='store_true')
    parser.add_argument('--write',action='store_true')
    args = parser.parse_args()
    if args.fetch and not args.raw:
        parser.error('--fetch requires --raw DIRECTORY')
    run(args.raw,args.fetch,args.write)
