"""Compare stored fields with independent phases. Ordinal hypotheses are post hoc."""
from collections import Counter, defaultdict
import json
import math
from statistics import fmean
import sys

from station import HERE,table
from extract import read

KEYS=['n','h','Ah','V0','V1','total_Ah','total_h']


def load(n):
    cats={'mode','record','plan','cell'}
    return [{k:x if k in cats else float(x) for k,x in r.items()} for r in table(HERE,n)]


def link():
    s=load('repeats_source')
    t=load('repeats_mat')
    assert len(s)==355 and len(t)==354
    out=[]
    for d in t:
        hits=[(v,k) for v in s for k in (1,2) if d['cell'] in v['record']
              and d['mode']==v['mode'] and abs(v[f'd{k}_Ah']+d['MaxAhStep'])<1e-9]
        assert len(hits)==1
        v,k=hits[0]
        assert abs(v[f'd{k}_t0']-d['tFirstLine'])<1e-9
        assert abs(v[f'd{k}_h']-d['tStep'])<1e-9
        assert abs(v[f'c{k}_Ah']-d['MaxAhStepBefore'])<1e-9
        assert abs(v[f'c{k+1}_Ah']-d['MaxAhStepNext'])<1e-9
        assert abs(d['EffAh']+d['MaxAhStep']/d['MaxAhStepNext'])<1e-9
        for b in ('arrival','c1','d1','c2','d2','c3'):
            for unit in ('Ah','h'):
                v[f'{b}_total_{unit}']=v[f'{b}_{unit}']+v[f'{b}_hold_{unit}']
        ce=[v[f'd{i}_total_Ah']/v[f'c{i}_total_Ah'] for i in [1,2]]
        matches=lambda x,y:abs(x-y)<1e-9
        if not math.isnan(d['EffAhNewFirst']):
            assert matches(ce[0],d['EffAhNewFirst'])
        assert matches(ce[k-1],d['EffAhNewSecond'])
        assert not matches(*ce)
        out.append(dict(v,**d,selected=k,ce1=ce[0],ce2=ce[1]))
    assert len(set(r['record'] for r in out))==len(t)
    return out


def ranges(data,key,target):
    # Bracket thresholds. For 1 lower values qualify. For 3 higher values qualify.
    left=[v[key] for v in data if (v['numCurve']==target)==(target==1)]
    right=[v[key] for v in data if (v['numCurve']==target)!=(target==1)]
    return [max(left),min(right)]


def counts(data):
    return Counter(int(x['numCurve']) for x in data)


def classifiers(data):
    cyc=[r for r in data if r['mode']=='cyc']
    cal=[r for r in data if r['mode']=='cal']
    out={}
    for k in ['arrival_V0','arrival_h','arrival_Ah','arrival_n']:
        bounds=ranges(cyc,k,3)
        out[k]=dict(cycling=bounds,pooled=ranges(data,k,3),
                    calendar_midpoint_misses=[int(r['row']) for r in cal
                          if (r[k]>fmean(bounds))!=(r['numCurve']==3)])
    for k in ['c1_n','c1_h','d1_V0','d2_Ah','d2_n','d2_total_Ah']:
        out[k]=dict(pooled=ranges(data,k,1))
    return out


def rules(data):
    """No single identical threshold on all discharges can count 1, 2 and 3 exactly."""
    errors={}
    for k in KEYS:
        # Count > t in each visit. Move t upward, processing exact ties together.
        buckets=defaultdict(list)
        for i,v in enumerate(data):
            for b in ('arrival','d1','d2'):
                buckets[v[f'{b}_{k}']].append(i)
        counts=[3]*len(data)
        err=sum(v['numCurve']!=3 for v in data)
        best=err
        for z in sorted(buckets):
            for i in buckets[z]:
                err-=counts[i]!=data[i]['numCurve']
                counts[i]-=1
                err+=counts[i]!=data[i]['numCurve']
            best=min(best,err)
        errors[k]=best
    return errors


def contrast(data):
    """Which unpublished curve choices would separate the duration and voltage gates?"""
    c=table(HERE,'impact_visits')
    v={r['record']:float(r['start_V']) for r in read('sodium_rate_audit') if r['role']=='first'}
    for r in data:
        if r['mode']=='cyc':
            assert abs(v[r['record']]-r['d1_V0'])<1e-9
        base=2+(r['arrival_V0']>3.1)
        assert (1 if r['d1_V0']<3.657 else base)==r['numCurve']
        assert (1 if r['c1_h']<0.55 else base)==r['numCurve']
    return [[r['record'],v[r['record']],float(r['charge1_CC_h'])] for r in c
            if r['good_mat']=='0' and (v[r['record']]<3.657)!=(float(r['charge1_CC_h'])<.55)]


def audit():
    a=link()
    alias=[v for v in a if v['numCurve']==1]
    assert all((v['selected']==1)==(v['numCurve']==1)==(v['EffAhNewFirst']==v['EffAhNewSecond']) for v in a)
    assert all(v['d1_count']==1 and v['d2_count']==2 for v in a)
    return dict(cycling=counts([v for v in a if v['mode']=='cyc']),
                calendar=counts([v for v in a if v['mode']=='cal']),
                same_pass_labels=len(alias),curve_one_plans=Counter(v['plan'] for v in alias),
                paired_fields=dict(archive_EffAh_pct=fmean(v['EffAh'] for v in alias)*100,
                    min_EffAh_pct=min(v['EffAh'] for v in alias)*100,
                    max_EffAh_pct=max(v['EffAh'] for v in alias)*100,
                    raw_CE2_pct=fmean(v['ce2'] for v in alias)*100,
                    C2_minus_C1_mean_mAh=fmean(v['c2_Ah']-v['c1_Ah'] for v in alias)*1000),
                threshold_brackets=classifiers(a),minimum_count_errors=rules(a),
                discriminating_records=contrast(a))


if __name__=='__main__':
    text=json.dumps(audit(),sort_keys=True,indent=2)+'\n'
    path=HERE/'repeats.json'
    if sys.argv[1:]==['--save']:
        path.write_text(text)
    elif path.read_text()!=text:
        raise ValueError('summary mismatch')
    print(text)
