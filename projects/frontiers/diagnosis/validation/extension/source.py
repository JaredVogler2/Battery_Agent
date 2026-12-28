"""Reproduce the F16 extension's CALCE sample. Only --download accesses URLs."""
import argparse
import csv
from hashlib import sha256
import io
import os
from pathlib import Path
import re
import struct
import urllib.request
import zipfile
import zlib

BASE='https://web.calce.umd.edu/batteries/data/'
CS2=((33,34),(35,36,37,38),(3,9),(7,),(5,6),(24,25))
PILOT={33,3,5}
HERE=Path(__file__).resolve().parent


def choose(cell,directory):
    records=[]
    for entry in directory:
        match=re.search(r'_(\d\d?)_(\d\d?)_(\d\d)\.xlsx$',entry['name'])
        if match:
            month,day,year=map(int,match.groups())
            records.append(((year,month,day),entry))
    records.sort(key=lambda x:x[0])
    if len(records)<5 or len(set(a for a,b in records))!=len(records):
        raise ValueError(f'unexpected regular date set for CS2_{cell}')
    for j in range(1,6):
        rank=round((len(records)-1)*j/6)
        row=records[rank][1]
        yield dict(cell=cell,series=next(k+1 for k,a in enumerate(CS2) if cell in a),
                   cohort='pilot' if cell in PILOT else 'transfer',pos=j,
                   dates=len(records),rank=rank+1,**row)


def manifest():
    with (HERE/'books.csv').open() as f:
        return list(csv.DictReader(f))


def read_range(cell,spec):
    url=BASE+'CS2_'+str(int(cell))+'.zip'
    req=urllib.request.Request(url,headers={'Range':'bytes='+spec})
    with urllib.request.urlopen(req,timeout=60) as response:
        if response.status!=206:
            raise ValueError('server does not support range request')
        length=int(response.getheader('content-range').split('/')[-1])
        data=response.read(24<<20)
    return data,length


def directory(cell):
    tail,size=read_range(cell,'-65536')
    with zipfile.ZipFile(io.BytesIO(tail)) as z:
        return [dict(name=e.filename,offset=size-len(tail)+e.header_offset,
                     compressed=e.compress_size,size=e.file_size,crc=e.CRC)
                for e in z.infolist() if not e.is_dir()]


def unpack(row):
    a=int(row['offset'])
    length=int(row['compressed'])
    raw,_=read_range(row['cell'],f'{a}-{a+length+512}')
    fields=struct.unpack('<4s5H3I2H',raw[:30])
    n,m=fields[-2:]
    if fields[0]!=b'PK\x03\x04' or fields[3] not in (0,8) or raw[30:30+n].decode()!=row['name']:
        raise ValueError('member header mismatch')
    data=raw[30+n+m:30+n+m+length]
    if len(data)!=length:
        raise ValueError('truncated data')
    return zlib.decompress(data,-15) if fields[3]==8 else data


def path_for(folder,row,download=False):
    p=Path(folder)/Path(row['name']).name
    if p.exists():
        data=p.read_bytes()
    elif download:
        data=unpack(row)
    else:
        raise FileNotFoundError(p)
    if (len(data)!=int(row['size']) or zlib.crc32(data)!=int(row['crc'])
            or sha256(data).hexdigest()!=row['sha256']):
        raise ValueError('workbook digest mismatch: '+str(p))
    if not p.exists():
        with p.open('xb') as f:
            f.write(data)
    return p


def verify(folder,download=False):
    if download:
        Path(folder).mkdir(exist_ok=True,parents=True)
    rows=manifest()
    for group in CS2:
        for cell in group:
            chosen=[r for r in rows if int(r['cell'])==cell]
            if download:
                recomputed=list(choose(cell,directory(cell)))
                if len(chosen)!=len(recomputed):
                    raise ValueError('cohort changed')
                for src,row in zip(recomputed,chosen):
                    if not all(row[k]==str(v) for k,v in src.items()):
                        raise ValueError('directory changed')
            for row in chosen:
                path_for(folder,row,download)
            print('verified',cell,len(chosen),flush=True)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('folder',nargs='?',default=os.environ.get('CALCE_CS2'))
    p.add_argument('--download',action='store_true')
    args=p.parse_args()
    if not args.folder:
        p.error('supply folder or set CALCE_CS2')
    verify(args.folder,args.download)
