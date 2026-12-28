"""Read and pin the two Chien et al. standard sulfur coin-cell records.

Source https://doi.org/10.5281/zenodo.3514967, CC BY 4.0. Keep times relative
to the first step-8 point in microseconds and voltage in microvolts. No
temperature or cycle values are passed to any forecast. See external.md.
"""
import argparse
from collections import defaultdict
import csv
from decimal import Decimal as D
from hashlib import sha256
from io import BytesIO
from itertools import groupby, pairwise
from pathlib import Path
from statistics import median
from urllib.request import urlopen
from zipfile import ZipFile

from archive import HERE, records, save

URL = 'https://zenodo.org/api/records/3514967/files/data.zip/content'
SHA = 'e7e738408dbbf52eea2c7bba41b24953ae1c0788dab87bc10dd9ac01451aeb7a'
BOOKS = {10:('Channel_1-027',47327,24),6:('Channel_1-003',49680,22)}
U = 1_000_000


def raw(path, fetch=False):
    if fetch and not path.exists():
        with urlopen(URL,timeout=180) as response:
            content=response.read()
        records.check(sha256(content).hexdigest()==SHA,'unexpected bytes')
        path.write_bytes(content)
    buf=path.read_bytes()
    records.check(sha256(buf).hexdigest()==SHA,'input digest')
    return ZipFile(BytesIO(buf))


def data(cache,fetch=False):
    from openpyxl import load_workbook
    modes = [['uL_mg','cycle','first_row','last_row','samples','interruptions',
              'duration_s','initial_step_s','first_V','last_V','min_mA','median_mA',
              'max_mA','q_difference_mAh','largest_gap_s','longest_restart_gap_s',
              'max_interrupt_time_error_s','offscale_samples','next_step']]
    output=[['uL_mg','cycle','time_us','voltage_uV','on_load']]
    with raw(cache,fetch) as z:
        for es,(name,n,end) in BOOKS.items():
            content=z.read(f'data/standard_coincell_{es}.xlsx')
            w=load_workbook(BytesIO(content), read_only=True, data_only=True)
            body=w[name].values
            records.check(next(body)[:10]==(
                'Data_Point','Test_Time(s)','Date_Time','Step_Time(s)','Step_Index',
                'Cycle_Index','Current(A)','Voltage(V)','Charge_Capacity(Ah)',
                'Discharge_Capacity(Ah)'), 'header')
            rows=list(body)
            w.close()
            records.check(len(rows)==n and all(row[0]==i+1 for i,row in enumerate(rows)),
                          'row count or order')
            records.check(all(r[1]<s[1] for r,s in pairwise(rows)), 'source time')
            cycles=[]
            for c,group in groupby(rows,key=lambda r:r[5]):
                g=list(group)
                cycles.append(c)
                if c==1:
                    records.check(set(r[4] for r in g)=={1,2,3,4,5},'formation steps')
                    continue
                records.check(set(r[4] for r in g)=={7,8,9,11,12},'unseen steps')
                seg=[r for r in g if r[4] in (8,9)]
                a,b=seg[0],seg[-1]
                records.check(b[0]+1-a[0]==len(seg) and a[4]==b[4]==8,'discharge extent')
                records.check(rows[b[0]][4]==11 and 1.799<b[7]<1.801,'terminal sample')
                records.check(all(r[6]<0 if r[4]==8 else r[6]==0 for r in seg),'load')
                gap=max(s[1]-r[1] for r,s in pairwise(seg))
                starts=[s for r,s in pairwise(seg) if r[4]==9 and s[4]==8]
                restarts=[s[1]-r[1] for r,s in pairwise(seg) if r[4]==9 and s[4]==8]
                stops=[r for r,s in pairwise(seg) if r[4]==8 and s[4]==9]
                records.check(len(stops)==len(starts) and all(abs(r[3]-300)<.1 for r in stops),
                              'interruption pattern')
                offset=max(abs(r[1]-a[1]-300-k*301) for k,r in enumerate(stops))
                active=[r for r in seg if r[4]==8]
                current=[r[6]*1000 for r in active]
                reference=median(current)
                odd=[r for r in active if abs(r[6]*1000-reference)>.005]
                records.check(all(r[3]<.00001 for r in odd),'anomalous load')
                vals=(b[1]-a[1],a[3],a[7],b[7],min(current),reference,max(current),
                      (b[9]-a[9])*1000,gap,max(restarts),offset)
                modes.append([es,c,a[0]+1,b[0]+1,len(seg),len(stops),
                              *(f'{x:.8f}' for x in vals),len(odd),rows[b[0]][4]])
                for r in seg:
                    t=round((D(str(r[1]))-D(str(a[1])))*U)
                    v=round(D(str(r[7]))*U)
                    output.append([es,c,t,v,int(r[4]==8)])
            records.check(cycles==list(range(1,end+1)), 'cycle sequence')
    return output,modes


def load():
    series = {es:defaultdict(list) for es in BOOKS}
    with (HERE/'coin.csv').open() as f:
        rows=csv.reader(f)
        next(rows)
        for row in rows:
            es,c,t,v,on=map(int,row)
            series[es][c].append((t,v,on))
    for es,group in series.items():
        records.check(list(group)==list(range(2,BOOKS[es][2]+1)),'missing cycle')
        for c,s in group.items():
            records.check(s[0][0]==0 and s[0][2]==s[-1][2]==1,'endpoints')
            records.check(all(r[0]<q[0] for r,q in pairwise(s)), 'clock')
    return series


def run(cache,fetch=False,write=False):
    a,b=data(cache,fetch)
    save('coin',a,write)
    save('protocol',b,write)
    load()
    print(len(a)-1,'rows',len(b)-1,'discharges')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('zipfile',type=Path)
    p.add_argument('--fetch',action='store_true')
    p.add_argument('--write',action='store_true')
    a=p.parse_args()
    run(a.zipfile,a.fetch,a.write)
