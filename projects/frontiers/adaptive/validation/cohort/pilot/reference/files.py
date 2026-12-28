"""Utility for deterministic public numerical summaries in the F20 reference audit."""
from pathlib import Path
import csv
import hashlib
import io

HERE=Path(__file__).resolve().parent


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def save(name,rows,write=False):
    out=io.StringIO()
    rows=list(rows)
    writer=csv.DictWriter(out,fieldnames=list(rows[0]),lineterminator="\n")
    writer.writeheader()
    for row in rows:
        writer.writerow({k:(format(x,".9f") if type(x)==float else x) for k,x in row.items()})
    path=HERE/(name+".csv")
    if write:
        path.write_text(out.getvalue())
    elif path.read_text()!=out.getvalue():
        raise ValueError("Table differs "+name)


def read(name):
    with (HERE/(name+".csv")).open() as f:
        return list(csv.DictReader(f))
