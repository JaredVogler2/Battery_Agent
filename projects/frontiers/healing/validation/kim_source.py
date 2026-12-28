"""Source audit of Kim et al. author manuscript hosted by DOE OSTI."""
from pathlib import Path
import csv


def recover_plots(cache):
    import fitz
    import numpy as np

    def extract(document, idx):
        p = fitz.Pixmap(document, idx)
        visible = fitz.Pixmap(document, idx + 1)
        alpha = np.frombuffer(visible.samples, dtype=np.uint8).reshape(p.height, p.width)
        colors = np.frombuffer(p.samples, dtype=np.uint8).reshape(p.height, p.width, p.n)
        r, g, b = colors[:, :, :3].astype(int).transpose(2, 0, 1)
        return r, g, b, alpha > 120

    def column(mask, y0, y1, x0, x1):
        y = np.where(mask[y0:y1, x0:x1])[0] + y0
        return float(np.median(y)) if len(y) else ""

    yield "panel", "index_or_column", "row"
    with fitz.open(cache / "Kim.pdf") as doc:
        r, g, b, vis = extract(doc, 166)
        mask = (b - r > 45) & (g - r > 48) & (g > 65) & vis
        for i in range(1, 31):
            x = round(719 + i * 440 / 30)
            yield "2b", i, column(mask, 173, 276, x - 5, x + 5)
        mask = (r < 194) & (g < 194) & (b < 194) & vis
        for x in range(704, 1165):
            yield "2d", x, column(mask, 675, 783, x, x + 1)
        r, g, b, vis = extract(doc, 176)
        purple = (b - g > 14) & (r - g > 13) & vis
        for x in range(663, 1169):
            yield "3b", x, column(purple, 160, 335, x, x + 1)
        r, g, b, vis = extract(doc, 186)
        red = (r - g > 26) & (r - b > 24) & vis
        mask = (r < 86) & (g < 86) & (b < 86) & vis
        for i in range(1, 21):
            x = round(714 + (i - 1) * 487 / 19)
            yield "4b", i, column(mask, 118, 236, max(718, x - 6), min(1198, x + 7))
        # Manual, sparse paths in 3a and 4a with an independent colour check.
        with Path(__file__).with_name("kim.csv").open() as file:
            for u in csv.DictReader(file):
                k = int(u["temp_C"])
                x, y = int(u["discharge_x"]), round(float(u["discharge_y"]))
                m = purple if k == 25 else red
                if (k, x) == (50, 305):
                    continue  # tiny section obscured by the ICE label
                if not m[y-4:y+5, x-3:x+4].any():
                    raise ValueError(f"Check Fig. 3a/4a at {k}, {x}, {y}")
        for m, y, x in ((purple, 109, 513), (red, 67, 520)):
            if not m[y-3:y+4, x-3:x+4].any():
                raise ValueError("Check high-loading charge endpoint")


def dense_profiles(cache):
    """Fit axes to ticks and re-read discharge branches independently of kim.csv."""
    import fitz
    import numpy as np
    from PIL import Image

    yield ("temp_C", "used_columns", "x_origin", "x_px_per_mAh_cm2", "y_px_per_V",
           "input_mAh_cm2", "output_mAh_cm2", "ICE", "mWh_cm2", "Wh_kg_material")
    # PDF image, temperature, bottom, top, left, right, scale, charge end, crossover, mass.
    plots = [(176, 25, 408, 83, 107, 554, 12, 513, 236, 80.2),
             (186, 50, 392, 36, 108, 572, 14, 520, 224, 85.9)]
    with fitz.open(cache / "Kim.pdf") as doc:
        for idx, t, y0, y1, x0, x1, limit, charge_x, cross, mass in plots:
            pixels = fitz.Pixmap(doc, idx)
            size = (pixels.width, pixels.height)
            rgb = Image.new("RGB", size, "white")
            rgb.paste(Image.frombytes("RGB", size, pixels.samples), (0, 0),
                      Image.frombytes("L", size, fitz.Pixmap(doc, idx+1).samples))
            im = np.asarray(rgb, dtype=int)
            r, g, b = im.transpose(2, 0, 1)
            color = ((b > g+15) & (b > r-15) & (r > g+15)) if t == 25 else (
                (r > g+35) & (r > b+35))

            # Axis tick centers, weighted by the ink's contrast with white.
            xs, ys = [], []
            for j in range(limit+1):
                x = round(x0+j*(x1-x0)/limit)
                ids = np.arange(x-4, x+5)
                xs.append(np.average(ids, weights=(255-r[y0+2:y0+6, ids]).sum(axis=0)))
            for j in range(6):
                y = round(y0-j*(y0-y1)/5)
                ids = np.arange(y-4, y+5)
                ys.append(np.average(ids, weights=(255-r[ids, x0-6:x0-1]).sum(axis=1)))
            dx, xzero = np.polyfit(np.arange(limit+1), xs, 1)
            dy, yzero = np.polyfit(2+np.arange(6)/2, ys, 1)
            end = float(np.mean([np.median(np.where(color[y, 400:460])[0]+400)
                                 for y in range(y0-5, y0-1)]))
            qout, qin = (end-xzero)/dx, (charge_x-xzero)/dx
            points = [(0., 4.3)]
            for x in range(x0+1, int(np.ceil(end))):
                if t == 50 and 294 <= x <= 319:
                    continue  # fully bridge the ICE label and its shadow
                cols = np.where(color[y1:y0, x])[0] + y1
                if x > 400:
                    cols = cols[cols > y1 + (170 if t == 25 else 130)]
                if not len(cols):
                    raise ValueError(f"Missing discharge stroke at {t} °C, x={x}")
                # The descending branch starts above the charging curve.
                stroke = cols[cols <= cols.min()+4] if x < cross else cols[cols >= cols.max()-4]
                points.append(((x-xzero)/dx, (stroke.mean()-yzero)/dy))
            points.append((qout, 2.))
            energy = sum((q-p)*(u+v)/2 for (p, u), (q, v) in zip(points, points[1:]))
            if (dx <= 0 or dy >= 0 or not np.isfinite(energy)
                    or any(q <= p or v-u > .05 for (p, u), (q, v) in zip(points, points[1:]))):
                raise ValueError("Check tick fit, intersection and voltage branch")
            yield (t, len(points)-2, *(f"{v:.7f}" for v in (
                xzero, dx, dy, qin, qout, qout/qin, energy, 1000*energy/mass)))
