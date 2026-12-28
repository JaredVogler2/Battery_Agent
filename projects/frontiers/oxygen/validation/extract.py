"""Offline extraction of original source pixels. Optional SHA-checked public download."""
import argparse
from math import ceil, floor
from hashlib import sha256
from io import BytesIO
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
from urllib.request import urlopen
from zipfile import ZipFile

from validation import check_or_write

PMC = "https://pmc-oa-opendata.s3.amazonaws.com"
SI = "ADVS-13-e24384-s001.docx"
FILES = {
    "chen.pdf": ("PMC13042874.1/PMC13042874.1.pdf", "fa95cea485357a42c6421576c5ce5d056108f9a5bb74ee1612e5bb59c35e261c"),
    SI: ("PMC13042874.1/" + SI, "e6640ce43a6b8e813dc2db595936f105ec52c4db47255be1ecbbc337388e4995"),
    "zhang_si.pdf": ("PMC8144552.1/41467_2021_23365_MOESM1_ESM.pdf", "0ede80eaf44b1a7fdd5c48105c4aa2995beebfe21e010c208b20f48e04de9883"),
    "li.pdf": ("PMC7378848.1/PMC7378848.1.pdf", "a653fd3699ca08edc2347b8e0dac5d41a17e96c9efe42877a893b413bee35baa"),
}


def sources(cache, download=False):
    for filename, (url, digest) in FILES.items():
        path = cache / filename
        if not path.exists() and download:
            cache.mkdir(parents=True, exist_ok=True)
            with urlopen(f"{PMC}/{url}", timeout=90) as stream:
                data = stream.read()
            if sha256(data).hexdigest() != digest:
                raise ValueError(f"{filename} changed, verify before proceeding")
            path.write_bytes(data)
        if sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(f"{filename} SHA-256 mismatch")


def masks(source, size, threshold, intensity):
    from PIL import Image
    import numpy as np
    with Image.open(source) as im:
        if im.size != size:
            raise ValueError(f"image {im.size} does not match {size}")
        r, g, b = np.moveaxis(np.asarray(im.convert("RGB"), dtype=np.int16), -1, 0)
    red = (r > intensity) & (r - g > threshold) & (r - b > threshold)
    blue = (b - r > 60) & (b - g > 12) & (b > 95)
    black = np.maximum(np.maximum(r, g), b) < 88
    return red, blue, black


def edges(mask, x1, x2, y1, y2):
    """First and last marked row in an inclusive rectangle, zero-based."""
    rows = mask[y1:y2 + 1, x1:x2 + 1].any(axis=1).nonzero()[0]
    if len(rows) == 0:
        raise ValueError(f"no trace in {x1}, {x2}, {y1}, {y2}")
    return y1 + int(rows[0]), y1 + int(rows[-1])


def pouch(red):
    """Chen Fig. 3h. Separate filled CE symbols and open capacity symbols."""
    for n in range(1, 51):
        x = round(1149 + 790.5 * n / 50)
        # Keep the last half-symbol, remove the right axis, ticks, legend and arrow.
        x1 = x - (2 if n == 46 else 5)
        x2 = min(x + 5, 1937)
        ce_top, ce_bottom = edges(red, x1, x2, 1190 if n == 50 else 1146, 1235 if n == 4 else 1212)
        q_gate = 1229 if n < 4 else 1280 if n < 9 else 1326 if n == 50 else 1305
        q_top, q_bottom = edges(red, x1, x2, q_gate, 1345)
        if not (9 <= ce_bottom - ce_top <= 14 and 9 <= q_bottom - q_top <= 14):
            raise ValueError(f"symbol height at cycle {n}")
        yield dict(cycle=n, x_min=x1, x_max=x2, q_top=q_top, q_bottom=q_bottom,
                   ce_top=ce_top, ce_bottom=ce_bottom)


def match(panel, red, comparison):
    """Conservative bands at separated common-cycle positions. Avoid legend overlaps."""
    # x0, xN, N, (cycle, y_min, y_max) gates. Each x neighborhood is +/-3 columns.
    gates = {
        "Chen_2d": (130.5, 1290.5, 500,
                    [(100, 715, 820), (150, 715, 890), (300, 715, 1018), (500, 715, 1018)]),
        "Chen_3g": (128, 924, 200,
                    [(20, 1250, 1475), (30, 1250, 1475), (40, 1250, 1475)]),
        "Li_9a": (134.5, 850.5, 400,
                  [(1, 166, 202), (200, 175, 230), (300, 180, 290), (400, 205, 335)]),
        "Li_9b": (139, 843.5, 300,
                  [(1, 732, 767), (180, 765, 825), (240, 780, 855), (300, 800, 900)]),
    }
    x0, x_end, end, milestones = gates[panel]
    for n, ymin, ymax in milestones:
        x = round(x0 + n * (x_end - x0) / end)
        # Avoid right axis and ticks in Chen 2d. Exclude blue legends.
        x1, x2 = x - 3, x + 3
        if panel == "Chen_2d" and n == 500:
            x2 = 1288
        for arm, mask in (("test", red), ("control", comparison)):
            if panel == "Chen_2d" and n >= 300:
                ymin, ymax = (715, 800) if arm == "test" else (930, 1018)
            if panel == "Chen_2d" and n == 500 and arm == "test":
                ymin, ymax = 755, 780
            top, bottom = edges(mask, x1, x2, ymin, ymax)
            yield dict(panel=panel, cycle=n, arm=arm, x_min=x1, x_max=x2, top=top, bottom=bottom)


def profile(red):
    """Chen Fig. S19. Keep the entire colored span around the crossover."""
    import numpy as np
    for x in range(550, 2506):
        rows = red[390:1730, x].nonzero()[0] + 390
        if x < 1200:
            rows = rows[rows < 845]
        elif x > 1340:
            rows = rows[rows > 838]
        runs = np.split(rows, np.where(np.diff(rows) > 1)[0] + 1)
        branch = runs[0] if x < 1270 else runs[-1]
        middle = (int(branch[0]) + int(branch[-1])) / 2
        yield dict(x=x, top=int(rows[0]), discharge_mid=middle, bottom=int(rows[-1]))


def hold(red, blue):
    """Chen Fig. S7. Interior 19-hour intervals, 4 through 23 hours in each step."""
    for step in range(3):
        x0, x1 = [round(540 + 2195 * (24 * step + dt) / 72) for dt in (4, 23)]
        for x in range(x0, x1 + 1):
            for arm, mask in (("test", red), ("control", blue)):
                top, bottom = edges(mask, x, x, 1400, 1960)
                if bottom - top > 100:
                    raise ValueError(f"unexpected stroke height at x={x}")
                yield dict(step=step, x=x, arm=arm, top=top, bottom=bottom)


def gas(source, arm):
    """Chen 1d and S3. Central activation region. Missing yellow columns use -1 sentinel."""
    from PIL import Image
    import numpy as np
    with Image.open(source) as im:
        r, g, b = np.moveaxis(np.asarray(im.convert("RGB"), dtype=np.int16), -1, 0)
    yellow = (r >= 165) & (g >= 115) & (r >= g) & (r - b > 95) & (g - b > 50)
    if arm == "test":
        voltage = (r >= 145) & (r - g > 80) & (r - b > 80)
        x0, x8, y5, y0, gas0 = 1490.5, 1902.5, 610.5, 1016.5, 990.5
    else:
        voltage = (b - r > 60) & (b - g > 12) & (b > 95)
        x0, x8, y5, y0, gas0 = 540, 2455, 210, 1976.5, 1866
    for x in range(floor(x0 + (x8 - x0) * 1.40 / 8), ceil(x0 + (x8 - x0) * 4.25 / 8) + 1):
        first, last = edges(voltage, x, x, int(y5), int(y5 + .14 * (y0 - y5)))
        ymin = int(y5 + .45 * (gas0 - y5))
        marks = np.flatnonzero(yellow[ymin:int(y0), x]) + ymin
        top, bottom = (int(marks[0]), int(marks[-1])) if len(marks) else (-1, -1)
        yield dict(arm=arm, x=x, voltage_top=first, voltage_bottom=last, co2_top=top, co2_bottom=bottom)


def morphology(source, panel):
    """Projected chords only. Hand-selected features in S5d are illustrative."""
    from PIL import Image
    import numpy as np
    with Image.open(source) as im:
        grey = np.asarray(im.convert("L"))
    # scale row, left/right search limits, length in micrometres
    y, left, right, microns = {"Zhang_S5c": (403, 900, 1152, 5), "Zhang_S5d": (839, 960, 1152, 1),
                               "Li_3b": (350, 500, 660, 2)}[panel]
    scale = np.flatnonzero(grey[y, left:right] > 170) + left
    scale_left, scale_right = int(scale[0]), int(scale[-1])
    if panel == "Zhang_S5d":
        chords = [(521, 954, 1032), (555, 910, 966), (641, 985, 1033),
                  (665, 655, 705), (780, 728, 785)]
        method = "visual"
    else:
        if panel == "Zhang_S5c":
            left, right, threshold, ys = 615, 1110, 125, (180, 210, 242, 255, 310)
        else:
            left, right, threshold, ys = 500, 970, 80, (180, 210, 242, 255)
        method = "threshold_" + str(threshold)
        chords = []
        for row in ys:
            hits = np.flatnonzero(grey[row, left:right] > threshold) + left
            chords.append((row, int(hits[0]), int(hits[-1])))
    for row, a, b in chords:
        yield dict(panel=panel, method=method, scale_y=y, scale_start=scale_left, scale_end=scale_right,
                   scale_um=microns, chord_y=row, chord_start=a, chord_end=b)


def digitize(cache, download=False):
    sources(cache, download)
    with TemporaryDirectory() as tmp:
        image = Path(tmp) / "pdf"
        chords = []
        for pdf, pages in (("chen.pdf", (3, 5, 7)), ("li.pdf", (4, 7)), ("zhang_si.pdf", (6,))):
            for page in pages:
                subprocess.run(["pdfimages", "-f", str(page), "-l", str(page), "-j",
                                str(cache / pdf), str(image)], check=True)
                if pdf == "zhang_si.pdf":
                    for panel in ("Zhang_S5c", "Zhang_S5d"):
                        chords.extend(morphology(Path(tmp) / "pdf-000.jpg", panel))
                elif pdf == "li.pdf" and page == 4:
                    chords.extend(morphology(Path(tmp) / "pdf-000.jpg", "Li_3b"))
                elif pdf == "chen.pdf" and page == 3:
                    flux = list(gas(Path(tmp) / "pdf-000.jpg", "test"))
                elif pdf == "chen.pdf":
                    red, blue, _ = masks(Path(tmp) / "pdf-000.jpg", (2050, 1666 if page == 5 else 1632), 55, 135)
                    if page == 5:
                        matched = list(match("Chen_2d", red, blue))
                    else:
                        matched.extend(match("Chen_3g", red, blue))
                        markers = list(pouch(red))
                else:
                    # Li, page 7 has three images. Figure 9 is second.
                    red, _, black = masks(Path(tmp) / "pdf-001.jpg", (985, 1110), 85, 140)
                    for panel in ("Li_9a", "Li_9b"):
                        matched.extend(match(panel, red, black))
    with ZipFile(cache / SI) as docx:
        flux.extend(gas(BytesIO(docx.read("word/media/image3.jpg")), "control"))
        red, blue, _ = masks(BytesIO(docx.read("word/media/image7.jpeg")), (3000, 2400), 55, 135)
        holds = list(hold(red, blue))
        red, _, _ = masks(BytesIO(docx.read("word/media/image20.jpeg")), (3000, 2400), 110, 160)
        trace = list(profile(red))
    return {"sem_pixels.csv": chords, "pouch_pixels.csv": markers, "matched_pixels.csv": matched,
            "co2_pixels.csv": flux, "hold_pixels.csv": holds, "profile_pixels.csv": trace}


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("cache", type=Path)
    cli.add_argument("--download", action="store_true", help="download missing public files to supplied cache")
    cli.add_argument("--write", action="store_true", help="overwrite source pixel tables instead of checking")
    args = cli.parse_args()
    check_or_write(digitize(args.cache, args.download), args.write)
