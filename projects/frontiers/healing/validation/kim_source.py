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
