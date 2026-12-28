"""Supplementary offline scan for timing and fault references."""
import argparse
import csv
from hashlib import file_digest, sha256
from pathlib import Path
import re
import sys

from comparison import HERE, table

sys.path.append(str(HERE.parent))
from prior import SOURCES, GATE

TIME = r'duration|time (needed|period|required|interval|difference)|elapsed time|discharg(e|ing) time'
FAULT = r'short.circuit|self.discharge|micro short|leakage current|abnormal|battery deteriorat'


def render(folder):
    import duckdb
    connection = duckdb.connect()
    connection.execute("SET threads=1; SET memory_limit='350MB'")
    out = []
    with SOURCES.open() as f:
        for row in csv.DictReader(f):
            year = row['grant_file']
            p = folder / ('claims_'+year+'.parquet')
            with p.open('rb') as raw:
                if file_digest(raw, 'sha256').hexdigest() != row['sha256']:
                    raise ValueError('source mismatch')
            query = ('select patent_id,claim_text from read_parquet(?) where '
                     'regexp_matches(lower(claim_text),?) order by patent_id,claim_text')
            for patent, claim in connection.execute(query, [str(p), GATE]).fetchall():
                s = claim.lower()
                if ('voltage' in s and 'discharg' in s and re.search(TIME, s)
                        and re.search(FAULT, s)):
                    out.append(dict(grant=patent, year=year, claim1=sha256(claim.encode()).hexdigest()))
    return table(out)


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('folder', type=Path)
    p.add_argument('--write', action='store_true')
    a = p.parse_args()
    data = render(a.folder)
    path = HERE/'claims.csv'
    if a.write:
        path.write_text(data)
    elif data != path.read_text():
        raise ValueError('patent mismatch')
