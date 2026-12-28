"""Optional local replay of Cui V1.0. Read only the discharge measurement columns."""
import argparse
import csv
import io
import sys
from hashlib import sha256
from pathlib import Path

from instrument import LEVELS, events, summarize

HERE=Path(__file__).resolve().parent
BASE=HERE.parent
sys.path.insert(0,str(BASE))
sys.path.insert(0,str(BASE/'intervention'))
import replay
from comparison import SLOTS


def fmt(rows):
    f=io.StringIO()
    out=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
    out.writeheader()
    for r in rows:
        out.writerow({k:round(float(v),9) if isinstance(v,float) else v for k,v in r.items()})
    return f.getvalue()


def load(folder,r):
    import numpy as np
    data=replay.read_bytes(folder,r)
    if r['file'].endswith('.xlsx'):
        from openpyxl import load_workbook
        book=load_workbook(io.BytesIO(data),read_only=True,data_only=True)
        sheet,=book.worksheets
        rows=sheet.iter_rows(min_col=7,max_col=11,values_only=True)
        header=next(rows)
        raw=np.asarray([(a,b,v) for a,b,_,_,v in rows],float)
        book.close()
    else:
        header=tuple(data.split(b'\n',1)[0].strip().decode('utf-8-sig').split(',')[6:])
        raw=np.genfromtxt(io.BytesIO(data),delimiter=',',skip_header=1,usecols=(6,7,10))
    assert header==replay.HEADER
    t,i,v=raw[~np.isnan(raw).all(axis=1)].T
    assert np.isfinite(t+i+v).all()
    return (t-t[0]).round(7),i,v


def envelope(t,i,v):
    """Stress at unchanged pulse indices under adjacent-value, gain and offset boxes."""
    import numpy as np
    dt=np.diff(t)/7200
    def area(x):
        return np.r_[0.,np.cumsum((x[1:]+x[:-1])*dt)]
    def radius(x):
        return np.r_[0.,np.cumsum(dt*abs(np.diff(x)))]
    a=np.array([j for j,_,_ in events(t.tolist(),v.tolist())])
    d,j,h=area(-1000*i),area(v),t/3600
    ed=1.001*radius(1000*i)+area(abs(i))+h
    ej=radius(v)+.003*h
    def pos(level):
        idx=np.flatnonzero(v[a]<=level)
        if len(idx) and idx[0]:
            k=idx[0]
            return k-1+(v[a[k-1]]-level)/(v[a[k-1]]-v[a[k]])
    grid=np.arange(len(a))
    for level in LEVELS:
        u,b=pos(level+.003),pos(level-.003)
        if u is None or b is None:
            continue
        points=np.r_[u,grid[(grid>u)&(grid<b)],b]
        def limits(y,err):
            return (float(min(np.interp(points,grid,(y-err)[a]))),
                    float(max(np.interp(points,grid,(y+err)[a]))))
        yield level,(*limits(d,ed),*limits(j,ej))


def compact(t,i,v,cell,n):
    import numpy as np
    d=np.r_[0.,np.cumsum(np.diff(t)*(i[1:]+i[:-1])/(-7.2))]
    sec=t.tolist()
    raw=summarize(sec,v.tolist(),delivery=d.tolist())
    coarse=summarize(sec,(np.rint(v*100)/100).tolist())
    signals=[]
    for level in LEVELS:
        if level not in raw:
            raise ValueError((cell,n,level))
        x=raw[level]
        y=coarse.get(level)
        signals.append(dict(cell=cell,cycle=n,**x._asdict(),
                            h10=y.h if y else '',j10=y.j if y else '',
                            jump10=y.jump if y else ''))
    return signals


def build(folder):
    import numpy as np
    rows,boxes,records,pulses=[],[],{},[]
    for r in replay.manifest():
        c=int(r['cell'])
        if not 37<=c<=56 or c==45:
            continue
        n=1+2*SLOTS.index(int(r['slot']))+int(r['shunt'])
        if n==1:
            print(c,flush=True)
        t,i,v=load(folder,r)
        rows.extend(compact(t,i,v,c,n))
        hits=list(events(t.tolist(),v.tolist()))
        # First accepted load edge, independently observed in the upstream meter.
        drop=hits[0][1]
        k=np.flatnonzero(abs(v[:-1]-v[1:]-drop)<1e-10)[0]
        pulses.append(dict(cell=c,cycle=n,step_A=float(i[k]-i[k+1]),drop_V=drop,
                           time_s=float(t[k+1]),n=len(hits)))
        if c in (46,53):
            for level,(dl,du,jl,ju) in envelope(t,i,v):
                boxes.append(dict(cell=c,cycle=n,level=level,d_min=dl,d_max=du,j_min=jl,j_max=ju))
        if c==46:
            a=[k for k,_,_ in hits]
            j=np.r_[0.,np.cumsum((v[1:]+v[:-1])*np.diff(t)/7200)]
            records[n]=np.stack([t[a],v[a],j[a],j[a]*3600/t[a],np.array(hits)[:,2]],axis=1)
    collisions=[]
    for n in range(1,29,2):
        a,b=records[n],records[22]
        k=min(len(a),len(b))
        dt,dv,dj,dmean,ready=np.max(abs(a[:k]-b[:k]),axis=0)
        collisions.append(dict(cell=46,compared=22,ordinary=n,n_ordinary=len(a),
                               n_compared=len(b),common_k=k,time_max_s=dt,
                               voltage_max_mV=dv*1000,
                               mVh_max=dj*1000,mean_max_mV=dmean*1000,ready_max_s=ready))
    return dict(landmarks=fmt(rows),stress=fmt(boxes),collision=fmt(collisions),
                pulse=fmt(pulses))


INPUTS=('../challenge/training.csv','../source.csv','../replay.py','../challenge/life.csv','../challenge/files.csv',
        '../intervention/markers.csv','../intervention/comparison.py','../intervention/voltage.py',
        '../intervention/readout.csv','../features.csv')


def pinned():
    return fmt([dict(file=name,sha256=sha256((HERE/name).read_bytes()).hexdigest())
                for name in INPUTS])


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('folder',type=Path)
    p.add_argument('--write',action='store_true')
    args=p.parse_args()
    for name,text in dict(inputs=pinned(),**build(args.folder)).items():
        target=HERE/(name+'.csv')
        if args.write:
            target.write_text(text)
        elif target.read_text()!=text:
            raise ValueError('check failed '+name)
