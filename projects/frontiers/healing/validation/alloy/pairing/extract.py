"""Optional reconstruction of plotted lines from pinned Kitaba et al. publications."""
from hashlib import sha256
from checkpoints import read_short
from pathlib import Path
from io import BytesIO, StringIO
from statistics import median
import argparse
import csv
from urllib.request import urlopen

HERE = Path(__file__).resolve().parent
INPUTS = {
    "kit.pdf": ("https://pmc-oa-opendata.s3.amazonaws.com/PMC12598704.1/PMC12598704.1.pdf",
                "583954c9180c258a34a5123d28fe0855eb99a473c3fe6ea8ddaf1c31d50f432c"),
    "intsi.pdf": ("https://ndownloader.figshare.com/files/58932549",
                  "6ed68399239152c0eec719491d4b67e0f0b1989e4845a9944deed836301b86c9"),
}
# Native images on SI pp. 11 and 17, and main p. 60420.
# S12 lower half. x0, x6, y0, y1.6, crossover of lower and upper strokes,
# major steep endpoint x, estimated starting and cutoff rows. y from row 408.
NEGATIVE = {
    "Si": (99, 440, 337, 28, 0, 313, 314, 46),
    "sulfide": (583, 924, 333, 29, 12, 870, 312, 47),
    "FG": (1056, 1398, 338, 30, 20, 1336, 316, 48),
}
# Sparse manual first-return locations. Other cycles can obscure the line.
# Use q=0 and q=reported as endpoints. x read from tick marks.
RETURN = {
    "NMC": [(139,205),(144,212),(151,218),(164,228),(176,237),(189,245),
            (201,252),(214,259),(226,266),(239,272),(251,277),(264,283),
            (276,287),(288,292),(301,297),(313,301),(326,306),(338,311),
            (351,314),(363,319),(376,326),(388,334),(400,345),(413,362),
            (425,383),(438,416),(450,446),(463,481),(475,523),(477,533)],
    "full_FG": [(84,122),(87,129),(92,146),(100,160),(108,172),(116,179),
                (124,186),(132,193),(140,200),(148,206),(156,213),(164,218),
                (172,224),(180,228),(188,231),(196,235),(204,239),(212,242),
                (220,245),(228,250),(236,254),(244,261),(251,268),(259,278),
                (267,292),(275,315),(283,342),(285,350),(287,359)],
}


def image(doc, obj, mode="L"):
    from PIL import Image
    return Image.open(BytesIO(doc.extract_image(obj)["image"])).convert(mode)


def silicon(im, name):
    x0, x6, y0, y1, cross, end, v0, v1 = NEGATIVE[name]
    rows = [(x0, v0)]
    for x in range(x0+3, end):
        # Eliminate the legend above the first part of each profile.
        top = 160 if x < end-20 else 35
        groups = []
        for y in range(top, y0-4):
            if im.getpixel((x, y+408)) < 110:
                if not groups or groups[-1][-1] != y-1:
                    groups.append([])
                groups[-1].append(y)
        rows.append((x, median(groups[-1 if x < x0+cross else 0])))
    rows.append((end, v1))
    for x, y in rows:
        yield name, x, y+408, 6*(x-x0)/(x6-x0), 1.6*(y0-y)/(y0-y1)


def positive(im, name):
    # Check each anchor against a plotted stroke, including overplotted cycles.
    pts = RETURN[name]
    top, bottom, high, low, total = ((122,533,4.5,2.5,135.5) if name == "NMC"
                                     else (67,345,4.5,2.5,126.94))
    for x, y in pts:
        if im.crop((x-3,y-4,x+4,y+5)).getextrema()[0] >= 185:
            raise ValueError((name,x,y))
        q = total*(x-pts[0][0])/(pts[-1][0]-pts[0][0])
        yield name, x, y, q, high - (y-top)*(high-low)/(bottom-top)


def check(cache, fetch=False, write=False):
    import fitz
    for key, (addr, digest) in INPUTS.items():
        path = cache / key
        if fetch and not path.exists():
            with urlopen(addr, timeout=90) as response:
                data = response.read(12_000_000)
            if sha256(data).hexdigest() != digest:
                raise ValueError(key)
            cache.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
        if sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(key)
    with fitz.open(cache/"intsi.pdf") as si, fitz.open(cache/"kit.pdf") as paper:
        from cycle import verify, verify_main
        verify(image(si,115,"RGB"))
        verify_main(image(paper,593,"RGB"))
        s12 = image(si, 70)
        data = [row for name in NEGATIVE for row in silicon(s12, name)]
        data.extend(positive(image(si,114), "NMC"))
        data.extend(positive(image(paper,593), "full_FG"))
        data.extend(read_short(image(paper,593)))
    stream = StringIO()
    writer = csv.writer(stream, lineterminator="\n")
    writer.writerow(["line", "x_px", "y_px", "axis_charge", "V"])
    for name, x, y, q, v in data:
        writer.writerow([name, x, "%.1f" % y, "%.8f" % q, "%.8f" % v])
    path = HERE/"lines.csv"
    if write:
        path.write_text(stream.getvalue())
    if path.read_text() != stream.getvalue():
        raise ValueError("Profile reconstruction differs")
    print("Verified both documents and", len(data), "axis readings and checked ink at 300 cycling points.")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("cache", type=Path)
    ap.add_argument("--fetch", action="store_true")
    ap.add_argument("--write", action="store_true")
    args = ap.parse_args()
    check(args.cache, args.fetch, args.write)
