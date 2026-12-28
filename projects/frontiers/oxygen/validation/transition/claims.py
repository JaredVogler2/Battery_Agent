"""Optional claim-1 screen over the existing 2005–2025 US grant archive."""
import argparse
from hashlib import sha256
from pathlib import Path
import re
from evidence import save

PATTERNS = (
    r'ideal diode|hot[- ]?(swap|plug)|seamless|hando(ver|ff)|make[- ]before[- ]break|current[- ]shar|current commutation|in[- ]?rush|slew rate|break[- ]before[- ]make|transferring (the )?(load|current)',
    r'power (sources?|supply|supplies|conver)|voltage sources?|input supplies|dc.*conver|power path',
    r'first .*second ',
)
SELECTED = ('7586727','7831860','9853447','10425006','11863013','12027914')


def search(folder):
    import duckdb
    with duckdb.connect() as db:
        db.execute("SET threads=2; SET memory_limit='470MB'; SET preserve_insertion_order=false")
        where=" and ".join("regexp_matches(lower(claim_text),?)" for _ in PATTERNS)
        for year in range(2025,2004,-1):
            path=folder/f"claims_{year}.parquet"
            query="select patent_id,claim_text from read_parquet(?) where "+where
            yield from db.execute(query,[str(path),*PATTERNS]).fetchall()


def ledger(hits):
    for key in SELECTED:
        text=hits[key]
        norm=re.sub("[^a-z0-9]","",text.lower())
        yield dict(US_grant=key,claim=1,normalized_sha256=sha256(norm.encode()).hexdigest(),
                   link="https://patents.justia.com/patent/"+key)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source",type=Path)
    args=parser.parse_args()
    hits=dict(search(args.source))
    if len(hits)!=329:
        raise ValueError("screen population changed")
    save("claims.csv",ledger(hits),False)
    print("329 claim-1 hits, six focal grant hashes checked.")
