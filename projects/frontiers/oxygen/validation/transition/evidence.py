"""Read the five manufacturer PDFs. Reuse raw files outside the repository."""
import argparse
from hashlib import sha256
from io import BytesIO, StringIO
from itertools import pairwise
import csv
from math import log10
from pathlib import Path
from statistics import median
from urllib.request import urlopen

HERE = Path(__file__).resolve().parent
FILES = {
    "PMP23377.pdf": ("https://www.ti.com/lit/pdf/TIDT418",
                     "32943aeafeeeb0db2b49b3c205659afc8cd5045faf5b4ceb5aa1f1d29fae837f"),
    "i7c_spec.pdf": ("https://product.tdk.com/system/files/dam/doc/product/power/switching-power/dc-dc-converter/specification/i7c_spec.pdf",
                     "8988e0c2b60396665f2908685553380ddfb5d27fcc8698c0cd2f9d1e6cfff1f7"),
    "csd.pdf": ("https://www.ti.com/lit/ds/symlink/csd19536ktt.pdf",
                "19e1a9660fac8577743f40acc2cdc791539afd5232bbc1fc350e15fec735d78d"),
    "RSD-60L-5.pdf": ("https://www.meanwell.com/Upload/PDF/RSD-60/RSD-60L-5-RPT.PDF",
                      "8851be84ef440f1cc67ca0ae8962a7bf4b92234f0b8a3ef8ec12a1b605745ad6"),
    "ltc4359.pdf": ("https://www.analog.com/media/en/technical-documentation/data-sheets/ltc4359.pdf",
                    "8d05e6ba4259028463bbdb751d639715506ef28d1bd5eabac1b012786ea7d970"),
}


def verify(cache, fetch):
    for name, (url, digest) in FILES.items():
        p = cache / name
        if fetch and not p.exists():
            cache.mkdir(parents=True, exist_ok=True)
            with urlopen(url,timeout=60) as response:
                data = response.read()
            if sha256(data).hexdigest() != digest:
                raise ValueError("source changed: "+name)
            p.write_bytes(data)
        if sha256(p.read_bytes()).hexdigest() != digest:
            raise ValueError("unrecognized file: "+name)


def save(file, rows, write):
    s = StringIO()
    rows = list(rows)
    writer = csv.DictWriter(s, fieldnames=list(rows[0]),lineterminator="\n")
    writer.writeheader()
    for row in rows:
        writer.writerow({k:f"{v:.6f}" if isinstance(v,float) else v for k,v in row.items()})
    path = HERE/file
    if write:
        path.write_text(s.getvalue())
    elif s.getvalue() != path.read_text():
        raise ValueError(file+" mismatch")


def ti(doc):
    for part,v in zip((doc[4].get_text()+doc[5].get_text()).split("TEMPERATURE (°C)")[1:], (42,48,53,58)):
        nums = list(map(float,part.split()[:60]))
        for idx in range(0,60,6):
            vi,i,u,j,eta,t = nums[idx:idx+6]
            if abs(vi-v)>.01 or abs(u-53)>.1:
                raise ValueError("wrong conversion")
            if i<=16 and v<58:
                yield dict(nominal_V=v, Vin=vi, A=i, Vout=u, load_A=j, temp_C=t,
                           loss_W=vi*i-u*j, reported_pct=eta, calculated_pct=100*u*j/(vi*i))


def polyline(page, index):
    p = page.get_drawings()[index]["items"]
    return [p[0][1],*(pt[2] for pt in p)]


def check_rounding(doc):
    tables = (doc[4].get_text()+doc[5].get_text()).split("TEMPERATURE (°C)")[1:]
    for part,v in zip(tables,(42,48,53,58)):
        nums = list(map(float,part.split()[:60]))
        for seen in (True,False):
            for_raw, for_shared = [], []
            for idx in range(0,60,6):
                vi,i,u,j,eta,t = nums[idx:idx+6]
                if (i<=16 and v<58)!=seen:
                    continue
                for_raw.append(abs(eta-100*u*j/(vi*i)))
                for_shared.append(abs(eta-100*u*(j-.005*(v>=48))/(vi*i)))
            if for_raw:
                yield dict(nominal_V=v, used_in_replay=int(seen), points=len(for_raw),
                           raw_match=sum(x<=.005 for x in for_raw), shared_match=sum(x<=.005 for x in for_shared),
                           raw_max_pp=max(for_raw), shared_max_pp=max(for_shared))


def tdk(doc):
    for index,vi in ((69,10), (140,24)):
        for page,field in ((11,"efficiency"),(12,"loss")):
            points = polyline(doc[page],index)
            if len(points)!=40:
                raise ValueError("unexpected plot")
            for x,y in points[1:]:
                current = 12.5*(x-98.51)/(189.11 if page==11 else 188.86)
                val = 20*((236.04 if page==11 else 239.52)-y)/109.66
                pout = 28*current
                pin = pout*100/(80+val) if page==11 else pout+val
                # Keep only data supporting the high-current interpolation.
                if pin/vi>=7:
                    yield dict(line_V=vi, plot=field, Pin_W=pin, Pout_W=pout)


def ratings(doc):
    for x,y in polyline(doc[9],185):
        yield dict(Vin=(x-339.23)*60/203.02, allowable_A=(261.60-y)*15/89.76)


def soa(doc):
    # Fig 4-10. 10 ms blue diagonal only. Axis 0.1..1000, rising y down.
    a,b = polyline(doc[5],73)[-2:]
    for v in (10,12,20,30):
        x = 98.942 + (log10(v)+1)*(284.523-98.942)/4
        y = a.y + (x-a.x)*(b.y-a.y)/(b.x-a.x)
        yield dict(volts=v, plot_10ms_A=10**(3-4*(y-78.794)/(210.612-78.794)))


def cold(doc):
    """Initial input ramp only. Uncertainty scenarios are not calibration errors."""
    from PIL import Image
    img, = [im for im in doc[3].get_images() if im[2:4]==(640,480)]
    image = Image.open(BytesIO(doc.extract_image(img[0])["image"])).convert("RGB")

    def rows(x,ch):
        out = []
        for y in range(55,391):
            r,g,b = image.getpixel((x,y))
            if (b-r>80 and g<90) if ch==0 else (min(g,b)-r>80 and abs(b-g)<32):
                out.append(y)
        return out

    # Tektronix screenshot, 50 pixels per major division.
    zero = [median(median(rows(x,c)) for x in range(195,255)) for c in range(2)]
    for label, op, shift in (("lower",max,-2),("center",median,0),("upper",min,2)):
        def read(x,c):
            values = rows(x,c)
            if not values:
                if (x,c)!=(279,1):
                    raise ValueError("unexpected missing trace")
                return (read(x-1,c)+read(x+1,c))/2
            return max(0., (zero[c]+shift-op(values))*(.2 if c==0 else .04))
        data=[(read(x,0),read(x,1)) for x in range(270,286)]
        integral = lambda fn: .0004*sum((fn(*a)+fn(*b))/2 for a,b in pairwise(data))
        yield dict(pixels=label, Q_mC=1000*integral(lambda v,i:i),
                   terminal_J=integral(lambda v,i:v*i), rail48_J=48*integral(lambda v,i:i),
                   peak_A=max(i for v,i in data), peak_V=max(v for v,i in data),
                   support_half11_J=48*integral(lambda v,i:max(0,i-11.7/2)),
                   support_double13_J=48*integral(lambda v,i:max(0,2*i-13.497)))


if __name__=="__main__":
    import fitz
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache",type=Path)
    p.add_argument("--fetch",action="store_true")
    p.add_argument("--write",action="store_true")
    args=p.parse_args()
    verify(args.cache,args.fetch)
    for key, functions in zip(FILES,((ti,check_rounding), (tdk,ratings), (soa,), (cold,), ())):
        with fitz.open(args.cache/key) as doc:
            for f in functions:
                save(f.__name__+".csv",f(doc),args.write)
    print("Five source PDFs and six extracted tables verified")
