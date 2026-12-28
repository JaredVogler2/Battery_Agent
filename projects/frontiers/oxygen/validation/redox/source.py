"""Pinned external materials. No workbook, article or figure redistribution."""
import csv
from hashlib import sha256
from io import StringIO
from pathlib import Path
from urllib.request import Request, urlopen

HERE=Path(__file__).resolve().parent
ROOT="https://pmc-oa-opendata.s3.amazonaws.com/"
SUPP="41467_2026_75215_MOESM1_ESM.pdf"
JIN="PMC13490549.1.xml"
YING="PMC13715697.1.xml"
SF="41467_2026_75215_MOESM5_ESM.xlsx"
MAIN="41467_2026_75215_MOESM6_ESM.xlsx"
YSI="sciadv.aei9538_sm.pdf"
CLOCK="41467_2026_75215_Fig4_HTML.webp"
PLOT="sciadv.aei9538-f2.webp"
PATENT="8557440.pdf"
GRANT="https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/8557440"
PEER="41467_2026_75215_MOESM4_ESM.pdf"
FILES = {
    CLOCK:"b6f1ae58e758897a3caa432b1f136c6cd9b9fe883cca11b317a5c8bcbf09230a",
    YSI:"a15f8e746ab9a78e9e6ce0d617bbf9977439c017e248409e3a5625e0ae58ac77",
    PATENT:"11f7cc39bbb80b2ee6fe13f90a33baf976d3c9f3a97dfed7578c3b791406231f",
    PEER:"3c02c48cf81a4790919fa37640def4ee5ec5f43a47486246ac1a1ac0c05bb25f",
    JIN: "99cb3537935d4fbb3572edea058e18cd7392e3b64052ff5771c71c679d4cc8a6",
    SUPP:"34cef2d060784347d6bd5254b8ad2870ad4c28a140b575e4e6a7b418d7f72daf",
    SF:  "091f7f0a839c991dd308fe78fc4f49ca940a3e68b7ad65ff56995f0cb403522e",
    MAIN:"7d2959e5e61393ce6850575d6971f7b0be5c0c8f4f335956573b99568ede54a9",
    YING:"7098471870c305ce6fe314853be9050c363169034eb32d0f8792c1a84b6da9b2",
    PLOT:"5225f22dd32d4e1a9c7e7b00f9a72a8c83c8c0497d0812294f01a31b20a933e2",
}


GRANT_BODY="a53819285ed5303c5d7830b495d313428fd086c537104270f6dfca3f8ae06f46"


def same_source(name,data):
    if sha256(data).hexdigest()==FILES[name]:
        return True
    if name!=PATENT or not data.startswith(b'%PDF-1.2') or b'/Title (8557440)' not in data[:150]:
        return False
    # USPTO PDF Builder timestamps object 1 afresh on request, shifting the xref.
    # Check everything from the metadata object's end through the last object.
    start,stop=data.find(b'endobj'),data.find(b'xref')
    return (0<start<stop and sha256(data[start:stop]).hexdigest()==GRANT_BODY)


def verify(folder,fetch=False):
    for name in FILES:
        key = 'PMC13715697.1/' if name in (PLOT,YING,YSI) else 'PMC13490549.1/'
        dest=folder/name
        if fetch and not dest.exists():
            url=GRANT if name==PATENT else ROOT+key+name
            request=Request(url,headers={'User-Agent':'Battery-Research-Review/1.0'})
            with urlopen(request,timeout=90) as f:
                data=f.read()
            if not same_source(name,data):
                raise ValueError("changed download "+name)
            folder.mkdir(parents=True,exist_ok=True)
            dest.write_bytes(data)
        if not same_source(name,dest.read_bytes()):
            raise ValueError("source mismatch "+name)


def tables(folder):
    from openpyxl import load_workbook
    for book,keys in [(SF,['S9','S18','S19','S20','S21','S24','S25','S27','S28','S31']),(MAIN,['Fig.2','Fig 4'])]:
        w=load_workbook(folder/book,read_only=True,data_only=True)
        try:
            for k in keys:
                s, = [s for s in w if k in s.title]
                yield k,list(s.values)
        finally:
            w.close()


def save(name,rows,write=False):
    rows=list(rows)
    out=StringIO()
    wr=csv.DictWriter(out,fieldnames=rows[0],lineterminator='\n')
    wr.writeheader()
    for r in rows:
        wr.writerow({k:(f"{v:.8f}" if isinstance(v,float) else v) for k,v in r.items()})
    path=HERE/name
    if write:
        path.write_text(out.getvalue())
    elif path.read_text()!=out.getvalue():
        raise ValueError(f"replay changed {name}")


def read(name):
    with (HERE/name).open() as f:
        return list(csv.DictReader(f))
