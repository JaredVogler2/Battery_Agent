"""Stream a pinned public patgr index, retaining likely technical records for local queries.

Index layout v1 documented by elfenomenokim/patgr, src/index.rs.
Source IFI CLAIMS Patent Services and Google, via patgr-data, CC BY 4.0.
Only Unicode and Zstandard decoding, simple keyword selection and counting are applied.
"""
import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import csv
from hashlib import sha256
import json
import io
from technical import useful
from pathlib import Path
import struct
import time
from urllib.request import Request, urlopen

HERE = Path(__file__).resolve().parent
REVISION = "8dcd3fd4ea75d3aa6a5ff8786bc4363b4ab37a3d"
BASE = "https://huggingface.co/datasets/patgr-data/us-patent-claims/resolve/"+REVISION+"/"
with (HERE/'source.csv').open() as f:
    FILES = {p:(int(n),h) for p,n,h in list(csv.reader(f))[1:]}
# Lowercase ASCII substrings. Entire record, including all available claims.
WORDS = (b'batter', b'electroly', b'cathod', b'anode', b'lithium', b'electrochem',
         b'accumulator', b'energy stor', b'storage cell', b'storage device',
         b'rechargeable', b'electrode', b'silicide', b'guard ring', b'kelvin probe',
         b'leakage current', b'resistance measur', b'charge capacity', b'vanadium oxide',
         b'vanadium pentoxide', b'ion cell', b'cell voltage', b'capacitance recovery')


def check(ok, msg):
    if not ok:
        raise ValueError(msg)


def fetch(name, first, last):
    """Use a half-open interval. Reject responses serving the wrong range."""
    request = Request(BASE+name, headers={'Range':f'bytes={first}-{last-1}'})
    for attempt in range(6):
        try:
            with urlopen(request, timeout=90) as r:
                total = FILES[name][0]
                if r.status == 206:
                    check(r.headers.get('Content-Range')==f'bytes {first}-{last-1}/{total}',
                          'incorrect byte interval')
                else:
                    check(r.status==200 and first==0 and last==total,'range unsupported')
                data = r.read(last-first+1)
                check(len(data)==last-first,'short download')
                return data
        except (OSError, ValueError) as err:
            print('Retry',name,first,last,type(err).__name__,flush=True)
            if attempt==5:
                raise
            time.sleep(2**attempt)


def small(cache, name):
    p = cache/name
    size,digest = FILES[name]
    step = 16_000_000
    data = p.read_bytes() if p.is_file() else b''.join(
        fetch(name,i,min(i+step,size)) for i in range(0,size,step))
    check(sha256(data).hexdigest()==digest, name)
    if not p.exists():
        p.write_bytes(data)
    return data


def varint(blob, pos):
    x = 0
    for shift in range(0,70,7):
        b = blob[pos]
        pos += 1
        x |= (b & 127) << shift
        if b < 128:
            return x,pos
    raise ValueError('invalid varint')


def sizes(blob, count):
    pos = 0
    for _ in range(count):
        _,pos = varint(blob,pos)
    pos += 2*count         # two-byte kind for each document
    for _ in range(count):
        n,pos = varint(blob,pos)
        if n <= 0:
            raise ValueError('empty frame')
        yield n
    check(pos==len(blob),'unexpected length column')


def groups(rows, size, limit=16_000_000):
    """Select batches ending on document boundaries."""
    batch = []
    for i,row in enumerate(rows):
        end = rows[i+1][1] if i+1<len(rows) else size
        batch.append(row)
        if i+1==len(rows) or end-batch[0][1] >= limit:
            yield batch[0][1],end,batch
            batch = []


def open_index(cache):
    import zstandard as zs
    cache.mkdir(parents=True,exist_ok=True)
    manifest = json.loads(small(cache,'manifest.json'))
    keys = small(cache,manifest['keys']['name'])
    blocks = list(struct.iter_unpack('<QQQIHH',keys[manifest['dir_offset']:]))
    dictionary = zs.ZstdCompressionDict(small(cache,manifest['dictionary']['name']))
    return manifest, keys, blocks, dictionary


def stream(cache, shard, index):
    import zstandard as zs
    manifest,keys,blocks,dictionary = index
    decoder = zs.ZstdDecompressor(dict_data=dictionary)
    plain = zs.ZstdDecompressor()
    rows = [r for r in blocks if r[4]==shard]
    name = manifest['shards'][shard]['name']
    size,digest = FILES[name]
    out = cache/f'{shard:02d}.jsonl.zst'
    meta = cache/f'{shard:02d}.json'
    if meta.exists() and out.exists():
        summary = json.loads(meta.read_text())
        if (summary.get('sha256')==digest and
                summary.get('gate')==sha256(b'\n'.join(WORDS)).hexdigest() and
                sha256(out.read_bytes()).hexdigest()==summary['cache_sha256']):
            return
    info = Counter()
    source = sha256()
    batches = list(groups(rows,size))
    check(batches[0][0]==0,'missing prefix')
    tmp = out.with_suffix('.part')
    with ThreadPoolExecutor(max_workers=1) as pool, zs.open(tmp,'wb') as dst:
        future = pool.submit(fetch,name,*batches[0][:2])
        for j,(start,stop,batch) in enumerate(batches):
            packed = future.result()
            if j+1<len(batches):
                future = pool.submit(fetch,name,*batches[j+1][:2])
            source.update(packed)
            p = 0
            for _,pos,a,n,_,count in batch:
                check(p+start==pos,'misaligned block')
                lengths = plain.decompress(keys[a:a+n],max_output_size=count*22)
                for length in sizes(lengths,count):
                    row = decoder.decompress(packed[p:p+length],max_output_size=2**28)
                    p += length
                    check(row[:2]==b'["' and row[-1:]==b']','row format')
                    country = row[2:4].decode('ascii')
                    info[country] += 1
                    low = row.lower()
                    if any(w in low for w in WORDS):
                        info[country+'_gate'] += 1
                        if useful(low):
                            dst.write(row+b'\n')
            check(p==len(packed),'unexpected frame count')
            print(name,j+1,'/',len(batches),stop,dict(info),flush=True)
    check(source.hexdigest()==digest, 'shard SHA-256 mismatch')
    tmp.replace(out)
    summary = dict(counts=info,sha256=digest,pruned=True,cache_sha256=sha256(out.read_bytes()).hexdigest(),
                   gate=sha256(b'\n'.join(WORDS)).hexdigest())
    meta.write_text(json.dumps(summary,sort_keys=True)+'\n')


def records(cache, shard):
    import zstandard as zs
    with io.BufferedReader(zs.open(cache/f'{shard:02d}.jsonl.zst','rb')) as f:
        for raw in f:
            if useful(raw.lower()):
                yield json.loads(raw)


if __name__=='__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('cache',type=Path)
    ap.add_argument('shards',type=int,nargs='*')
    args = ap.parse_args()
    index = open_index(args.cache)
    for number in args.shards or range(13):
        stream(args.cache,number,index)
