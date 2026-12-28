"""Revisit all 14 earlier grant examples by number, independently of keywords.

patgr v1 index format and key layout documented in src/{id,index}.rs
in elfenomenokim/patgr. Read one compressed frame per ordinary US grant.
"""
import argparse
from bisect import bisect_right
from concurrent.futures import ThreadPoolExecutor
import csv
from io import StringIO
import json
from pathlib import Path

from catalog import FILES, WORDS, check, fetch, open_index, varint
from extract import HERE, read, signature
from motifs import rules
from technical import useful


def grants(index, number):
    import zstandard as zs
    check(number.isdigit() and len(number) in (7, 8), number)
    target = (21 << 59) | (19 << 54) | int(number)
    manifest, keys, blocks, _ = index
    k = bisect_right(blocks, target, key=lambda row: row[0]) - 1
    check(k >= 0, number)
    first, offset, start, size, shard, count = blocks[k]
    block = zs.ZstdDecompressor().decompress(keys[start:start + size],
                                           max_output_size=count * 22)
    key = first
    entries = []
    p = 0
    for _ in range(count):
        step, p = varint(block, p)
        key += step
        entries.append(key)
    i = p
    p += 2 * count
    for key in entries:
        n, p = varint(block, p)
        kind = block[i:i + 2]
        if key == target and kind in (b"B1", b"B2"):
            name = manifest["shards"][shard]["name"]
            check(0 <= offset < offset + n <= FILES[name][0], number)
            yield kind.decode(), name, offset, offset + n
        i += 2
        offset += n
    check(p == len(block), number)


def locate(index, cache, number):
    import zstandard as zs
    [(kind, name, start, stop)] = list(grants(index, number))
    dest = cache / (number + ".frame")
    packed = dest.read_bytes() if dest.is_file() else fetch(name, start, stop)
    check(len(packed) == stop - start, number)
    decoder = zs.ZstdDecompressor(dict_data=index[-1])
    raw = decoder.decompress(packed, max_output_size=2**28)
    row = json.loads(raw)
    pub = "US-" + number + "-" + kind
    check(row[0] == pub, pub)
    if not dest.exists():
        dest.write_bytes(packed)
    low = raw.lower()
    if not any(w in low for w in WORDS):
        stage = "outside_gate"
    elif not useful(low):
        stage = "outside_technical"
    elif not list(rules(row[1], row[2])):
        stage = "outside_motifs"
    else:
        stage = "matched"
    return pub, stage, row[3], signature(row), " ".join(row[1].split())


def previous():
    return sorted(r["patent_id"] for name in ("../selected.csv", "../supplement.csv")
                  for r in read(name))


def generate(cache):
    index = open_index(cache)
    hits = {r["patgr_publication"]: r["record_sha256"] for r in read("index.csv")}
    output = StringIO()
    w = csv.writer(output, lineterminator="\n")
    w.writerow(("patgr_publication", "stage", "publication", "record_sha256", "title"))
    with ThreadPoolExecutor(max_workers=2) as pool:
        tasks = [pool.submit(locate, index, cache, n) for n in previous()]
        for task in tasks:
            row = task.result()
            pub, stage, date, digest, title = row
            check((pub in hits) == (stage == "matched"), pub)
            check(hits.get(pub, digest) == digest, pub)
            w.writerow(row)
            print(pub, stage)
    return output.getvalue()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cache", type=Path)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    dest = HERE / "controls.csv"
    result = generate(args.cache)
    if args.write:
        dest.write_text(result, encoding="utf-8")
    else:
        check(result == dest.read_text(encoding="utf-8"), "Control replay differs")
