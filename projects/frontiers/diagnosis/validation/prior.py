"""Supplementary public first-claim screen. Uses the shared, hash-pinned patent corpus."""
import argparse
import csv
import io
from hashlib import sha256, file_digest
from pathlib import Path
import re

HERE=Path(__file__).resolve().parent
SOURCES=HERE.parents[3]/'research'/'patents'/'sources.csv'
A=r'(?:short[ -]?circuit|leakage|self[ -]?discharg)'
B=r'(?:coulomb|charging capacity|charge capacity|charge( amount)? and discharge|constant voltage|taper|cut.?off current)'
RULES=[A+r'.{0,400}'+B,B+r'.{0,400}'+A,
       r'constant[ -]?voltage.{0,450}(?:duration|time period|elapsed time|slope|time constant).{0,450}(?:defect|fault|abnormal|degrad|leak|short|anomaly)']
GATE=r'batter(y|ies)|electrochemical cell|secondary cell|lithium.ion cell|energy storage (cell|device)'


def verify(folder,write=False):
    import duckdb
    conn=duckdb.connect()
    conn.execute("SET threads=1; SET memory_limit='350MB'")
    text=io.StringIO()
    w=csv.writer(text,lineterminator='\n')
    w.writerow(['patent_id','year','rules','claim_sha256'])
    with SOURCES.open() as f:
        for r in csv.DictReader(f):
            y=r['grant_file']
            p=folder/('claims_'+y+'.parquet')
            with p.open('rb') as raw:
                if file_digest(raw,'sha256').hexdigest()!=r['sha256']:
                    raise ValueError(p)
            query=('select patent_id,claim_text from read_parquet(?) where '
                   'regexp_matches(lower(claim_text),?) order by patent_id,claim_text')
            for n,c in conn.execute(query,[str(p),GATE]).fetchall():
                h=[str(j) for j,rule in enumerate(RULES,1) if re.search(rule,c,re.I)]
                if h:
                    w.writerow([n,y,' '.join(h),sha256(c.encode()).hexdigest()])
    path=HERE/'first_claims.csv'
    if write:
        path.write_text(text.getvalue())
    elif path.read_text()!=text.getvalue():
        raise ValueError('stale prior art screen')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder',type=Path)
    parser.add_argument('--write',action='store_true')
    args=parser.parse_args()
    verify(args.folder,args.write)
