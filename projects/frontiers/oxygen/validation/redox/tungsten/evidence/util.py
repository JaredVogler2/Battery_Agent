"""Common file helpers. No network or external package needed."""
import csv
from hashlib import sha256
import io
from pathlib import Path

ROOT=Path(__file__).resolve().parent


def read(name):
    with (ROOT/name).open(encoding='utf-8') as f:
        return list(csv.DictReader(f))


def rows(data):
    data=list(data)
    out=io.StringIO()
    w=csv.DictWriter(out,fieldnames=list(data[0]),lineterminator='\n')
    w.writeheader()
    for r in data:
        w.writerow({k:(round(v,10) if isinstance(v,float) else v) for k,v in r.items()})
    return out.getvalue()


def check(files,write=False):
    for name,s in files.items():
        p=ROOT/name
        if write:
            p.write_text(s,encoding='utf-8')
        if p.read_text(encoding='utf-8')!=s:
            raise ValueError(name+' differs')


def digest(path):
    return sha256(Path(path).read_bytes()).hexdigest()
