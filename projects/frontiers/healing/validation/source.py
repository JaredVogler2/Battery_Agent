"""Recover the compact source tables from five research papers and supplements.

Usage: python source.py CACHE [--fetch] [--write]
Requires openpyxl, Pillow, PyMuPDF and numpy only for the source audit.
"""
import argparse
import csv
import hashlib
import io
from pathlib import Path
from urllib.request import Request, urlopen
from zipfile import ZipFile
from kim_source import recover_plots, dense_profiles

HERE = Path(__file__).resolve().parent
SOURCES = {
    "graf.pdf": ("https://iopscience.iop.org/article/10.1149/1945-7111/ac4b80/pdf",
                 "906b23bcfe95b825afd19d3245ee488a9204836b868e6be50a9a816bfb887bf1"),
    "Kim.pdf": ("https://www.osti.gov/servlets/purl/2575388",
                "d0712400ae80dc6b5a08138d30a58a8a32b64af0693fb9ef8dbd65018ae95733"),
    "p1.webp": ("PMC13771295.1/ADVS-9999-e78812-g001.webp",
                "550d0e9cc53666bc5e62943628f2fd4ec9168d832b6f731a05b1de9205702499"),
    "ham.xml": ("PMC10998844.1/PMC10998844.1.xml",
                "1699a5cfcf18d77e5d4bfd8f1bac336409396da718ef172c94b5334e19804a6b"),
    "ham1_ESM.pdf": ("PMC10998844.1/41467_2024_47352_MOESM1_ESM.pdf",
                     "d72d381c2cda6002c83fa27b9604e8c36b6aadebec5a57227697339c3a782174"),
    "ham2_ESM.pdf": ("PMC10998844.1/41467_2024_47352_MOESM2_ESM.pdf",
                     "06c5a9238e27b259a80d061fd89cb4c930b8e7fa58a339891c867e3ba3e9f775"),
    "ham4.jpg": ("PMC10998844.1/41467_2024_47352_Fig4_HTML.jpg",
                 "500139b0ce6147ff5fd906ab2bad8d6b1684663e224c4bd002c0a488c306bffe"),
    "ham5.jpg": ("PMC10998844.1/41467_2024_47352_Fig5_HTML.jpg",
                 "fa9b3f9c3a71cf1c2ba6b42168b7922f00a2ddc4d07ff9b96ca632208aec7635"),
    "ham6.jpg": ("PMC10998844.1/41467_2024_47352_Fig6_HTML.jpg",
                 "48d9fe0a54e059b73ecb7a8e6b47cca28419412f57438e71fee95a0fd3bb6380"),
    "mec.xml": ("PMC11761052.1/PMC11761052.1.xml",
                "6213a8177e28003b68cd6a7a37d1f4e388c4fdc73279733e1d2886768eb44f6d"),
    "mec.xlsx": ("PMC11761052.1/41467_2025_56366_MOESM7_ESM.xlsx",
                 "5a677073f83d52202bce6ce9f4e2a4509e566e9b6b396df801f2bfdebbd02148"),
    "mecSI.pdf": ("PMC11761052.1/41467_2025_56366_MOESM1_ESM.pdf",
                  "5a6ac0a7f740b60915eb954f95eb980dc24e98ce9d414b4ef8ff99da56f25a42"),
    "mecMethod.pdf": ("PMC11761052.1/41467_2025_56366_MOESM6_ESM.pdf",
                      "8ea3cc0aab2c6cb4662bb60dbf8ee83a2614e1f3dcb3673667c5e03f801ec795"),
    "pressure.xml": ("PMC13771295.1/PMC13771295.1.xml",
                     "13877ed7ae03ea7b61609795c98cbcc093e09cab8972cffe29543538fa84a808"),
    "pressureSI.docx": ("PMC13771295.1/ADVS-9999-e78812-s001.docx",
                        "5f03220b56a7b94d9beb0252cb22df41868b989f4862ac89224cf376572159ef"),
}


def matches(name, raw, sha):
    if hashlib.sha256(raw).hexdigest() == sha:
        return True
    # IOP generates a different cover page at each retrieval.
    if name != "graf.pdf":
        return False
    import fitz
    with fitz.open(stream=raw, filetype="pdf") as doc:
        text = "\n".join(" ".join(p.get_text().split()) for p in list(doc)[1:])
    return hashlib.sha256(text.encode()).hexdigest() == (
        "aaf2af66ecff4882a451fb8118df75689fa9f68d9e54a310d2fb16b8b27da981")


def recover(cache, fetch=False):
    for name, (ref, sha) in SOURCES.items():
        p = cache / name
        if fetch and not p.exists():
            cache.mkdir(parents=True, exist_ok=True)
            url = ref if ref.startswith("https:") else "https://pmc-oa-opendata.s3.amazonaws.com/" + ref
            request = Request(url, headers={"User-Agent": "Battery-Research-Review/1.0"})
            with urlopen(request, timeout=60) as response:
                raw = response.read()
            if not matches(name, raw, sha):
                raise ValueError("Changed download " + name)
            p.write_bytes(raw)
        if not matches(name, p.read_bytes(), sha):
            raise ValueError("Source mismatch " + name)


def workbook(cache):
    from openpyxl import load_workbook
    book = load_workbook(cache / "mec.xlsx", read_only=True, data_only=True)
    five_e = list(book["Fig. 5e"].values)
    five_f = list(book["Fig. 5f"].values)
    book.close()
    if five_e[0][::3] != ("N/P=1.6", "N/P=3.3", "N/P=6.7") or len(five_e) != 102:
        raise ValueError("Changed Fig. 5e")
    if "Discharge" not in five_f[0][2]:
        raise ValueError("Missing reference label")
    yield ("cycle", "q16", "ce16", "q33", "ce33", "q67", "ce67", "charge67_5f")
    for i, row in enumerate(five_e[2:], 1):
        if row[::3] != (i, i, i) or five_f[i][0] != i or five_f[i][2:] != row[-2:]:
            raise ValueError(f"Index mismatch or 5f disagreement at cycle {i}")
        yield (i, *[f"{row[j]:.2f}" for j in (1, 2, 4, 5, 7, 8)], f"{five_f[i][1]:.2f}")


def pixels(cache):
    import numpy as np
    from PIL import Image

    def image(number):
        with ZipFile(cache / "pressureSI.docx") as source:
            data = source.read(f"word/media/image{number}.tiff")
        return np.asarray(Image.open(io.BytesIO(data)).convert("RGB"), dtype=int).transpose(2, 0, 1)

    def xs(mask, x0, x1, y0, y1):
        return np.where(mask[y0:y1, x0:x1])[1] + x0

    r, g, b = image(20)
    colors = {
        "Si": (r - b > 50) & (r - g > 50),
        "SiO": (b - r > 50) & (b - g > 25),
        "alloy": (g - r > 32) & (g - b > 17),
        "SiO2": (r == g) & (g == b) & (r >= 40) & (r < 155),
    }
    endpoints = {
        k: (int(max(xs(m, 162, 664, 419, 429))), float(np.median(xs(m, 510, 600, 144, 151))))
        for k, m in colors.items()
    }
    r, g, b = image(18)
    curves = {"SiO": (b - r > 50) & (b - g > 12),
              "alloy": (r == g) & (g == b) & (r >= 60) & (r <= 125)}
    # Hand-located first discharge circles in panel a. The grey cross
    # partly overlaps its marker. Confirm a coloured arc at the right edge.
    markers = {"SiO": 98.5, "alloy": 194.5}
    if not (r[98, 124] < 50 and b[98, 124] > 80 and 180 < r[194, 124] < 200):
        raise ValueError("Check the S18a marker calibration")
    yield ("host", "s20_down_x", "s20_up_x", "s18_charge_x", "s18_discharge_x", "s18a_capacity_y")
    for k, xy in endpoints.items():
        full = ("", "", "")
        if k in curves:
            m = curves[k]
            full = (max(xs(m, 630, 935, 78, 83)), max(xs(m, 630, 935, 224, 230)), markers[k])
        yield (k, *xy, *full)


def lee25(cache):
    import numpy as np
    from PIL import Image
    r, g, b = np.asarray(Image.open(cache / "p1.webp").convert("RGB"), dtype=int).transpose(2, 0, 1)
    masks = ((r - b > 50) & (r - g > 50), (b - r > 50) & (b - g > 20))
    yield ("cycle", "SiO_y", "Si_y")
    for i in range(1, 13):
        x = round(i * 206 / 12.5 + 576)
        # Filled capacity markers. The hollow first efficiency pair is below them.
        lo, hi = (412, 426) if i == 1 else (425, 500)
        yield (i, *(float(np.median(np.where(m[lo:hi, x-4:x+5])[0])) + lo for m in masks))


def s11_audit(cache):
    """Independent check of manually selected Ham anchors against the embedded raster."""
    import fitz
    import numpy as np
    with fitz.open(cache / "ham1_ESM.pdf") as document:
        color, mask, w, h = document[13].get_images()[0][:4]
        p = fitz.Pixmap(document, color)
        r, g, b = np.frombuffer(p.samples, np.uint8).reshape(h, w, p.n).astype(int).transpose(2, 0, 1)[:3]
        visible = np.frombuffer(fitz.Pixmap(document, mask).samples, np.uint8).reshape(h, w) > 72
    masks = {22: (r == 0) & (g == 0) & (b == 0), 42: (b > 50) & (b > g + 15),
             57: (g > 40) & (g > b + 15)}
    with (HERE / "ham.csv").open() as source:
        for row in csv.DictReader(source):
            if row["source"].startswith("S11"):
                m = masks[int(row["loading_mg"])] & visible
                lo, hi = (160, 550) if row["source"] == "S11a" else (1000, 1140)
                for key, v in [("charge_x", np.max(np.where(m[88:92, lo:hi])[1])),
                               ("discharge_x", np.median(np.where(m[422:429, lo:hi])[1]))]:
                    if abs(float(row[key]) - (lo + v)) > 1:
                        raise ValueError("S11 endpoint mismatch")
    # Curves obscure one another during the initial descent.
    with (HERE / "s11.csv").open() as source:
        for row in csv.DictReader(source):
            m = masks[int(row["active_LCO_mg"])] & visible
            x = round(float(row["discharge_x"]))
            y = round(float(row["discharge_y"]))
            if x >= 179 and not m[y-4:y+5, x-2:x+3].any():
                raise ValueError(f"Check discharge anchor at {x}, {y}")


def audit(cache, fetch=False, write=False):
    recover(cache, fetch)
    s11_audit(cache)
    for name, rows in (("kim_markers.csv", recover_plots(cache)),
                       ("kim_dense.csv", dense_profiles(cache)),
                       ("lee25.csv", lee25(cache)), ("cycles.csv", workbook(cache)),
                       ("pixels.csv", pixels(cache))):
        stream = io.StringIO()
        csv.writer(stream, lineterminator="\n").writerows(rows)
        raw = stream.getvalue().encode()
        if write:
            (HERE / name).write_bytes(raw)
        if (HERE / name).read_bytes() != raw:
            raise ValueError("Stale extract " + name)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cache", type=Path)
    parser.add_argument("--fetch", action="store_true")
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    audit(args.cache, args.fetch, args.write)
    print("Matched source tables and all source digests.")
