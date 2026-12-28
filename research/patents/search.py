"""First-claim screen. DuckDB required only for the large source replay."""
from pathlib import Path
from hashlib import sha256, file_digest
from concurrent.futures import ThreadPoolExecutor
import csv
import argparse
import re
import shutil
from urllib.request import urlopen

HERE=Path(__file__).resolve().parent
REV='be0923cadfaaf175f959224a9bb9394c38f86c71'
DATASET='mhurhangee/us_patent_claim1'
BASE=f'https://huggingface.co/datasets/{DATASET}/resolve/{REV}/data/'
YEARS=range(2005,2026)
REVIEWED={'9608456','10345388','9490045','12315871','11990613','11258054',
          '11289695','10693188','11362400'}
GATE='batter(y|ies)|electrochemical cell|secondary cell|lithium.ion cell|energy storage (cell|device)|positive electrode|negative electrode'
RULES={
 'F11':r'self[ -]?discharg|internal short|leakage current|voltage relaxation|relaxation voltage|relaxation curve|polarization voltage|open circuit voltage.{0,90}(rest|time period)',
 'F12':r'self[ -]?(heal|repair)|(silicon|SiOx).{0,1500}(bind|recover|reconnect)|(bind|recover|reconnect).{0,1500}(silicon|SiOx)|electrode.{0,250}contact resistance',
 'F13':r'vanadium (pentoxide|oxide)|V2O5|magnesium (ion|battery|secondary|metal)|calcium (ion|battery|secondary|metal)|multivalent (metal|ion)',
 'F14':r'oxygen (redox|loss|release|evolution)|lithium[ -](rich|excess)|excess lithium|voltage (fade|fading|decay)|anion(ic)? redox|lithium.manganese.rich',
 'F15':r'thermally responsive|thermo[ -]?(responsive|reversible|sensitive)|phase separation|critical solution temperature|thermal (shut|switch)|shut[ -]?down temperature|recover.{0,120}temperature|temperature.{0,120}recover',
}

def download(pair):
    folder,year=pair
    p=folder/f'claims_{year}.parquet'
    if p.exists():
        return
    with urlopen(BASE+p.name,timeout=120) as r,p.with_suffix('.part').open('wb') as out:
        shutil.copyfileobj(r,out)
    p.with_suffix('.part').rename(p)
    print('Downloaded',year,flush=True)


def write(folder,name,fields,rows):
    with (folder/name).open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(fields)
        w.writerows(rows)


def screen(source,output,years):
    import duckdb
    db=duckdb.connect()
    db.execute("SET threads=2; SET memory_limit='550MB'")
    output.mkdir(parents=True,exist_ok=True)
    rules={k:re.compile(v,re.I) for k,v in RULES.items()}
    counts=[]
    hits=[]
    selected=[]
    for year in years:
        p=source/f'claims_{year}.parquet'
        with p.open('rb') as f:
            digest=file_digest(f,'sha256').hexdigest()
        total=db.execute('select count(*) from read_parquet(?)',[str(p)]).fetchone()[0]
        claims=db.execute("select patent_id,claim_text from read_parquet(?) where regexp_matches(lower(claim_text),?) order by patent_id,claim_text",[str(p),GATE]).fetchall()
        n={k:0 for k in rules}
        for number,claim in claims:
            if number in REVIEWED:
                selected.append((number,claim))
            for track,rule in rules.items():
                m=rule.search(claim)
                if m:
                    hits.append((track,year,number,sha256(claim.encode()).hexdigest()))
                    n[track]+=1
        counts.append((year,total,len(claims),*n.values(),digest))
        print(year,total,len(claims),n,flush=True)
    write(output,'selected.csv',['patent_id','normalized_claim_1'],selected)
    write(output,'sources.csv',['grant_file','rows','battery_gate',*rules,'sha256'],counts)
    write(output,'matches.csv',['track','grant_file','patent_id','claim_sha256'],hits)


if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('source',type=Path)
    ap.add_argument('output',type=Path)
    ap.add_argument('--download',action='store_true')
    args=ap.parse_args()
    if args.download:
        args.source.mkdir(exist_ok=True,parents=True)
        with ThreadPoolExecutor(3) as pool:
            list(pool.map(download,((args.source,y) for y in reversed(YEARS))))
    screen(args.source,args.output,YEARS)
