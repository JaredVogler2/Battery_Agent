"""Independent score and time-order checks for A33b using challenge outputs."""
import csv
from collections import defaultdict
from pathlib import Path
from statistics import mean
from challenge import predict

base = Path(__file__).resolve().parent


def read(name):
    with (base/('a33b_'+name+'.csv')).open() as f:
        return list(csv.DictReader(f))


data = read('forecasts')
scores = read('scores')
assert len(data)==1611 and len(scores)==105
for score in scores:
    if score['subset']!='all':
        continue
    groups = defaultdict(lambda:defaultdict(list))
    errors = []
    for r in data:
        if score['arm'] not in ('both',r['arm']):
            continue
        e = float(r[score['method']])-float(r['truth'])
        errors.append(e)
        groups[r['cell']][r['cycle']].append(abs(e))
    assert sum(e>.25 for e in errors)==int(score['high'])
    assert sum(e<-.25 for e in errors)==int(score['low'])
    mae = mean(mean(mean(v) for v in c.values()) for c in groups.values())
    assert abs(mae-float(score['mae']))<2e-9
look = {r['record']:r for r in data}
for r in data:
    if r['prior'] in look:
        assert int(look[r['prior']]['cycle'])+int(r['gap'])==int(r['cycle'])
    change = float(r['change'])
    assert abs(float(r['shifted'])-float(r['position'])-change)<2e-9
    assert abs(float(r['shifted_nearest'])-float(r['nearest'])-change)<2e-9
earlier = [(.125,3.3,4.)]
prior = [(.125,3.25,3.5),(.375,3.,3.)]
v = predict(earlier,prior,2.,1,3.125)
assert v['position']==3 and v['local']==3 and v['nearest']==3.25 and v['shifted']==2
print('Rechecked all paired and separate scores, history gaps, ties and missing-position fallback.')
