"""Reconstruct Capkova cycling windows and check what the capacity table represents."""
import argparse
import csv
from decimal import Decimal as D
from hashlib import sha256
from io import StringIO
from pathlib import Path
from urllib.request import urlopen

HERE=Path(__file__).resolve().parent
SOURCE='https://zenodo.org/api/records/16527416/files/'
HASH={
    1:'3b6cca713401d28dba1a3ea886f92be9060797a0e8badcd07eb91b757d0f283a',
    3:'c8d03cc39e265a1bc9420005f8f1061e371d8e0ad61c70aa7083ca19a672cf3c',
    5:'cb7b1a2af3b2bef4bdaaf354a08c77b5ad91532f38f2e91110d1e35728bd2355',
}
# Voltage units in this extractor are 0.1 mV. Output time is in seconds.
RULES=(24400,23000,22000,21000,20000,19500,19000,18000)
EXTRA=(21050,20950,20050,20010,20005,19995,19990,19950,19550,19450,19050,18950)


def check(ok,why):
    if not ok:
        raise ValueError(why)


def read(root,n,fetch=False):
    name='VZ1_035_021_CVUT_D_%04d_v1.txt'%n
    path=root/name
    if fetch and not path.exists():
        with urlopen(SOURCE+name+'/content',timeout=120) as f:
            data=f.read()
        check(sha256(data).hexdigest()==HASH[n],name)
        path.write_bytes(data)
    buf=path.read_bytes()
    check(sha256(buf).hexdigest()==HASH[n],name)
    return buf.decode('latin-1').splitlines()


def label(v):
    return f's_{v/10000:.4f}V'


def trace(lines):
    data=[]
    duplicates=back=0
    for line in lines[1:]:
        fields=line.split()
        if len(fields)==4:
            check(fields[:2]==fields[2:] and len(data)==duplicates,'not the expected zoom')
            duplicates+=1
        else:
            check(len(fields)==2,'unexpected trace length')
        t=D(fields[0])*3600
        v=D(fields[1])*10000
        check(v==int(v),'voltage precision')
        if data and t<data[-1][0]:
            back+=1
            check(len(data)==duplicates and data[-1][0]-t==D('319.3128'),'backstep')
        data.append((t,int(v)))
    check((len(data),duplicates,back)==(80173,29656,1),'file layout')
    return data


def events(lines):
    data=trace(lines)
    def starts(v):
        return [k for k in range(1,len(data))
                if data[k-1][1]>=v>data[k][1] and 85*3600<data[k][0]<370*3600]
    starts_by_v={v:starts(v) for v in (24350,24400,24450)}
    check(all(len(v)==20 for v in starts_by_v.values()),'cycling block')
    yield ['cycle','row_start','row_end','start_s','end_s','duration_s',
           'gap_max_s','charge_transition_s','end_gap_s','rise_max_mV','n_2V',
           'end_v','prior_v','duration_start_2435_mV','duration_start_2445_mV',
           'duration_end_1510_mV','duration_end_1520_mV',
           *map(label,RULES[1:]+EXTRA)]
    for i,k in enumerate(starts_by_v[24400]):
        stop=next(j for j in range(k,len(data)) if data[j][1]<=15000)
        window=data[k-1:stop+1]
        times=[b[0]-a[0] for a,b in zip(window,window[1:])]
        rise=max(b[1]-a[1] for a,b in zip(window,window[1:]))
        check(min(times)>0 and max(times)<31 and times[0]<1,'discontinuity')
        end=data[stop][0]
        start=data[k][0]
        def crossings(v):
            return [b[0] for a,b in zip(window,window[1:]) if a[1]>v>=b[1]]
        yield [i+1,k+2,stop+2,start,end,end-start,max(times),times[0],times[-1],
               D(rise)/10,len(crossings(20000)),D(data[stop][1])/10000,
               D(data[stop-1][1])/10000,
               *(end-data[starts_by_v[v][i]][0] for v in (24350,24450)),
               *(crossings(v)[0]-start for v in (15100,15200)),
               *(end-crossings(v)[0] for v in RULES[1:]+EXTRA)]


def parse(lines,paired=False):
    groups={}
    for line in lines:
        line=line.strip()
        if not line or line.startswith('Cycles'):
            continue
        if line.endswith('C'):
            group=line
            groups[group]={}
            cell=0
        elif line.startswith('Cell'):
            cell=int(line[-1])
        else:
            cycle,*r=line.split()
            check(len(r)==(3 if paired else 8),'field count')
            key=int(cycle),cell
            check(key not in groups[group],'repeated observation')
            groups[group][key]=tuple(map(D,r))
    return groups


def compare(caplines,peaklines):
    groups=parse(caplines)
    peaks=parse(peaklines,True)
    check(set(groups)==set(peaks) and len(peaks)==10,'case count')
    # Compare every reported value, not only the normalized starting value.
    for table in (groups,peaks):
        check(table['30oC']==table['0.1C/0.2C'],'control mismatch')
    yield ['group','omitted_repeat','capacity_rows','fresh_total_mean','fresh_total_error',
           'fresh_first_share','fresh_first_error','fresh_second_share','fresh_second_error',
           'first_at_20','total_at_20','error_at_20','peak_1_V','peak_2_V',
           'max_share_sum_error','max_error_sum','negative_error_entries']
    for name,rows in groups.items():
        q,e,h,he,l,le,ce,ceerr=rows[0,0]
        check(q==ce==1 and e==ceerr==0,'normalized baseline')
        dif=max(abs(r[2]+r[4]-1) for r in rows.values())
        ed=max(abs(r[3]+r[5]) for r in rows.values())
        neg=sum(x<0 for r in rows.values() for x in r[1::2])
        yield [name,int(name=='0.1C/0.2C'),len(rows),q,e,h,he,l,le,
               rows[20,0][2],*rows[20,0][:2],
               *(peaks[name][0,j][0] for j in (1,2)),dif,ed,neg]


def save(name,rows,write):
    text=StringIO()
    w=csv.writer(text,lineterminator='\n')
    for row in rows:
        w.writerow([format(x,'f') if isinstance(x,D) else x for x in row])
    path=HERE/(name+'.csv')
    if write:
        path.write_text(text.getvalue())
    check(path.read_text()==text.getvalue(),name)


def run(root,fetch=False,write=False):
    if fetch:
        root.mkdir(parents=True,exist_ok=True)
    raw={k:read(root,k,fetch) for k in HASH}
    save('times',events(raw[1]),write)
    save('plateaus',compare(raw[3],raw[5]),write)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('cache',type=Path)
    p.add_argument('--fetch',action='store_true')
    p.add_argument('--write',action='store_true')
    a=p.parse_args()
    run(a.cache,a.fetch,a.write)
