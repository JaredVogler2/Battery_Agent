"""Verify selected patent records, scanned page images, and the two physical studies."""
import argparse
from hashlib import sha256
import csv
from io import StringIO
import json
from pathlib import Path
from urllib.request import Request,urlopen
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[6]/'research/patents/international'))
from extract import claims,identifier,digest
from documents import frames

CHOICE={
    'US-11658279-B2':[1,3,5,6,7,8],
    'US-12021217-B2':[1,2,3,4,6,7,8],
    'US-12555835-B2':[1,2,5,7,11],
    'US-12671073-B2':[1,2,3,11],
    'US-2026162960-A1':[1,2,4,12,13,16,19],
    'US-2020395593-A1':[1,13,19,21,25,26],
    'US-11831001-B2':[1,15,16,17],
    'US-2020335771-A1':[1,3,4,10,14,15,16,17],
    'US-2024290941-A1':[1,3,11],
    'US-12463199-B2':[1,2],
}
PAGES={'11658279':[9],'12021217':[7,8,9],'12555835':[17],
       '12671073':[11,12,13,14],'20260162960':[4,5]}
PAPERS={
    'PMC12592915.1':['12592915.xml','ADMA-37-e08973-g003.jpg','ADMA-37-e08973-s001.docx'],
    'PMC11960597.1':['11960597.xml'],
}


def emit(name,heading,rows,write=False):
    out=StringIO()
    w=csv.writer(out,lineterminator='\n')
    w.writerow(heading.split())
    w.writerows(rows)
    p=HERE/(name+'.csv')
    if write:
        p.write_text(out.getvalue())
    elif p.read_text()!=out.getvalue():
        raise ValueError('Check '+name)


def claim_rows(folder):
    for pub,nums in CHOICE.items():
        r=json.loads((folder/(pub+'.json')).read_text())
        if r[0]!=pub:
            raise ValueError('Record mismatch')
        body=claims(r[2])
        id_,number=identifier(pub)
        for n in nums:
            yield [pub,id_,r[3],n,'https://patents.justia.com/patent/'+number,
                   digest(body[n]),body[n]]


def image_rows(folder):
    for number,pages in PAGES.items():
        data=(folder/(number+'.pdf')).read_bytes()
        observed=list(frames(data))
        url='https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/'+number
        for i in pages:
            yield [number,i,*observed[i-1],url]


def paper_rows(folder,fetch):
    for pmc,names in PAPERS.items():
        for name in names:
            url='https://pmc-oa-opendata.s3.amazonaws.com/'+pmc+'/'+(
                pmc+'.xml' if name.endswith('.xml') else name)
            p=folder/name
            if fetch and not p.exists():
                folder.mkdir(exist_ok=True,parents=True)
                with urlopen(Request(url),timeout=90) as r:
                    blob=r.read(3_000_000)
                with (HERE/'papers.csv').open() as f:
                    refs={v['name']:v['sha256'] for v in csv.DictReader(f)}
                if sha256(blob).hexdigest()!=refs[name]:
                    raise ValueError('Changed source '+url)
                p.write_bytes(blob)
            data=p.read_bytes()
            yield [name,len(data),sha256(data).hexdigest(),url]


def offline():
    with (HERE/'claims.csv').open() as f:
        rows=list(csv.DictReader(f))
    if len(rows)!=sum(map(len,CHOICE.values())):
        raise ValueError('Claim count')
    if [(r['patgr'],int(r['claim'])) for r in rows]!=[(p,n) for p,a in CHOICE.items() for n in a]:
        raise ValueError('Claim number')
    for r in rows:
        if digest(r['text'])!=r['text_sha256']:
            raise ValueError('Text digest')
    with (HERE/'counts.csv').open() as f:
        counts=list(csv.DictReader(f))
    if len(counts)!=13 or sum(int(r['hits']) for r in counts)!=1341:
        raise ValueError('Coverage')


if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__)
    for item in ['claims','scans','papers']:
        a.add_argument('--'+item,type=Path)
    a.add_argument('--write',action='store_true')
    a.add_argument('--fetch-papers',action='store_true')
    args=a.parse_args()
    if args.claims:
        emit('claims','patgr publication date claim mirror text_sha256 text',
             claim_rows(args.claims),args.write)
    if args.scans:
        emit('scans','number page width height image_sha256 url',
             image_rows(args.scans),args.write)
    if args.papers:
        emit('papers','name bytes sha256 url',paper_rows(args.papers,args.fetch_papers),args.write)
    offline()
