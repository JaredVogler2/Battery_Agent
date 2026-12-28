"""Optional narrow screen over the parent's 13 verified and prefiltered shards.

Do not infer comprehensive coverage. EP and WO are title-only and the
archive omits or truncates claim text for some publications. The optional
external work directory stores fetched candidate text for manual review.
"""
from collections import Counter
import csv
import io
import json
from pathlib import Path
import re
import sys

HERE=Path(__file__).resolve().parent
PATENTS=next(p for p in HERE.parents if (p/"research/patents/international").exists())/"research/patents/international"


def review(title,claims):
    words=(title+" "+claims).lower().replace("-"," ")
    if not ("batter" in words or "cell voltage" in words or "electric accumulator" in words):
        return []
    x=" ".join(words.split())
    title=title.lower().replace("-"," ")
    tags=[]
    if ("time" in title or "life" in title or "duration" in title) and re.search(r"remaining (?:run ?|operat\w+ |discharge |standby |battery |usable |use |working |service )?time|discharge (?:duration|time)|run ?time (?:estimat|predict)|time to (?:empty|discharge|cut ?off)|battery (?:run ?time|service life)",title):
        tags.append("title_time")
    if "voltage" not in x:
        return tags
    if ("time" in x or "duration" in x) and ("remain" in x or "run" in x or "time to" in x or "time until" in x or "discharge time" in x or "discharge duration" in x or "operating time" in x) and re.search(r"remaining (?:run ?|operat\w+ |discharge |standby |battery |usable |use |working |service )?time|run ?time (?:estimat|predict)|time (?:remaining|to (?:empty|discharge|cut ?off|exhaustion|depletion|end of discharge))|(?:estimat\w*|predict\w*|calculat\w*|remaining) (?:the |a )?(?:battery |remaining )?(?:discharge (?:duration|time)|run ?time|time until|operating time)",x):
        tags.append("time")
        if re.search(r"(?:refere\w+|stored|previous|historical|candidate|compar\w+|match\w+|select\w+|closest|plurality of|lookup|library).{0,60}(?:profile|curve|pattern|table|characteristic|trace|trajectory|histor\w+|voltage)|discharg\w+.{0,10}(?:pattern|curve|profile|characteristic)",x):
            tags.append("reference")
        if re.search(r"uncertain|confidence|error (?:bound|margin|range|limit)|worst case|lower bound|upper bound|range of (?:possible|time)|not (?:predic|estimat|display)|refrain|(?:outside|in) .{0,15}range",x):
            tags.append("guard")
        if re.search(r"warn|alert|alarm|prior to|advance notice",x):
            tags.append("warning")
    if ("interval" in x or "period" in x or "frequency" in x or "timing" in x or "rate" in x or "next" in x) and ("sampling " in x or "sample " in x or "measurement " in x or "monitoring " in x or "detection " in x or "next " in x) and re.search(r"(?:next|interval|intermittent|frequency|timing|cadence|periodic|rate).{0,22}(?:sampl\w+|measur\w+|monitor\w+|acquisition|voltage)|(?:sampl\w+|measur\w+|monitor\w+|acquisition|detection) (?:time |cycle )?(?:period|interval|frequenc|timing|rate)",x):
        if re.search(r"(?:chang\w*|adjust\w*|set\w*|select\w*|determin\w*|increas\w*|decreas\w*|short\w*|differ\w*|vari\w*|adapt\w*|modif\w*|next).{0,60}(?:sampl\w+|measur\w+|monitor\w+|acquisition|detection) (?:time |cycle )?(?:period|interval|frequenc|timing|rate)|next (?:voltage |battery )?(?:sample|measurement|monitor|detection)|(?:sampling|measurement|detection|monitoring) (?:interval|frequency|rate|period).{0,50}(?:adjust|adapt|according to|chang|decreas|shorten|increase|based on|variable|depending)",x):
            tags.append("timing")
    if ("state of charge" in x or "remaining capacity" in x or "discharge time" in x) and re.search(r"interval observer|set membership|worst case|uncertainty (?:value|range|interval|bound)|error bound|guaranteed.{0,12}time|allowable error|maximum estimation error",x):
        tags.append("bounded")
    return tags


def scan(cache,out):
    if out.resolve().is_relative_to(HERE.resolve()):
        raise ValueError("Keep the hits outside this study")
    out.mkdir(parents=True,exist_ok=True)
    sys.path.insert(0,str(PATENTS))
    from screen import checked,signature
    from technical import useful
    import zstandard as zs
    def records(shard):
        with io.BufferedReader(zs.open(cache/f"{shard:02d}.jsonl.zst","rb")) as f:
            for raw in f:
                low=raw.lower()
                if b"batter" not in low and b"cell voltage" not in low and b"electric accumulator" not in low:
                    continue
                if b"voltage" not in low:
                    title=low.split(b'","',2)[1]
                    if not any(t in title for t in (b"time",b"duration",b"life")):
                        continue
                elif not (b"time" in low or b"duration" in low or b"interval" in low or b"sampling " in low or b"measurement " in low or b"monitoring " in low or b"bound" in low or b"worst" in low or b"error" in low or b"uncertainty" in low):
                    continue
                if useful(low):
                    yield json.loads(raw)
    with (out/"hits.csv").open("w") as stream:
        writer=csv.writer(stream,lineterminator="\n")
        writer.writerow(["shard","id","date","tags","digest","title"])
        for shard in range(13):
            checked(cache,shard)
            counts=Counter()
            for row in records(shard):
                pub,title,claims,*dates=row
                counts["rows"]+=1
                if claims:
                    counts["claims"]+=1
                tags=review(title or "",claims or "")
                if not tags:
                    continue
                counts["matched"]+=1
                counts.update(tags)
                if not re.fullmatch("[A-Za-z0-9-]+",pub):
                    raise ValueError(pub)
                writer.writerow([shard,pub,dates[0],"|".join(tags),signature(row),
                                 " ".join((title or "").split())])
                (out/(pub+".json")).write_text(json.dumps(row))
            stream.flush()
            print(shard,dict(counts),flush=True)


if __name__=="__main__":
    scan(Path(sys.argv[1]),Path(sys.argv[2]))
