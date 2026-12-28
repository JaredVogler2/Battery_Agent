"""Source replay for the AAU c4 resistor experiments. No third-party dependencies."""
from array import array
import argparse
import csv
import gzip
import hashlib
import io
import math
from pathlib import Path
from statistics import median
from urllib.request import urlopen

HERE = Path(__file__).resolve().parent
COMMIT = 'ca2e9334b6cce54be69edd4abb159ac0b33f0ff0'
SOURCE = ('https://raw.githubusercontent.com/RemusTeodorescu/4680-cell-models/' + COMMIT +
          '/Micro-short-circuit-detection-in-LFP-4680-modules/lab_data/resistor_tests/')
# Paired endpoints from the authors' README. Absolute file times in seconds.
EVENTS = {
    'B2': [(10, 2574.1, 4377.4), (3, 8166.9, 9980.3), (1, 13626.9, 15464.0)],
    'B5': [(30, 13750+4469, 13750+11674), (100, 13750+15382, 13750+22528)],
    'B3a': [(3, 14180.5, 17693.6)],
    'B3b': [(10, 34160., 37718.2)],
    'B4': [],
}
# Run label, filename tag, origin in s, length in s, measurements per s.
RUNS = [('B2', 'B2', 0., 24787.4, 10), ('B5', 'B5', 13750., 23073., 1),
        ('B3a', 'B3', 12375.2, 5396.9, 10), ('B3b', 'B3', 32350.4, 5396.9, 10),
        ('B4', 'B4', 15657.7, 5396.9, 10)]
ORIGIN = {k: x for k, _, x, _, _ in RUNS}


def verify(folder, fetch):
    paths = {}
    with (HERE/'inputs.csv').open() as manifest:
        for r in csv.DictReader(manifest):
            path = folder/r['name']
            if not path.exists() and fetch:
                path.parent.mkdir(exist_ok=True, parents=True)
                with urlopen(SOURCE+r['name'], timeout=60) as response:
                    data = response.read(int(r['bytes'])+1)
                if hashlib.sha256(data).hexdigest() != r['sha256']:
                    raise ValueError('changed download '+str(path))
                path.write_bytes(data)
            if hashlib.sha256(path.read_bytes()).hexdigest() != r['sha256']:
                raise ValueError('input mismatch '+str(path))
            paths[r['tag']] = path
    return paths


def raw(path):
    times, volts, amps = (array('d') for _ in range(3))
    with gzip.open(path, 'rt') as f:
        rows = csv.reader(f)
        header = next(rows)
        jt, jv = (header.index(k) for k in ['time_s', 'voltage_V'])
        ji = header.index('current_mA') if 'current_mA' in header else None
        for row in rows:
            t = float(row[jt])
            if times and t <= times[-1]:
                raise ValueError('non-increasing source clock')
            times.append(t)
            volts.append(float(row[jv]))
            if ji is not None:
                amps.append(float(row[ji])/1000)
    return times, volts, amps


def uniform(source, origin, duration, rate):
    t, v, a = source
    if t[0] > origin or t[-1] < origin+duration:
        raise ValueError('outside data')
    y, i = array('d'), array('d')
    k = 0
    for j in range(round(duration*rate)+1):
        q = origin+j/rate
        while q > t[k+1]:
            k += 1
        if t[k+1]-t[k] > 1.001:
            raise ValueError('source gap')
        weight = (q-t[k])/(t[k+1]-t[k])
        y.append(v[k]+weight*(v[k+1]-v[k]))
        if a:
            i.append(a[k]+weight*(a[k+1]-a[k]))
    return y, i


def local(y, j, rate):
    """Chronological outer, inner, inner, outer window medians."""
    if rate == 10:
        return (median(y[j-21:j-11]), median(y[j-11:j-1]),
                median(y[j+2:j+12]), median(y[j+12:j+22]))
    if rate == 1:
        return (median(y[j-4:j-2]), median(y[j-2:j]),
                median(y[j+1:j+3]), median(y[j+3:j+5]))
    raise ValueError('unsupported sampling rate')


def jumps(a, b, c, d, rate):
    k = .65 if rate == 10 else .75
    return (b-c, (1+k)*(b-c)+k*(d-a))


def spaced(y, j, rate, step):
    def sample(side):
        stop = j + rate*round(30+side*step/2)
        if stop-59*rate < 0 or stop >= len(y):
            raise ValueError('unsupported long window')
        return median(y[stop-59*rate:stop+1:rate])
    return [sample(side) for side in (-3, -1, 1, 3)]


def windows(x):
    return dict(zip(('outer_before', 'inner_before', 'inner_after', 'outer_after'), x))


def flat(i, j, rate):
    if not i:
        return True  # B2 rest file is voltage and temperature only
    s = i[j-3*rate:j+3*rate+1]
    return max(s)-min(s) < .1


def stairs(y, i, rate):
    """Large ordinary current steps in B4. No annotated resistor edges."""
    if rate != 10:
        raise ValueError('B4 expected at 10 Hz')
    for j in range(21, len(i)-21):
        jump = abs(i[j]-i[j-1])
        if jump < 4 or any(abs(i[k]-i[k-1]) > jump for k in range(j-10, j+11)):
            continue
        before, after = i[j-21:j-1], i[j+2:j+22]
        if max(before)-min(before) >= .1 or max(after)-min(after) >= .1:
            continue
        obs = local(y, j, rate)
        din = median(i[j-11:j-1])-median(i[j+2:j+12])
        if abs(din) >= 4:
            yield dict(seconds=j/rate, delta_A=din, **windows(obs))


def probes(run, origin):
    if run == 'B4':
        for other in ('B3a', 'B3b'):
            for r, start, stop in EVENTS[other]:
                for direction, time in ((1, start), (-1, stop)):
                    yield other, r, direction, time-ORIGIN[other]
    else:
        for r, start, stop in EVENTS[run]:
            for direction, time in ((1, start), (-1, stop)):
                yield run, r, direction, time-origin


def integrate(y, first, last, rate):
    """Trapezoidal exposure in V h."""
    return (.5*(y[first]+y[last])+math.fsum(y[first+1:last]))/(rate*3600)


def scan(y, i, rate):
    """Independent scans. No event time argument. Return NMS peaks above 0.20 mV."""
    guard = max(3*rate, 4)
    by_method = {'pair': [], 'joint': []}
    eligible = 0
    for j in range(guard, len(y)-guard):
        if not flat(i, j, rate):
            continue
        eligible += 1
        a, b, c, d = local(y, j, rate)
        for key, score in zip(by_method, jumps(a, b, c, d, rate)):
            if abs(score) >= .0002:
                by_method[key].append((abs(score), j, score, (b+c)/2))
    for key, candidates in by_method.items():
        taken = bytearray(len(y))
        for magnitude, j, score, volts in sorted(candidates, key=lambda t: (-t[0], t[1])):
            if not taken[j]:
                left, right = max(0, j-30*rate), min(len(y), j+30*rate+1)
                taken[left:right] = bytes([1])*(right-left)
                yield (key, j, score, volts)
    yield ('eligible', eligible, None, None)


def summarize(paths):
    tables = {k: [] for k in ('records', 'known', 'pulses', 'peaks', 'exposure')}
    source = None
    latest = ''
    for run, tag, start, length, hz in RUNS:
        if tag != latest:
            source = raw(paths[tag])
            latest = tag
        y, i = uniform(source, start, length, hz)
        hits = []
        for key, j, score, v in scan(y, i, hz):
            if key == 'eligible':
                tables['records'].append(dict(run=run, origin=start, source_rows=len(source[0]),
                    rate_Hz=hz, n=len(y), eligible=j, charge_Ah=integrate(i, 0, len(i)-1, hz) if i else ''))
                continue
            hits.append((key, j, score, v))
        for key, j, score, v in hits:
            tables['peaks'].append(dict(run=run, method=key, seconds=j/hz, mV=score*1000, V=v))
        if run == 'B4':
            tables['pulses'].extend(stairs(y, i, hz))
        for k, r, sign, time in probes(run, start):
            j = round(time*hz)
            base = dict(run=run, paired=k, ohm=r, sign=sign, seconds=j/hz)
            for shift in range(-2, 3):
                n = j+shift
                if n < 4*hz or n+4*hz >= len(y):
                    raise ValueError('unsupported short window')
                tables['known'].append(dict(**base, spacing_s=0, shift=shift, eligible=int(flat(i, n, hz)),
                                            **windows(local(y, n, hz))))
            if run in ('B2', 'B5'):
                for step in (61, 65, 70, 75):
                    tables['known'].append(dict(**base, spacing_s=step, shift=0, eligible=1,
                                                **windows(spaced(y, j, hz, step))))
        for r, close, opened in EVENTS[run]:
            a, b = (round((x-start)*hz) for x in (close, opened))
            tables['exposure'].append(dict(run=run, ohm=r, seconds=(b-a)/hz, Vh=integrate(y, a, b, hz)))
        print('reduced', run, flush=True)
    return tables


def serialize(rows):
    f = io.StringIO()
    writer = csv.DictWriter(f, list(rows[0]), lineterminator='\n')
    writer.writeheader()
    for r in rows:
        writer.writerow({k: round(v, 10) if isinstance(v, float) else v for k, v in r.items()})
    return f.getvalue()


def report(name, rows, write):
    data = serialize(rows)
    target = HERE / (name+'.csv')
    if write:
        target.write_text(data)
    if data != target.read_text():
        raise ValueError('divergence in '+name)
    print('checked', name, len(rows))


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('folder', type=Path)
    ap.add_argument('--download', action='store_true')
    ap.add_argument('--write', action='store_true')
    args = ap.parse_args()
    for name, rows in summarize(verify(args.folder, args.download)).items():
        report(name, rows, args.write)
