"""Verify reviewed patent records and local official PDFs. No network IO."""
import csv
from hashlib import sha256
import json
from pathlib import Path
import sys


HERE = Path(__file__).resolve().parent
DIGEST = '70a60df42e14b204171cd4c2ef47042ff0b693d561d4834bf94e7e183c0c6843'


def require(ok,reason):
    if not ok:
        raise ValueError(reason)


def check(hits,primary):
    with (HERE/'selected.csv').open() as f:
        chosen = list(csv.DictReader(f))
    require(len(chosen)==len(set(r['id'] for r in chosen))==9,'selection')
    if hits is not None:
        require(sha256((hits/'hits.csv').read_bytes()).hexdigest()==DIGEST,'screen')
        with (hits/'hits.csv').open() as f:
            rows = {r['id']:r for r in csv.DictReader(f)}
        require(len(rows)==906,'hits')
    for r in chosen:
        pub = r['id']
        region,number,kind = pub.split('-')
        require(region=='US','country')
        if kind=='A1':
            number=number[:4]+number[4:].zfill(7)
        require(r['url']=='https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/'+number,pub)
        if hits is not None:
            meta = rows[pub]
            require(meta['date']==r['publication'] and meta['digest']==r['record_sha256'],pub)
            data = json.loads((hits/(pub+'.json')).read_bytes())
            raw = json.dumps(data,ensure_ascii=False,separators=(',',':')).encode()
            require(sha256(raw).hexdigest()==r['record_sha256'],pub)
        if primary is not None:
            pdf = (primary/(number+'.pdf')).read_bytes()
            require(sha256(pdf).hexdigest()==r['pdf_sha256'],pub)
    print('Verified',len(chosen),'links, screen =',hits is not None,', official copies =',primary is not None)


if __name__=='__main__':
    if len(sys.argv)!=3:
        sys.exit('Usage: python3 -B documents.py HITS_DIR PDF_DIR  (use - to skip either)')
    check(*(Path(v) if v!='-' else None for v in sys.argv[1:]))
