"""Optional. Technical scan of the F17 patgr cache, IFI CLAIMS / Google CC BY 4.0."""
from argparse import ArgumentParser
import csv
from hashlib import sha256
import io
import json
from pathlib import Path
import sys


def tags(row):
    v = row.lower()
    if b"electrolyte" in v:
        if b"solid electrolyte" in v and (
            any(w in v for w in (b"co-roll", b"co roll", b"coroll"))
            or all(w in v for w in (b"rolling", b"dry", b"film", b"layer"))):
            yield "joint"
        if (any(w in v for w in (b"ureidopyrimidin", b"uredopyrimidin", b"upyma"))
            or (b"gel polymer" in v and b"hydrogen bond" in v)):
            yield "gel"
        if b"stack pressure" in v and any(w in v for w in (b"bellows", b"gas", b"end plate")):
            yield "pressure"


def hits(cache):
    import zstandard as zs
    common = Path(__file__).resolve().parents[7]/"research"/"patents"/"international"
    sys.path.insert(0,str(common))
    from technical import useful
    for i in range(13):
        p = cache/f"{i:02d}.jsonl.zst"
        meta = json.loads((cache/f"{i:02d}.json").read_text())
        if sha256(p.read_bytes()).hexdigest() != meta["cache_sha256"]:
            raise ValueError("Cache file changed")
        with io.BufferedReader(zs.open(p,"rb")) as stream:
            for raw in stream:
                for tag in tags(raw):
                    if useful(raw.lower()):
                        doc, title, text, *_ = json.loads(raw)
                        yield tag, doc, sha256((text or "").encode()).hexdigest(), title


if __name__=="__main__":
    ap = ArgumentParser(description=__doc__)
    ap.add_argument("directory", type=Path)
    args = ap.parse_args()
    writer = csv.writer(sys.stdout,lineterminator="\n")
    writer.writerow(("tag","patgr_publication","indexed_claims_sha256","title"))
    writer.writerows(sorted(hits(args.directory)))
