"""Compare pinned claim language and ordered USPTO page images."""
import argparse
import csv
from io import StringIO
import json
from hashlib import sha256
from pathlib import Path
import sys

from methods import HERE,ROOT,tags
sys.path.insert(0,str(ROOT))
from documents import frames
from extract import identifier
from screen import signature


def book(folder):
    out=StringIO()
    w=csv.writer(out,lineterminator="\n")
    w.writerow(("publication","scan","pages","image_digest","url"))
    with (HERE/"documents.csv").open() as f:
        for r in csv.DictReader(f):
            pub=r["publication"]
            code,n=identifier(pub)
            if folder is not None:
                data=(folder/f"coh{n}.pdf").read_bytes()
                images=[bytes.fromhex(h) for _,_,h in frames(data)]
                if (b"%%EOF" not in data[-256:] or
                    len(images)!=data.count(b"/Subtype /Image") or not images):
                    raise ValueError("Incomplete PDF")
                w.writerow((pub,code,len(images),sha256(b"".join(images)).hexdigest(),
                            "https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/"+n))
    return out.getvalue()


def verify(folder,keep=None,write=False):
    if keep:
        with (HERE/"documents.csv").open() as f:
            for r in csv.DictReader(f):
                p=keep/(r["publication"]+".json")
                row=json.loads(p.read_text())
                if signature(row)!=r["sha256"] or tags(row[1],row[2])!=r["tags"].split("|"):
                    raise ValueError("Different indexed record")
    if folder:
        text=book(folder)
        p=HERE/"scans.csv"
        if write:
            p.write_text(text)
        if p.read_text()!=text:
            raise ValueError("Changed page images")


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder",type=Path)
    parser.add_argument("--keep",type=Path)
    parser.add_argument("--write",action="store_true")
    options=parser.parse_args()
    verify(options.folder,options.keep,options.write)
