"""F12. Reproduce the capacity tradeoff in Foss et al. Figures 2a and 3a.
Only raw re-extraction needs Pillow. Use FOSS_SOURCE or --source <directory>.
"""
import argparse
import csv
from fractions import Fraction as F
from hashlib import sha256
import io
import os
from pathlib import Path

HERE = Path(__file__).resolve().parent
HASHES = {
    'foss.xml': 'a7849ac57d769931b6d9ae7a946560fc565500f61fd76c9264339d94a6d9401b',
    'foss2.jpg': 'ba49d91fc3ce7cd3947e7481464aea539577680baf2e549551b18078c0c8c08c',
    'foss3.jpg': '3f13214987f8187052bcd2cb1540801836bb64ecb50ff9690cdeb18ca7f9c7d2',
}
CYCLES = tuple(range(5,101))
PRODUCTS = ('G1','S1')


def columns(n):
    return range(93+6*n,min(695,97+6*n))


def extract(root):
    """Read the labelled red stroke in integer pixel-center coordinates."""
    from PIL import Image
    for name,digest in HASHES.items():
        if sha256((root/name).read_bytes()).hexdigest()!=digest:
            raise ValueError('source mismatch '+name)
    out=[]
    for fig,key in enumerate(PRODUCTS,2):
        with Image.open(root/f'foss{fig}.jpg') as im:
            if im.size!=(708,494) or im.mode!='RGB':
                raise ValueError('image format')
            p=im.load()
            ticks=[y for y in range(187) if p[89,y][1]<180]
            if ticks!=[6,7,51,52,96,97,141,142,185,186]:
                raise ValueError('y ticks')
            for n in range(0,101,10):
                if not any(p[x,434][1]<180 for x in columns(n)):
                    raise ValueError('x ticks')
            for n in CYCLES:
                row=dict(source=key,cycle=n)
                for threshold,field in [(90,'red_y'),(60,'red_y_60'),(120,'red_y_120')]:
                    edges=[]
                    for x in columns(n):
                        ys=[y for y in range(50,180)
                            if p[x,y][0]-max(p[x,y][1:])>threshold]
                        if not 2<=len(ys)<=9 or len(ys)!=ys[-1]-ys[0]+1:
                            raise ValueError((fig,n,x,ys))
                        edges.append(f'{ys[0]}:{ys[-1]}')
                    row[field]=' '.join(edges)
                out.append(row)
    return out


def bounds(row):
    """Reported center, conservative full visible stroke, and 1 px stress."""
    n=int(row['cycle'])
    edges=[tuple(map(int,pair.split(':'))) for pair in row['red_y'].split()]
    if len(edges)!=len(columns(n)) or not all(50<=a<b<180 for a,b in edges):
        raise ValueError('stroke outside panel')
    central=edges[1:3]
    mid=F(sum(a+b for a,b in central),2*len(central))
    # y0 and y4000 uncertain independently by half a pixel. Both partial
    # derivatives are positive. Both reach like endpoints simultaneously.
    ylo=min(a for a,_ in edges)
    yhi=max(b for _,b in edges)
    scale=F(4000,179)
    est=(F(371,2)-mid)*scale
    lo=(185-yhi)*scale
    hi=(186-ylo)*scale
    return dict(center=est,lower=lo,upper=hi,wide_lower=lo-scale,wide_upper=hi+scale)


def curves(rows):
    if [(r['source'],int(r['cycle'])) for r in rows]!=[(s,n) for s in PRODUCTS for n in CYCLES]:
        raise ValueError('missing or duplicate cycles')
    return {s:[bounds(r) for r in rows if r['source']==s] for s in PRODUCTS}


def column(data,key):
    return [r[key] for r in data]


def rebound(data,key):
    trough=min(data[10-5:31-5])
    peak=max(data[31-5:61-5])
    return dict(source=key,min_10_30=trough,max_31_60=peak,recovery_pct=100*(peak/trough-1),
                peak_based_pct=100*(1-trough/peak),cycle100=data[-1],
                total_Ah_g=sum(data)/1000)


def compare(g,s):
    delta=[a-b for a,b in zip(g,s)]
    prefix=[]
    running=F()
    for x in delta:
        running+=x
        prefix.append(running)
    suffix=[]
    running=F()
    for x in reversed(delta):
        running+=x
        suffix.append(running)
    return dict(g_minus_s_Ah_g=sum(delta)/1000,
                first_not_greater=next((n for n,x in zip(CYCLES,delta) if x<=0),101),
                s_strict_from=1+max([4]+[n for n,x in zip(CYCLES,delta) if x>=0]),
                s_suffix_strict_from=1+max([4]+[n for n,x in zip(CYCLES,reversed(suffix)) if x>=0]),
                lowest_prefix_Ah_g=min(prefix)/1000,
                relative_scale_break_even_s_over_g=sum(g)/sum(s),
                symmetric_scale_margin_pct=100*sum(delta)/(sum(g)+sum(s)),
                end_margin_pct=100*(s[-1]-g[-1])/(s[-1]+g[-1]))


def discount(g,s):
    """Lower gap at geometric weights r**(n-5). Bracket the sign change."""
    dif=[(a-b)*179 for a,b in zip(g,s)]
    if any(x.denominator!=1 for x in dif) or dif[0]<=0 or dif[-1]>=0:
        raise ValueError('unexpected coefficients')
    j=next(i for i,x in enumerate(dif) if x<0)
    if any(x>0 for x in dif[j:]):
        raise ValueError('cannot use single-crossing proof')
    scale=10**9
    def sign(k):
        # Integer evaluation times scale**95 by Horner.
        p,power=0,1
        for x in reversed(dif):
            p=p*k+int(x)*power
            power*=scale
        return p
    if sign(scale)>0:
        return 'all','',''
    lo,hi=0,scale
    while hi-lo>1:
        mid=(lo+hi)//2
        if sign(mid)>0:
            lo=mid
        else:
            hi=mid
    return 'crossing',F(lo,scale),F(hi,scale)


def portfolio(g,s,s_upper,target,burden):
    """Conditional separated-pair account, relative to the same underlying curves."""
    a,b=g[-1],s[-1]
    x=(target*(1+burden)-a)/(b-a)
    if not (0<x<1 and a<b and sum(g)>sum(s)):
        raise ValueError('interior case only')
    q=sum(g)
    r=sum(s)
    u=sum(s_upper)
    minimum=((1-x)*q+x*r)/(1+burden)
    gap=q-u
    hmax=(b-target)*gap/((b-a)*u+target*gap)
    return dict(target=target,burden_pct=burden*100,s_fraction=x,
                g_end=a,s_end=b,pair_end=((1-x)*a+x*b)/(1+burden),
                g_Ah_g=q/1000,s_Ah_g=r/1000,pair_Ah_g=minimum/1000,
                pair_minus_s_same_Ah_g=((1-x)*gap-burden*u)/(1+burden)/1000,
                pair_minus_s_separate_Ah_g=(minimum-u)/1000,
                breakeven_burden_pct=100*hmax)


def tables(rows):
    data=curves(rows)
    g,s=[data[k] for k in PRODUCTS]
    counts=[]
    for key,v in data.items():
        for tag,l,h in [('center','center','center'),('lower','lower','upper'),('upper','upper','lower')]:
            r=rebound(column(v,l),key)
            trough=rebound(column(v,h),key)['min_10_30']
            peak=r['max_31_60']
            # Extrema fields describe the named edge. Ratio fields use the
            # opposite edge of the trough window for a conservative enclosure.
            r.update(recovery_pct=100*(peak/trough-1),peak_based_pct=100*(1-trough/peak))
            counts.append(dict(bound=tag,**r))
    yield 'throughput_totals',counts
    windows=[]
    for start,end in ((5,56),(57,62),(63,100),(5,59),(5,62)):
        for key,v in data.items():
            for tag in ('center','lower','upper'):
                a=column(v,tag)[start-5:end-4]
                windows.append(dict(source=key,first=start,last=end,bound=tag,
                                    sum_Ah_g=sum(a)/1000,discharge_only_days=sum(a)/(716*24)))
    yield 'throughput_windows',windows
    thresholds=[]
    for cut,key in [(60,'red_y_60'),(90,'red_y'),(120,'red_y_120')]:
        alt=curves([dict(row,red_y=row[key]) for row in rows])
        for label,l,u in [('center','center','center'),('G_low','lower','upper'),('G_high','upper','lower')]:
            thresholds.append(dict(red_threshold=cut,bound=label,
                **compare(column(alt['G1'],l),column(alt['S1'],u))))
    yield 'throughput_thresholds',thresholds
    discounts=[]
    for cut,key in [(60,'red_y_60'),(90,'red_y'),(120,'red_y_120')]:
        alt=curves([dict(row,red_y=row[key]) for row in rows])
        for label,l,u in [('stroke','lower','upper'),('wider','wide_lower','wide_upper')]:
            state,lo,hi=discount(column(alt['G1'],l),column(alt['S1'],u))
            discounts.append(dict(red_threshold=cut,case=label,result=state,positive_at=lo,nonpositive_at=hi))
    yield 'throughput_discount',discounts
    comparisons=[]
    for name,kg,ks,sg,ss in [
            ('center','center','center',1,1),
            ('G_low','lower','upper',1,1),('G_high','upper','lower',1,1),
            ('wide_G_low','wide_lower','wide_upper',1,1),
            ('wide_G_high','wide_upper','wide_lower',1,1),
            ('lower_G_loading','lower','upper',F(785,1000),F(1025,1000)),
            ('higher_G_loading','upper','lower',F(1025,1000),F(785,1000)),
            ('both_buffered','center','center',F(73,100),F(73,100))]:
        a=[x*sg for x in column(g,kg)]
        b=[x*ss for x in column(s,ks)]
        unit='mAh_cm2' if 'loading' in name else ('Ah_g_coating' if name=='both_buffered' else 'Ah_g_Si')
        result=compare(a,b)
        comparisons.append(dict(case=name,unit=unit,g_total=sum(a)/1000,s_total=sum(b)/1000,
                                g_end=a[-1],s_end=b[-1],gap=result.pop('g_minus_s_Ah_g'),
                                min_prefix_gap=result.pop('lowest_prefix_Ah_g'),**result))
    yield 'throughput_comparison',comparisons
    pairs=[]
    for scenario,l,u in [('center','center','center'),('stroke','lower','upper')]:
        for target in [550,650,750]:
            for h in [0,F(1,1000),F(1,100),F(2,100),F(5,100)]:
                result=portfolio(column(g,l),column(s,l),column(s,u),target,h)
                pairs.append(dict(case=scenario,**result))
    yield 'throughput_pairs',pairs


def render(rows):
    text=io.StringIO()
    w=csv.DictWriter(text,fieldnames=list(rows[0]),lineterminator='\n')
    w.writeheader()
    for r in rows:
        w.writerow({k:format(float(v),'.9f') if isinstance(v,F) else v for k,v in r.items()})
    return text.getvalue()


def replay(source=None,write=False):
    def save(name,r):
        path=HERE/(name+'.csv')
        text=render(r)
        if write:
            path.write_text(text)
        elif text!=path.read_text():
            raise ValueError('stale '+str(path))
    if source:
        save('throughput_pixels',extract(Path(source)))
    with (HERE/'throughput_pixels.csv').open() as f:
        rows=list(csv.DictReader(f))
    for name,r in tables(rows):
        save(name,r)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--source',type=Path,default=os.environ.get('FOSS_SOURCE'))
    p.add_argument('--write',action='store_true')
    a=p.parse_args()
    replay(a.source,a.write)
