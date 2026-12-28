"""Rest records from the indexed Borealis HPPC files and five HAKADI logs.

Use A123_DATA.md for provenance and the license of the LFP adaptations.
"""
import csv
from hashlib import sha256
from itertools import groupby
from pathlib import Path
from statistics import median

import numpy as np

CHARGING = Path(__file__).resolve().parents[1]
AGEING = CHARGING.parent/'ageing'


def clock(text):
    h,m,s = text.split(':')
    return (int(h)*60+int(m))*60000+round(float(s)*1000)


def trace(info,points):
    t,volts,amps = map(np.asarray,zip(*points))
    if not np.isfinite(volts).all() or not np.isfinite(amps).all():
        raise ValueError('invalid rest reading')
    return dict(**info,t=t-t[0],v=1000*volts,i=amps)


def lfp(root,extended=False):
    with (AGEING/'results/a123_audit.csv').open() as f:
        audit = {(r['archive'],r['name']):r for r in csv.DictReader(f)}
    with (AGEING/'a123.tsv').open() as f:
        index = list(csv.DictReader(f,delimiter='\t'))
    ids = set()
    for entry in index:
        key = entry['archive'],entry['name']
        meta = audit[key]
        raw = root.joinpath(*key).read_bytes()
        if sha256(raw).hexdigest()!=entry['sha256']:
            raise ValueError(key)
        body = raw[raw.index(b'Time Stamp,'):]
        if sha256(body).hexdigest()!=meta['body_sha256']:
            raise ValueError('changed table')
        if meta['duplicate_of']:
            continue
        if meta['body_sha256'] in ids:
            raise ValueError('duplicate')
        ids.add(meta['body_sha256'])
        clean = meta['complete']=='True' and meta['flagged_rows']=='0' and not meta['messages']
        table = csv.reader(body.decode('latin1').splitlines())
        if next(table)[7:10]!=['Procedure','Voltage','Current'] or next(table)[8:10]!=['[V]','[A]']:
            raise ValueError('header')
        rows = (r for r in table if r[2]!='MSG')
        previous = None
        for (proc,step),g in groupby(rows,lambda r:(r[7],int(r[1]))):
            batch = list(g)
            if proc=='HPPC_4pulse_Return' and step in (3,13,23,33):
                info = dict(source='A123',cell=meta['cell'],file=meta['record'],
                            clean=clean,load=str(step),direction='discharge')
                if (not previous or previous[-1][7]!=proc or int(previous[-1][1])!=step-1
                    or not all(r[2].startswith('DCH') for r in previous)
                    or not all(r[2].startswith('PAU') for r in batch)
                    or not (1000 if extended else 9950)<=clock(previous[-1][4])<=10050):
                    yield dict(**info,skip='protocol')
                else:
                    info.update(duration=clock(previous[-1][4]),offset=clock(batch[0][4]))
                    yield trace(info,[(clock(r[4]),float(r[8]),float(r[9])) for r in batch])
            previous = batch
    if len(ids)!=114:
        raise ValueError('coverage')


def sodium(root,extended=False):
    names = (CHARGING/'monikes.sha256').read_text().splitlines()
    for idx,line in enumerate(names,1):
        digest,name = line.split()
        raw = (root/name).read_bytes()
        if sha256(raw).hexdigest()!=digest:
            raise ValueError(name)
        header = ['step','mode','time','voltage','current']
        table = csv.reader(raw.decode().splitlines())
        if next(table)!=header:
            raise ValueError('header')
        previous = None
        for mode,g in groupby((r for r in table if r!=header),lambda r:int(r[1])):
            batch = list(g)
            if mode==0 and previous and previous[0][1] in (('2','3') if extended else ('2',)):
                amps = median(float(x[4]) for x in previous)
                info = dict(source='HAKADI',cell='2',file=f'run{idx}',clean=True,
                            load='high' if idx<3 else 'low',
                            direction='discharge' if amps<0 else 'charge')
                ms = int(previous[-1][2])-int(previous[0][2])
                info.update(duration=ms,offset=0)
                if not (9800<=ms<=10200 or (ms>=100000 and previous[0][1]=='3')):
                    yield dict(**info,skip='protocol')
                else:
                    yield trace(info,[(int(r[2]),float(r[3]),float(r[4])) for r in batch])
            previous = batch
