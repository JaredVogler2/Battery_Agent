"""Optional US claim-one discovery over the prior archive, plus local corroboration."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
import html
import re
from evidence import save, verify, read

QUERIES = {
    'through': (
        r'(pass[- ]?(through|thru)|non[- ]switching (mode|state|operation)|bypass (mode|state))',
        r'boost|step[- ]?up|switching (converter|regulator)',
        r'input (voltage|power)|[vd]c[- ](to[- ])?dc'),
    'series': (
        r'(partial|fractional|differential|compensating|series.injection|series.connected|incremental)[- ](power|voltage|converter)|in series with (the |a )?(first )?(battery|energy storage|dc source)|battery (pack |module )?(is )?(electrically )?connected in series',
        r'converter|conversion circuit',r'voltage')
}

SELECT = ('12088203','12334833','12294304','9263932')
PDFS = {
    '12088203': '92253437e56b8ce68b2f57ea10d05e2c26a30e102157c9c51f8b5eb4231684fb',
    '12334833': '92402260b50c43732a1d535e67d43ef253f13cf3e4f7e7632044c8c91d1b50db'
}


def hits(folder):
    import duckdb
    with duckdb.connect() as db:
        db.execute("SET threads=2; SET memory_limit='470MB'; SET preserve_insertion_order=false")
        filters=[" and ".join("regexp_matches(lower(claim_text),?)" for _ in a)
                 for a in QUERIES.values()]
        for year in range(2025,2004,-1):
            path=folder/f"claims_{year}.parquet"
            query="select patent_id,claim_text from read_parquet(?) where ("+") or (".join(filters)+")"
            yield from db.execute(query,[str(path),*(v for row in QUERIES.values() for v in row)]).fetchall()


def digest(text):
    plain = re.sub('[^a-z0-9]', '', text.lower())
    return sha256(plain.encode()).hexdigest()


def ledger(records):
    if len(records)!=275:
        raise ValueError("claim-one screen population changed")
    for key in SELECT:
        yield dict(US_grant=key,claim=1,normalized_sha256=digest(records[key]),
                   pdf_sha256=PDFS.get(key),link="https://patents.justia.com/patent/"+key)


def docs(folder):
    for row in read('rights.csv'):
        p = row['US_grant']
        if p in PDFS:
            verify(folder/(p+'.pdf'),PDFS[p])
        raw = (folder/(p+'.html')).read_text().split('>Claims</h2>')[-1]
        text = html.unescape(re.sub('<[^>]+>', ' ',raw))
        claim = ' '.join(re.split(r'(?:^|\n)\s*[0-9]+\. ',text)[1].split())
        if p=='12334833':
            # Justia misplaced one introductory clause. Restore the PDF order.
            clause='wherein said partial power DC-DC converter additionally comprises: '
            if 'comprises: '+clause in claim:
                claim=claim.replace(clause,'').replace('a first switch',clause+'a first switch')
        if digest(claim)!=row['normalized_sha256']:
            raise ValueError(f"claim transcription mismatch: {p}")


if __name__ == "__main__":
    p=ArgumentParser(description=__doc__)
    p.add_argument("--archive",type=Path)
    p.add_argument("--docs",type=Path)
    a=p.parse_args()
    if a.archive:
        save("rights.csv",ledger(dict(hits(a.archive))))
        print("275 distinct US hits, four selected claims reproduced.")
    if a.docs:
        docs(a.docs)
        print("Four transcriptions and two grant PDFs checked.")
    if not (a.archive or a.docs):
        p.error("specify --archive and/or --docs")
