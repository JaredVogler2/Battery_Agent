"""Targeted comparison to dynamic series and parallel battery structures."""
import argparse
import csv
import json
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parents[5]/'research'/'patents'/'international'


def tags(title, claims=''):
    t = (title or '').lower().replace('-', ' ')
    x = t+' '+(claims or '').lower().replace('-', ' ')
    if not any(k in x for k in ('batter','storage cell','electrochemical cell','energy storage',
                               'power storage','secondary cell','accumulator')):
        return []
    out = []
    if ('reconfigur' in t or 'series parallel' in t or 'parallel series' in t
            or 'variable voltage' in t or 'switchable voltage' in t or 'multi voltage' in t):
        out.append('title')
    if 'series' in x and 'parallel' in x and 'switch' in x and 'voltage' in x:
        def has(expression):
            return re.search(expression, x)
        series = has(r'(?:number|quantity|count) of [^,.;]{0,70}series|'
                     r'series (?:count|number|connection number)|'
                     r'series connected [^.;]{0,50}(?:number|quantity)|'
                     r'number of [^,.;]{0,60}parallel')
        if series:
            out.append('count')
        change = (has(r'reconfigur|switch.{0,60}(?:arrangement|configuration|connection)|'
                      r'change.{0,60}(?:arrangement|configuration|connection|state)|'
                      r'connect.{0,50}either in (?:series|parallel)')
                  and has(r'discharg|supplying power|output voltage|driving voltage|load voltage'))
        if change:
            if has(r'(?:constant|desired|target|regulated|predetermined|threshold|'
                   r'minimum|maximum|specified|allowable|range of) (?:[\w]+ ){0,2}voltage|'
                   r'voltage (?:range|level|threshold|window)'):
                out.append('control')
            if has(r'third (?:switching |connection |battery |cell |output |operating )?'
                   r'(?:mode|configuration|state|topology|arrangement|voltage level)|'
                   r'three (?:distinct |different )?(?:voltages|configurations|states|modes)'):
                out.append('three')
            if 'equaliz' in x or 'equalis' in x or 'inrush' in x or 'balanc' in x:
                out.append('balance')
    return out


def scan(cache, keep, selector=tags):
    sys.path.insert(0, str(SOURCE))
    from catalog import records
    from screen import checked, signature
    with (SOURCE/'counts.csv').open() as f:
        expected = {(int(r['shard']), r['country']): int(r['triaged']) for r in csv.DictReader(f)}
    if keep:
        keep.mkdir(parents=True, exist_ok=True)
    for k in range(13):
        checked(cache, k)
        seen = dict.fromkeys(('US','WO','EP'),0)
        for row in records(cache, k):
            pub, title, claims, published, grant, filed, priority = row
            seen[pub[:2]] += 1
            tests = selector(title, claims)
            if tests:
                if keep and claims:
                    if not re.fullmatch('[A-Za-z0-9-]+', pub):
                        raise ValueError(pub)
                    (keep/(pub+'.json')).write_text(json.dumps(row, ensure_ascii=False))
                yield [str(k), pub, published or '', priority or '', str(int(bool(claims))),
                       '|'.join(tests), signature(row), ' '.join((title or '').split())]
        if any(n!=expected.get((k,c), 0) for c,n in seen.items()):
            raise ValueError('triage changed')
        print('confirmed shard', k, flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('cache', type=Path)
    parser.add_argument('--keep', type=Path, help='external scratch for selected claims')
    parser.add_argument('--write', action='store_true')
    a = parser.parse_args()
    dest = HERE/'matches.csv'
    records_out = [['shard','publication','published','priority','claims','tests','sha256','title']]
    records_out.extend(scan(a.cache,a.keep))
    if a.write:
        with dest.open('w',newline='') as f:
            csv.writer(f,lineterminator='\n').writerows(records_out)
    with dest.open() as f:
        if list(csv.reader(f)) != records_out:
            raise ValueError('claim screen changed')
    print('matches',len(records_out)-1)
