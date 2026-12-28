"""Verify (default) or regenerate the public source-curve comparisons."""
from pathlib import Path
from io import StringIO
import argparse
import csv
from bench import HERE, analyze, first_count, GAUSS3, pieces, solve
from balance import BOX, integrate
import source


def compare(trace, amps, result):
    """Pass nominal steady points and quadrature times through both meters."""
    branch, terminals = [], []
    for n, dq, a, b in pieces(trace, result["first"], extra=BOX.crossings()):
        if not n:
            continue
        for x, weight in GAUSS3:
            v = (a+b+x*(b-a))/2
            j = solve(v, amps, n)
            dt = weight*dq*3600/amps
            branch.append((dt, v, j, amps-j, 5*n))
            terminals.append((dt, v, j, amps, v+5*n))
    for peer in (95, 98):
        diff = result[f"vs{peer}_Wh"]
        row = dict(cycle=result["cycle"], A=amps, peer_pct=peer, delta_Wh=diff)
        for name, data in (("branch", branch), ("terminal", terminals)):
            lo, hi = integrate(data, peer/100, result["overhead_Wh"], name == "branch")
            row[name+"_lo_Wh"], row[name+"_hi_Wh"] = lo, hi
        row["width_ratio"] = ((row["terminal_hi_Wh"]-row["terminal_lo_Wh"]) /
                              (row["branch_hi_Wh"]-row["branch_lo_Wh"]))
        yield row


def scenarios(cache, balance):
    for study, cycle, arm, _, _, discharge, _ in source.profiles(cache):
        if study == "Song40" and arm == "4320":
            currents = (11.7, 13.497)
        elif study == "Zheng14":
            currents = (.7,)
        else:
            continue
        profile = [(q, 16*v) for q, v in discharge]
        for current in currents:
            for first in (first_count(current), 4):
                result = dict(study=study, cycle=cycle, arm=arm, source_A=current,
                              **analyze(profile, current, first))
                if first < 4 and study == "Song40":
                    balance.extend(compare(profile, current, result))
                yield result


def table(rows):
    text = StringIO()
    writer = csv.DictWriter(text, fieldnames=list(rows[0]), lineterminator="\n")
    writer.writeheader()
    for row in rows:
        writer.writerow({k: f"{v:.6f}" if isinstance(v, float) else v
                         for k, v in row.items()})
    return text.getvalue()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cache", type=Path)
    parser.add_argument("--fetch", action="store_true")
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    source.sources(args.cache, args.fetch)
    balance = []
    cases = list(scenarios(args.cache, balance))
    for name, rows in (("results.csv", cases), ("balance.csv", balance)):
        content = table(rows)
        path = HERE / name
        if args.write:
            path.write_text(content)
        elif path.read_text() != content:
            raise ValueError(f"source replay does not match {name}")
    print("Verified two source archives, 20 cases and 16 paired meter comparisons.")
