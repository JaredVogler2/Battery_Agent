"""Supplementary U.S. grant first-claim screen. See SOURCES.md for limits."""
import csv
from hashlib import sha256,file_digest
from pathlib import Path
import re
import argparse
from source import HERE
from extract import check

PINS=HERE.parents[4]/'research'/'patents'/'sources.csv'
GATE=r'batter(y|ies)|electrochemical cell|secondary cell|lithium.ion cell|energy storage (cell|device)'
FAULT=r'leakage current|self[ -]?discharg|short[ -]?circuit|parasitic current|abnormal discharge'
SUM=(r'coulomb|ampere[ -]?hour|amp[ -]?hour|current integr|integrat.{0,35}current|'
     r'accumulat.{0,35}current|cumulative.{0,35}charge|charge balance|capacity difference|'
     r'discharge amount|amount of charge|amount of discharge|charge amount')
BOUND=(r'capacity.{0,18}(?:upper|lower|limit|maximum|minimum)|(?:maximum|minimum).{0,18}capacity|'
       r'(?:upper|lower).{0,15}(?:limit|bound)|interval observer|set membership')


def matches(folder):
    import duckdb
    conn=duckdb.connect()
    conn.execute("SET threads=1; SET memory_limit='350MB'")
    with PINS.open() as f:
        for row in csv.DictReader(f):
            y=row['grant_file']
            p=folder/('claims_'+y+'.parquet')
            with p.open('rb') as raw:
                if file_digest(raw,'sha256').hexdigest()!=row['sha256']:
                    raise ValueError('grant file changed')
            query=('select patent_id,claim_text from read_parquet(?) where '
                   'regexp_matches(lower(claim_text),?) order by patent_id,claim_text')
            for n,c in conn.execute(query,[str(p),GATE]).fetchall():
                a,b,d=(bool(re.search(q,c,re.I)) for q in (FAULT,SUM,BOUND))
                if b and (a or d):
                    yield (dict(year=y,grant=n,fault=int(a),bound=int(d),
                                claim_sha256=sha256(c.encode()).hexdigest()),c)


def verify(folder,write=False):
    check('claims',[a for a,c in matches(Path(folder))],write)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('folder')
    p.add_argument('--write',action='store_true')
    args=p.parse_args()
    verify(args.folder,args.write)
