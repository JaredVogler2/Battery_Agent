"""Selected U.S. claim text from the pinned patgr records, CC BY 4.0.

See README.md for data attribution, coverage, limitations and date fields.
No family inference. Strip extra whitespace and the numeric claim heading.
"""
import argparse
import csv
from hashlib import sha256
from io import StringIO
import json
from pathlib import Path
import re
from screen import HERE, signature
from catalog import check

FIELDS = ("study", "patgr_publication", "publication_id", "publication_date",
          "claim", "link", "text_sha256", "text")
HEADER = re.compile(r"(?m)^[ \t]*(\d+)[ \t]*\.[ \t]+(?=[A-Z(])")


def identifier(pub):
    """Convert only the U.S. number formats used in the curated selection."""
    country, number, kind = pub.split("-")
    check(country == "US" and number.isdigit(), pub)
    if kind == "A1":
        check(len(number) == 10, pub)
        number = number[:4] + "0" + number[4:]
    else:
        check(kind in ("A", "B1", "B2") and len(number) in (7, 8), pub)
    return country + number + kind, number


def claims(text):
    flags = list(HEADER.finditer(text))
    extracted = {}
    for i, m in enumerate(flags):
        n = int(m[1])
        end = flags[i + 1].start() if i + 1 < len(flags) else len(text)
        check(n not in extracted, f"Duplicate claim {n}")
        extracted[n] = " ".join(text[m.end():end].split())
    return extracted


def digest(body):
    return sha256(body.encode("utf-8")).hexdigest()


def read(name):
    with (HERE / name).open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def collect(cache):
    indexed = {row["patgr_publication"]: row for row in read("index.csv")}
    result = StringIO()
    writer = csv.writer(result, lineterminator="\n")
    writer.writerow(FIELDS)
    for row in read("selection.csv"):
        pub = row["patgr_publication"]
        record = json.loads((cache / (pub + ".json")).read_text(encoding="utf-8"))
        check(record[0] == pub and signature(record) == indexed[pub]["record_sha256"], pub)
        official, number = identifier(pub)
        body = claims(record[2])
        for n in map(int, row["claims"].split()):
            check(n in body, f"Missing {pub} claim {n}")
            writer.writerow([row["study"], pub, official, record[3], n,
                             "https://patents.justia.com/patent/" + number, digest(body[n]), body[n]])
    return result.getvalue()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("hits", type=Path, help="output of screen.py --keep")
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    output = collect(args.hits)
    dest = HERE / "selected.csv"
    if args.write:
        dest.write_text(output, encoding="utf-8")
    else:
        check(output == dest.read_text(encoding="utf-8"), "Selection has changed")
    print("Verified", len(output.splitlines()) - 1, "selected claims")
