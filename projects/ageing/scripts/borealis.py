"""Borealis v1.1. Fetch only the HPPC CSVs using the central directory."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import csv
from hashlib import sha256
import io
from pathlib import Path
import struct
import time
from urllib.request import Request, urlopen
import zipfile
import zlib

from audit import ROOT

LENGTH = {652693:855456121, 652694:1235991595, 652727:1280745394}
MANIFEST = ROOT.parent/'a123.tsv'


def chunk(source, start, end):
    url = 'https://borealisdata.ca/api/access/datafile/'+str(source)
    request = Request(url,headers={'Range':f'bytes={start}-{end}'})
    for attempt in range(4):
        try:
            with urlopen(request,timeout=65) as stream:
                if stream.status!=206 or stream.headers['Content-Range']!=f'bytes {start}-{end}/{LENGTH[source]}':
                    raise ValueError('unexpected range response')
                data = stream.read(end-start+2)
            if len(data)==end-start+1:
                return data
        except OSError:
            if attempt==3:
                raise
        time.sleep(2**attempt)
    raise ValueError('incomplete source range')


def directory(source):
    size = LENGTH[source]
    start = size-300000
    with zipfile.ZipFile(io.BytesIO(chunk(source,start,size-1))) as tail:
        for item in tail.infolist():
            if 'HPPC' not in item.filename or not item.filename.lower().endswith('.csv'):
                continue
            if item.compress_type!=8 or '..' in Path(item.filename).parts or Path(item.filename).is_absolute():
                raise ValueError('unexpected member layout')
            yield dict(archive=source,name=item.filename,offset=start+item.header_offset,
                       compressed=item.compress_size,bytes=item.file_size,crc32=item.CRC)


def path_for(root, entry):
    return root/str(entry['archive'])/entry['name']


def get(root, entry):
    path = path_for(root,entry)
    if path.exists():
        content = path.read_bytes()
    else:
        start = entry['offset']
        raw = chunk(entry['archive'],start,start+256+entry['compressed'])
        name_len, extra = struct.unpack('<HH',raw[26:30])
        if raw[:4]!=b'PK\x03\x04' or raw[30:30+name_len].decode()!=entry['name']:
            raise ValueError('incorrect local member')
        i = 30+name_len+extra
        content = zlib.decompress(raw[i:i+entry['compressed']],-15)
    if len(content)!=entry['bytes'] or zlib.crc32(content)!=entry['crc32']:
        raise ValueError(path)
    row = dict(**entry,sha256=sha256(content).hexdigest())
    if not path.exists():
        path.parent.mkdir(exist_ok=True,parents=True)
        path.write_bytes(content)
    return row


def fetch(folder, write=False):
    entries = [x for source in LENGTH for x in directory(source)]
    if len(entries)!=118 or len({e['name'] for e in entries})!=118:
        raise ValueError('changed HPPC inventory')
    with ThreadPoolExecutor(max_workers=4) as pool:
        found = list(pool.map(lambda e:get(folder,e),entries))
    buf = io.StringIO()
    writer = csv.DictWriter(buf,fieldnames=found[0],delimiter='\t',lineterminator='\n')
    writer.writeheader()
    writer.writerows(found)
    if write:
        MANIFEST.write_text(buf.getvalue())
    elif MANIFEST.read_text()!=buf.getvalue():
        raise ValueError('source details changed')
    print('Checked',len(found),'HPPC files in three Borealis archives.')


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder',type=Path)
    parser.add_argument('--write',action='store_true')
    args = parser.parse_args()
    fetch(args.folder,args.write)
