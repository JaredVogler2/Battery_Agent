"""Exploratory check on all rests excluding zero drift at ±100 microvolts."""
import csv
import io
import json
from diagnosis import ROOT, traces, load, search, excluded, feasible


def candidates():
    # Use the earlier project's 200 mV baseline independently of our solver.
    return {int(row['id']) for row in load('compatibility_cases')
            if row['cap'] == '200' and row['u100'] == 'excluded'}


def propose():
    fail = candidates()
    data = []
    for i, _, t, y in traces():
        if i not in fail:
            continue
        opt, err, c = search(t, y, True)
        if err > .1:
            data.append([i, None, [], c])
            continue
        low, high = 0, round(10*opt)
        while low+1 < high:
            mid = (low+high)//2
            z = [v+mid*n for v, n in zip(y, t)]
            modes, _ = search(t, z)
            if feasible(t, z, modes, 100):
                high = mid
            else:
                low = mid
        modes, _ = search(t, [v+high*n for v, n in zip(y, t)])
        _, c = search(t, [v+low*n for v, n in zip(y, t)])
        data.append([i, high, modes, c])
    (ROOT/'alternatives.json').write_text(json.dumps(data)+'\n')


def check():
    store = json.loads((ROOT/'alternatives.json').read_text())
    fail = candidates()
    if len(fail) != 14 or [w[0] for w in store] != sorted(fail):
        raise ValueError('cohort')
    cap302 = {int(r['id']):r['u100'] for r in load('compatibility_cases') if r['cap']=='302'}
    data = io.StringIO()
    writer = csv.writer(data, lineterminator='\n')
    writer.writerow(['id','file','any_drift','min_exceeds_mV_h','min_at_most_mV_h','zero_drift_C14_cap302'])
    for i, name, t, y in traces():
        if i not in fail:
            continue
        _, d, terms, c = store.pop(0)
        if any(type(x) is not int for x in c+[v for pair in terms for v in pair]):
            raise ValueError('noninteger witness')
        if d is None:
            if sum(w*n for w, n in zip(c, t)) < 0 or not excluded(t, y, c, 100):
                raise ValueError('all-drift exclusion failed', i)
            writer.writerow([i, name, 'out', '', '', cap302[i]])
        else:
            if type(d) is not int or d < 1:
                raise ValueError('invalid drift')
            if not feasible(t, [v+d*n for v,n in zip(y,t)], terms, 100):
                raise ValueError('upper endpoint failed', i)
            if not excluded(t, [v+(d-1)*n for v,n in zip(y,t)], c, 100):
                raise ValueError('lower endpoint failed', i)
            writer.writerow([i, name, 'fit', (d-1)/10, d/10, cap302[i]])
    return data.getvalue()


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--search', action='store_true')
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args()
    if args.search:
        propose()
    table = check()
    path = ROOT/'alternatives.csv'
    if args.write:
        path.write_text(table)
    elif table != path.read_text():
        raise ValueError('stale alternatives')
    print(table)
