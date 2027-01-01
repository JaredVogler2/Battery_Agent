"""Audit the points in Ergun et al., ACS Omega, Figure S1 (PDF page 1).

Run as 'python3 -B s1.py path/to/ao5c08835_si_001.pdf'. The parser only
supports the hash-pinned 2026 archive. It checks all 54 marker positions
against s1.csv. No third-party PDF library or network call is needed.
"""
from pathlib import Path
import argparse
import csv
import hashlib
import io
import re
import zlib

HERE = Path(__file__).resolve().parent
URL = ("https://pmc-oa-opendata.s3.amazonaws.com/PMC12809325.1/"
       "ao5c08835_si_001.pdf")
SHA256 = "fa730c7ae106749c4d1290d2805233075f9a3d0b2a91bc5937f4ee752a900fd1"
FIELDS = ("ion", "mM", "cycle", "booster", "PB_label_g", "x_right", "y_center",
          "axis_y0", "axis_height", "axis_max_mAh", "plot_mAh")
# Axis labels, x-axis sequence and mass labels read directly on page 1.
PANELS = (("K", 250, (2.968, 2.761, 2.770)),
          ("Na", 200, (3.006, 2.688, 2.810)),
          ("Li", 150, (2.965, 2.564, 2.637)))


def extract(path):
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != SHA256:
        raise ValueError(f"Expected the exact supporting file at {URL}")
    # Object 6 is the first page content stream, compressed with FlateDecode.
    match = re.search(rb"\n6 0 obj\s*<</Length (\d+)/Filter/FlateDecode>>stream\r\n", data)
    if not match:
        raise ValueError("Missing page content")
    stream = zlib.decompress(data[match.end():match.end() + int(match[1])]).decode("latin1")

    # Coordinates before the common scaling and translation. Each panel's
    # left axis starts at the zero line and rises by the given line length.
    axes = re.findall(r"1 0 0 -1 206\.625 ([\d.]+) cm [^m]{1,60}0 0 m 0\.00007874 ([\d.]+) l S", stream)
    # Each filled circular marker starts at its rightmost point, followed by
    # four cubic curves. Stroke-only duplicates end in 'h s', not 'h f'.
    marks = re.findall(r"([\d.]+) ([\d.]+) m (?:[\d. ]+c ){4}h f", stream)
    if (len(axes), len(marks)) != (3, 54):
        raise ValueError("Unexpected chart geometry")

    out = io.StringIO()
    writer = csv.writer(out, lineterminator="\n")
    writer.writerow(FIELDS)
    for p, (ion, fullscale, labels) in enumerate(PANELS):
        y0, height = map(float, axes[p])
        for i, (sx, sy) in enumerate(marks[18*p:18*(p+1)]):
            group, j = divmod(i, 6)
            cycle = 1 + j + 7 * group
            x, y = float(sx), float(sy)
            # Left axis x=206.625. The right axis x=737.625 is cycle 20.
            # Marker radius is 2.625 points in the same coordinate system.
            if abs((x - 2.625 - 206.625) * 20 / 531 - cycle) > .08:
                raise ValueError("Marker sequence does not match the x labels")
            value = fullscale * (y0 - y) / height
            if not (0 < value < fullscale):
                raise ValueError("Point out of range")
            writer.writerow((ion, 100 + 50 * group, cycle, int(j >= 2),
                             f"{labels[group]:.3f}" if j >= 2 else "",
                             sx, sy, y0, height, fullscale, f"{value:.3f}"))
    return out.getvalue()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pdf", type=Path, help=URL)
    parser.add_argument("--write", action="store_true", help="replace the local s1.csv")
    args = parser.parse_args()
    target = HERE / "s1.csv"
    generated = extract(args.pdf)
    if args.write:
        target.write_bytes(generated.encode("ascii"))
    if generated.encode("ascii") != target.read_bytes():
        raise SystemExit("Archived figure points differ")
    print("Figure S1 verified for all 54 markers")
