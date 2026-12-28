"""Recover plotted discharge coordinates from the open PDF. No files are downloaded."""
import csv
from hashlib import sha256
from pathlib import Path
import sys

PDF_HASH = "130c50d93b033577cccfee987d7b1ef2af6afc4e3f21f8d00b1f55023a7944f0"
ROOT = Path(__file__).resolve().parent
NODES = ("FC", "QD", "HD", "3QD", "FD")


def extract(path):
    import pymupdf

    if sha256(path.read_bytes()).hexdigest() != PDF_HASH:
        raise ValueError("unexpected source version")
    with pymupdf.open(path) as doc:
        paths = doc[2].get_drawings()
    if len(paths) != 364:
        raise ValueError("unexpected path count, check PyMuPDF version")
    # Fig. 2a,d and 2c,f, zero-based vector indices. The FC marker is
    # the fifth in each panel. The other four follow in discharge order.
    for cycle, load, zero, signal, cap in [(2, 28, 154, 163, 185),
                                          (100, 58, 232, 244, 266)]:
        for j, node in enumerate(NODES):
            x = paths[load+j]
            y = paths[signal+j]
            upper = paths[cap+4*j]["rect"]
            lower = paths[cap+4*j+2]["rect"]
            if (x["type"] != "fs" or y["type"] != "f" or
                    max(abs(a-b) for a, b in zip(x["fill"], y["fill"])) > .02):
                raise ValueError("marker order")
            xx, yy = x["rect"], y["rect"]
            center = (yy.y0 + yy.y1)/2
            if not upper.y0 < center < lower.y0:
                raise ValueError("error bar order")
            for bar in (upper, lower):
                if bar.height > .002 or not bar.x0 < (yy.x0+yy.x1)/2 < bar.x1:
                    raise ValueError("error bar geometry")
            raw = [(xx.x0+xx.x1)/2, paths[zero]["rect"].y0,
                   paths[zero+4]["rect"].y0, upper.y0, center, lower.y0]
            yield dict(cycle=str(cycle), state=node,
                       **dict(zip(("capacity_x", "zero_y", "two_hundred_y",
                                   "cap_top_y", "marker_y", "cap_bottom_y"),
                                  [f"{v:.3f}" for v in raw], strict=True)))


def verify(path, write=False):
    found = list(extract(path))
    target = ROOT/"coordinates.csv"
    if write:
        with target.open("w", newline="") as f:
            writer = csv.DictWriter(f, list(found[0]), lineterminator="\n")
            writer.writeheader()
            writer.writerows(found)
    with target.open() as f:
        if found != list(csv.DictReader(f)):
            raise ValueError("plotted coordinates changed")
    print("Verified ten discharge points against Marie et al., Fig. 2.")


if __name__ == "__main__":
    verify(Path(sys.argv[1]), "--write" in sys.argv)
