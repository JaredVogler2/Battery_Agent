"""Focused follow-up of the central patent screen. Metadata only."""
from hashlib import sha256,file_digest
from pathlib import Path
import argparse
import csv
import io
import json
import re

HERE=Path(__file__).resolve().parent
DATABASE=HERE.parents[6]/'research/patents/international'
patterns={
    'sense':(r'batter|electrochemical cell|electr\w+ storage',
             r'current collect|electrode tab|\btabs?\b',
             r'(potential difference|voltage drop|voltage difference|voltage measur|sense tab|voltage sens|kelvin|voltage detection)',
             r'current distribut|current densit|different position|location|two point|plurality of tabs?|plurality of (?:positive |negative )?electrode tabs?|second (?:positive |negative )?tab|sensing tab|measur.{0,80}collector|collector.{0,80}measur'),
    'route':(r'batter|electrochemical cell|electr\w+ storage',
             r'tab(?:s)?\b|current collector',
             r'current distribut|current densit|current imbalance|uniform current|non.uniform current|uneven current|local current',
             r'switch|balanc|adjust|feedback|controller|current control'),
    'pulse':(r'charging|recharge|deposit|plating',
             r'puls(?:e|ing)|duty cycle',
             r'current distribut|current densit|uniform deposition|lithium plating|magnesium plating',
             r'pulse width|duty|pulsed current|current pulse|amplitude',
             r'electrochemical|battery|electroplat|electrodeposition|electrolyt',
             r'vary|modulat|monitor|sense|feedback|adjust|control'),
    'titles':(r'batter|cell|electrode|accumulator',r'current distribution|current density distribution|current uniformity|electrode potential distribution|multiple tabs|multi-tab|plurality of tabs|tab switching|different tabs|current collection point'),
}
compiled={k:tuple(re.compile(v) for v in z) for k,z in patterns.items()}


def matches(row):
    if not row[0].startswith('US-'):
        return []
    x=row[1].lower()
    text=x+' '+' '.join((row[2] or '').lower().split())
    return [k for k,rule in compiled.items() if all(p.search(x if k=='titles' else text) for p in rule)]


def records(cache):
    import sys
    sys.path.insert(0,str(DATABASE))
    from catalog import FILES,WORDS,records as read
    for shard in range(13):
        meta=json.loads((cache/f'{shard:02d}.json').read_text())
        assert meta['sha256']==FILES[f'patgr-20261219T040542Z-{shard:03d}.shard'][1]
        assert meta['gate']==sha256(b'\n'.join(WORDS)).hexdigest()
        with (cache/f'{shard:02d}.jsonl.zst').open('rb') as f:
            assert file_digest(f,'sha256').hexdigest()==meta['cache_sha256']
        for row in read(cache,shard):
            labels=matches(row)
            if labels:
                yield shard,row,labels


def build(cache,targets):
    out=io.StringIO()
    w=csv.writer(out,lineterminator='\n')
    w.writerow(['shard','source_id','publication','gates','sha256','title'])
    for s,row,m in records(cache):
        raw=json.dumps(row,ensure_ascii=False,separators=(',',':'))
        w.writerow([s,row[0],row[3],' '.join(m),sha256(raw.encode()).hexdigest(),row[1]])
        if '*' in targets or row[0] in targets:
            print(raw)
    return out.getvalue()


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('cache',type=Path)
    p.add_argument('--show',nargs='+',default=[])
    p.add_argument('--write',action='store_true')
    opt=p.parse_args()
    data=build(opt.cache,opt.show)
    path=HERE/'patents.csv'
    if opt.write:
        path.write_text(data)
    elif path.read_text()!=data:
        raise ValueError('patent results changed')
