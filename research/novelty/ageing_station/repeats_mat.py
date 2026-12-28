"""Small, pinned MATLAB readers for the two reductions and individual check-ups."""
import argparse
import csv
from hashlib import sha3_512
from pathlib import Path
from struct import unpack_from
import zlib
import impact_dma
from repeats_source import inventory

CAL_SHA='6f2c0c2aa0dfc9ecb240997027116d2004929876bac9a0a5bab5c81055d704ee10cc10809a6847ff381506d4cb34dc450fccf83b38a25f3274095d3a96c31d4d'
GOOD=('8604','8652','8723','8750','9255','8161','8186','8981')


def calendar(path):
    """Select only the 104 serials and 56-column summary in Cal_DMA_reduced."""
    h=sha3_512()
    z=zlib.decompressobj()
    spans=((189928,192456),(405780296,407369072))
    parts=[bytearray() for _ in spans]
    offset=0
    with path.open('rb') as f:
        head=f.read(241)
        h.update(head)
        assert b'all_good_cell_cal_DMA' in zlib.decompress(head[136:233])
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
    if h.hexdigest()!=CAL_SHA or not z.eof or offset!=407371704:
        raise ValueError('Cal MAT version or digest')
    return parts


def payload(data,start):
    k,n=unpack_from('<II',data,start)
    if k>>16:
        return data[start+4:start+4+(k>>16)],start+8
    return data[start+8:start+8+n],start+8+8*((n+7)//8)


def elements(data,offset):
    while offset<len(data):
        _,end=payload(data,offset)
        yield data[offset:end]
        offset=end
    assert offset==len(data)


def struct(m):
    assert unpack_from('<I',m,16)==(2,)
    names,i=payload(m,56)
    keys=[x.decode() for x in names.split(b'\x00') if x]
    return dict(zip(keys,elements(m,i),strict=True))


def text(m):
    return payload(m,48)[0].decode()


def nums(m,n):
    assert unpack_from('<III',m,8)==(6,8,6)
    assert unpack_from('<6I',m,32)==(n,1,1,0,9,8*n)
    return unpack_from(f'<{n}d',m,56)


def summary(mode,parts):
    serial,data=parts
    n,offset=(250,909517200-905556616) if mode=='cyc' else (104,407365176-405780296)
    assert unpack_from('<4Q',serial)==(1,2,n,1)
    assert unpack_from(f'<{n}Q',serial,32)==(8,)*n
    ids=serial[32+8*n:].decode('utf-16le')
    fields=[text(m) for m in impact_dma.items(data,offset)]
    cols=dict(zip(fields,impact_dma.items(data,0),strict=True))
    keys='numCurve tStep MaxAhStep MaxAhStepBefore MaxAhStepNext EffAh EffAhNewFirst EffAhNewSecond'.split()
    scalar=[nums(cols[k],n) for k in keys]
    for j,m in enumerate(elements(cols['data'],48)):
        s=struct(m)
        assert nums(s['MaxAhStep'],1)[0]==scalar[2][j]
        yield dict(mode=mode,row=j+1,cell=ids[8*j:8*j+8],
                   tFirstLine=round(nums(s['tFirstLine'],1)[0],11),
                   **{k:round(v[j],12) for k,v in zip(keys,scalar)})
    assert j+1==n


def source(path):
    """Numeric columns from the TestData timetable, with all rows kept."""
    data=path.read_bytes()
    j=128
    while j<len(data):
        k,n=unpack_from('<II',data,j)
        assert k==15
        last=zlib.decompress(data[j+8:j+8+n])
        j+=n+8
    # Last compressed matrix holds MCOS, whose first large struct is the timetable.
    raw=memoryview(last)
    tab=next(m for m in elements(raw[200:200+8+unpack_from('<I',raw,204)[0]],48)
             if len(m)>24 and unpack_from('<I',m,16)==(2,))
    t=struct(bytes(tab))
    names=[text(m) for m in elements(t['varNames'],48)]
    return dict(zip(names,elements(t['data'],48),strict=True))


def compare(folder,good):
    manifest=inventory(folder)
    fields={0:'Time',1:'DataSet',2:'t_Step',3:'Line',5:'U',6:'I',10:'Ah_Step',15:'Count',16:'State'}
    for suffix in GOOD:
        files=[k for k in manifest if '/cycle_ageing/' in k and k.endswith('_'+suffix+'.mat')]
        h,={manifest[k] for k in files}
        assert any('/Good_Cells/' in k for k in files) and any('/All_Cells/' in k for k in files)
        path=good/(suffix+'.mat')
        assert sha3_512(path.read_bytes()).hexdigest()==h
        key=next(k for k in files if '/All_Cells/' in k)[:-3]+'txt'
        raw=(folder/Path(key).name).read_bytes()
        assert sha3_512(raw).hexdigest()==manifest[key]
        lines=[s for s in raw.splitlines() if not s.startswith(b'~')]
        cols=source(path)
        n=unpack_from('<I',cols['Line'],32)[0]
        assert len(lines)==n+1 and lines[0].split(b'\t')[4]==b'CalcOnce'
        a={k:nums(cols[v],n) for k,v in fields.items()}
        err=0.
        for j,s in enumerate(lines[1:]):
            x=s.split(b'\t')
            err=max(err,max(abs(series[j]-float(x[k])) for k,series in a.items()))
        selected=[j for j in range(n-1) if a[3][j] in (14,15,17,18) and a[3][j]!=a[3][j+1]]
        assert len(selected)==8
        q=[abs(a[10][j]) for j in selected]
        yield dict(suffix=suffix,mat_sha3_512=h,rows=n,max_abs_diff=err,
                   ce1_pct=round(100*sum(q[2:4])/sum(q[:2]),8),
                   ce2_pct=round(100*sum(q[6:])/sum(q[4:6]),8))


def save(path,rows):
    with path.open('w') as f:
        for i,r in enumerate(rows):
            if not i:
                w=csv.DictWriter(f,list(r.keys()),lineterminator='\n')
                w.writeheader()
            w.writerow(r)


if __name__=='__main__':
    p=argparse.ArgumentParser()
    for key in ('folder','good','cyc','cal','out'):
        p.add_argument(key,type=Path)
    args=p.parse_args()
    save(args.out/'repeats_good.csv',compare(args.folder,args.good))
    save(args.out/'repeats_mat.csv',list(summary('cyc',impact_dma.select(args.cyc)))+
                                     list(summary('cal',calendar(args.cal))))
