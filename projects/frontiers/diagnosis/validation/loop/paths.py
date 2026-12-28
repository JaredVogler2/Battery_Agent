"""Reproduce conditional branch switching tests on actual marker sequences."""
import argparse
import csv
from math import inf
from compare import read, profiles, measure, label, write_or_check, PARENT
from switch import best, fit, minimum, straight


def series(a, b, g, meter=True, start=4000, end=3500):
    marks=list(range(start,end-1,-50))
    ma=640 if '523' in b['group'] else 720
    def q(row,v):
        key='p'+str(v)
        return row[key+'q'] if meter else ma*row[key+'h']
    x=[b['p'+str(v)+'j']*g for v in marks]
    y=[q(a,v)-q(b,v) for v in marks]
    p=[]
    for i,v in enumerate(marks):
        k=marks[max(0,i-1)]
        j=marks[min(len(marks)-1,i+1)]
        p.append(.001*v*(q(a,j)-q(a,k))/(k-j))
    return [t-x[0] for t in x],y,p


def constant(t,y):
    """Continuously connected fraction 0–1 with a free charge offset."""
    lines=[]
    for i in range(len(t)):
        for j in range(i):
            lines.extend(((t[i]-t[j],y[j]-y[i]), (t[j]-t[i],y[i]-y[j])))
    e,level=minimum(lines,0.,1.)
    return e/2,level


def text(x):
    return ' '.join(format(t,'.8f') for t in x)


def results(rows):
    for i,n in ((46,22),(53,24)):
        a,b=rows[i,n-1],rows[i,n]
        g=label(n)
        for meter in (True, False):
            for mult,mode,cap in [
                    (1,'none',0.), (1,'active',.08), (1,'active',inf),
                    (1,'static',inf), (1/1.05,'none',0.), (1/.95,'none',0.)]:
                t,y,p=series(a,b,g*mult,meter)
                minerr,frac=constant(t,y)
                line=straight(frac,t[-1],1)
                prev=None
                for k in range(4):
                    v=best(t,y,p,k,mode,cap*g*mult)
                    prev=min(prev,v) if prev else v
                    yield dict(cell=i, cycle=n, signal='meter' if meter else 'time',
                               g=g*mult, mode=mode, R_cap=cap,
                               allowed=k, full=t[-1], delivered=y[-1]-y[0],
                               cost=prev.error, count=sum(prev.events),
                               start=prev.states[0], switches_mAh=text(prev.transitions),
                               coefficient=prev.coefficient, profile_mAh=text(prev.levels),
                               steady_g=g*mult*frac, steady_cost=minerr, one_switch_line=line)


def comparison(rows):
    for i,n,a,b in profiles(rows):
        if 'DST' not in b['group']:
            continue
        g=label(n)
        r=dict(cell=i,cycle=n,nominal=g)
        for meter in (True,False):
            t,y,p=series(a,b,g or 1,meter)
            for lo in (3500,3450):
                t,y,p=series(a,b,g or 1,meter,end=lo)
                base=('charge' if meter else 'time')+str(lo)
                obs=y[-1]-y[0]
                expected=t[-1] if g else 0.
                err=[u-(v if g else 0.) for u,v in zip(y,t)]
                r[base+'_obs']=obs
                r[base+'_prediction']=expected
                r[base+'_cost']=(max(err)-min(err))/2
                r[base+'_estimate']=obs*(g or 1)/t[-1]
        for c in ('ci1200','ci1050','ci900','ci750','ci600','c3900','c4000',None):
            z,j=measure(a,b,c,'p3500')
            r[(c or 'top')+'_residual']=z-g*j if z is not None else None
        yield r


def verify(write=False):
    rows=read()
    write_or_check('constraints.csv',comparison(rows),write)
    write_or_check('paths.csv',results(rows),write)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--write',action='store_true')
    verify(p.parse_args().write)
