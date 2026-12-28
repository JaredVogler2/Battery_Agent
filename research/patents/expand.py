"""Search specific terminology without the battery keyword gate, all 21 files."""
import argparse
from pathlib import Path
from hashlib import sha256
import re
import csv

from search import HERE, YEARS, write

FOLLOW_UP = {'11870067','9018916','9768476','10651500','12292482'}
EXTRA = {
    'F11': ('relaxation|self.discharge', 'puls|polariz', 'cell|batter'),
    'F12': ('differential capacity|incremental capacity|dq/dv', 'cell|batter|electrode'),
    'F13': ('v2o5|vanadium pentoxide', 'ζ|zeta|metastable'),
    'F13-reservoir': ('electrolyte reservoir', 'test|inventory|sampl|switch'),
    'F14': (r'zircon|zro|\bzr\b', r'manganese|\bmn\b','phosphate|po4','electrode|cathode'),
    'F15': ('thermally responsive|thermoresponsive|lower critical solution|biphasic mixture',
            'electrolyte|separator', 'ion|battery'),
}


def expand(source, folder):
    import duckdb
    db = duckdb.connect()
    db.execute("SET threads=2; SET memory_limit='570MB'")
    with (HERE/'matches.csv').open() as f:
        baseline = {(row['track'],row['patent_id']) for row in csv.DictReader(f)}
    rows = []
    selected = []
    lead = '|'.join(r[0] for r in EXTRA.values())
    rules = {t:[re.compile(s) for s in r] for t,r in EXTRA.items()}
    for year in YEARS:
        p = source/f'claims_{year}.parquet'
        data = db.execute("""SELECT patent_id, claim_text FROM read_parquet(?)
                             WHERE regexp_matches(lower(claim_text),?)
                             ORDER BY patent_id,claim_text""",[str(p),lead]).fetchall()
        for number,claim in data:
            low = claim.lower()
            for track,terms in rules.items():
                if all(term.search(low) for term in terms):
                    old = int((track.split('-')[0],number) in baseline)
                    rows.append([track,year,number,old,sha256(claim.encode()).hexdigest()])
                    if number in FOLLOW_UP:
                        selected.append([number,claim])
        print(year,len(rows),flush=True)
    folder.mkdir(parents=True,exist_ok=True)
    write(folder,'expanded.csv',['query','grant_file','patent_id','same_track_hit','claim_sha256'],rows)
    write(folder,'supplement.csv',['patent_id','normalized_claim_1'],selected)


if __name__=='__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('source',type=Path)
    ap.add_argument('output',type=Path)
    args = ap.parse_args()
    expand(args.source,args.output)
