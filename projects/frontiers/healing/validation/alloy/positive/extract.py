"""Re-extract coordinates from two USPTO PDF scans. Optional offline check."""
from pathlib import Path
import hashlib
import io
import csv
import argparse
import statistics

import fitz
import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
SHA = {
    "sugiyama": "da196d73a757fef2acdf0a17bc6ab573af31f253162a18f378a5f24d80dc7d79",
    "matsuyama": "4af71078384b5f656b505bf570f97ff1d7f9a3d9429ea7ddc33700b773745d07",
}


def raster(path, source, page):
    data = Path(path).read_bytes()
    if hashlib.sha256(data).hexdigest() != SHA[source]:
        raise ValueError("Unexpected source digest, check the edition and coordinates first")
    with fitz.open(stream=data, filetype="pdf") as doc:
        xref, = doc[page - 1].get_images()
        img = Image.open(io.BytesIO(doc.extract_image(xref[0])["image"]))
        if img.size != (2560, 3300):
            raise ValueError("Scan scale changed")
        return np.asarray(img.convert("L")) < 128


def profiles(path):
    """Crossing traces. Separate branches on opposite sides of each crossing."""
    from positive import calibration
    yield ("fig", "x_px", "median_y_px", "n_pixels")
    for c in calibration():
        ink = raster(path, "sugiyama", c.fig + 2)
        for x in range(c.left+6, c.end-3):
            if abs(x - c.cross_x) <= 12:
                continue
            top, bottom = (c.top + 10, c.cross_y) if x < c.cross_x else (c.cross_y, c.base-18)
            yy = np.where(ink[top:bottom, x])[0] + top
            # Remove the small marks extending to the right of the voltage axis.
            if x < c.left + 22:
                yy = yy[abs(yy - c.start) < 15]
            if len(yy) >= 2:
                yield (c.fig, x, statistics.median(yy.tolist()), len(yy))


def endpoints(path):
    from positive import calibration
    yield ("fig", "charge_last_dense_x", "charge_top_dense_y", "discharge_x_intercept")
    for c in calibration():
        ink = raster(path, "sugiyama", c.fig + 2)
        y = c.top + 10
        x = c.charge - 80
        z = ink[y:y+62, x:x+120]
        last = x + np.where(z.sum(axis=0) >= 2)[0][-1]
        top = y + np.where(z.sum(axis=1) >= 2)[0][0]
        # Extrapolate the last 22 rows above the dotted horizontal axis.
        yy, xx = np.where(ink[c.base-28:c.base-6, c.end-18:c.end+12])
        intercept = c.end - 18 + np.polyval(np.polyfit(yy, xx, 1), 28)
        yield (c.fig, int(last), int(top), f"{intercept:.3f}")


def text(rows):
    s = io.StringIO()
    csv.writer(s, lineterminator="\n").writerows(rows)
    return s.getvalue()


def xrd(sugiyama, matsuyama):
    """Centroids of ink in preselected scan windows. No phase fitting."""
    cache = {}
    yield ("study", "fig", "feature", "count", "ink_x_px", "two_theta_deg")
    with (HERE/"xrd_boxes.csv").open() as f:
        for row in csv.DictReader(f):
            key = (row["study"], int(row["page"]))
            path = matsuyama if key[0] == "matsuyama" else sugiyama
            if key not in cache:
                cache[key] = raster(path, *key)
            x0,x1,tmax,l,r,t,b = (int(row[k]) for k in
                                  ("axis_left","axis_right","max_angle","left","right","top","bottom"))
            xx = np.where(cache[key][t:b, l:r])[1] + l
            center = angle = ""
            if xx.size:
                center = f"{xx.mean():.3f}"
                angle = f"{10+(tmax-10)*(xx.mean()-x0)/(x1-x0):.3f}"
            yield (key[0], row["fig"], row["feature"], xx.size, center, angle)


def charge_samples(path):
    """Selected charge points away from the crossing and axes in Fig 7."""
    ink = raster(path, "sugiyama", 9)
    yield ("x_px","median_y_px","n_pixels")
    for x in range(1180, 1451, 5):
        yy = np.where(ink[1400:1610,x-1:x+2])[0] + 1400
        if len(yy):
            yield (x, statistics.median(yy.tolist()), len(yy))


def inputs(sugiyama, matsuyama=None):
    out = {"pixels.csv": text(profiles(sugiyama)), "endpoint_check.csv": text(endpoints(sugiyama))}
    out["charge_pixels.csv"] = text(charge_samples(sugiyama))
    if matsuyama:
        out["xrd.csv"] = text(xrd(sugiyama, matsuyama))
    return out


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("sugiyama", type=Path, help="US12015153B2 scan")
    p.add_argument("--matsuyama", type=Path, help="US12308382B2 scan")
    p.add_argument("--write", action="store_true", help="replace the saved digitizations")
    args = p.parse_args()
    for name, data in inputs(args.sugiyama, args.matsuyama).items():
        if args.write:
            (HERE/name).write_text(data)
        elif (HERE/name).read_text() != data:
            raise ValueError(f"{name} does not match")
        print(name, len(data.splitlines())-1)
