"""Score verified patgr caches. Write compact metadata only, no patent claim text."""
import argparse
from collections import Counter
import csv
from hashlib import sha256
import json
from pathlib import Path
import sys
from catalog import FILES, WORDS, check, records
from motifs import rules


HERE = Path(__file__).resolve().parent
FIELDS = ("shard", "patgr_publication", "publication", "granted", "filed", "priority",
          "matches", "record_sha256", "title")
COUNTS = ("shard", "country", "rows", "gate", "triaged", "triaged_with_claims",
          "hits", "triage_sha256")


def signature(row):
    return sha256(json.dumps(row, ensure_ascii=False, separators=(",", ":")).encode()).hexdigest()


def checked(cache, k):
    meta = json.loads((cache / f"{k:02d}.json").read_text())
    source = f"patgr-20261219T040542Z-{k:03d}.shard"
    check(meta["sha256"] == FILES[source][1], "incorrect source")
    check(meta["gate"] == sha256(b"\n".join(WORDS)).hexdigest(), "incorrect gate")
    data = cache / f"{k:02d}.jsonl.zst"
    check(sha256(data.read_bytes()).hexdigest() == meta["cache_sha256"], "cache changed")
    return meta["counts"]


def writer(stream, heading):
    w = csv.writer(stream, lineterminator="\n")
    w.writerow(heading)
    return w


def run(cache, k, out, keep=False):
    out.mkdir(exist_ok=True, parents=True)
    raw = checked(cache, k)
    book = {country: [0, 0, 0, sha256()] for country in raw if len(country) == 2}
    matches = Counter()
    with (out / f"index{k:02d}.csv").open("w", newline="") as f:
        w = writer(f, FIELDS)
        for row in records(cache, k):
            pub, title, claims, *dates = row
            bucket = book[pub[:2]]
            digest = signature(row)
            bucket[0] += 1
            bucket[1] += bool(claims)
            bucket[3].update(bytes.fromhex(digest))
            hits = sorted(rules(title, claims))
            if hits:
                bucket[2] += 1
                matches.update(hits)
                w.writerow((k, pub, *dates, "|".join(hits), digest, " ".join((title or "").split())))
                if keep:
                    check(all(c.isalnum() or c == "-" for c in pub), "unsafe document identifier")
                    (out / (pub + ".json")).write_text(json.dumps(row, ensure_ascii=False))
    with (out / f"counts{k:02d}.csv").open("w", newline="") as f:
        w = writer(f, COUNTS)
        for c, (n, a, m, h) in sorted(book.items()):
            w.writerow((k, c, raw[c], raw.get(c + "_gate", 0), n, a, m, h.hexdigest()))
    print(k, {c: r[:3] for c, r in book.items()}, dict(matches), flush=True)


def combine(src, dest):
    dest.mkdir(exist_ok=True, parents=True)
    for prefix, heading in (("index", FIELDS), ("counts", COUNTS)):
        with (dest / (prefix + ".csv")).open("w", newline="") as f:
            w = writer(f, heading)
            for k in range(13):
                with (src / f"{prefix}{k:02d}.csv").open() as g:
                    data = csv.reader(g)
                    check(tuple(next(data)) == heading, "header")
                    w.writerows(data)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cache", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("shards", nargs="*", type=int)
    parser.add_argument("--collect", type=Path)
    parser.add_argument("--keep", action="store_true", help="include full matched documents in external cache")
    args = parser.parse_args()
    if args.collect:
        combine(args.output, args.collect)
        sys.exit()
    for k in args.shards or range(13):
        run(args.cache, k, args.output, args.keep)
