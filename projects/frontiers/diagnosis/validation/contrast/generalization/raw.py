"""Raw replay from a local cache. Run voltage before meters to seal the first pass.

The first SQL projection contains no current column. All information on
the comparison targets comes from the second projection after the seal.
"""
from argparse import ArgumentParser
import csv
from hashlib import md5
import json
import math
from pathlib import Path
import sys
from statistics import mean

from study import (HERE,BLOCKS,PLAN,ORIGINAL,MODES,ANCHORS,read,write,
                   digest,clocks,pair)
import duckdb
import numpy as np
sys.path.insert(0,str(HERE.parent))
import instrument

INDEX = "https://dataverse.csuc.cat/api/datasets/:persistentId/?persistentId=doi:10.34810/data2395"
BASE = "https://dataverse.csuc.cat/api/access/datafile/"
REF = "WLTP_Driving_cycle_reference.tab"
TEXT = "Readme.txt"
CON = duckdb.connect(config={"threads":1})


def manifest(cache,blocks=BLOCKS):
    record = json.loads((cache/"pack.json").read_text())["data"]["latestVersion"]
    if (record["versionNumber"],record["versionMinorNumber"],record["id"])!=(3,0,6066):
        raise ValueError("Use CORA version 3.0")
    entries = {item["label"]:item for item in record["files"]}
    ids = {int(name[11:14]):name for name in entries if name.endswith(".parquet")}
    sequence = "".join("C" if "Capacity" in ids[i] else "W" for i in range(1,411))
    available = [i for i in range(186,408) if sequence[i-1:i+3]=="CCWW"]
    if available[::2]!=list(BLOCKS):
        raise ValueError("Check cycle ordering")
    for n in (TEXT,REF,*[i for m in blocks for i in range(m,m+4)]):
        name = ids[n] if type(n)==int else n
        meta = entries[name]["dataFile"]
        path = cache/name
        if entries[name]["restricted"] or md5(path.read_bytes()).hexdigest()!=meta["md5"]:
            raise ValueError(name)
        url = BASE+str(meta["id"])+("?format=original" if name==REF else "")
        yield dict(cycle=n,filename=name,url=url,bytes=path.stat().st_size,
                   md5=meta["md5"],sha256=digest(path))


def protocol(cache):
    with (cache/REF).open() as f:
        values = [float(row["Current Adapted [A]"]) for row in csv.DictReader(f)]
    if len(values)!=1801:
        raise ValueError("Unexpected driving reference")
    return -1000.*mean(values)


def raw_file(path,cycle,dynamic,meters=False):
    names = ["Cycle","Semicycle","Timestamp"]
    names += [f"Voltage_Cell_P{i}S{j} [V]" for i in (1,2,3) for j in range(1,13)]
    if meters:
        names += ["Current_Actual_Battery [A]"]+[f"Current_Actual_P{i} [A]" for i in (1,2,3)]
    columns = ",".join('"'+k+'"' for k in names)
    sql = f"SELECT file_row_number,{columns} FROM read_parquet(?,file_row_number=true) WHERE Semicycle=? ORDER BY file_row_number"
    stage = "WLTP" if dynamic else "Capacity check Discharge"
    data = CON.execute(sql,[str(path),stage]).fetchnumpy()
    if len(data["Timestamp"])<2 or not np.all(np.diff(data["file_row_number"])==1):
        return "missing_or_split_stage",None,None
    if set(data["Cycle"])!={f"Cycle_{cycle}"}:
        raise ValueError(f"Unexpected cycle {cycle}")
    t = np.asarray((data["Timestamp"]-data["Timestamp"][0])/np.timedelta64(1,"s"),float)
    if not (np.all(np.diff(t)>0) and np.max(np.diff(t))<=2):
        return "time",None,None
    v = np.array([data[c] for c in names[3:39]],dtype=float).reshape(3,12,-1)
    valid = np.all(np.isfinite(v)&(v>=2)&(v<=4.5),axis=(1,2))
    v = np.mean(v,axis=1)
    v[~valid] = np.nan
    current = None
    if meters:
        current = -1000.*np.array([data[c] for c in names[39:]],dtype=float)
        if not np.all(np.isfinite(current)):
            raise ValueError(f"Current integrity {cycle}")
    return t,v,current


def prefix(t,v):
    y = (v[...,1:]+v[...,:-1])*np.diff(t)/7200.
    return np.concatenate((np.zeros(v.shape[:-1]+(1,)),np.cumsum(y,axis=-1)),axis=-1)


def profile(t,v,current=None):
    rows = [t/3600.,prefix(t,v)]
    if current is not None:
        rows.extend(prefix(t,current))
    return t,v,np.array(rows)


def brackets(profile,level,phased):
    t,v,totals = profile
    if not phased:
        idx = np.where((v[:-1]>=level)&(v[1:]<level))[0]
        if not len(idx):
            return np.full((1,len(totals)),np.nan)
        i = idx[0]
        f = (v[i]-level)/(v[i]-v[i+1])
        return (totals[:,i]*(1-f)+totals[:,i+1]*f)[None,:]
    count = int(t[-1])+1
    clock = np.arange(count)
    y = np.interp(clock,t,v)
    crossing = np.flatnonzero((y[:-1800]>=level)&(y[1800:]<level))
    out = np.full((1800,len(totals)),np.nan)
    if len(crossing):
        phases,ids = np.unique(crossing%1800,return_index=True)
        k = crossing[ids]
        f = (y[k]-level)/(y[k]-y[k+1800])
        for h,raw in enumerate(totals):
            out[phases,h] = np.interp(k,t,raw)*(1-f)+np.interp(k+1800,t,raw)*f
    return out


def aggregate(a,b,mode):
    """Average over jointly observed phases separately at each voltage."""
    vals,counts=[],[]
    for level in ANCHORS:
        x = brackets(a,level,mode=="W")
        y = brackets(b,level,mode in ("W","C_to_W"))
        if mode=="C_to_W":
            keep = np.isfinite(y[:,0])
            ok = keep.sum()>=90 and np.isfinite(x[0,0])
            if ok:
                vals.append((x[0],np.mean(y[keep],axis=0)))
        else:
            keep = np.isfinite(y[:,0])&np.isfinite(x[:,0])
            ok = keep.sum()>=(90 if mode=="W" else 1)
            if ok:
                vals.append((np.mean(x[keep],axis=0),np.mean(y[keep],axis=0)))
        counts.append(int(keep.sum()))
    if len(vals)!=2:
        return counts,None
    start,end = np.array(vals)
    if np.min((end-start)[:,:2])<=0 or min(end[:,0])<=0:
        return counts,None
    return counts,(end-start,end)


def current_result(files):
    audit=[]
    for n,(t,v,z) in files.items():
        if isinstance(t,str):
            continue
        q = prefix(t,z)[:,-1]
        diff = z[0]-z[1:].sum(axis=0)
        audit.append(dict(cycle=n,n=len(t),seconds=float(t[-1]),max_dt=float(max(np.diff(t))),
                          total=float(q[0]),branch_sum=float(sum(q[1:])),
                          mean_delta_mA=float(3600*(q[0]-sum(q[1:]))/t[-1]),
                          abs_delta_mA=float(3600*prefix(t,abs(diff))[-1]/t[-1])))
    return audit


def evaluate(block,files,ma):
    packet = []
    features = []
    for mode in MODES:
        i,j=pair(block,mode)
        current = ma if mode in ("W","W_raw") else 640.
        for p in range(3):
            if any(isinstance(files[h][0],str) for h in (i,j)):
                counts,res = [None,None],None
            else:
                paths = [profile(t,v[p],z) for t,v,z in (files[i],files[j])]
                counts,res = aggregate(*paths,mode)
            key = dict(block=block,mode=mode,branch=p+1)
            row = dict(**key,ma=current,phases4=counts[0],phases35=counts[1],
                       valid=int(res is not None),h1=None,h2=None,j1=None,j2=None,
                       end1=None,end2=None,clock=None,two_time=None,two_voltage=None)
            if res is not None:
                spans,end = res
                h1,h2 = map(float,spans[:,0])
                j1,j2 = map(float,spans[:,1])
                t1,t2 = map(float,end[:,0])
                row.update(h1=h1,h2=h2,j1=j1,j2=j2,end1=t1,end2=t2,
                           **clocks(current,h1,h2,j1,j2,t1,t2))
                if spans.shape[1]>2:
                    packet.append(dict(**key,**{f"{name}_{q+1}":float(spans[q,k+2])
                           for q in range(2) for k,name in enumerate(("total","p1","p2","p3"))}))
            features.append(row)
    return features,packet


def original(files):
    for n,(t,v,_) in files.items():
        times = list(t)
        for p in range(3):
            status = t if isinstance(t,str) else "voltage" if not np.isfinite(v[p]).all() else "valid"
            summary = instrument.summarize(times,list(v[p]),levels=ANCHORS) if status=="valid" else {}
            row = dict(cycle=n,branch=p+1,status=status,hits4=int(4. in summary),hits35=int(3.5 in summary),
                       h=None,j=None,end=None)
            if len(summary)==2:
                row.update(h=float(summary[3.5].h-summary[4.].h),
                           j=float(summary[3.5].j-summary[4.].j),end=float(summary[3.5].h))
            yield row


def run(cache,meters=False,replace=False,blocks=BLOCKS,root=HERE):
    if digest(HERE/"PLAN.md")!=PLAN or digest(HERE.parent/"instrument.py")!=ORIGINAL:
        raise ValueError("Review earlier plan and original Cui instrument code")
    rows=list(manifest(cache,blocks))
    write("sources",rows,replace and not meters,root)
    files={r["cycle"]:cache/r["filename"] for r in rows}
    sensor = protocol(cache)
    if meters:
        verify_seal(root)
    pred,lab,cu,checks=[],[],[],[]
    for block in blocks:
        batch={n:raw_file(files[n],n,n>=block+2,meters) for n in range(block,block+4)}
        x,y=evaluate(block,batch,sensor)
        pred.extend(x)
        lab.extend(y)
        if meters:
            checks.extend(current_result(batch))
        else:
            cu.extend(original(batch))
    write("predictions",pred,replace and not meters,root)
    if meters:
        write("readings",lab,replace,root)
        write("closure",checks,replace,root)
    else:
        write("literal",cu,replace,root)
        seal=[dict(name=p,sha256=digest(root/p)) for p in
              ("sources.csv","predictions.csv","literal.csv")]
        write("seal",seal,replace,root)


def verify_seal(root):
    for r in read("seal",root):
        if digest(root/r["name"])!=r["sha256"]:
            raise ValueError("Current labels require unchanged voltage predictions")


if __name__=="__main__":
    cli=ArgumentParser(description=__doc__)
    cli.add_argument("cache",type=Path)
    cli.add_argument("--pass",dest="stage",choices=("voltage","meters"),required=True)
    cli.add_argument("--write",action="store_true")
    args=cli.parse_args()
    run(args.cache,args.stage=="meters",args.write)

