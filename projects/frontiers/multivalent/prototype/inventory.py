"""F13. Compare integrated charge with finite Mg and V inventories."""
import argparse
import csv
from hashlib import sha256
from io import BytesIO, StringIO
from itertools import product
from pathlib import Path
from urllib.request import urlopen

HERE = Path(__file__).resolve().parent
ROOT = "https://pmc-oa-opendata.s3.amazonaws.com/PMC9597546.1/"
URLS = {
    "jpg": (ROOT+"ae2c02371_0003.jpg",
            "a1df2b10011da2b31058d83027df5d0af2ad3d777b03a25f0254400c483a0b1f"),
    "pdf": (ROOT+"PMC9597546.1.pdf",
            "8ed69c32d25b66086bba2b24794205571a764e8d80d235f4fa635f4e0ae0f3aa"),
    "xml": (ROOT+"PMC9597546.1.xml",
            "246ced68b8383e4160ca6be7e7312f487e805003d4f0f34946e48f4258b47529"),
    "SI": ("https://ndownloader.figshare.com/files/37690523",
           "8edcdc0ab73bc9348000b9d83182261210e15bb3bf3876fe11e85ff2f26daabd"),
}
F = 96485.33212
V2O5 = 2*50.9415 + 5*15.999
PER_MOL = 2*F/3.6  # mAh/mol divalent
Q = PER_MOL/V2O5  # mAh/g per Mg
CA = 40.078


def download(key):
    url, digest = URLS[key]
    with urlopen(url, timeout=40) as response:
        data = response.read()
    if sha256(data).hexdigest()!=digest:
        raise ValueError("changed source "+key)
    return data


def raster(data,kind):
    import numpy as np
    from PIL import Image
    if kind=="pdf":
        import pymupdf
        with pymupdf.open(stream=data,filetype="pdf") as doc:
            data = doc.extract_image(402)["image"]
    a = np.asarray(Image.open(BytesIO(data)).convert("RGB"),int)
    h,w = a.shape[:2]
    if (h,w)!={"jpg":(1297,666),"pdf":(1948,1000)}[kind]:
        raise ValueError("image size")
    return a


def measure(data,kind,threshold=17):
    import numpy as np
    a = raster(data,kind)
    h,w = a.shape[:2]
    sx,sy = w/666,h/1297
    def axis(y):
        rows = np.arange(round((y-4)*sy),round((y+4)*sy)+1)
        ink = 255-a[rows,round(150*sx):round(590*sx)].mean(axis=(1,2))
        return float(np.average(rows,weights=ink))
    for i in range(15):
        x,half = round((122+35.35*i)*sx),round(7*sx)
        win = a[:,x-half:x+half+1,:]
        color = (win[:,:,2]-win[:,:,0]).max(axis=1)
        rows = np.arange(h)
        mask = (color>=threshold)&(rows>sy*(1060 if i==0 else 1027))&(rows<1185*sy)
        loc = rows[mask]
        groups = [g for g in np.split(loc,np.where(np.diff(loc)>2)[0]+1) if len(g)>2]
        if len(groups)!=2 or not color[groups[0]].max()>180>color[groups[1]].max():
            raise ValueError("ambiguous markers")
        yield dict(source=kind,cycle=i+1,x=x,y500=axis(1018),y0=axis(1245),
                   yR=float(groups[0].mean()),yO=float(groups[1].mean()),scale=sy)


def profiles(data,kind,rows):
    """Independent panel 3b endpoint check, with three color thresholds."""
    import numpy as np
    a = raster(data,kind)
    h,w = a.shape[:2]
    sx,sy = w/666,h/1297
    # Bottom zero and 500 mAh/g tick centers.
    tick = a[round(910*sy):round(915*sy)].mean(axis=(0,2))
    def center(x):
        loc = np.arange(round((x-4)*sx),round((x+4)*sx)+1)
        return float(np.average(loc,weights=np.maximum(0,200-tick[loc])))
    left,right = center(157),center(622)
    for side,start,end in [("R",850,890),("O",590,616)]:
        x0 = round(235*sx)
        region = a[round(start*sy):round(end*sy),x0:round(608*sx)]
        blue,red = region[:,:,2],region[:,:,0]
        for n,color in [(1,255-region.max(axis=2)),(10,blue-red),(14,red-blue)]:
            line = color.max(axis=0)
            for cutoff in (45,70,120):
                x = int(x0+np.flatnonzero(line>cutoff)[-1])
                q = 500*(x-left)/(right-left)
                other = branch(rows[n-1],side)
                yield dict(source=kind,cycle=n,branch=side,threshold=cutoff,
                           zero=left,full=right,rightmost_x=x,
                           panel_b=q,panel_c=other,b_minus_c=q-other)


def read():
    with (HERE/"coordinates.csv").open() as f:
        return [{k:(v if k=="source" else float(v)) for k,v in row.items()}
                for row in csv.DictReader(f)]


def branch(row,side):
    return 500*(row["y0"]-row["y"+side])/(row["y0"]-row["y500"])


def charge(rows):
    return [(branch(r,"R"),branch(r,"O")) for r in rows]


def peaks(pairs):
    net = 0
    for reduction,oxidation in pairs:
        peak = net+reduction
        net = peak-oxidation
        yield peak,net


def peak_range(rows,pixels,tick):
    """Independent marker errors and shared axis errors in equivalent JPEG pixels."""
    r = rows[0]
    z,t,s = (r[k] for k in ("y0","y500","scale"))
    offset = sum(r["yO"]-r["yR"] for r in rows)-rows[-1]["yO"]
    d = s*(2*len(rows)-1)*pixels
    values = [500*(Z+offset+e)/(Z-T)
              for Z,T,e in product((z-s*tick,z+s*tick),(t-s*tick,t+s*tick),(-d,d))]
    return min(values),max(values)


def budget(mass_mg,ml=.6,molar=.1,reserve=0):
    """Available two-electron inventory in mAh/g of active host."""
    return PER_MOL*ml*molar*(1-reserve)/mass_mg


def spill(pairs,ceiling):
    """Minimum reduction outside a bounded reversible store."""
    state = loss = other_ox = 0.
    for r,o in pairs:
        if min(r,o,ceiling)<0:
            raise ValueError("negative charge")
        loss += max(0.,state+r-ceiling)
        state = min(ceiling,state+r)
        other_ox += max(0.,o-state)
        state = max(0.,state-o)
    return loss,other_ox,state


def audit(rows):
    pairs = charge(rows)
    for n,((r,o),(peak,net)) in enumerate(zip(pairs,peaks(pairs)),1):
        lo,hi = peak_range(rows[:n],2,.5)
        yield dict(cycle=n,reduction=r,oxidation=o,return_pct=100*o/r,
                   peak=peak,after_return=net,peak_low=lo,peak_high=hi,
                   required_x=peak/Q,V_formal=5-peak/Q,
                   max_mass_mg=budget(1)/peak,
                   max_mass_favorable_mg=budget(1)/lo)


def ceilings(rows):
    pairs = charge(rows)
    R = sum(r for r,o in pairs)
    for label,h in [("V_to_IV",Q),("V_to_III",2*Q),("V_to_zero",5*Q),
                    ("Mg_2mg",budget(2)),("Mg_7mg",budget(7))]:
        lost,excess,left = spill(pairs,h)
        first = next((i for i,(p,_) in enumerate(peaks(pairs),1) if p>h),None)
        yield dict(store=label,ceiling=h,first_peak_over=first,min_outside_R=lost,
                   min_outside_R_pct=100*lost/R,outside_O_in_solution=excess,final_store=left)


def sensitivity(data):
    for source in ("pdf","jpg"):
        rows = [r for r in data if r["source"]==source]
        for pixels,tick in [(0,0),(1,.5),(2,.5),(4,1)]:
            lo,hi = peak_range(rows,pixels,tick)
            for mass,ml,molar in [(2,.6,.1),(1.8,.63,.105),(7,.6,.1)]:
                b = budget(mass,ml,molar)
                yield dict(source=source,marker_px=pixels,axis_px=tick,
                           mass_mg=mass,volume_ml=ml,molar=molar,
                           peak_low=lo,peak_high=hi,min_x=lo/Q,
                           outside_V_to_3_floor=max(0,lo-2*Q),outside_V0_floor=max(0,lo-5*Q),
                           inventory=b,outside_Mg_floor=max(0,lo-b))


def design(rows):
    pairs = charge(rows)
    points = list(peaks(pairs))
    for n in (1,2,4,10,12,13,14,15):
        peak = points[n-1][0]
        high = peak_range(rows[:n],2,.5)[1]
        for mass in (2,7):
            for ml in (.6,1.0):
                b = budget(mass,ml)
                yield dict(cycle=n,mass_mg=mass,ml=ml,peak=peak,
                           required_umol=mass*peak*1000/PER_MOL,
                           available_umol=100*ml,
                           leftover_pct=100*(1-peak/b),
                           min_ml_for_20pct_reserve=mass*high/(PER_MOL*.1*.8))


def candidates():
    cases = [("Mg_beta_text",V2O5,361),("Mg_zeta_nano",V2O5,130),
             ("Mg_zeta_bulk",V2O5,70),("Ca_beta",V2O5+.14*CA,247)]
    for name,m,q in cases:
        start = .14 if name=="Ca_beta" else 0.
        yield dict(host=name,start_M=m,reported_mAh_g=q,required_swing=q*m/PER_MOL,
                   lowest_endpoint_x_if_all_divalent=start+q*m/PER_MOL,
                   max_mAh_g_to_x1=(1-start)*PER_MOL/m,
                   needed_umol_per_mg=q*1000/PER_MOL)


def stages():
    m = V2O5+.14*CA
    for start,end in zip((.14,.33,.67),(.33,.67,1.)):
        yield dict(start=start,end=end,increment=(end-start)*PER_MOL/m,
                   cumulative=(end-.14)*PER_MOL/m,mean_V_valence=5-end,
                   cumulative_mg_Ca_per_g_initial=(end-.14)*CA*1000/m)


def prototype():
    for label,molar_mass,ions in [
        ("Mg_EDS_swing",V2O5,.62-.20),("Mg_electrochem_swing",V2O5,.78-.15),
        ("Mg_beta_test",V2O5,.73-.20),("Mg_beta_guard",V2O5,1-.20),("Ca_beta_guard",V2O5+.14*CA,.67-.14),
        ("Ca_beta_full",V2O5+.14*CA,1-.14)]:
        q = ions*PER_MOL/molar_mass
        yield dict(window=label,swing=ions,mAh_g=q,umol_per_mg=ions*1000/molar_mass,
                   min_ml_for_2mg_at_0p1M_and_20pct_reserve=2*q/(PER_MOL*.1*.8))


def matched():
    # 10 micromoles of oxide units per electrode. Target delta x = 0.53.
    for host,m,start in [("beta_Mg",V2O5,.2),("beta_Ca",V2O5+.14*CA,.14),
                         ("zeta_Mg_control",V2O5,0)]:
        for swing in (.42,.53):
            q = swing*PER_MOL/m
            yield dict(host=host,x0=start,x1=start+swing,delta_x=swing,
                       mass_basis_mg=m*.01,cell_mAh=swing*PER_MOL*1e-5,
                       mAh_g_original=q,mAh_g_starting_state=q*m/(m+(.20*24.305 if host=="beta_Mg" else 0)),
                       min_recovered_umol_at_90pct=9*swing,
                       metal_mg_delta=.01*swing*(CA if host=="beta_Ca" else 24.305),
                       recovery_pct_for_130_mAh_g=13000/q)


def tables(data):
    rows = [r for r in data if r["source"]=="pdf"]
    return dict(cycles=audit(rows),ceilings=ceilings(rows),stress=sensitivity(data),
                reservoir=design(rows),candidates=candidates(),calcium=stages(),windows=prototype(),matched=matched())


def check(name,rows,write=False):
    rows = list(rows)
    buf = StringIO()
    w = csv.DictWriter(buf,fieldnames=list(rows[0]),lineterminator="\n")
    w.writeheader()
    for r in rows:
        w.writerow({k:f"{v:.8f}" if isinstance(v,float) else v for k,v in r.items()})
    path = HERE/(name+".csv")
    if write:
        path.write_text(buf.getvalue())
    if path.read_text()!=buf.getvalue():
        raise ValueError("mismatch "+name)
    print("Checked",name,len(rows))


def run(source=False,write=False):
    if source:
        download("xml")
        download("SI")
        images = {k:download(k) for k in ("pdf","jpg")}
        coords = {k:list(measure(v,k)) for k,v in images.items()}
        check("coordinates",(r for k in images for r in coords[k]),write)
        check("profiles",(r for k,v in images.items() for r in profiles(v,k,coords[k])),write)
    for name,rows in tables(read()).items():
        check(name,rows,write)


if __name__=="__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--source",action="store_true")
    p.add_argument("--write",action="store_true")
    args = p.parse_args()
    run(args.source,args.write)
