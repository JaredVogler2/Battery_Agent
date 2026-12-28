"""Targeted claim-language screen. See references.md for scope and provenance."""
from pathlib import Path
import argparse
import csv
import sys
import re

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[4]/"research"/"patents"/"international"


def tags(title,claims):
    s=((title or "")+" "+(claims or "")).lower()
    if "batter" not in s and "electrochemical cell" not in s:
        return []
    if "capac" not in s and "discharg" not in s:
        return []
    def has(pattern):
        return re.search(pattern,s)
    found=[]
    test=has(r"test|measur|assay|diagnos|experimen|predict|estimat")
    if test and has(r"censor(?:ed|ing)|survival (?:function|analysis|probability)|time.to.event"):
        found.append("censor")
    charge=has(r"capacity|amount of charge|charge amount|quantity of electricity|coulomb")
    cut=has(r"cut.?off|discharge threshold|end of discharge|discharge end|termination voltage")
    if charge and test and "discharg" in s:
        if (cut and has(r"predetermined (?:period|time)|elapsed time|interval of time|duration")
                and has(r"has not (?:yet )?(?:been )?(?:reach|finish|elaps|complet|discharg)|"
                        r"does not reach|not reach(?:ed)? (?:the |a )?(?:voltage|threshold|cut)|"
                        r"before.{0,25}(?:discharg|end|terminat)")):
            found.append("pending")
        if ("test" in s and has(r"channel|plurality of (?:cells|batteries)|second (?:cell|battery)")
                and has(r"stagger|time offset|offset in time|different start times|time.shift|"
                        r"start time.{0,50}(?:second|another)|overlapping.{0,30}time")
                and has(r"rest|relax|cut.?off|recover|test (?:result|time|schedul|signal)")):
            found.append("offset")
    return found


def scan(cache,keep=None):
    sys.path.insert(0,str(ROOT))
    from catalog import records
    from screen import checked,signature
    import json
    with (ROOT/"counts.csv").open() as f:
        expected={int(r["shard"]):int(r["triaged_with_claims"])
                  for r in csv.DictReader(f) if r["country"]=="US"}
    if keep:
        keep.mkdir(parents=True,exist_ok=True)
    for k in range(13):
        checked(cache,k)
        count=0
        for row in records(cache,k):
            pub,title,claims,*dates=row
            if not pub.startswith("US-") or not claims:
                continue
            count+=1
            found=tags(title,claims)
            if found:
                if keep:
                    if not re.fullmatch("[A-Za-z0-9-]+",pub):
                        raise ValueError("Invalid identifier")
                    (keep/(pub+".json")).write_text(json.dumps(row,ensure_ascii=False))
                yield [str(k),pub,dates[0],"|".join(found),signature(row),
                       " ".join((title or "").split())]
        if count!=expected[k]:
            raise ValueError(f"Different count on shard {k}")


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cache",type=Path)
    parser.add_argument("--keep",type=Path)
    parser.add_argument("--write",action="store_true")
    opt=parser.parse_args()
    rows=[["shard","publication","published","tags","sha256","title"]]
    rows.extend(scan(opt.cache,opt.keep))
    dest=HERE/"documents.csv"
    if opt.write:
        with dest.open("w",newline="") as f:
            csv.writer(f,lineterminator="\n").writerows(rows)
    with dest.open() as f:
        if list(csv.reader(f))!=rows:
            raise ValueError("Claim screen changed")
    print(f"{len(rows)-1} screened records")
