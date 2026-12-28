"""Scale challenge from H. Wang et al., Supplementary Fig. 35a.
Optional source scan requires pdftoppm from Poppler and Pillow.
"""
import hashlib
from io import BytesIO
from pathlib import Path
from statistics import median
import subprocess
import sys

import pressure as p

PIN = "a0f987f72481cd37c4e876d67eec593d721f1ddd415f21cf22a98a09ac98b55a"
MARK = 682 - 100   # 100 mm height, manually marked arrow endpoints
SCANS = (32., 35.5)


def scan(path):
    from PIL import Image
    if hashlib.sha256(path.read_bytes()).hexdigest() != PIN:
        raise ValueError("Unexpected PDF")
    cmd = ("pdftoppm", "-f", "42", "-l", "42", "-singlefile", "-scale-to", "4900",
           "-x", "500", "-y", "860", "-W", "1320", "-H", "725", "-png", str(path))
    im = Image.open(BytesIO(subprocess.check_output(cmd))).convert("L")

    def apparent_edge(x):
        def slope(y):
            return im.getpixel((x,y+2)) - im.getpixel((x,y-2))
        top = min(range(90,111), key=slope)
        lower = max(range(120,146), key=slope)
        return lower-top
    return tuple(median(apparent_edge(x) for x in window)
                 for window in (range(165,286), range(550,700)))


def rows():
    yield ("plate_case", "assumed_mm", "gross_volume_cm3", "max_density_10pct_g_cm3",
           "max_density_film_g_cm3", "single_plate_g_if_solid_1p55", "gross_WhL")
    for case, t in (("left_scale", SCANS[0]*100/MARK), ("mid_scale", SCANS[1]*100/MARK),
                    ("round_down", 5.), ("half_thickness", 2.5)):
        volume = 22*11.5*t/10
        yield (case, t, volume, 4*p.ROOM/volume, 4*(p.LIMIT-p.DRY-p.FILM)/volume,
               volume*1.55, 4*p.ENERGY/2.53)


def check(path=None, write=False):
    if path is not None:
        measured = scan(path)
        if any(abs(x-y)>1 for x,y in zip(measured, SCANS)):
            raise ValueError(f"Check scan and Poppler version {measured}")
        print("Top edge medians in pixels", measured)
    target = p.HERE/"fixture.csv"
    result = p.formatted(rows())
    if write:
        target.write_text(result)
    elif target.read_text() != result:
        raise ValueError("Changed fixture comparison")


if __name__ == "__main__":
    check(Path(sys.argv[1]) if len(sys.argv)>1 else None)
