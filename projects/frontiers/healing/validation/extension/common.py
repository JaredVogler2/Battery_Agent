"""Deterministic text tables, with source files kept outside this directory."""
from pathlib import Path
from io import StringIO
import csv

HERE = Path(__file__).resolve().parent


def records(name):
    with (HERE / (name + ".csv")).open(encoding="utf-8") as f:
        yield from csv.DictReader(f)


def render(rows):
    rows = iter(rows)
    out = StringIO()
    w = csv.writer(out, lineterminator="\n")
    head = next(rows)
    w.writerow(head)
    for row in rows:
        if len(row) != len(head):
            raise ValueError("row length")
        w.writerow([format(v, ".9g") if isinstance(v, float) else v for v in row])
    return out.getvalue()


def check(name, rows, write=False):
    p = HERE / (name + ".csv")
    text = render(rows)
    if write:
        p.write_text(text, encoding="utf-8")
    if text != p.read_text(encoding="utf-8"):
        raise ValueError(name + " does not replay")
    return text.count("\n") - 1
