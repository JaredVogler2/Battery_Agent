"""Optional patent recensus on the repository's filtered international archive."""
import argparse
import csv
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parent


def tags(title, claims=''):
    s=((title or '')+' '+(claims or '')).lower()
    if not any(k in s for k in ('wash','rins','filtrate','cleaning water')):
        return []
    if not any(k in s for k in ('positive electrode','cathode','lithium nickel','lithium metal composition')):
        return []
    if not any(k in s for k in ('lithium','li ion','manganese','nickel')):
        return []
    s=' '.join(s.replace('-',' ').split())
    out=[]
    if any(k in (title or '').lower() for k in ('wash','rins')):
        out.append('title')
    match={
        'electrical':r'conductivity|ms/cm|specific conductance',
        'pH':r'\bph\b',
        'element':r'(?:concentration|amount) of (?:dissolved |residual )?(?:aluminum|lithium|tungsten)|'
                  r'residual lithium|eluted (?:li|w|al)\b|tungsten element eluted|lithium concentration',
        'stages':r'second washing|second rinsing|first washing|first rinsing|repeated wash',
        'stop':r'\buntil\b|end point|endpoint|stopping|feedback'
    }
    for m in re.finditer('wash|rins|filtrate|cleaning water',s):
        region=s[max(0,m.start()-200):m.end()+200]
        for key,pat in match.items():
            if key not in out and re.search(pat,region):
                out.append(key)
    return out


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('cache',type=Path)
    ap.add_argument('--write',action='store_true')
    a=ap.parse_args()
    sys.path.insert(0,str(ROOT.parents[2]/'reconfigure'/'art'))
    from landscape import scan
    path=ROOT/'claims.csv'
    rows=[['shard','publication','published','priority','claims','tests','sha256','title']]
    rows.extend(scan(a.cache,None,tags))
    if a.write:
        with path.open('w',newline='') as f:
            csv.writer(f,lineterminator='\n').writerows(rows)
    with path.open() as f:
        if list(csv.reader(f))!=rows:
            raise ValueError('claim scan changed')
    print('Matches',len(rows)-1)
