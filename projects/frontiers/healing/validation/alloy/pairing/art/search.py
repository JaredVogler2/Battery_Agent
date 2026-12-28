"""Single-process follow-up to the repository's pinned international triage.

Source is patgr-data, IFI CLAIMS Patent Services and Google via CC BY 4.0,
as documented in research/patents/international. Outputs are new digests
and counts. Full matched rows can be saved to a private cache for review.
"""
import argparse
import csv
import hashlib
import io
import json
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[6]/'research/patents/international'))
from catalog import records
from screen import checked, signature


def pattern(x):
    return re.compile(x).search


PRE = pattern(r'pre[\s-]?(?:lithi|doping|doped|dope |charg|load|insert)|'
              r'lithium (?:supplement|compens|reservoir|enrich|doping)|'
              r'(?:supplemental|excess|additional|sacrificial) lithium|auxiliary electrode')
SI = pattern(r'silicon|silicide|\bsi\b|sio[x0-9]|lixsi|li[0-9]+si')
BAL = pattern(r'first (?:charge|chargi|cycle|discharge)|initial (?:irreversible|charg|discharg|coulomb|efficien)|'
              r'irreversible capacity|charge/discharge efficiency|positive electrode capacity|'
              r'cathode capacity|specific capacity|areal capacity|capacity ratio|state of charge|'
              r'\bsoc\b|charge capacity|discharge capacity|utilization|n/p|positive electrode loading|capacity of the')
STEP = pattern(r'formation (?:charge|step|cycle|process)|activation (?:step|process)|after (?:the )?pre|'
               r'after (?:an? )?initial|additional charging|charging step|charging (?:the |a |an )?(?:battery|cell|electrode assembly)|'
               r'second (?:charging|charge|lithiation)|target (?:capacity|voltage|state)|constant current|coulomb count')
BLEND = pattern(r'(?:weight|mass|mixing|blending) ratio|mixture|mixing|blend|proportion')
TEST = pattern(r'(?:lithium|li) (?:content|concentration|amount|ratio)|'
               r'(?:content|concentration|amount|fraction|ratio) of (?:lithium|li )|'
               r'titrat|spectrom|chemical analysis|inductively|analyz|\bicp[\s-]|assay|'
               r'measur\w* (?:the )?(?:amount|concentration|content)|degree of (?:lithiation|pre)')
ADJUST = pattern(r'adjust|determin|according to (?:an? |the )?(?:amount|measured|ratio|value)|based on (?:an? |the )?(?:amount|measured|ratio|value)')


def tags(row):
    pub, title, claims, *_ = row
    if not pub.startswith('US-') or not claims:
        return ''
    s = ((title or '')+' '+claims).lower()
    if 'lithi' not in s and 'silicid' not in s:
        return ''
    if not ('negative electrode' in s or 'anode' in s or 'battery' in s or 'secondary cell' in s):
        return ''
    pre, si = PRE(s), SI(s)
    t = []
    if pre:
        if BAL(s):
            t.append('balance')
        if STEP(s):
            t.append('steps')
        if si:
            t.append('silicon')
    if si and TEST(s) and BLEND(s) and (pre or ADJUST(s) or 'silicide' in s):
        t.append('assay')
    return '+'.join(t)


def run(cache, keep=None):
    out = io.StringIO()
    writer = csv.writer(out,lineterminator='\n')
    writer.writerow('shard us_claims hits balance steps silicon assay digest'.split())
    if keep:
        keep.mkdir(exist_ok=True,parents=True)
    for k in range(13):
        checked(cache,k)
        digest = hashlib.sha256()
        ns=[0]*6
        for row in records(cache,k):
            if not row[0].startswith('US-') or not row[2]:
                continue
            ns[0]+=1
            hits=tags(row)
            if hits:
                ns[1]+=1
                for j, name in enumerate(('balance','steps','silicon','assay')):
                    ns[2+j]+=name in hits
                digest.update(bytes.fromhex(signature(row))+hits.encode()+b'\n')
                if keep and re.fullmatch('US-[A-Za-z0-9-]+',row[0]):
                    (keep/(row[0]+'.json')).write_text(json.dumps(row,ensure_ascii=False))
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
