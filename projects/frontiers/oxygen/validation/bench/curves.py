"""Recover marker centres of the RSD-60L-5 from two primary MEAN WELL PDFs."""
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from urllib.request import urlopen
import argparse
import csv

HERE = Path(__file__).resolve().parent
ROOT = "https://www.meanwell.com/Upload/PDF/"
BK = "https://bkpmedia.s3.amazonaws.com/downloads/datasheets/en-us/"
PDFS = {
    ROOT + "RSD-60/RSD-60-SPEC.PDF": "0255ea8800b54bd52e46a29414dcba0501dae1326d1d306a2aba04bf817441c6",
    ROOT + "RSD-60/RSD-60L-5-RPT.PDF": "8851be84ef440f1cc67ca0ae8962a7bf4b92234f0b8a3ef8ec12a1b605745ad6",
    ROOT + "SD-1000/SD-1000-SPEC.PDF": "ad920a824da600a36da83b9ed447c1ec299332769f7687bb5764f0c70d69fe6e",
    ROOT + "SD-1000/SD-1000L-48-RPT.PDF": "3e1685df42742c70298c54282609d36b657a74659d520dbb8507a665bfc5a0ea",
    BK + "9115_Series_datasheet.pdf": "3a5a138087388e7449448ed6e6701ef1977523c2a8430fdd816934ea48d26c08",
    BK + "8600_Series_datasheet.pdf": "af5106ba0857f789d5bab196cf7f4492a25f26652469e0edf236b262f314be43",
    "https://www.ti.com/lit/ds/symlink/ina228.pdf": "6dd06c522c1ea8847ca6c7486b35fc59fc9571a7129f4f3b26e15bdd453abaf9",
}


def read_pdfs(cache, fetch=False):
    for name, digest in PDFS.items():
        path = cache / Path(name).name
        if fetch and not path.exists():
            cache.mkdir(parents=True, exist_ok=True)
            with urlopen(name, timeout=60) as response:
                data = response.read()
            if sha256(data).hexdigest() != digest:
                raise ValueError(f"check changed upstream document {name} before using")
            path.write_bytes(data)
        if sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(f"unknown version of {path}")
        yield path


def recover(spec, report):
    import fitz
    from PIL import Image
    with fitz.open(spec) as doc:
        shapes = doc[5].get_drawings()
    markers = {18: [], 48: [], 72: []}
    for s in shapes:
        r = s['rect']
        if not (s['color'] and 413 < r.x0 < 514 and 225 < r.y0 < 280
                and 2.50 < r.width < 2.56 and 2.50 < r.height < 2.56):
            continue
        voltage = {576: 18, 267: 48, 737: 72}.get(round(s['color'][0] * 1000))
        if voltage:
            # 96 and 64% gridlines. Use bounding centre, including triangles.
            pct = 96 - 32 * ((r.y0 + r.y1) / 2 - 226.3343) / (280.0840 - 226.3343)
            markers[voltage].append((r.x0, pct))
    if any(len(row) != 10 for row in markers.values()):
        raise ValueError("unexpected chart geometry")
    with fitz.open(report) as doc:
        match, = [im for im in doc[3].get_images() if im[2:4] == (461, 201)]
        image = Image.open(BytesIO(doc.extract_image(match[0])['image'])).convert('RGB')
    yield ["load_pct", "spec_18_pct", "spec_48_pct", "spec_72_pct", "report_48_pct"]
    for j, x in enumerate((75, 106, 137, 168, 199, 230, 262, 293, 324, 355)):
        y = [k for k in range(15, 60) if (image.getpixel((x, k))[0] -
                                         image.getpixel((x, k))[1]) > 50]
        if len(y) != 9:
            raise ValueError("unexpected marker")
        report_pct = 95 - (y[4] - 7) / 4
        yield [str(10 * (j+1)), *(f"{sorted(row)[j][1]:.2f}" for row in markers.values()),
               f"{report_pct:.2f}"]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cache", type=Path)
    parser.add_argument("--fetch", action="store_true")
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    spec, report, *_ = read_pdfs(args.cache, args.fetch)
    rows = list(recover(spec, report))
    path = HERE / "curves.csv"
    if args.write:
        with path.open("w", newline="") as out:
            csv.writer(out, lineterminator="\n").writerows(rows)
    elif rows != list(csv.reader(path.read_text().splitlines())):
        raise ValueError("curve mismatch")
    print("Seven sources verified, three line-voltage curves and one report curve checked.")
