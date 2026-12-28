"""Optional title and claims review, using the repository's pinned technical cache.

Example: python3 -B claims.py /path/to/records > screen.csv
No full text is copied into the report. Metadata via IFI/Google and patgr, CC BY 4.0.
"""
from pathlib import Path
import csv
from collections import Counter
import re
import sys
HERE = Path(__file__).resolve().parent
AUDIT = HERE.parents[4]/"research"/"patents"/"international"


def pattern(s):
    return re.compile(s).search


# All terms are document-level filters. Different claims can supply different terms.
design = pattern(r"design of experiment|experimental design|next experiment|number of experiments|test strateg|next test|test schedul|testing schedul|subsequent test|test planning|adaptive test|select.{0,16}test parameter|test parameter.{0,16}select|active learning|bayesian optimi")
repeat = pattern(r"plurality of (?:battery|batteries|cells|samples)|second (?:battery|cell|sample)|number of (?:battery|batteries|tests|cells)|test cells|sample cells|test batteries|sample batteries|iteration|iterativ|experiments|further test|second test")
opt = pattern(r"uncertaint|information gain|minimax|min[ -]max|error bound|bounded error|worst[ -]case|lipschitz|set membership|set-membership|bisection|binary search|confidence interval")
clock = pattern(r"timestamp|time stamp|duration|start time|end time|discharge time|rest time|termination time|elapsed time|cut.?off time")
rest = pattern(r"rest period|resting|rest time|relaxation|recover|rebound|rest duration|intermittent discharge")
cut = pattern(r"cut[ -]?off|end of discharge|end[ -]of[ -]discharge|discharge end|termination voltage|discharge termination|terminat.{0,20}discharg")
measure = pattern(r"capacity|charge amount|amount of charge|electric quantity|amount of electricity|ampere.hour|coulomb")
cell = pattern(r"batter|electrochemical cell|storage cell")


def rules(title, claims):
    s = ((title or "") + " " + (claims or "")).lower()
    if "discharg" not in s and "capacity" not in s and "test" not in s:
        return ()
    if not cell(s):
        return ()
    names = []
    if design(s) and repeat(s):
        names.append("plan")
    if opt(s) and "discharg" in s and measure(s) and (cut(s) or rest(s)) and clock(s):
        names.append("bound")
    if "discharg" in s and "test" in s and measure(s) and cut(s) and rest(s) and clock(s):
        names.append("trial")
    return names


def run(cache, retain=None):
    sys.path.insert(0, str(AUDIT))
    from screen import checked, signature
    from catalog import records
    with (AUDIT/"counts.csv").open() as f:
        expected = {(int(r['shard']),r['country']):int(r['triaged_with_claims'])
                    for r in csv.DictReader(f)}
    w = csv.writer(sys.stdout, lineterminator="\n")
    w.writerow(("shard","identifier","screen","date","sha256","title"))
    for n in range(13):
        checked(cache,n)
        counts = Counter()
        for row in records(cache,n):
            k,t,c,date,*_ = row
            if not c or not k.startswith("US-"):
                continue
            counts["claims"] += 1
            tags = rules(t,c)
            if tags:
                counts.update(tags)
                if retain:
                    retain(row)
                w.writerow((n,k,"|".join(tags),date,signature(row)," ".join((t or "").split())))
        if counts["claims"] != expected.get((n,"US"),0):
            raise ValueError(f"Corpus drift in shard {n}")
        print(n,dict(counts),file=sys.stderr,flush=True)


if __name__ == "__main__":
    run(Path(sys.argv[1]))
