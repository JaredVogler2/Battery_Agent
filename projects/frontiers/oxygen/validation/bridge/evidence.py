"""Small reductions of public plots, never write external source files here."""
import argparse
from hashlib import sha256
from io import StringIO
from pathlib import Path
import csv
from urllib.request import urlopen

HERE = Path(__file__).resolve().parent
VIC = "DCM3623x50M26C2yzz_ds.pdf"
V15 = "DCM3623x50M17C2yzz_ds.pdf"
V5 = "DCM3623x50M06A8yzz_ds.pdf"
V12 = "DCM3623x50M13C2yzz_ds.pdf"
TDK = "i9cspec.pdf"
SOURCES = {
    VIC: ("https://www.vicorpower.com/documents/datasheets/" + VIC,
          "098bef73b08e82589802b95d45977784bf633c57592f1b8de72d7db924f94007"),
    V15: ("https://www.vicorpower.com/documents/datasheets/" + V15,
          "3edfb749432baf215b92f22203c2cd923808fb83365e5b01c1462c4471977aff"),
    V5: ("https://www.vicorpower.com/documents/datasheets/" + V5,
         "f3da3b36cf5a241c781d103b605083fde4ddd13ff1306bc10979b736f789f9f3"),
    V12: ("https://www.vicorpower.com/documents/datasheets/" + V12,
          "dd35559b337bebdf0bd57337d4dc56489e5e4a19710e9b96318a4e378cdd1eac"),
    TDK: ("https://product.tdk.com/system/files/dam/doc/product/power/switching-power/"
          "dc-dc-converter/specification/i9c_spec.pdf",
          "87cb57f4d7d3caee60dacaf70d080a95e3fd9a1e3d1f5628641450c1881f7ef8"),
}


def verify(p, digest, url=None):
    if url and not p.exists():
        p.parent.mkdir(parents=True, exist_ok=True)
        with urlopen(url, timeout=60) as response:
            data = response.read()
        if sha256(data).hexdigest() != digest:
            raise ValueError(f"unrecognized file at {url}")
        p.write_bytes(data)
    if sha256(p.read_bytes()).hexdigest() != digest:
        raise ValueError(f"source changed: {p}")


def save(name, rows, write=False):
    rows = list(rows)
    s = StringIO()
    w = csv.DictWriter(s, fieldnames=rows[0], lineterminator="\n")
    w.writeheader()
    for row in rows:
        w.writerow({k: f'{v:.8f}' if isinstance(v, float) else v for k,v in row.items()})
    out = HERE / name
    if write:
        out.write_text(s.getvalue())
    elif out.read_text() != s.getvalue():
        raise ValueError(f"replay mismatch: {name}")


def read(name):
    with (HERE / name).open() as f:
        return list(csv.DictReader(f))


def extract(folder, fetch=False):
    """Use PDF vector line coordinates, *not* nominal current labels."""
    import fitz
    for filename, (url, digest) in SOURCES.items():
        verify(folder / filename, digest, url if fetch else None)
    with (fitz.open(folder / V15) as z, fitz.open(folder / VIC) as d,
          fitz.open(folder / V5) as a, fitz.open(folder / V12) as b,
          fitz.open(folder / TDK) as t):
        m, n = a[15].get_drawings(), b[15].get_drawings()
        s = z[15].get_drawings()
        v, r, p = d[15].get_drawings(), t[13].get_drawings(), t[12].get_drawings()
        # page, legend input, drawing IDs eta and W, axis frames in pt, y eta / W ranges
        for model, dr, lines, ef, wf, e0, e1, w0, w1, xmax in [
            ("DCM5", m, [(28,111,266),(50,112,267)],
             m[9]['rect'], m[146]['rect'], 70,95,4,20,40),
            ("DCM12", n, [(28,111,243),(50,112,244)],
             n[9]['rect'], n[146]['rect'], 80,94,5,30,30),
            ("DCM15", s, [(28,106,233),(50,107,234)],
             s[9]['rect'], s[141]['rect'], 80,94,5,30,25),
            ("DCM24", v, [(28,136,270),(50,137,271)],
             v[9]['rect'], v[171]['rect'], 75,95,5,30,14),
            ("i9C48", r, [(24,266,528),(48,189,448),(60,227,488),(80,150,408)],
             r[67]['rect'] | r[68]['rect'], r[320]['rect'] | r[321]['rect'], 84,100,0,50,30),
            ("i9Cpass", p, [(48,147,324)],
             p[66]['rect'] | p[67]['rect'], p[239]['rect'] | p[240]['rect'], 84,100,0,50,30)
        ]:
            for vin, ke, kw in lines:
                for measure, idx, frame, ymin, ymax in [
                    ("eta_pct",ke,ef,e0,e1), ("loss_W",kw,wf,w0,w1)
                ]:
                    # Ignore clipped endpoints, light load < 3 A and unused high loads.
                    items = dr[idx]['items']
                    for op, _, pt in items:
                        if op != 'l':
                            raise ValueError("unexpected non-line geometry")
                        j = (pt.x-frame.x0)*xmax/frame.width
                        if not 3 <= j <= 21:
                            continue
                        val = ymax-(pt.y-frame.y0)*(ymax-ymin)/frame.height
                        if not ymin <= val <= ymax:
                            raise ValueError("out of plot")
                        yield dict(model=model,Vin=vin,measure=measure,
                                   current_A=j,value=val)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--fetch", action="store_true")
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    save("knots.csv", extract(args.folder, args.fetch), args.write)
    print("Five PDF digests and extracted path coordinates checked.")
