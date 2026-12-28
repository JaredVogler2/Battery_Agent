"""Targeted normalized US first-claim screen. All expressions refer to the same text."""
import re
import csv
from pathlib import Path
from hashlib import file_digest,sha256
import argparse
import io

HERE=Path(__file__).resolve().parent
SOURCES=HERE.parents[5]/'research/patents/sources.csv'
PATTERNS={
    'graded':r'(thick|thin|width|sectional area|conductiv).{0,80}(increas|decreas|gradual|gradient|varies|varying|variable|higher|lower|larger|smaller|closer|nearer|toward|farther)|taper(ed|ing)|gradient.{0,80}(thick|conductiv|width)',
    'BP':r'black phosphor',
    'thin':r'(sputter|metalli[sz]|electrochemical deposition|vapor deposit|vapour deposit).{0,100}(current collector|metal|copper)|(metal|copper|current collector).{0,100}(sputter|metalli[sz]|electrochemical deposition|vapor deposit|vapour deposit)',
}


def hits(folder):
    import duckdb
    con=duckdb.connect()
    con.execute("set threads=1; set memory_limit='350MB'")
    with SOURCES.open() as f:
        for row in csv.DictReader(f):
            year=row['grant_file']
            p=folder/f'claims_{year}.parquet'
            with p.open('rb') as raw:
                if file_digest(raw,'sha256').hexdigest()!=row['sha256']:
                    raise ValueError('source mismatch')
            data=con.execute("""select patent_id,claim_text from read_parquet(?)
                    where regexp_matches(lower(claim_text),'(current.collector|current.collecting|collector.grid|electrode.grid|battery.grid|grid.segment|grid.wire)')
                    and regexp_matches(lower(claim_text),'(batter|electrochem|anode|cathode|rechargeable|storag|solar|positive electrode)')
                    order by patent_id,claim_text""",[str(p)]).fetchall()
            for grant,text in data:
                for k,expr in PATTERNS.items():
                    if re.search(expr,text.lower()):
                        yield dict(grant=grant,year=year,gate=k,sha256=sha256(text.encode()).hexdigest()),text


def render(folder):
    rows=[r for r,_ in hits(folder)]
    f=io.StringIO()
    w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
    w.writeheader()
    w.writerows(rows)
    return f.getvalue()


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('folder',type=Path)
    p.add_argument('--write',action='store_true')
    args=p.parse_args()
    text=render(args.folder)
    out=HERE/'claims.csv'
    if args.write:
        out.write_text(text)
    elif text!=out.read_text():
        raise ValueError('claims changed')
