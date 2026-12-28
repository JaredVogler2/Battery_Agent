"""Independent checks on small published reductions. Run with Python 3.11+, no fitting."""
from collections import Counter, defaultdict
from itertools import combinations, product
from statistics import mean
from ageing_clock import read


def splits():
    records=list(read('folds'))
    count=Counter(r['cell'] for r in records)
    assert len(records)==len({r['sha3_512'] for r in records})==818
    assert len(count)==len({(r['cell'],r['fold']) for r in records})==33
    for counts in ([int(r['copies']) for r in records],count.values()):
        print('overlap',sum(counts),sum(n*(1-.2**(n-1)) for n in counts)/sum(counts))
    errors=defaultdict(list)
    for r in read('predictions'):
        if r['cohort']=='primary':
            errors[r['cell']].append(abs(float(r['nn15'])-float(r['target'])))
    fixed=mean(map(mean,errors.values()))
    shuffled=mean(float(r['nn15_mae']) for r in read('shuffles') if r['cohort']=='primary')
    print('NN15 grouped and shuffled',fixed,shuffled,'decrease',1-shuffled/fixed)
    assert abs(shuffled/fixed-.8571654)<1e-6


def haidi():
    # Reconstruct ambiguities directly from measured pauses and recorded Wh.
    data=defaultdict(list)
    timing={(r['cell'],r['chamber'],r['pulse']):r for r in read('pause_voltages') if r['model']=='HAIDI'}
    for r in read('chemistry_inputs'):
        if r['model']=='HAIDI' and r['rate']=='1C':
            k=(r['cell'],r['chamber'],r['pulse'])
            data[k[:2]].append((float(r['actual']),float(r['last_V']),timing.get(k)))
    def bound(rs,t=None):
        samples=[(q,v if not t else float(trigger[t])) for q,v,trigger in rs if not t or trigger]
        err=0 if not t else .002
        return max([0.]+[abs(q-p)/2 for (q,x),(p,y) in combinations(samples,2) if abs(x-y)<=err])
    n=[sum(bound(values,t)>.25 for values in data.values()) for t in (None,'V_10','V_end')]
    pred=[r for r in read('rest_transfer_predictions') if r['model']=='HAIDI' and r['sample']=='all']
    same=sum(abs(float(r['early'])-float(r['index']))<=1e-9 for r in pred)
    print('HAIDI forced over .25 Wh, exact all / 10s / end; position matches',n,same,len(pred))
    assert len(data)==24 and n==[22,0,24] and (same,len(pred))==(449,456)


def samsung():
    a={r['record']:r for r in read('rates_audit')}
    groups=defaultdict(list)
    for r in read('rates_visits'):
        if not r['primary_skip']:
            groups[r['cell']].append(r)
    p={r['record']:r for r in read('rates_prefix') if float(r['x_Ah'])==1.5}
    assert sum(map(len,groups.values()))==287
    def work(r,i,v):
        return (float(r['right_Wh'])+i*float(r['right_Vh'])+
                v*(float(r['right_Ah'])+i*float(r['duration_s'])/3600))
    def lead(visit,f=1,constant=False):
        # Minimize the observed 0.5C minus 2C event label. For a common
        # bias let each visit use a potentially different extremal corner.
        def event(arm,d):
            x=[a[r[arm]] for r in visit]
            if constant:
                bounds=[min(d*(work(r,i,v)-.8*work(x[0],i,v))
                            for i,v in product((-.024,.024),(-.002,.002))) for r in x]
                z=[d*b for b in bounds]
            else:
                def w(r,dd): return work(r,.024*f*dd,.002*f*dd)
                z=[w(r,-d)-.8*w(x[0],d) for r in x]
            return next(int(visit[j]['cycle']) for j in range(1,len(x)-1) if max(z[j:j+2])<0)
        return event('half',1)-event('two',-1)
    floor=[]
    print('Samsung case, nominal lead, minimum lead, first loss fraction, common-bias lead floor, A49 lower mV')
    for name,vis in sorted(groups.items()):
        vis.sort(key=lambda r:int(r['cycle']))
        lo,hi=0.,1.
        for _ in range(30):
            mid=(lo+hi)/2
            if lead(vis,mid)>0:lo=mid
            else:hi=mid
        def end(j,rate,key):return float(p[vis[j][rate]][key+'_V'])
        gap=1000*(end(-1,'half','lo')-end(-1,'two','hi')-end(0,'half','hi')+end(0,'two','lo'))
        print(name,lead(vis,0),lead(vis),round(hi,5),lead(vis,constant=True),round(gap,4))
        assert lead(vis,0)>0 and lead(vis)<=0 and lead(vis,constant=True)>0
        floor.append(gap)
    assert 95.08<min(floor)<95.10


def ties():
    # Direct application of each scenario to original visit summaries.
    for row in read('duque_witness'):
        if row['cohort']!='complete':
            continue
        records=sorted((r for r in read('duque_audit') if r['cell']==row['cell']),
                       key=lambda r:r['start'])
        ah,wh=[],[]
        for j,r in enumerate(records):
            dc=-.024 if r['cycle'] in (row['minus_start'],row['minus_end']) else .024
            if not j:
                dc=float(row['base_delta_A'])
            q=float(r['right_Ah'])+dc*float(r['duration_s'])/3600
            ah.append(q)
            wh.append(float(r['right_Wh'])+dc*float(r['right_Vh'])+(.002 if j else -.002)*q)
        def first(x):
            return next(records[j]['cycle'] for j in range(1,len(x)-1) if max(x[j:j+2])<.8*x[0])
        assert first(ah)==first(wh)==row['minus_start']
        print('A45 simultaneous at',row['cell'],first(ah))


def sodium():
    pairs=[r for r in read('sodium_rate_final') if r['cohort']=='primary' and
           float(r['width_Ah'])==.5 and int(r['offset_mAh'])==0]
    assert len(pairs)==33
    for skip in (0,10):
        rec={(r['record'],r['role']):r for r in read('sodium_rate_windows') if
             float(r['width_Ah'])==.5 and int(r['offset_mAh'])==skip}
        def change(pair,side):
            opp={'lo':'hi','hi':'lo','nominal':'nominal'}[side]
            def level(tag,arm,key):return float(rec[pair[tag],arm][key+'_V'])
            return 1000*(level('record','slow',side)-level('record','second',opp)
                         -level('baseline','slow',opp)+level('baseline','second',side))
        for label in ('all','full','other'):
            rows=[r for r in pairs if label=='all' or r['protocol'].startswith('00_100')==(label=='full')]
            vals=[[change(r,k) for r in rows] for k in ('nominal','lo','hi')]
            print('skip',skip,label,len(rows),'mean mV nominal, lower, upper',
                  [round(mean(v),4) for v in vals],sum(z>0 for z in vals[1]),sum(z<0 for z in vals[2]))
            if label=='all':
                assert (mean(vals[1])>0)==(skip==0)


def thermometry():
    removed={(r['cell'],r['cycle']) for r in read('shared_jumps')
             if r['cohort']=='primary' and int(r['gt2'])>0}
    possible=defaultdict(list)
    for r in read('shared_projection'):
        k=r['cell'],r['cycle']
        if r['cohort']=='primary' and r['mode']=='combined' and k not in removed:
            possible[k].append(r['empty']=='False' and float(r['r_upper'])>=.5)
    assert all(len(x)==2 for x in possible.values())
    n=sum(not any(x) for x in possible.values())
    print('screened out, retained, both signs fail at 10 mV/K',len(removed),len(possible),n)
    assert (len(removed),len(possible),n)==(5,277,27)


if __name__=='__main__':
    splits()
    haidi()
    samsung()
    ties()
    sodium()
    thermometry()
