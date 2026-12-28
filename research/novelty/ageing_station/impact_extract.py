"""Independent CapCC reduction of the Bahrke et al. cycling check-ups."""
import argparse
import csv
from hashlib import sha3_512
from pathlib import Path
import extract
import station

STEPS = (14,15,17,18)*2


def measure(handle):
    """Reduce contiguous phases of two CapCCs without relying on Cyc-Count."""
    blocks=[]
    for s in handle:
        fields=s.split(b'\t')
        line=int(fields[3])
        if line>19:
            break
        if line not in STEPS:
            continue
        if not blocks or blocks[-1]['line']!=line:
            blocks.append(dict(line=line,t=0.,integral=0.,event=0))
        b=blocks[-1]
        sign=1 if line<17 else -1
        assert fields[4]==(b'Charge' if sign==1 else b'Discharge')
        t=float(fields[2])
        assert t>=b['t']
        b['integral']+=sign*float(fields[6])*(t-b['t'])
        b.update(t=t,counter=sign*float(fields[10]),end_V=float(fields[5]),
                 event=max(b['event'],int(fields[16])==4))
    if tuple(b['line'] for b in blocks)!=STEPS:
        raise ValueError([b['line'] for b in blocks])
    out={}
    for n in range(2):
        pair=blocks[4*n:4*n+4]
        out[f'state4_{n+1}']=int(any(b['event'] for b in pair))
        for j,kind in enumerate(('charge','discharge')):
            cc,cv=pair[2*j:2*j+2]
            for field in ('counter','integral'):
                out[f'{kind}{n+1}_{field}_Ah']=round(cc[field]+cv[field],10)
            out[f'{kind}{n+1}_CC_h']=round(cc['t'],8)
            out[f'{kind}{n+1}_end_V']=round(cv['end_V'],5)
    return out


def run(folder,out):
    data=extract.inventory(folder)
    hashes={h for h,p in (line.split(' *',1) for line in
            (folder/'checksums.sha3-512').read_text(encoding='utf-8-sig').splitlines())
            if '/cycle_ageing/Good_Cells/' in p.replace(chr(92),'/')}
    meta={Path(m['path']).stem+'.txt':m for m in extract.read('folds')}
    with out.open('w') as f:
        for i,row in enumerate(station.table(station.HERE,'records')):
            d=station.record(row)
            name=d['record']
            m=meta[name]
            good=int(m['sha3_512'] in hashes)
            assert good==(int(m['copies'])>1)
            with (folder/name).open('rb') as s:
                header=extract.parse(s)
                assert all(row[k]==v for k,v in header.items())
                try:
                    values=measure(s)
                except Exception:
                    print('check',name)
                    raise
                s.seek(0)
                digest=sha3_512()
                while block:=s.read(1<<20):
                    digest.update(block)
                if digest.hexdigest()!=data[name]['sha3_512']:
                    raise ValueError(name)
            entry=dict(record=name,cell=m['cell'],protocol=m['protocol'],good_mat=good,
                       gap=int(abs(d['adjusted'])>120),state4=int(bool(d['state_four'])),**values)
            if i==0:
                w=csv.DictWriter(f,entry.keys(),lineterminator='\n')
                w.writeheader()
            w.writerow(entry)
            if (i+1)%100==0:
                print(i+1,flush=True)
    assert i==817


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('folder',type=Path)
    p.add_argument('out',type=Path)
    a=p.parse_args()
    run(a.folder,a.out)
