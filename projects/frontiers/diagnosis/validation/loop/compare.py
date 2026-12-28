"""Charging and return measurements, with pre-existing discharge controls."""
import argparse
import csv
from collections import defaultdict
from math import log
from statistics import mean
from integrate import UP, HERE, PARENT, SLOTS, write_or_check


def read():
    with (HERE/'landmarks.csv').open() as f:
        rows = {(int(r['cell']), int(r['cycle'])):
                {k: r[k] if k=='group' else float(r[k]) if r[k] else None for k in r}
                for r in csv.DictReader(f)}
    with (PARENT/'contrast/landmarks.csv').open() as f:
        for r in csv.DictReader(f):
            cell = int(r['cell'])
            row = rows[cell, int(r['cycle'])]
            key = 'p'+str(round(float(r['level'])*1000))
            row.update({key+k: float(r[source]) for k, source in zip('qjh', ('d','j','h'))})
    return rows


def profiles(rows, first=False):
    for (cell, n), row in rows.items():
        if n==1:
            continue
        idx = 1 if first else n-1-(n%2)
        while (cell, idx) not in rows and idx > 1:
            idx -= 2
        yield cell, n, rows[cell, idx], row


def label(n):
    return 0. if n%2 else 1000/SLOTS[n//2-1]


def get(row, c, d, q):
    return row[c+q] if c else 0., row[d+q] if d else 0.


def measure(a, b, c=None, d=None):
    """Difference of the signed integrals, and the test exposure."""
    try:
        c0, d0 = get(a, c, d, 'q')
        c1, d1 = get(b, c, d, 'q')
        return (c1-c0)-(d1-d0), sum(get(b, c, d, 'j'))
    except (TypeError, KeyError):
        return None, None


def estimates(a, b, start=3900, stop=3500):
    marker = 'p' if b['group'].startswith('DST') else 'd'
    c, d = 'c'+str(start), marker+str(stop)
    x, j = measure(a, b, c)
    y, k = measure(a, b, None, d)
    ret, exposure = measure(a, b, c, d)
    r = {}

    def put(key, q, u):
        r[key] = q/u if q is not None and u is not None and u>0 else None

    put('charge', x, j)
    put('discharge', y, k)
    put('return', ret, exposure)
    put('input', *measure(a, b, 'call'))
    put('netdiff', *measure(a, b, 'call', 'dall'))
    put('net', b['callq']-b['dallq'], b['callj']+b['dallj'])
    for key, high in [('early', 'c4150'), ('taper', 'ci1200')]:
        xr, jr = measure(a, b, high)
        yes = x is not None and xr is not None
        put(key, x-xr if yes else None, j-jr if yes else None)
        if key=='taper':
            put('end', xr, jr)
    tau = None
    if a['ci900h'] is not None and a['ci600h'] is not None:
        tau = (a['ci900h']-a['ci600h'])/log(1.5)
    put('corrected', x, j+4.2*tau if x is not None and tau is not None else None)

    for name, high in [('span', 4000), ('same', start)]:
        xr, jr = measure(a, b, None, marker+str(high))
        yes = y is not None and xr is not None
        put(name, y-xr if yes else None, k-jr if yes else None)
    if marker == 'p':
        try:
            r['time'] = (640 if '523' in b['group'] else 720)*(
                (a[d+'h']-a['p4000h'])-(b[d+'h']-b['p4000h']))/(b[d+'j']-b['p4000j'])
        except KeyError:
            r['time'] = None
    else:
        r['time'] = None
    return r, dict(dq_in=x, j_in=j, dq_out=y, j_out=k, tau_h=tau)


def summary(rows, key):
    obs = [(v, n, i) for i, n, row in rows if (v:=row[key]) is not None]
    strong = [(v-label(n), i, n) for v,n,i in obs if label(n)>=10]
    small = [(v-label(n), i, n) for v,n,i in obs if label(n)<10]
    blank = [v for v,n,i in obs if not label(n)]
    return dict(n=len(obs), large=len(strong), ordinary=len(blank),
                MAE=mean(abs(v-label(n)) for v,n,i in obs) if obs else None,
                MAE_10=mean(abs(v) for v,_,_ in strong) if strong else None,
                bias_10=mean(v for v,_,_ in strong) if strong else None,
                MAE_0=mean(abs(v) for v in blank) if blank else None,
                max_10=max((abs(v) for v,_,_ in strong), default=None),
                max_err=max((abs(v-label(n)) for v,n,i in obs), default=None),
                FP=sum(v+label(n)>=10 for v,_,n in small),
                miss=sum(v+label(n)<10 for v,_,n in strong))


def comparisons(rows, first=False):
    for i,n,a,b in profiles(rows, first):
        val,extra = estimates(a,b)
        yield dict(cell=i, cycle=n, ref=int(a['cycle']), protocol=b['group'],
                   target=label(n), **val, **extra)


def scores(data):
    groups=defaultdict(list)
    for row in data:
        groups[row['protocol']].append((row['cell'], row['cycle'], row))
    for group, part in groups.items():
        for key in estimates_keys:
            yield dict(protocol=group, method=key, **summary(part,key))


estimates_keys = ('charge','corrected','early','taper','end','input',
                  'return','discharge','span','same','time','netdiff','net')


def sweep(rows):
    for start in UP:
        tests=defaultdict(list)
        for i,n,a,b in profiles(rows):
            entry,_=estimates(a,b,start)
            tests[b['group']].append((i,n,entry))
        for group,part in tests.items():
            for key in ('charge','corrected','early','taper','return','same'):
                yield dict(protocol=group, method=key, start=start, **summary(part,key))


def verify(write=False):
    rows = read()
    out = list(comparisons(rows))
    write_or_check('cases.csv', out, write)
    write_or_check('scores.csv', scores(out), write)
    write_or_check('fixed.csv', scores(comparisons(rows, True)), write)
    write_or_check('entry.csv', sweep(rows), write)


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write', action='store_true')
    verify(parser.parse_args().write)
