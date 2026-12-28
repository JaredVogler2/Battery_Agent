"""Private A33b. Use only with the paired study input files, outside version control."""
import argparse
from collections import defaultdict
from pathlib import Path
from statistics import mean
from bisect import bisect_left
import cycling_energy
from capacity_extract import extract, prefix
from capacity_pairs import inventory, measured, histories

ROOT = Path(__file__).resolve().parent
cycling_energy.ROOT = ROOT


def grid(curve):
    out = []
    q = .125
    while q<curve[-1][0]:
        j = bisect_left(curve,q,key=lambda x:x[0])
        a,_,v = curve[j-1]
        b,_,u = curve[j]
        out.append((q,v+(q-a)*(u-v)/(b-a),curve[-1][1]-prefix(curve,q)))
        q += .25
    if not out:
        raise ValueError('no common reference')
    return out


def predict(earlier,prior,ratio,j,voltage):
    first = prior[0][2]
    shift = (first-earlier[0][2])*ratio
    last = prior[j][2] if j<len(prior) else 0.
    distances = [abs(x[1]-voltage) for x in prior]
    nearest = mean(p[2] for d,p in zip(distances,prior) if d==min(distances))
    local = last + ratio*(last-earlier[j][2]) if j<min(len(prior),len(earlier)) else last
    return dict(position=last,shifted=last+shift,nearest=nearest,shifted_nearest=nearest+shift,
                local=local,change=shift)


def estimates(rows,curves):
    for visits in histories(rows):
        for old,prev,test in zip(visits,visits[1:],visits[2:]):
            assert old['end']<prev['start']<prev['end']<test['start']
            gap = test['cycle']-prev['cycle']
            ratio = gap/(prev['cycle']-old['cycle'])
            for arm in ('a','b'):
                a,b,c = (grid(curves[r['record'],arm]) for r in (old,prev,test))
                for j,(q,v,w) in enumerate(c):
                    yield dict(cell=test['cell'],cycle=test['cycle'],record=test['record'],arm=arm,
                               prior=prev['record'],older=old['record'],previous_gap=prev['cycle']-old['cycle'],
                               gap=gap,grid_change=len(c)-len(b),delivered_Ah=q,voltage=v,truth=w,
                               **predict(a,b,ratio,j,v))


def stats(rows):
    groups = defaultdict(list)
    for r in rows:
        for arm in ('both',r['arm']):
            for tag in ('all',r['cell'],'gap'+str(r['gap'])):
                groups[arm,tag].append(r)
    for (arm,tag),seq in groups.items():
        controls = {}
        for method,control in [('position',None),('nearest',None),('shifted','position'),
                               ('shifted_nearest','nearest'),('local','position')]:
            errors = defaultdict(lambda:defaultdict(list))
            for r in seq:
                errors[r['cell']][r['record']].append(r[method]-r['truth'])
            def balance(fn):
                return mean(mean(mean(map(fn,z)) for z in f.values()) for f in errors.values())
            es = [r[method]-r['truth'] for r in seq]
            unique = {(r['record'],r['arm']):r['grid_change'] for r in seq}
            high,low,peak = sum(e>.25 for e in es),sum(e<-.25 for e in es),max(map(abs,es))
            mae = balance(abs)
            ok = gain = ''
            if control:
                m,u,l,p = controls[control]
                gain = 100*(1-mae/m)
                ok = mae<=.8*m and high<=u and low<=l and peak<=p
            controls[method] = (mae,high,low,peak)
            worst = max(seq,key=lambda r:abs(r[method]-r['truth']))
            yield dict(arm=arm,subset=tag,method=method,visits=sum(len(v) for v in errors.values()),
                       series=len(unique),points=len(es),increases=sum(n>0 for n in unique.values()),
                       decreases=sum(n<0 for n in unique.values()),mae=mae,bias=balance(float),
                       high=high,low=low,lo=min(es),hi=max(es),worst=worst['record']+worst['arm'],
                       worst_Ah=worst['delivered_Ah'],gain_pct=gain,passes=ok)


def run(raw,write=False):
    _,curves = extract(raw)
    pairs = [measured(p,'integral') for p in inventory() if p['clean']]
    results = list(estimates(pairs,curves))
    for name,data in [('forecasts',results),('scores',list(stats(results)))]:
        cycling_energy.artifact(name,data,write,'a33b')
    print('Checked',len(results),'capacity landmarks and 5 methods.')


if __name__=='__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--raw',type=Path,required=True)
    p.add_argument('--write',action='store_true')
    args = p.parse_args()
    run(args.raw,args.write)
