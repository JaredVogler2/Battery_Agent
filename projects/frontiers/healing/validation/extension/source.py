"""External verification. Supply a cache and optionally --fetch. No raw data in Git."""
from argparse import ArgumentParser
import hashlib
from io import BytesIO
from pathlib import Path
from urllib.request import urlopen
from zipfile import ZipFile
import xml.etree.ElementTree as ET
import re

from common import check

PMC = "https://pmc-oa-opendata.s3.amazonaws.com/"
WANG = PMC + "PMC13725741.1/"
JI = PMC + "PMC13726702.1/"
SOURCES = {
    "sanders.pdf": ("https://ndownloader.figshare.com/files/42418054",
                    "9fc156de427f3b8d87922c33eab9383feab253bf6b8550729858fd2067dbbe79"),
    "reservoir.pdf": (WANG + "PMC13725741.1.pdf",
                      "828098b109d9993a76a3f81fddd147d4d895a51338612173669ca75e610718a5"),
    "reservoir.xml": (WANG + "PMC13725741.1.xml",
                      "84c08211daccd9beb330ba5881911d35277531249a62e23bcfb562e0d56d4080"),
    "reservoir.docx": (WANG + "ADVS-9999-e78198-s001.docx",
                       "1a3a4eeb2fd28a803ef6705aad63159abbc76cdd6f5450ede5b78ba8c335aba3"),
    "ji.pdf": (JI + "PMC13726702.1.pdf",
               "9000c26ddc6eaae99520866e7c7fa9e9207161376a6758bf59a1d957bc667a93"),
    "ji.xml": (JI + "PMC13726702.1.xml",
               "c25da19b7e9537d4ffd1c1e3d0bfe036a70bf0e2fa0b735f6a55ded28fe9cf63"),
    "nitrido.docx": (JI + "ADMA-38-e75015-s001.docx",
                     "f0669f3b8486ebcaf4eddc5de90cedd971e99a01e80d962b66e6bb4163329920"),
    "cm402721n_si_003.cif": ("https://ndownloader.figshare.com/files/4204609",
                             "6b3da1d8ed8ae1ade409153ac9a45f5b43521176df9047d890a140618fe59b25"),
    "6362206.xml": (PMC + "PMC6362206.1/PMC6362206.1.xml",
                    "fd348fd5f8e3bf07543efbb922dc3bec5539aa83743e4c24730f8fe122a3e9b4"),
}


def acquire(folder, fetch=False):
    if fetch:
        folder.mkdir(exist_ok=True, parents=True)
    for key, (url, sha) in SOURCES.items():
        p = folder / key
        if not p.is_file() and fetch:
            with urlopen(url, timeout=90) as res:
                data = res.read(16_000_000)
            if hashlib.sha256(data).hexdigest() != sha:
                raise ValueError("different remote bytes " + key)
            p.write_bytes(data)
        if hashlib.sha256(p.read_bytes()).hexdigest() != sha:
            raise ValueError("different local bytes " + key)


def audit_text(folder):
    def text(xml):
        return " ".join("".join(ET.fromstring(xml).itertext()).split())

    def require(actual, expected):
        for item in expected:
            if item not in actual:
                raise ValueError("missing source fact " + repr(item))

    require(text((folder / "reservoir.xml").read_bytes()),
            ["1–5 µm", "approximately 5 nm", "0.15 mg of Li", "1:10",
             "0.57 mAh", "0.85 mg/cm2", "10.20 mg/cm2", "70:30",
             "diameter of 8 mm", "200 mg", "182.6 mAh", "179.0 mAh"])
    require(text((folder / "ji.xml").read_bytes()), ["115 mg/cm2", "40 mg/cm2", "20% pre"])
    with ZipFile(folder / "nitrido.docx") as ji:
        require(text(ji.read("word/document.xml")), ["6:3:1", "80 mg", "70 % LCO",
                                                     "2 to 3", "3600 mAh/g Si", "150 mAh/g LCO"])
    require(text((folder / "6362206.xml").read_bytes()), ["5.431 Å"])
    cif = (folder / "cm402721n_si_003.cif").read_text("latin-1")
    for field, value in [("_cell_volume", "1220.5(13)"), ("_cell_length_a", "10.687(7)"),
                         ("_cell_formula_units_Z", "4"), ("_chemical_formula_sum", "'Li15 Si4'")]:
        if not re.search(r"(?m)^"+field+r"\s+"+re.escape(value)+r"\s*$", cif):
            raise ValueError(field)


def images(folder):
    import fitz
    import numpy as np
    from PIL import Image

    def pixels(raw):
        return np.asarray(Image.open(BytesIO(raw)).convert("RGB"), dtype=int)

    with fitz.open(folder / "reservoir.pdf") as pdf:
        for ref in (13, 20, 24):
            yield pixels(pdf.extract_image(ref)["image"])
    with fitz.open(folder / "ji.pdf") as pdf:
        yield pixels(pdf.extract_image(33)["image"])
    with ZipFile(folder / "reservoir.docx") as si:
        for num in (3, 8):
            yield pixels(si.read("word/media/image%d.tiff" % num))
        yield si.read("word/media/image9.emf")


def reserve(fig2, fig4, s3):
    import numpy as np

    yield ("feature", "sample", "observable", "unit", "value")
    r, g, b = fig4.transpose(2, 0, 1)
    y, x = np.where((r[75:90, 540:610] > g[75:90, 540:610] + 25))
    end = float(np.median(x) + 540)
    yield ("Fig4a", "outward", "x_end", "px", end)
    yield ("Fig4a", "outward", "capacity", "mAh", .6 * (end - 107) / 527)
    # Dashed interfaces. Exclude labels and isolate the white bar.
    bar = int(np.sum(fig2[1514, 1850:2027].min(axis=1) > 230))
    yield ("Fig2g", "interface", "bar_length", "px", bar)
    for y in range(1060, 1430, 20):
        if 1260 < y <= 1320:
            continue
        def xedge(start, stop):
            v, u = np.where(fig2[y-10:y+10, start:stop].min(axis=2) > 220)
            return float(np.median(u)+start) if len(v) >= 3 else None
        x0 = xedge(1770, 1900)
        x1 = xedge(1930, 2023)
        if x0 and x1:
            yield ("Fig2g", y, "horizontal_width", "nm", (x1 - x0) * 5 / bar)
    # Equivalent diameter of the colored projection. A field may include
    # more than one object. Exclude white annotations by the blue+green excess.
    for sample, sx, sy, scale, bx in [
            ("a", 47, 23, 1., 268), ("b", 611, 23, .5, 830),
            ("c", 47, 402, .5, 265), ("d", 611, 402, .5, 830)]:
        frame = s3[sy:sy+332, sx:sx+342]
        bar = max(int((row.min(axis=1) >= 240).sum())
                  for row in s3[sy+310:sy+327, bx:bx+115])
        yield ("FigS3", sample, "bar_length", "px", bar)
        for cut in (30, 60, 100):
            count = int((frame[:, :, 1:].max(axis=2)-frame[:, :, 0] >= cut).sum())
            yield ("FigS3", sample, "colored_diameter_"+str(cut), "um",
                   2 * (count / np.pi)**.5 * scale / bar)


def activation(image):
    import numpy as np

    r, g, b = image.transpose(2, 0, 1)
    masks = [(abs(r-g) < 9) & (abs(g-b) < 9) & (r < 170),
             (r > g+32) & (r > b+32), (b > g+10) & (b > r+20)]
    yield ("anode", "cycle", "x0", "x250", "x_charge", "x_discharge", "CE_percent")
    for name, x0, lo, hi, yc, yd, ce in [
            ("Si", 122, 390, 562, 46, 218, [76.94, 93.31, 94.84]),
            ("treated", 756.5, 1060, 1180, 63, 338, [82.05, 98.72, 99.13])]:
        for i, mask in enumerate(masks):
            _, xc = np.where(mask[yc-2:yc+3, lo:hi])
            _, xd = np.where(mask[yd-4:yd+2, lo:hi])
            yield (name, i+1, x0, x0+455, float(xc.max()+lo-1),
                   float(np.median(xd)+lo), ce[i])


def rates(fig5):
    import numpy as np

    r, g, b = fig5[1010:1500, :730].transpose(2, 0, 1)
    masks = {"Si": (b > g+10) & (b > r+20),
             "treated": (r > g+32) & (r > b+32)}
    yield ("anode", "order", "block", "C", "colored_pixels", "center_row")
    for name, mask in masks.items():
        for i in range(1, 26):
            x = round(103 + i*516/25)
            yy, xx = np.where(mask[95:350, x-7:x+8])
            # First red circle mostly hidden. Use the exposed top plus a radius.
            y = yy.min()+7 if i == 1 and name == "treated" else np.median(yy)
            block = (i-1)//5
            yield (name, i, block+1, (.1, .2, .5, 1, .1)[block], len(yy), float(95+y))


def verify(folder, fetch=False, write=False):
    from curves import profiles
    from extra_readings import nmr, late
    acquire(folder, fetch)
    audit_text(folder)
    f2, f4, f5, ji, s3, s8, s9 = images(folder)
    for name, rows in (("reserve_readings", reserve(f2, f4, s3)),
                       ("activation_readings", activation(s8)),
                       ("rate_readings", rates(f5)),
                       ("nmr_readings", nmr(folder / "sanders.pdf")),
                       ("late_readings", late(ji)),
                       ("profiles", profiles(f5, ji, s9, s8))):
        print(name, check(name, rows, write))


if __name__ == "__main__":
    p = ArgumentParser()
    p.add_argument("folder", type=Path)
    p.add_argument("--fetch", action="store_true")
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    verify(args.folder, args.fetch, args.write)
