"""Check complete source PDFs or specific image streams in the patent review.

US PDFs may have changing metadata. Check their individual ordered page
image digests in addition to the raw digest. This is a reader for the
observed USPTO scan layout, not a general PDF parser.
"""
import argparse
from collections import defaultdict
from hashlib import sha256
from pathlib import Path
import re
from urllib.parse import urlparse
from urllib.request import Request, urlopen

from catalog import check
from extract import read

SCAN = re.compile(rb"/Type /XObject +/Length (\d+) +/Filter /CCITTFaxDecode  "
                  rb"/ColorSpace /DeviceGray  /DecodeParms <<  /Columns (\d+)  "
                  rb"/K -1  /Rows (\d+) >>[^\n]*?stream\r")
HOSTS = {"image-ppubs.uspto.gov", "data.epo.org", "patentimages.storage.googleapis.com"}


def frames(data):
    """Extract the raw Group 4 fax image hashes in the order of the page objects."""
    i = 0
    while found := SCAN.search(data, i):
        length, width, height = map(int, found.groups())
        start = found.end()
        stop = start + length
        if len(data) < stop + 12:
            return
        check(data[stop:].startswith(b"\nendstream"), "Unexpected scan format")
        yield width, height, sha256(data[start:stop]).hexdigest()
        i = stop


def verify(doc, data, pages):
    check(data.startswith(b"%PDF"), "Missing PDF header")
    if doc["format"] != "partial_scan":
        check(b"%%EOF" in data[-256:], "Incomplete PDF")
    same = sha256(data).hexdigest() == doc["sha256"]
    if same:
        check(len(data) == int(doc["bytes"]), "Wrong length")
    if doc["format"] == "pdf":
        check(same, "PDF changed")
    else:
        observed = list(frames(data))
        if doc["format"] == "scan":
            check(len(observed) == data.count(b"/Subtype /Image") == len(pages), "Page count")
        for r in pages:
            expected = int(r["width"]), int(r["height"]), r["image_sha256"]
            check(observed[int(r["page"]) - 1] == expected, f"Changed page {r['page']}")
    return "identical file" if same else "all logged page images identical"


def retrieve(url):
    u = urlparse(url)
    check(u.scheme == "https" and u.hostname in HOSTS, "Unexpected URL")
    request = Request(url, headers={"User-Agent": "Battery-Research-Review/1.0"})
    with urlopen(request, timeout=150) as response:
        data = response.read(30_000_001)
        check(len(data) <= 30_000_000, "Large file")
        check(b"%%EOF" in data[-256:], "Incomplete PDF")
        return data


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cache", type=Path)
    parser.add_argument("ids", nargs="*", help="optional publication IDs from documents.csv")
    parser.add_argument("--fetch", action="store_true", help="download missing PDFs to the cache")
    args = parser.parse_args()
    if args.fetch:
        args.cache.mkdir(exist_ok=True, parents=True)
    docs = {d["publication"]: d for d in read("documents.csv")}
    pages = defaultdict(list)
    for row in read("images.csv"):
        pages[row["publication"]].append(row)
    for pub in args.ids or sorted(docs):
        info = docs[pub]
        check(re.fullmatch("[A-Z0-9]+", pub), "Invalid publication ID")
        path = args.cache / (pub + ".pdf")
        if path.is_file():
            body = path.read_bytes()
        else:
            check(args.fetch, f"Missing {path.name}")
            body = retrieve(info["url"])
        status = verify(info, body, pages[pub])
        if not path.is_file():
            path.write_bytes(body)
        print(pub, status)
