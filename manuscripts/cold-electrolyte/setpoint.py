"""Hold every other selection fixed. Change only Y053 at one cold temperature."""
from argparse import ArgumentParser
from itertools import permutations
from math import log10

from audit import HERE, SOURCE, encode, require
from priority import rawdata, build, fit, predict


def vary(records, tables, t, positions):
    # Only one group changes. All reduced group sizes, hence all interim
    # random draws, stay the same. Final group sizes can change downstream draws.
    src = tables[1].copy()
    src[132] = src[132].copy()
    src[132][t] = [records[132][2][t][i] for i in positions]
    prelim = fit(records, src, 50)[132]
    final = tables[2].copy()
    final[132] = {}
    for key, vs in src[132].items():
        final[132][key] = [v for i,v in enumerate(vs)
                           if any(i!=j and abs(log10(v/w))<=.1 for j,w in enumerate(vs))
                           and abs(log10(v)-predict(prelim,key))<.15]
    out = fit(records, final, 50)
    require(all(out[n][2] <= -2.5 for n in (132,133)), 'Focal fit excluded')
    x,y = [1000*10**predict(out[n],-20) for n in (132,133)]
    return dict(changed_A_setpoint=t, A_positions=' '.join(map(str,positions)),
                A_upper_minus20=sum(v>=.00125 for v in src[132][-20]),
                A_kept_minus20=len(final[132][-20]), A_kept_minus10=len(final[132][-10]),
                A_kept_zero=len(final[132][0]), B_kept_minus20=len(final[133][-20]),
                Y053_mS_cm=f'{x:.9f}', Y058_mS_cm=f'{y:.9f}',
                A_minus_B=f'{x-y:.9f}', A_higher=int(x>y))


def verify(write=False):
    records = rawdata(SOURCE)
    tables = build(records)
    rows = []
    for t, target in [(-20,102), (-10,78), (0,60)]:
        block = [vary(records, tables, t, ix) for ix in permutations(range(6),3)]
        require(sum(r['A_higher'] for r in block)==target, 'Unexpected sensitivity')
        print('A positions changed at',t,'| A higher',target,'of 120')
        rows.extend(block)
    path = HERE/'setpoint.csv'
    raw = encode(rows).encode('ascii')
    if write:
        path.write_bytes(raw)
    require(raw == path.read_bytes(), 'Stale setpoint table')


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--write', action='store_true')
    verify(parser.parse_args().write)
