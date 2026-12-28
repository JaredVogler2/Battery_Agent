"""Check both public branches as they stood at the start of the review.

Reads revision objects and hashes archived files. No checkout, downloads,
or execution of code from inside the historical ZIPs.
"""
import argparse
import csv
from collections import Counter
from hashlib import sha256
from io import BytesIO, StringIO
from pathlib import Path
from subprocess import Popen, PIPE, check_output
from zipfile import ZipFile


HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
MAIN='6240a8a1b65a248269e85549f82bd065bf9740a1'
SNAP='80fb71acb1a3e31a3064f0a24efb930498e68ce8'


def confirm(condition,msg):
    if not condition:
        raise ValueError(msg)


def tree(ref):
    entries=check_output(['git','ls-tree','-r',ref],cwd=ROOT).decode().splitlines()
    return {v.split('\t')[1]:v.split('\t')[0].split()[-1] for v in entries}


def content(pipe,key):
    pipe.stdin.write(key.encode()+b'\n')
    pipe.stdin.flush()
    name,kind,size=pipe.stdout.readline().split()
    confirm(name.decode()==key and kind==b'blob',key)
    buf=pipe.stdout.read(int(size))
    confirm(len(buf)==int(size) and pipe.stdout.read(1)==b'\n',key)
    return buf


def review(ref,pipe):
    items=tree(ref)
    def read(path):
        return content(pipe,items[path])
    counts=Counter()
    digest={}
    for path in sorted(items):
        counts['tracked files']+=1
        if path.startswith('manuscripts/') and path.endswith('/README.md'):
            counts['manuscript readmes']+=1
        if not path.startswith('research/'):
            continue
        data=read(path)
        digest[path]=sha256(data).hexdigest()
        if path.endswith('.zip'):
            with ZipFile(BytesIO(data)) as archive:
                confirm(archive.testzip() is None,path)
                counts['ZIPs with CRC checked']+=1
                counts['members across ZIPs incl. repeats']+=len(archive.infolist())
    for path in sorted(digest):
        if path.endswith('/MANIFEST.sha256'):
            for line in read(path).decode().splitlines():
                h,target=line.split('  ',1)
                key=str(Path(path).parent/target)
                confirm(digest.get(key)==h,key)
                counts['manifest digests checked']+=1
    claims=list(csv.DictReader(StringIO(read('research/claims.csv').decode())))
    confirm(len(set(r['id'] for r in claims))==len(claims),'duplicate')
    for r in claims:
        confirm(all(r.values()) and r['evidence'] in items,r)
        counts['registered entries with evidence paths']+=1
        counts['entries '+r['id'][0]]+=1
    return counts,digest


def build():
    with Popen(['git','cat-file','--batch'],cwd=ROOT,stdin=PIPE,stdout=PIPE) as pipe:
        try:
            m,a=review(MAIN,pipe)
            s,b=review(SNAP,pipe)
        finally:
            pipe.stdin.close()
    confirm(pipe.returncode==0,'cat-file')
    out=StringIO()
    w=csv.writer(out,lineterminator='\n')
    w.writerow(('measure','main_at_'+MAIN[:8],'snapshots_at_'+SNAP[:8]))
    for k in sorted(m.keys()|s.keys()):
        w.writerow((k,m[k],s[k]))
    overlap=set(p for p in a.keys()&b.keys() if p.startswith('research/artifacts/'))
    same=sum(a[p]==b[p] for p in overlap)
    w.writerow(('matching artifact files in both',same,same))
    return out.getvalue()


if __name__=='__main__':
    args=argparse.ArgumentParser(description=__doc__)
    args.add_argument('--write',action='store_true')
    create=args.parse_args().write
    path=HERE/'archive.csv'
    data=build()
    if create:
        path.write_text(data)
    confirm(path.read_text()==data,'changed archive summary')
    print(data,end='')
