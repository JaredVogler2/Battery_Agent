"""Convert the selected Capkova windows into exact integer clocks and voltages."""
import argparse
import csv
from decimal import Decimal
from io import StringIO
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
T = 10000   # ticks per second
M = 10      # voltage counts per mV
GRID = 30*T
sys.path.insert(0, str(HERE.parent))
import records
import timing


def extract(cache):
    data = records.trace(records.read(cache, 1))
    yield ['cycle','tick_100us','voltage_100uV']
    for row in timing.read('times'):
        a, b = [int(row[key])-2 for key in ('row_start','row_end')]
        records.check(data[a][0] == Decimal(row['start_s']) and
                      data[b][0] == Decimal(row['end_s']), 'wrong clock')
        for j in range(a, b+1):
            ticks = (data[j][0]-data[a][0])*T
            records.check(ticks == int(ticks), 'unknown time precision')
            yield [row['cycle'],int(ticks),data[j][1]]


def save(name, rows, write):
    stream = StringIO()
    writer = csv.writer(stream,lineterminator='\n')
    writer.writerows(rows)
    dest = HERE/(name+'.csv')
    if write:
        dest.write_text(stream.getvalue())
    records.check(stream.getvalue() == dest.read_text(),name+' has changed')


def curves():
    data = {}
    with (HERE/'windows.csv').open() as f:
        r = csv.reader(f)
        records.check(next(r) == ['cycle','tick_100us','voltage_100uV'], 'fields')
        for row in r:
            i,t,v = map(int,row)
            data.setdefault(i,[]).append((t,v))
    records.check(list(data)==list(range(1,21)), 'cycle order')
    for row in timing.read('times'):
        series = data[int(row['cycle'])]
        records.check(len(series) == int(row['row_end'])-int(row['row_start'])+1, 'rows')
        records.check(series[0][0] == 0 and series[-1][0]==T*Decimal(row['duration_s']),
                      'window')
        records.check(all(q[0]>p[0] for p,q in zip(series,series[1:])), 'order')
        records.check(series[-1][1] <= 15000 < min(x[1] for x in series[:-1]), 'cutoff')
    return data


def jitter(data):
    yield ['cycle','samples_before_cutoff','min_offset_s','max_offset_s','final_gap_s']
    for i, series in data.items():
        errors = [t-j*GRID for j,(t,v) in enumerate(series[:-1])]
        values = (min(errors),max(errors),series[-1][0]-series[-2][0])
        records.check(max(map(abs,errors)) <= 1260 and
                      (len(series)-2)*GRID < series[-1][0] < (len(series)-1)*GRID,
                      'index clock invalid')
        yield [i,len(errors),*(f'{x/T:.4f}' for x in values)]


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('cache',type=Path)
    p.add_argument('--write',action='store_true')
    a=p.parse_args()
    save('windows',extract(a.cache),a.write)
    save('jitter',jitter(curves()),a.write)
