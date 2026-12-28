"""Reproduce a narrow first-claim lookup over the repository's prior archive."""
import argparse
from hashlib import sha256
from pathlib import Path
from source import save

PATTERNS=[
    (r'thiourea|thiocarbamide',r'cathod|positive electrode|lithium.{1,24}manganese'),
    (r'spinel',r'layered|layer[- ]?structure',r'manganese',r'li(thium)?.?(rich|excess)|excess lithium|overlithiated'),
    (r'(sulfite|sulfate|sulphate|sulphite)',r'spinel',r'layered',r'cathod|positive electrode')]


def hits(folder):
    import duckdb
    with duckdb.connect() as db:
        db.execute("SET threads=2; SET memory_limit='440MB'; SET preserve_insertion_order=false")
        filters=[" and ".join("regexp_matches(lower(claim_text),?)" for _ in a) for a in PATTERNS]
        for year in range(2025,2004,-1):
            path=folder/f"claims_{year}.parquet"
            query="select patent_id,claim_text from read_parquet(?) where ("+") or (".join(filters)+")"
            args=[str(path),*(v for row in PATTERNS for v in row)]
            yield from db.execute(query,args).fetchall()


def ledger(records):
    for key,text in sorted(records.items()):
        yield dict(grant=key,claim=1,claim_text_sha256=sha256(text.encode()).hexdigest(),
                   checked_against_full_text=int(key=='8557440'))


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive",type=Path)
    save("grants.csv",ledger(dict(hits(parser.parse_args().archive))))
    print('Reproduced grant screen')
