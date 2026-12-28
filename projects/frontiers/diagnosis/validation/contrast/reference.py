"""Verified ordinary refresh, independent held-cell controls and noise amplification."""
from itertools import combinations
from math import fsum
from statistics import median,mean
import argparse

from instrument import terms,centered,inner,estimate
from analysis import profiles, alternatives, truth, group, scale, error_score, fmt, run, split, slope


def exact(j,p):
    """Optimal linear contrast cancelling both constant and p. None if impossible."""
    if not j or len(j)!=len(p):
        raise ValueError('inconsistent inputs')
    best,answer=0.,None
    def consider(indices,w):
        nonlocal best,answer
        den=fsum(a*j[i] for i,a in zip(indices,w))
        if abs(den)>best*fsum(map(abs,w)) and den:
            best=abs(den)/fsum(map(abs,w))
            z=[0.]*len(j)
            for k,v in zip(indices,w):
                z[k]=v/den
            answer=z
    for i,k in combinations(range(len(p)),2):
        if p[i]==p[k]:
            consider((i,k),(1.,-1.))
    for a,b,c in combinations(range(len(p)),3):
        consider((a,b,c),(p[b]-p[c],p[c]-p[a],p[a]-p[b]))
    return answer


def free_gain(j,p):
    z=centered(j)
    v=centered(p)
    s=inner(z,v)/inner(v,v)
    z=[a-s*b for a,b in zip(z,v)]
    return fsum(map(abs,z))/abs(inner(z,j))


def contrasts(a,b,m,tag):
    hi,lo=4.,3.6 if tag=='36' else 3.5
    x,y,j,d,p=terms(a,b,m,hi,lo)
    r=alternatives(a,b,m,hi,lo)
    w=exact(j,p)
    keep=('pulse','slope','segment','R40','clock','free_R')
    res={k+tag:r[k] for k in keep}
    return dict(**res,**{'minimax'+tag:inner(w,d),
                         'gain_minimax'+tag:fsum(map(abs,w)),
                         'gain_free'+tag:free_gain(j,p)})


def train_signal(rows,k,held):
    """Fit on all nominal strengths and all ordinary on other cells of like chemistry."""
    pairs=[(r[k],r['target']) for r in rows if r['cell']!=held and group(r['cell'])==group(held)]
    x,y=zip(*pairs)
    b=slope(x,y)
    a=mean(y)-b*mean(x)
    centres={v:median(u for u,t in pairs if t==v) for v in sorted(set(y))}
    return a,b,centres


def predictions(raw,coarse):
    for c,n in sorted(raw):
        if n==1:
            continue
        k=n-1-n%2
        m=scale(c)
        a,b=raw[c,k],raw[c,n]
        v=dict(cell=c,cycle=n,ref=k,target=truth(n))
        for tag in ('36','35'):
            v.update(contrasts(a,b,m,tag))
            lo=int(tag)/10
            q=estimate(coarse[c,k],coarse[c,n],m,lo=lo)
            if q is None:
                raise ValueError('coarse support')
            v['coarse_pulse'+tag]=q['raw_mS']
            terms10=terms(coarse[c,k],coarse[c,n],m,lo=lo)
            j,d=terms10[2:4]
            v['coarse_segment'+tag]=(d[-1]-d[0])/(j[-1]-j[0])
            r=alternatives(a,b,m,4.,lo,True)
            for key in ('pulse','segment','slope'):
                v['meter_'+key+tag]=r[key]
        z=[]
        for old in range(k,max(k-14,0),-2):
            z.append([alternatives(raw[c,old],b,m,4.,3.6)['pulse'],
                      alternatives(raw[c,old],b,m,4.,3.5)['segment']])
        for limit in (2,3,4,7):
            for i,key in enumerate(('pulse36','segment35')):
                v['median'+str(limit)+'_'+key]=median(p[i] for p in z[:limit])
        for key in ('segment','slope','pulse','zero_intercept'):
            v['planned_'+key]=alternatives(a,b,m,3.9,3.5)[key]
        for key in ('pulse','segment','clock','slope'):
            v['initial_'+key+'35']=alternatives(raw[c,1],b,m,4.,3.5)[key]
        yield v


def scores(data):
    for k in ('initial_clock35','clock35','clock36','pulse36','segment36','segment35','slope36'):
        models={c:train_signal(data,k,c) for c in {r['cell'] for r in data}}
        for r in data:
            a,b,centres=models[r['cell']]
            r['affine_'+k]=a+b*r[k]
            r['code_'+k]=min(centres,key=lambda v:abs(centres[v]-r[k]))
    for r in data:
        for a in ('pulse36','slope36','segment36','pulse35','minimax36','clock35'):
            for f in (min,max,mean):
                r[f.__name__+'_'+a+'_segment35']=f([r[a],r['segment35']])
    for groupname,rows in split(data).items():
        for k in rows[0]:
            if k in ('cell','cycle','ref','target') or k.startswith('gain'):
                continue
            err=error_score([r['target'] for r in rows],[r[k] for r in rows])
            signed=[r[k]-r['target'] for r in rows]
            yield dict(group=groupname,method=k,**err,
                       unclip_MAE=mean(map(abs,signed)),unclip_bias=mean(signed))


def design(raw):
    for hi in (4.05,4.,3.95,3.9):
        for lo in (3.7,3.6,3.55,3.5,3.45):
            cases=[]
            for c,n in sorted(raw):
                if n==1:
                    continue
                a,b=raw[c,n-1-n%2],raw[c,n]
                x,y,j,d,p=terms(a,b,scale(c),hi,lo)
                w=exact(j,p)
                if w is None:
                    raise ValueError('singular geometry')
                methods=alternatives(a,b,scale(c),hi,lo)
                cases.append(dict(cell=c,target=truth(n),minimax=inner(w,d),
                                  free_R=methods['free_R'],gain_minimax=fsum(map(abs,w)),
                                  gain_free_R=free_gain(j,p)))
            for name,data in split(cases).items():
                if name=='523_no53':
                    continue
                for method in ('minimax','free_R'):
                    gain=[r['gain_'+method] for r in data]
                    err=error_score([r['target'] for r in data],[r[method] for r in data])
                    yield dict(group=name,hi=hi,lo=lo,method=method,median_gain=median(gain),
                               max_gain=max(gain),**err)


def report():
    raw,coarse=profiles()
    info=list(predictions(raw,coarse))
    table=list(scores(info))
    return dict(ordinary=fmt(info),verified=fmt(table),design=fmt(list(design(raw))))


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--write',action='store_true')
    run(report(),p.parse_args().write)
