"""Check the source records used for this technical comparison."""
import argparse
import csv
from hashlib import sha256
from io import StringIO
import json
from pathlib import Path
import sys
from urllib.request import Request, urlopen

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[6] / "research/patents/international"))
from documents import frames, retrieve
from extract import claims, identifier, digest
from screen import signature

# Indexed US record => (number of claims, number of pages for PDF verification).
# Zero pages marks an index-only comparator.
DOCS = {
    "US-2021119207-A1": (5, 16), "US-12015153-B2": (7, 17),
    "US-2024290968-A1": (2, 16), "US-12525610-B2": (2, 17),
    "US-2021119199-A1": (8, 14), "US-11728467-B2": (8, 15),
    "US-2022173431-A1": (5, 14), "US-12308382-B2": (12, 15),
    "US-2024213467-A1": (8, 14), "US-2024222622-A1": (4, 8),
    "US-2024243262-A1": (6, 0), "US-2024347720-A1": (5, 9),
    "US-2024343603-A1": (5, 13), "US-2025174628-A1": (6, 22),
    "US-2026103394-A1": (9, 22), "US-8301285-B2": (18, 0),
    "US-10283819-B2": (9, 0), "US-2026133255-A1": (18, 0),
}
ROOT = "https://pmc-oa-opendata.s3.amazonaws.com/"
CODES = "https://raw.githubusercontent.com/"
URLS = {
    "7497172.xml": ROOT + "PMC7497172.1/PMC7497172.1.xml",
    "j2.jpg": ROOT + "PMC7497172.1/CSSC-13-3928-g002.jpg",
    "12679462.xml": ROOT + "PMC12679462.2/PMC12679462.2.xml",
    "dma2py": CODES + "ImperialCollegeLondon/PyProBE/755bb00aa883f3b0cbaf3c225a975701fdcb08ca/"
                     "pyprobe/analysis/degradation_mode_analysis.py",
    "esohpy": CODES + "pybamm-team/PyBaMM/v25.8.0/src/pybamm/models/full_battery_models/"
                      "lithium_ion/electrode_soh.py",
}


def emit(name, fields, rows, write=False):
    out = StringIO()
    w = csv.writer(out, lineterminator="\n")
    w.writerow(fields.split())
    w.writerows(rows)
    path = HERE / (name + ".csv")
    if write:
        path.write_text(out.getvalue(), encoding="utf-8")
    elif out.getvalue() != path.read_text(encoding="utf-8"):
        raise ValueError("Changed " + name)


def check_records(folder, write=False):
    docs, selected = [], []
    for pub, (count, pages) in DOCS.items():
        tag, *row = json.loads((folder / (pub + ".json")).read_text(encoding="utf-8"))
        name, number = identifier(pub)
        body = claims(row[2])
        if row[0] != pub or list(body) != list(range(1, count + 1)):
            raise ValueError("Unexpected identifiers or claim count: " + pub)
        url = "https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/" + number
        docs.append([pub, name, *row[3:], row[1], count, pages, tag, url, signature(row)])
        for n, text in body.items():
            selected.append([name, n, digest(text), text])
    emit("documents", "patgr publication published granted filed priority title "
         "claims scan_pages tags url row_sha256", docs, write)
    emit("claims", "publication n sha256 index_text", selected, write)


def check_sources(folder, write=False, fetch=False):
    if fetch and write:
        raise ValueError("Review files before regenerating digests")
    if fetch:
        folder.mkdir(exist_ok=True, parents=True)
    scans, papers = [], []
    for pub, (_, pages) in DOCS.items():
        if not pages:
            continue
        name, number = identifier(pub)
        path = folder / (number + ".pdf")
        if fetch and not path.exists():
            data = retrieve("https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/" + number)
            path.write_bytes(data)
        data = path.read_bytes()
        pix = list(frames(data))
        if len(pix) != pages or b"%%EOF" not in data[-256:]:
            raise ValueError("Incomplete scan " + name)
        # Pin every Group 4 stream in page order. Container timestamps may vary.
        h = sha256(b"".join(bytes.fromhex(t[2]) for t in pix)).hexdigest()
        scans.append([name, pages, h])
    for name, url in URLS.items():
        path = folder / name
        if fetch and not path.exists():
            with urlopen(Request(url), timeout=70) as f:
                path.write_bytes(f.read(1_000_000))
        data = path.read_bytes()
        papers.append([name, len(data), sha256(data).hexdigest(), url])
    emit("scans", "publication pages ordered_images_sha256", scans, write)
    emit("sources", "name bytes sha256 url", papers, write)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--hits", type=Path)
    p.add_argument("--sources", type=Path)
    p.add_argument("--fetch", action="store_true")
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    if a.sources:
        check_sources(a.sources, a.write, a.fetch)
    if a.hits:
        check_records(a.hits, a.write)
    if not (a.hits or a.sources):
        p.error("Specify --hits or --sources")
