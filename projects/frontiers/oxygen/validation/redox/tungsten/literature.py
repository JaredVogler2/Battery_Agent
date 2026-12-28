"""Select public claim text and titles near a W-treated layered cathode."""
import argparse
import csv
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[1]/'reconfigure'/'art'))
from landscape import scan


def tags(title, claims=''):
    t=(title or '').lower().replace('-',' ')
    s=t+' '+(claims or '').lower().replace('-',' ')
    if not ('lithium' in s or 'positive electrode' in s or 'cathod' in s
            or 'battery' in s or 'secondary cell' in s):
        return []
    test=[]
    cathode=any(k in s for k in ('cathod','positive electrode','manganese','layered oxide'))
    if any(k in t for k in ('tungst','wolfram','li2wo4')) and cathode:
        test.append('title')
    if not cathode:
        return test
    if ('vacanc' in s or 'vacant lithium' in s) and ('manganese' in s or 'mn' in s):
        if (
                'lithium vacanc' in s or 'li vacanc' in s or 'cation vacanc' in s
                or 'vacant lithium' in s or 'lithium ion vacanc' in s
                or ('lithium' in s and ('layered' in s or 'spinel' in s))):
            test.append('vacancy')
    if not ('tungst' in s or 'wolfram' in s or 'wo3' in s or 'wo4' in s or
            ' w ' in s or ' w,' in s or ' w.' in s or ',w,' in s):
        return test
    water=any(k in s for k in ('wash','rins','treated with water','water treatment'))
    bulk='lithium rich' in s or 'li rich' in s or 'excess lithium' in s or 'overlithiat' in s
    mangan='manganese' in s or 'mn' in s
    named=any(k in s for k in ('tungst','wolfram','wo3','wo4'))
    if water and mangan and named:
        test.append('wash')
    if named and ('lithium tungstate' in s or 'li2wo4' in s or 'ammonium tungstate' in s
                  or 'paratungstate' in s or 'metatungstate' in s):
        test.append('salt')
    if mangan and bulk and (named or 'spinel' in s or 'vacanc' in s):
        test.append('rich')
    if mangan and 'spinel' in s and named and ('layered' in s or 'layer structure' in s):
        test.append('spinel')
    return test


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('cache',type=Path)
    p.add_argument('--keep',type=Path)
    p.add_argument('--write',action='store_true')
    a=p.parse_args()
    dest=HERE/'matches.csv'
    records=[['shard','publication','published','priority','claims','tests','sha256','title']]
    records.extend(scan(a.cache,a.keep,tags))
    if a.write:
        with dest.open('w',newline='') as f:
            csv.writer(f,lineterminator='\n').writerows(records)
    with dest.open() as f:
        if list(csv.reader(f))!=records:
            raise ValueError('tungsten screen changed')
    print('matches',len(records)-1)
