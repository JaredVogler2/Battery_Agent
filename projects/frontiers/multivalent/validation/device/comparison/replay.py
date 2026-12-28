"""Read already-downloaded sources only. Full optional replay of aggregate evidence."""
import argparse
import csv
import json
from hashlib import file_digest
from pathlib import Path

HERE = Path(__file__).resolve().parent


def sources(folders):
    found = {}
    with (HERE/'sources.csv').open() as f:
        for r in csv.DictReader(f):
            p = next((d/n for d in folders for n in (r['cache'],r['url'].split('/')[-1])
                      if (d/n).is_file()),None)
            if p is None:
                if r['id'].startswith('P'):
                    continue
                raise FileNotFoundError(r['cache'])
            with p.open('rb') as raw:
                if file_digest(raw,'sha256').hexdigest()!=r['sha256']:
                    raise ValueError('Hash mismatch '+str(p))
            found[r['id']] = p
    return found


def zhao(files):
    from openpyxl import load_workbook
    from zhao import matched, substrate
    from sulfur import zhao_cycles
    wb = load_workbook(files['Mg6'],read_only=True,data_only=True)
    data = matched(wb['Fig. 33'],files['Mg1'])
    data["sulfur"]=zhao_cycles(files["Mg1"])
    data['substrate'] = substrate(wb['Fig. S10a'])
    wb.close()
    return data


def yang(files):
    from openpyxl import load_workbook
    from yang import pouch,three,artwork
    from sulfur import yang_cycles,solvents,vector_screen
    wb = load_workbook(files['S3'],read_only=True,data_only=True)
    courses,curves,numbers = pouch(wb['Fig.6'])
    coins=yang_cycles(wb["Fig.6"])
    salts=solvents(wb['Supplementary Figure 3'])
    electrode,flags = three(wb['Supplementary Figure 13'])
    wb.close()
    cross = [v for scale in (6,9) for v in artwork(files['S2'], curves, scale)]
    return dict(courses=courses,table=numbers,half=electrode,issues=flags,art=cross,coins=coins,solvents=salts,
                vector=vector_screen(files['S1']))


def rounded(data):
    if isinstance(data,dict):
        return {k:rounded(x) for k,x in data.items()}
    if isinstance(data,list):
        return [rounded(x) for x in data]
    return round(data,8) if isinstance(data,float) else data


def verify(folders, write=False):
    files = sources(folders)
    for name,read in [('yang',yang),('zhao',zhao)]:
        data = json.dumps(rounded(read(files)),indent=2,allow_nan=False)+'\n'
        path = HERE / (name+'.json')
        if write:
            path.write_text(data)
        elif data!=path.read_text():
            raise ValueError(name+' evidence mismatch')


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('folders',type=Path,nargs='+')
    p.add_argument('--write',action='store_true')
    args=p.parse_args()
    verify(args.folders,args.write)
