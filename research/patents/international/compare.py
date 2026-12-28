"""Compare selected claim strings with a second transcription on Justia.

Individual document links are recorded in selected.csv. Keep downloaded
HTML out of the repository. Match keys retain only lowercase alphanumerics.
"""
import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import csv
from io import StringIO
from pathlib import Path
import re
from urllib.request import Request, urlopen

from catalog import check
from extract import HERE, digest, identifier, read

FIELDS = ("patgr_publication", "claim", "status", "indexed_chars", "second_chars",
          "indexed_key_sha256", "second_key_sha256")


def key(text):
    return "".join(c.lower() for c in text if c.isalnum())


def reorder(a, b):
    # HTML can place the final dependent clause before a list of steps.
    start = next((i for i, (x, y) in enumerate(zip(a, b)) if x != y), 0)
    if len(a) != len(b):
        return False
    # Detect a single block rotation after a common prefix without relying on
    # exact word boundaries at the prefix.
    for cut in range(max(start - 12, 0), start + 1):
        if b[cut:] in a[cut:] * 2:
            return True
    return False


def load_page(cache, info, fetch):
    _, number = identifier(info["patgr_publication"])
    path = cache / (number + "_j.html")
    if fetch and not path.is_file():
        url = "https://patents.justia.com/patent/" + number
        check(url == info["link"], "Unexpected URL")
        try:
            with urlopen(Request(url, headers={"User-Agent": "Battery-Research-Review/1.0"}),
                         timeout=45) as response:
                page = response.read(12_000_000)
                check(len(page) < 12_000_000, "Large document")
            path.write_bytes(page)
        except OSError as e:
            print(number, type(e).__name__)
    if not path.is_file():
        return {}
    from lxml import html
    doc = html.parse(str(path))
    out = {}
    for node in doc.xpath('//div[@class="claim"]'):
        m = re.match(r"^\s*([0-9]+)\s*\.\s*(.*)", node.text_content(), re.S)
        if m and int(m[1]) not in out:
            out[int(m[1])] = key(m[2])
    return out


def generate(cache, fetch=False):
    cache.mkdir(parents=True, exist_ok=True)
    items = read("selected.csv")
    by_doc = {r["patgr_publication"]: r for r in items}
    with ThreadPoolExecutor(max_workers=2) as pool:
        jobs = {k: pool.submit(load_page, cache, r, fetch) for k, r in by_doc.items()}
        sources = {k: job.result() for k, job in jobs.items()}
    report = StringIO()
    writer = csv.writer(report, lineterminator="\n")
    writer.writerow(FIELDS)
    tally = Counter()
    for row in items:
        pub, n = row["patgr_publication"], int(row["claim"])
        a = key(row["text"])
        b = sources[pub].get(n, "")
        if not b:
            status = "not_compared"
        elif a == b:
            status = "same_key"
        elif reorder(a, b):
            status = "block_order"
        else:
            status = "different"
        tally[status] += 1
        writer.writerow([pub, n, status, len(a), len(b), digest(a), digest(b) if b else ""])
    print(dict(tally))
    return report.getvalue()


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache", type=Path)
    p.add_argument("--fetch", action="store_true")
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    out = generate(args.cache, args.fetch)
    dest = HERE / "comparison.csv"
    if args.write:
        dest.write_text(out)
    else:
        check(out == dest.read_text(), "Comparison differs. Inspect source changes or availability.")
