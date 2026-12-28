"""Rebuild F16 aggregate features from Cui et al. V1.0, DOI 10.5281/zenodo.7703318.

The offline analysis does not import NumPy or openpyxl. Reading raw traces here
requires both. Files are read from the source directory, no network access.
"""
from pathlib import Path
from math import fsum
from hashlib import sha256
from collections import Counter
import argparse
import csv
import gzip
import io
import os
from taper import Span,Point,diagnostic

HERE=Path(__file__).resolve().parent
HEADER=('测试时间/Sec','电流/A','容量/Ah','SOC|DOD/%','电压/V')
COLUMNS=('cell group slot shunt status start_zero gap_s charge_step_s discharge_step_s '
         'clock_duplicates end_ok charge_mAh net_mAh counter_net_mAh active_h volt_hours '
         'loaded_drop_mV tau_s ratio ratio_low ratio_high duration_s relative_duration '
         'single_mS scale_nominal scale_upper scale_if95 violates violates_stress').split()


def manifest(prefix=''):
    with (HERE/(prefix+'source.csv')).open() as f:
        return list(csv.DictReader(f))


def read_bytes(root,row):
    path=root/row['file']
    if path.exists():
        data=path.read_bytes()
    else:
        # Support a compact local cache as well as the original directory layout.
        data=gzip.open(root/(path.name+'.gz'),'rb').read()
    if sha256(data).hexdigest()!=row['sha256']:
        raise ValueError('source hash mismatch '+row['file'])
    return data


def phases(name,data):
    import numpy as np
    if name.endswith('.xlsx'):
        from openpyxl import load_workbook
        book=load_workbook(io.BytesIO(data),read_only=True,data_only=True)
        sheet,=book.worksheets
        rows=sheet.values
        header=tuple(x or '' for x in next(rows))
        raw=np.asarray(list(rows),dtype=float)
        book.close()
    else:
        header=tuple(data.split(b'\n',1)[0].strip().decode('utf-8-sig').split(','))
        raw=np.genfromtxt(io.BytesIO(data),delimiter=',',skip_header=1)
    if header!=(*HEADER,'',*HEADER) or raw.ndim!=2 or raw.shape[1]!=11:
        raise ValueError('header or column mismatch')
    for block in [raw[:,:5],raw[:,6:]]:
        block=block[~np.isnan(block).all(axis=1)]
        t,i,q,_,v=block.T
        if len(t)<3 or not np.isfinite(block[:,[0,1,2,4]]).all():
            raise ValueError('missing measurement')
        if min(np.diff(t))<0 or t[-1]<=t[0] or min(v)<=0:
            raise ValueError('bad time or voltage')
        yield t,i,q,v


def integrate(phase):
    import numpy as np
    t,i,q,v=phase
    h=np.diff(t)/3600
    def area(x):
        return fsum((x[1:]+x[:-1])*.5*h)
    return area(i)*1000,area(v),float((t[-1]-t[0])/3600)


def taper(c,scale):
    import numpy as np
    t,i,q,v=c
    points=[]
    for threshold in (1.2,.9,.6):
        indices=np.flatnonzero((v>=4.15)&(i<=threshold*scale))
        if not len(indices) or not indices[0] or i[indices[0]-1]<=threshold*scale:
            return None
        j=indices[0]
        points.append(Point(float(t[j]),float(i[j]),float(v[j])))
    try:
        return Span(*points)
    except ValueError:
        return None


def features(c,d,scale):
    import numpy as np
    qc,vc,hc=integrate(c)
    qd,vd,hd=integrate(d)
    if qc<=0 or qd>=0:
        raise ValueError('phase sign')
    tc,_,ac,uc=c
    td,_,ad,ud=d
    load=None
    if td[-1]-td[0]>=600:
        p=np.interp(td[0]+np.array([60.,600.]),td,ud)
        load=float((p[0]-p[1])*1000)
    summary=dict(start_zero=int(tc[0]==0),gap_s=float(td[0]-tc[-1]),
                 charge_step_s=float(max(np.diff(tc))),discharge_step_s=float(max(np.diff(td))),
                 clock_duplicates=int((np.diff(tc)==0).sum()+(np.diff(td)==0).sum()),
                 end_ok=int(4.17<=uc[-1]<=4.23 and 2.70<=ud[-1]<=2.80),
                 charge_mAh=qc,net_mAh=qc+qd,counter_net_mAh=float((ac[-1]-ad[-1])*1000),
                 active_h=hc+hd,volt_hours=vc+vd,loaded_drop_mV=load)
    return summary,taper(c,scale)


def clock_audit(c,d):
    """Half-width when each unknown signal stays between adjacent samples."""
    import numpy as np
    def width(x,col):
        return fsum(np.diff(x[0])*abs(np.diff(x[col])))/7200
    return dict(
        charge_end_error_mV=float((c[3][-1]-4.2)*1000),
        load_end_error_mV=float((d[3][-1]-2.75)*1000),
        load_min_error_mV=float((min(d[3])-2.75)*1000),
        charge_box_mAh=1000*width(c,1),
        load_box_mAh=1000*width(d,1),
        exposure_box_Vh=width(c,3)+width(d,3),
        load_counter_resets=int((np.diff(d[2])<0).sum()),
        total_reverse_mAh=fsum(np.diff(d[0])*np.maximum(0,d[1][:-1]))/3.6)


def extract(root,prefix='',audit=None):
    refs={}
    for k,r in enumerate(manifest(prefix)):
        data=read_bytes(root,r)
        row={key:r[key] for key in ('cell','group','slot','shunt')}
        if r['exclude']:
            yield dict(row,status=r['exclude'])
            continue
        try:
            c,d=phases(r['file'],data)
            part,clock=features(c,d,2.4/2.7 if '523' in r['group'] else 1.)
        except Exception as exc:
            raise ValueError(r['file']) from exc
        if audit is not None:
            audit.append(dict(row,**clock_audit(c,d)))
        row.update(part)
        if not int(r['shunt']) and int(r['slot'])==1000:
            refs[r['cell']]=clock
        ref=refs[r['cell']]
        if clock is None:
            status='no_span'
        elif ref is None:
            status='no_reference'
        else:
            status='ok'
            row.update(diagnostic(ref,clock,int(r['slot']) if int(r['shunt']) else 0))
        if k%100==0:
            print('processed',k,flush=True)
        yield dict(row,status=status)


def render(rows,fields=COLUMNS):
    text=io.StringIO()
    w=csv.DictWriter(text,fieldnames=fields,lineterminator='\n')
    w.writeheader()
    for r in rows:
        w.writerow({k:format(x,'.8f') if isinstance(x,float) else x for k,x in r.items()})
    return text.getvalue()


def verify(root,write=False,prefixes=('', 'random_')):
    def save(name,text):
        path=HERE/(name+'.csv')
        if write:
            path.write_text(text)
        elif path.read_text()!=text:
            raise ValueError('features differ for '+name)
    for prefix in prefixes:
        audit=[]
        rows=list(extract(Path(root),prefix,audit))
        print(Counter((r['group'],r['status']) for r in rows))
        save(prefix+'features',render(rows))
        save(prefix+'clocks',render(audit,list(audit[0])))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source',nargs='?',default=os.environ.get('CUI_SOURCE'))
    parser.add_argument('--write',action='store_true')
    args=parser.parse_args()
    if not args.source:
        parser.error('provide the V1.0 folder or CUI_SOURCE')
    verify(args.source,args.write)
