"""Re-extract aggregate research statistics from the three published workbooks."""
import argparse
import csv
import hashlib
import json
from itertools import permutations
from math import fsum
from pathlib import Path
import statistics as st
from urllib.request import urlopen

import inventory as inv

HERE = Path(__file__).resolve().parent
LABELS = ("PV", "PV_Li", "PP", "PP_Li")
NOMINAL = 4e-4 * 0.534 * 3860 / 0.011  # dense Li equivalent, conditional
WINDOWS = (1, 2, 3, 5, 10, 20, 30, 40, 50, 60, 70, 80, 90, 100)


def materialize(path, download):
    path.mkdir(parents=True, exist_ok=True)
    with (HERE / "sources.csv").open() as f:
        for r in csv.DictReader(f):
            if not r['file'].endswith('.xlsx'):
                continue
            p = path / r["file"]
            if p.exists():
                raw = p.read_bytes()
            elif download:
                with urlopen(r["url"], timeout=90) as u:
                    raw = u.read(int(r["bytes"]) + 1)
            else:
                raise FileNotFoundError(p)
            if hashlib.sha256(raw).hexdigest() != r["sha256"]:
                raise ValueError("hash mismatch " + str(p))
            if not p.exists():
                p.write_bytes(raw)


def columns(path, names):
    import openpyxl
    w = openpyxl.load_workbook(path, read_only=True, data_only=True)
    try:
        return {k: list(zip(*w[f"Supplementary Fig. {k}" if type(k) is int else k].values))
                for k in names}
    finally:
        w.close()


def num(q):
    return type(q) in (int, float)


def pair(cols, j):
    return [(q, v) for q, v in zip(*cols[j:j+2]) if num(q) and num(v)]


def cut(trace, stop):
    """First descending crossing, integrated to linearly interpolated endpoint."""
    assert trace[0][0] == 0 and trace[0][1] > stop
    terms = []
    for (a, x), (b, y) in zip(trace, trace[1:]):
        assert b >= a
        if y <= stop:
            q = a + (b - a) * (x - stop) / (x - y)
            terms.append((q - a) * (x + stop) / 2)
            return q, fsum(terms)
        terms.append((b - a) * (x + y) / 2)
    raise ValueError("cutoff absent")


def formation(t):
    traces = {}
    for j in range(0, 12, 2):
        v = pair(t[15], j)
        reset, = [k for k in range(1, len(v)) if v[k][0] < v[k-1][0]]
        traces[chr(65+j)] = (v[:reset], v[reset:])
    duplicates = {}
    for sample, offset in [('C', 0), ('I', 4)]:
        for side, tag in enumerate(('in', 'out')):
            x, y = traces[sample][side], pair(t['Fig. 3b'], offset + 2*side)
            assert len(x) == len(y)
            duplicates[sample + '_' + tag] = [len(x)] + [
                max(abs(a[j]-b[j]) for a, b in zip(x, y)) for j in range(2)]
    traces["pre"] = pair(t["Fig. 6e"], 0), pair(t["Fig. 6e"], 2)
    summary = []
    for key, (charge, discharge) in traces.items():
        d, e = cut(discharge, 2.5)
        q, upper = charge[-1]
        summary.append(dict(key=key, I=q, Vhigh=upper, Vlow=discharge[-1][1],
                            native_D=discharge[-1][0], D25=d, Whkg25=e,
                            D30=cut(discharge, 3)[0], D35=cut(discharge, 3.5)[0],
                            D38=cut(discharge, 3.8)[0], D40=cut(discharge, 4)[0]))
    return dict(first=summary, repeated=duplicates)


def profiles(t):
    out = {}
    a, b, c = t["Fig. 3d"][:3]
    s, m = t[17], t[18]
    assert s[0][2:] == m[0][2:]
    assert all(num(x) for col in (*s, *m) for x in col[2:])
    out['ndp_duplicate'] = [sum(x == y for x, y in zip(s[2][2:], m[1][2:])), len(s[2])-2]
    ix = [k for k, z in enumerate(a) if num(z) and 0 <= z <= 4]
    out["ndp_0to4"] = dict(points=len(ix), upper_label_C=sum(c[k] > b[k] for k in ix),
                            mean1e21=[st.mean(z[k] for k in ix)/1e21 for z in (b,c)],
                            pearson_Ucc=[st.correlation([z[k] for k in ix], [s[1][k] for k in ix])
                                         for z in (b, c)])
    for j, key in enumerate(('U', 'M')):
        y = pair(t['Fig. 3e'], 2*j)
        gc = []
        for l, h in [(.533, .624), (.544, .613), (.549, .608)]:
            v = [(x, q) for x, q in y if l <= x <= h]
            (x0, z0), (x1, z1) = v[0], v[-1]
            assert x0 == l and x1 == h
            def baseline(r):
                return z0 + (r-x0)*(z1-z0)/(x1-x0)
            peak = next(q for x, q in v if x == .576) - baseline(.576)
            area = fsum((b-a)*(p + q - baseline(a) - baseline(b))/2
                        for (a,p), (b,q) in zip(v, v[1:]))
            gc.append([l, h, peak, area])
        i, d, end = [pair(t[19], 6*j + n)[-1][0] for n in (0,2,4)]
        out[key] = dict(gc_window_peak_area=gc, allocation=t['Fig. 3e'][6+j][2:5],
                        cc_cv=[i,d,end], hold_pct=100*(end-d)/i,
                        fig3c_ice=t['Fig. 3c'][1][1+j])
    return out


def li_match(t):
    """S47 paired with S48 as unordered groups, because headers conflict."""
    curves = [pair(t[47], k) for k in range(29, 49, 2)]
    charge = [y[-1][0] for y in curves if y[-1][1] == 4.3]
    discharge = [y[-1][0] for y in curves if y[-1][1] == 2.5]
    assert len(charge) == len(discharge) == 5
    points = [pair(t[48], j)[0] for j in range(1, 10, 2)]
    distances = {}
    for branch in ('D', 'I'):
        ii, dd = zip(*(inv.from_ce(*v, branch) for v in points))
        def best(x, y):
            return min(max(abs(a-b) for a, b in zip(x,z)) for z in permutations(y))
        distances[branch] = (best(ii,charge), best(dd,discharge))
    return distances


def rates(t):
    assert [(k, q) for k, q in enumerate(t[35][1][2:], 1) if q is not None] == [
        (1,.1),(4,.2),(9,.5),(14,1),(19,1.5),(24,2),(29,3),(34,.5)]
    records, checks = [], []
    for n, columns_, names, first in [(35, (5,2), ('bare','Al'), 2),
                                       (48, (1,3,5,7,9), ('Zn','Mg','P','Ta','Bi'), 4)]:
        for j, key in zip(columns_, names):
            v = pair(t[n], j)
            assert v == list(zip(*t[n][j:j+2]))[first:first+len(v)]
            if n == 48:
                assert list(t[n][0][4:4+len(v)]) == list(range(1, len(v)+1))
            a = 13 if n == 35 else 14
            b, c = a + 20, a + 21
            for branch in ('D', 'I'):
                pairs = [inv.from_ce(q,e,branch) for q,e in v]
                box = [inv.corners(q,e,.5,.5,(branch,)) for q,e in v]
                records.append(inv.excursion(key,pairs,box,a,c,'Li_'+branch))
                if branch != 'D':
                    continue
                both = [inv.corners(q,e,.5,.5,('I','D')) for q,e in v]
                B, low, high = inv.histories(pairs, cap=230)
                r = lambda k: [B[k]-high[k], B[k]-low[k]]
                end = min(400,len(v))
                late = inv.bounds(box,50,end)
                early = inv.bounds(both,1,b)
                # Misaligned CE values are destructive controls. q still denotes D.
                lag = [v[c-1][0]*(1-100/v[c-1+s][1]) for s in (-1,1)]
                # Endpoint release stress. E_(b:c) lower vs W_(a:b) upper.
                full = inv.diagnose(inv.excursion(key,pairs,both,a,c,'mixed'))
                checks.append(dict(key=key, cycles=len(v), B1=B[1], I1=pairs[0][0],
                    D1=pairs[0][1], R1=r(1), Ra=r(a), Rb=r(b), Rc=r(c),
                    R_after5=r(a+5), G1b=pairs[0][1]-pairs[b-1][1]+B[1]-B[b],
                    G1b_mixed=early['G'], Gb_mixed=inv.bounds(both,a,b)['G'],
                    threshold_mixed=full['threshold_low'], CEshiftE=lag,
                    late_end=end, G50late=pairs[49][1]-pairs[end-1][1]+B[50]-B[end],
                    G50late_box=late['G'],
                    B1box=[min(i-d for i,d in box[0]), max(i-d for i,d in box[0])]))
    return dict(excursions=records, rate_checks=checks, branch_max_errors=li_match(t))


def zhang(t):
    z = list(zip(*t["Fig. 5d"]))[1:]
    assert [v[0] for v in z] == list(range(1,162))
    pairs = [(i,d) for _,i,d,e in z]
    box = [inv.both_channels(i,d,e) for _,i,d,e in z]
    out = []
    for c in range(82, 153, 10):
        a = 153 - c
        out.append(inv.excursion(f'Z{c}',pairs,box,a,c,'Zhang'))
    return out


def half_control(t):
    """Jun S39. Panel a uses the descending capacity coordinate on return."""
    result = {}
    for key,j,k in [('PP',4,13),('PP_Li',8,17)]:
        y, d = pair(t[39], j), pair(t[39], j+2)
        i_si, d_si = (pair(t[39], v)[-1][0] for v in (k,k+2))
        i_a, d_a = y[-1][0], d[0][0] - d[-1][0]
        assert y[-1][0] == d[0][0]
        result[key] = dict(I_areal=i_a, D_areal=d_a, I_Si=i_si, D_Si=d_si,
                           implied_mg_cm2_in=1000*i_a/i_si,
                           implied_mg_cm2_out=1000*d_a/d_si)
    return result


def one_time_witnesses(pairs, p, B, hi):
    """Two indistinguishable pairs of paths with one known state (cycles 10 or 100)."""
    out = {}
    for k, target in ((10,30), (100,90)):
        ends = []
        for losing in (False, True):
            at10 = p+B[k]-target-(hi[k]-hi[10] if losing else 0)
            assert 0 <= at10 <= hi[10]
            L = [z*at10/hi[10] for z in hi[:11]]
            L.extend(at10+(z-hi[10] if losing else 0) for z in hi[11:])
            for n,(i,d) in enumerate(pairs,1):
                r = p+B[n]-L[n]
                assert -1e-8 <= L[n]-L[n-1] <= i+1e-8
                assert r >= -1e-8 and r+d <= 313.6
            assert abs(p+B[k]-L[k]-target) < 1e-7
            ends.append([p+B[10]-L[10], p+B[100]-L[100], L[100]-L[10]])
        out[str(k)] = ends
    return out


def jun(t):
    x = t[40]
    arms, all_b, dd, ii = [], [], [], []
    for key, j, k in zip(LABELS,(0,4,16,20),(9,12,25,28)):
        curve_in, curve_out = pair(x,j), pair(x,j+2)
        y = list(zip(*x[k:k+3]))[3:103]
        assert [v[0] for v in y] == list(range(1,101))
        pairs = [inv.from_ce(q,ce) for _,q,ce in y]
        assert abs(curve_in[-1][0]-pairs[0][0]) < .001
        assert abs(curve_out[-1][0]-pairs[0][1]) < .001
        p = NOMINAL if key.endswith("_Li") else 0
        B, lo, hi = inv.histories(pairs, p, cap=1.6*196)
        all_b.append(B[1:])
        dd.append([d for _,d in pairs])
        ii.append([i for i,_ in pairs])
        box = {}
        for dce in (.00005, .01, .05, .1):
            pts = [inv.corners(q,ce,.00005,dce) for _,q,ce in y]
            box[f"{dce:g}"] = inv.bounds(pts,10,100)
        witnesses = one_time_witnesses(pairs,p,B,hi) if p else {}
        arms.append(dict(key=key, P=p, high_V=curve_in[-1][1], witnesses=witnesses,
                         peak_demand=p+max(B[n]+d for n,(_,d) in enumerate(pairs,1)),
                         max_L100=hi[100], min_L100=lo[100], B10=B[10], B100=B[100],
                         I1=curve_in[-1][0], D1=curve_out[-1][0], B1=B[1],
                         W_hi_sink_path=hi[100]-hi[10], boxes=box))
    development = []
    for n in range(100):
        jj = [[r[n] for r in z] for z in (ii,dd,all_b)]
        def interaction(v):
            return v[1]-v[0]-(v[3]-v[2])
        step = dict(cycle=n+1, GI=interaction(jj[0]), GD=interaction(jj[1]),
                    GB=interaction(jj[2]), pre_gap=jj[2][1]-jj[2][3])
        if n+1 in WINDOWS:
            step.update(I=jj[0], D=jj[1], B=jj[2])
        development.append(step)
    transitions = {key:[n+1 for n in range(1,len(development))
                        if development[n][key]*development[n-1][key] < 0]
                   for key in ('GI','GD','GB','pre_gap')}
    return dict(arms=arms, changes=transitions, half=half_control(t), series=[s for s in development if 'I' in s])


def rounded(t):
    if isinstance(t, dict):
        return {k:rounded(v) for k,v in t.items()}
    if isinstance(t, (list, tuple)):
        return [rounded(v) for v in t]
    return round(t,9) if isinstance(t,float) else t


def extract(path):
    t = columns(path / "hal.xlsx", ['Fig. 3b','Fig. 3c','Fig. 3d','Fig. 3e','Fig. 6e',
                                   15,17,18,19,35,47,48])
    r = rates(t)
    r['excursions'] += zhang(columns(path/'11761052.xlsx', ['Fig. 5d']))
    r['formation'] = formation(t)
    r['profiles'] = profiles(t)
    r['jun'] = jun(columns(path / '12774888.xlsx', [39,40]))
    return rounded(r)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory', type=Path)
    parser.add_argument('--download', action='store_true')
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args()
    materialize(args.directory, args.download)
    result = extract(args.directory)
    p = HERE / 'statistics.json'
    if args.write:
        p.write_text(json.dumps(result, indent=2) + '\n')
    else:
        assert result == json.loads(p.read_text()), "statistics changed"
    print('Three workbooks verified. All statistics reproduced.')


if __name__ == '__main__':
    main()
