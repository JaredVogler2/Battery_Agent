"""Extract matched full constant-current and constant-power steps from Basytec text."""
from itertools import groupby
import csv
import sys
from fetch import traces

RATES = [.1, .2, 1/3, .5, 2/3]
LINES = {34:'CC', 38:'CP', 53:'CC', 57:'CP'}
FIELDS = ['model','cell','nominal_Wh','mode','rate','repeat','charge_h','discharge_h',
          'input_Wh','output_Wh','input_Ah','output_Ah','peak_C','max_integral_error']


def step(rows, curve=None):
    t = energy = 0.
    peak = -100.
    for row in rows:
        if curve is not None:
            curve.append((float(row[12]), float(row[15])))
        now = float(row[3])
        if now < t:
            raise ValueError('time reversal')
        energy += (now-t)*float(row[6])*float(row[7])
        t = now
        peak = max(peak, float(row[17]))
    wh = float(row[15])
    return t, wh, float(row[12]), peak, abs(energy/wh-1)


def extract(file, curves=None):
    model = {'CY':'Na_HP','HAIDI':'LFP','Sh':'Na_HE'}[file.name.split('_')[0]]
    with file.open(encoding='latin1') as stream:
        header = {}
        for line in stream:
            if line.startswith('~Time'):
                cols = line.rstrip().split('\t')
                assert [cols[i] for i in (3,4,6,7,12,15)] == [
                    't-Step[h]','Line','U[V]','I[A]','Ah-Step','Wh-Step']
                break
            key, _, value = line[1:].partition(':')
            header[key] = value.strip()
        ah = float(header['Nominal battery capacity [Ah]'])
        nominal = ah*float(header['Nominal battery voltage [V]'])
        serial = header['Battery serial']
        steps = groupby(csv.reader(stream, delimiter='\t'), lambda row: int(row[4]))
        counts = dict(CC=0, CP=0)
        for line, data in steps:
            if line not in LINES:
                continue
            mode = LINES[line]
            curve = None
            if curves is not None and mode == 'CP' and counts[mode] % 2 == 0:
                curve = [(0., 0.)]
                curves.append(curve)
            ch = step(data, curve)
            next_line, data = next(steps)
            assert next_line == line+1
            dis = step(data)
            idx = counts[mode]
            rate = RATES[idx//2]
            for s, sign in [(ch, 1), (dis, -1)]:
                measured = s[1]/nominal if mode == 'CP' else s[2]/ah
                assert abs(sign*measured/s[0]/rate-1) < .02, (file, line, rate, measured/s[0])
                assert s[4] < .005, (file, line, s)
            yield [model, serial, nominal, mode, round(rate,6), idx%2+1,
                   ch[0], dis[0], ch[1], -dis[1], ch[2], -dis[2],
                   max(ch[3],dis[3]), max(ch[4],dis[4])]
            counts[mode] += 1
            if counts == dict(CC=10, CP=10):
                return
        raise ValueError('incomplete trace')


if __name__ == '__main__':
    rows = [row for file in traces(sys.argv[1]) for row in extract(file)]
    assert len(rows) == 240
    with open('results/cycles.csv','w',newline='') as f:
        writer = csv.writer(f,lineterminator='\n')
        writer.writerow(FIELDS)
        writer.writerows(rows)
