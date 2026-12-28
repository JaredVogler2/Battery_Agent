"""Extract the published DMA table scalars from this one pinned MATLAB v5 file.

This small reader never constructs a MATLAB object and discards all waveforms.
"""
import argparse
import csv
import hashlib
from pathlib import Path
import struct
import zlib

SHA3='ae45ccd51b86804669118ec4f75d7e0c64d5a94637a5024bad0fbedae7ec5cb7f81214a27029c9c8532420d787b034753fc8296ab3609986589ba0ceb9eb9941'


def select(path):
    """Bytes in uncompressed second stream relative to miMATRIX, little endian."""
    h=hashlib.sha3_512()
    z=zlib.decompressobj()
    spans=((464472,470504),(905556616,909521088))
    parts=[bytearray() for _ in spans]
    offset=0
    with path.open('rb') as f:
        head=f.read(241)
        h.update(head)
        assert struct.unpack_from('<II',head,233)==(15,384575292)
        assert b'all_good_cell_cyc_DMA' in zlib.decompress(head[136:233])
        while chunk:=f.read(65536):
            h.update(chunk)
            while chunk:
                buf=z.decompress(chunk,1<<20)
                chunk=z.unconsumed_tail
                end=offset+len(buf)
                for (a,b),part in zip(spans,parts):
                    if a<end and offset<b:
                        part+=buf[max(0,a-offset):min(b,end)-offset]
                offset=end
    if h.hexdigest()!=SHA3 or not z.eof or offset!=909523720:
        raise ValueError('MAT version or digest')
    return parts


def items(data,offset):
    # Regular MAT cell arrays. Matrix payloads and nested values are 8-byte aligned.
    k,n=struct.unpack_from('<II',data,offset)
    assert k==14 and struct.unpack_from('<I',data,offset+16)[0]==1
    assert struct.unpack_from('<II',data,offset+32)==(1,56)
    i=offset+48
    while i<offset+8+n:
        tag,size=struct.unpack_from('<II',data,i)
        assert tag==14 and size%8==0
        yield data[i:i+8+size]
        i+=8+size
    assert i==offset+8+n


def column(z):
    assert struct.unpack_from('<III',z,8)==(6,8,6)
    assert struct.unpack_from('<6I',z,32)==(250,1,1,0,9,2000)
    return struct.unpack_from('<250d',z,56)


def parse(serial,table):
    assert struct.unpack_from('<4Q',serial)==(1,2,250,1)
    assert struct.unpack_from('<250Q',serial,32)==(8,)*250
    ids=serial[2032:].decode('utf-16le')
    blocks=list(items(table,0))
    names=[]
    for m in items(table,909517200-905556616):
        size=struct.unpack_from('<I',m,36)[0]
        names.append(m[56:56+size].decode() if size>4 else m[52:52+size].decode())
    assert len(blocks)==len(set(names))==len(names)==56
    cols=dict(zip(names,blocks))
    assert struct.unpack_from('<6I',cols['Battery_serial'],56)==(3707764736,2,1,1,3,1)
    fields='EFC numCurve tStep MaxAhStep MaxAhStepAtEFC0 SOH EffAhNewFirst EffAhNewSecond LLI'.split()
    for i,values in enumerate(zip(*(column(cols[k]) for k in fields))):
        # Check exact equality before and after reducing to CSV precision.
        a,b=values[6:8]
        assert (a==b)==(round(a,12)==round(b,12))
        yield dict(row=i+1,cell=ids[i*8:i*8+8],
                   **dict(zip(fields,(round(v,12) for v in values))))


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('mat',type=Path)
    p.add_argument('out',type=Path)
    a=p.parse_args()
    rows=list(parse(*select(a.mat)))
    with a.out.open('w') as f:
        w=csv.DictWriter(f,rows[0].keys(),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)
