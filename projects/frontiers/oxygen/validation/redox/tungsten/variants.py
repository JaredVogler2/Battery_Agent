"""Additional control searches that do not require tungsten in the record."""
import argparse
import csv
from pathlib import Path
import re
from literature import HERE, scan


def controls(title, claims=''):
    x = ' '.join(((title or '')+' '+(claims or '')).lower().replace('-', ' ').split())
    out = []
    if 'lithium' not in x or not any(k in x for k in
                ('oxide', 'positive electrode', 'cathode', 'manganese', 'battery')):
        return out
    if 'spinel' in x and ('mn' in x or 'manganese' in x):
        if any(k in x for k in ('layered','lithium rich','manganese rich','li rich',
                                'excess lithium','lithium excess','overlithiated')):
            if any(k in x for k in ('coat','surface','shell','core')):
                out.append('surface')
    if 'wash' in x and any(k in x for k in ('positive electrode', 'cathode', 'lithium metal oxide')):
        if any(k in x for k in ('filtrate','wash water','wash solution','washing solution',
                                'washing liquid','washing water','washing fluid','supernatant',
                                'leachate','effluent','liquid phase','mother liquor')):
            if any(k in x for k in ('concentration','amount of lithium','amount of residual',
                                    'content of lithium','conductivity',' ph ','ph of',' ph,',
                                    'titration','end point','endpoint','repeat','monitor','ratio')):
                out.append('solution')
    if 'vacan' in x and ('mn' in x or 'manganese' in x or 'layered' in x):
        if re.search(r'lithium.{0,18}vacan|li .{0,7}vacan|vacan.{0,18}lithium|vacan.{0,12}li\b', x):
            if 'cathod' in x or 'positive electrode' in x or 'transition metal' in x:
                out.append('Li')
    return out


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('cache', type=Path)
    p.add_argument('--keep', type=Path)
    p.add_argument('--write', action='store_true')
    a = p.parse_args()
    dest = HERE/'variants.csv'
    records = [['shard','publication','published','priority','claims','tests','sha256','title']]
    records.extend(scan(a.cache, a.keep, controls))
    if a.write:
        with dest.open('w', newline='') as f:
            csv.writer(f, lineterminator='\n').writerows(records)
    with dest.open() as f:
        if list(csv.reader(f)) != records:
            raise ValueError('variant screen changed')
    print('matches', len(records)-1)
