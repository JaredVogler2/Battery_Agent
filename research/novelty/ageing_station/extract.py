"""Hash all 818 source files and reduce event and clock summaries in one process."""
import argparse
import csv
import ctypes as c
from datetime import datetime
from hashlib import sha256,sha3_512
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
TABLES = HERE.parents[2]/'projects'/'ageing'/'results'
COUNTS = 'rows same_step directional elapsed_back elapsed_equal step_back repeat id_back id_skip one_four rollback state_four timer_mismatch'.split()
PIN = '998701e530d7fb01b87ca760257a2129a4e8923c40912d0e25c284995b0c48d8'


class Row(c.Structure):
    _fields_=[(n,c.c_double) for n in ('t','step','q')]+[(n,c.c_long) for n in ('id','line','state')]+[('cmd',c.c_char*64)]


EVENT = c.CFUNCTYPE(None,c.c_long,c.POINTER(Row),c.POINTER(Row),c.c_double)


def read(table):
    with (TABLES/(table+'.csv')).open() as f:
        yield from csv.DictReader(f)


def inventory(folder):
    raw=(folder/'checksums.sha3-512').read_bytes()
    if sha256(raw).hexdigest()!=PIN:
        raise ValueError('manifest mismatch')
    paths={p.replace(chr(92),'/'):h for h,p in
           (row.split(' *',1) for row in raw.decode('utf-8-sig').splitlines())}
    checks={r['record']:r for k in ('availability_inputs','repeat_inputs','cycling_inputs')
            for r in read(k) if r['cohort']=='cycling'}
    source={Path(r['path']).stem+'.txt':paths[r['path'][:-3]+'txt'] for r in read('folds')}
    if len(checks)!=818 or len(set(source.values()))!=818 or source!={k:r['sha3_512'] for k,r in checks.items()}:
        raise ValueError('index mismatch')
    return checks


def parse(stream):
    h={}
    for line in stream:
        if line.startswith(b'~Time['):
            break
        key,_,val=line[1:].decode('latin1').strip().partition(': ')
        h[key]=val
    schema='Time[h] DataSet t-Step[h] Line Command U[V] I[A] Ah[Ah] Ah-Charge Ah-Discharge Ah-Step Ah-Set Wh[Wh] Wh-Step T1[°C] Cyc-Count State'
    if line[1:].decode('latin1').strip().split('\t')!=schema.split():
        raise ValueError('header')
    dt=lambda field:datetime.strptime(h[field+' of Test'],'%d.%m.%Y %H:%M:%S')
    serial=re.fullmatch(r'(?:MJBRe_?)?([0-9]{3})',h['Battery serial'])
    if not serial:
        raise ValueError(h['Battery serial'])
    return dict(cell='MJBRe'+serial.group(1),channel=h['Testchannel'],
                start=dt('Start').isoformat(),end=dt('End').isoformat())


def scan(lib,path,base,writer):
    digest=sha3_512()
    last=Row()
    counters=(c.c_long*len(COUNTS))()
    short=path.stem.rsplit('_',1)[-1]
    errors=[]
    @EVENT
    def event(index,a,b,back):
        try:
            x,y=a.contents,b.contents
            writer.writerow([base['record'],index,x.line,y.line,x.cmd.decode(),y.cmd.decode(),x.id,y.id,
                            x.state,y.state,round(y.t*3600,6),round((y.t-x.t)*3600,6),
                            round((y.step-x.step)*3600,6),round(back,9)])
        except Exception as exc:
            errors.append(exc)
    with path.open('rb') as f:
        h=parse(f)
        if any(base[k]!=v for k,v in h.items()):
            raise ValueError((path.name,h))
        n=f.tell()
        f.seek(0)
        digest.update(f.read(n))
        while data:=f.read(1<<19):
            if not data.endswith(b'\n'):
                data+=f.readline()
            digest.update(data)
            if b'\0' in data or not data.endswith(b'\n'):
                raise ValueError('line ending')
            status=lib.reduce_rows(c.create_string_buffer(data),c.byref(last),counters,event)
            if status or errors:
                raise ValueError((short,counters[0],status,errors))
    if digest.hexdigest()!=base['sha3_512']:
        raise ValueError('SHA3 mismatch '+short)
    return dict(record=path.name,**h,elapsed_s=round(last.t*3600,6),**dict(zip(COUNTS,counters)))


def run(folder,library,out):
    data=inventory(folder)
    lib=c.CDLL(str(library.resolve()))
    lib.reduce_rows.argtypes=(c.c_char_p,c.POINTER(Row),c.POINTER(c.c_long),EVENT)
    lib.reduce_rows.restype=c.c_int
    with (out/'records.csv').open('w') as f, (out/'events.csv').open('w') as g:
        w=csv.writer(g,lineterminator='\n')
        w.writerow('record row prev_line line prev_cmd cmd prev_id id prev_state state t_s dt_s step_dt_s back_mAh'.split())
        for j,(key,r) in enumerate(sorted(data.items()),1):
            result=scan(lib,folder/key,r,w)
            if j==1:
                a=csv.DictWriter(f,list(result),lineterminator='\n')
                a.writeheader()
            a.writerow(result)
            if j%50==0 or j==818:
                print('verified',j,flush=True)
                f.flush()
                g.flush()


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('folder',type=Path)
    p.add_argument('library',type=Path)
    p.add_argument('out',type=Path)
    args=p.parse_args()
    run(args.folder,args.library,args.out)
