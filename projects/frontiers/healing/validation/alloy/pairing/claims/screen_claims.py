"""Filter the repository's pinned US claim corpus for F17 cathodes and sizing."""
import argparse
import csv
import hashlib
import io
import json
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[6]/'research/patents/international'))
from catalog import records
from screen import checked,signature

def pat(s):
    return re.compile(s).search

O2 = pat(r'\bo[ -]?2\b|\bp[ -]?2\b')
O3 = pat(r'\bo[ -]?3\b')
STRUCT = pat(r'phase|structure|space group|layered|crystal')
SOLID = pat(r'sulfide|sulphide|sulfidic|solid[ -](?:state|electrolyte)')
HIGH = pat(r'4\.[56789]\d?\s*v|(?:high|upper.limit|cut.off|upper|maximum|end.of.charge) (?:potential|voltage)')
POS = pat(r'positive electrode|cathode')
NEG = pat(r'negative electrode|anode')
PROFILE = pat(r'curve|profile|d[qv]\s*/\s*d[qv]|open.circuit (?:potential|voltage)|open electrode|half.cell')
BLEND = pat(r'blen[dt]|mixture|mixing|composite|first (?:positive electrode|cathode) active|two (?:positive|cathode)')
DESIGN = pat(r'(?:mass|weight|capacity|mixture|blending|mixing|load|content|composition|material|amount|mix) ratio|design|sizing|loading|proportion|mass fraction')
ENERGY = pat(r'energy density|specific energy|energy capacity|discharge energy|amount of energy|integrat(?:ing|ion|ed|e) |integral |average discharge (?:voltage|potential)')
CATH = pat(r'manganese|layered oxide|nickel|aluminum|\bmn\b|\bal\b|\bni\b')


def tags(row):
    pub,title,claims,*dates=row
    if not pub.startswith('US-') or not claims:
        return ''
    s=((title or '')+' '+claims).lower()
    if 'lithi' not in s and 'battery' not in s and 'electrode' not in s:
        return ''
    if not POS(s):
        return ''
    t=[]
    if O2(s) and STRUCT(s):
        if O3(s):
            t.append('structures')
        if SOLID(s) and CATH(s):
            t.append('solid')
    if HIGH(s) and SOLID(s) and CATH(s):
        t.append('high')
    if PROFILE(s) and NEG(s):
        if DESIGN(s) and BLEND(s):
            t.append('blend')
        if DESIGN(s) and ENERGY(s):
            t.append('energy')
    return '+'.join(t)


def run(cache, keep=None):
    out=io.StringIO()
    writer=csv.writer(out,lineterminator='\n')
    writer.writerow('shard us_claims hits structures solid high blend energy digest'.split())
    if keep:
        keep.mkdir(exist_ok=True,parents=True)
    for k in range(13):
        checked(cache,k)
        digest=hashlib.sha256()
        ns=[0]*7
        for row in records(cache,k):
            if not row[0].startswith('US-') or not row[2]:
                continue
            ns[0]+=1
            t=tags(row)
            if t:
                ns[1]+=1
                for j,name in enumerate(('structures','solid','high','blend','energy')):
                    ns[2+j]+=name in t
                digest.update(bytes.fromhex(signature(row))+t.encode()+b'\n')
                if keep and re.fullmatch('US-[A-Za-z0-9-]+',row[0]):
                    (keep/(row[0]+'.json')).write_text(json.dumps([t,*row],ensure_ascii=False))
        writer.writerow([k,*ns,digest.hexdigest()])
        print(k,*ns,flush=True)
    return out.getvalue()


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('cache',type=Path)
    p.add_argument('--keep',type=Path)
    p.add_argument('--write',action='store_true')
    a=p.parse_args()
    data=run(a.cache,a.keep)
    target=HERE/'counts.csv'
    if a.write:
        target.write_text(data)
    elif target.read_text()!=data:
        raise ValueError('Mismatched screen')
