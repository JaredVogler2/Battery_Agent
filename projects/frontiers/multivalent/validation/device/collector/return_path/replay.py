"""Offline schedule comparisons. Inputs are stress scales, never a live cell."""
import argparse
import csv
from itertools import product
import io
from functools import lru_cache
from pathlib import Path
from path_model import (VT,K,X,N,Q,SHEET,RHO,J,L,solve,indicator,infer,evaluate)
from guarantee import paired
from differential import MU,POWER,SHIFT,ALPHA,BETA,EPS

HERE=Path(__file__).resolve().parent
SLOW,FAST=.8,1.2


@lru_cache(maxsize=256)
def forecast(x,c,k=K,span=2):
    """Best-case feedforward with the deposition contrast known before return."""
    base=solve(x,k,span).local(1.)
    lo,hi=SLOW,FAST
    for _ in range(22):
        m=(lo+hi)/2
        if solve(x*c,m*k,span).local(1.)<base:
            lo=m
        else:
            hi=m
    return (lo+hi)*.5


def stress():
    with (HERE/'stress.csv').open() as f:
        return [{k:float(v) for k,v in row.items()} for row in csv.DictReader(f)]


def histories():
    for c in (.97,1.,1.03):
        yield 'constant_'+str(c),[(.1303,.1303*c,.06328)]*(N+1)
    yield 'blocks',[(.13,.13*(.97 if (i//65)%2==0 else 1.03),K) for i in range(N+1)]
    blocks=stress()
    for field in ('bv','secant'):
        for c in (.97,1.03):
            yield field+'_'+str(c),[(r[field],r[field]*c,K) for r in blocks for _ in range(10)]
    for i,j in [('neg_bv','pos_bv'),('pos_bv','neg_bv')]:
        yield i+'_to_'+j,[(r[i],r[j],K) for r in blocks for _ in range(10)]


@lru_cache(maxsize=1024)
def measured(profile,sign=0.):
    """Systematic sign stress on measured contrast and magnitude."""
    i,o=profile.observations()
    s=i/o-2.e-6*sign
    value=o*(1+sign*.0005)
    return infer(s*value,value)


@lru_cache(maxsize=2048)
def light_read(profile,sign=0.,direction=1):
    """Fixed geometry and ratio scale error within each run, opposing residuals."""
    shift=float(SHIFT)*sign
    inner=profile.primitive(.75+shift)-profile.primitive(.25-shift)
    ratio=(1+float(ALPHA)*sign)*inner/profile.primitive(1)-direction*float(EPS)*sign
    voltage=profile.observations()[1]*(1+direction*float(BETA)*sign)
    return float(MU)*(.5-ratio)+float(POWER)*(voltage/VT)**2


@lru_cache(maxsize=2048)
def two_taps(k,voltage):
    """Alternative. Invert just the outer drop with k independently known."""
    lo,hi=.005,.17
    for _ in range(24):
        m=(lo+hi)/2
        if solve(m,k).observations()[1]>voltage:
            lo=m
        else:
            hi=m
    return solve((lo+hi)/2,k).local(1)


def maximum(coeff):
    """Numerical diagnostic using 128 intervals with a Taylor interpolation guard."""
    # For z=s², a second derivative bound gives chord error <= max|p''|/8n².
    # Many cases are monotone, verified by the sum of higher derivative terms.
    if abs(coeff[1])>=sum(abs(a)*k for k,a in enumerate(coeff) if k>=2):
        peak=max(sum(coeff),coeff[0])
        return peak,peak
    n=128
    def at(z):
        v=0.
        for c in reversed(coeff):
            v=v*z+c
        return v
    samples=[at(i/n) for i in range(n+1)]
    curv=sum(abs(a)*k*(k-1) for k,a in enumerate(coeff))
    return max(samples),max(samples)+curv/(8*n*n)


def run(sequence,method,sign=0,returned=1.):
    """Run positive stripping first. No capacity after the first empty patch is inferred."""
    active=method in ('feedback','uncorrected','differential','outer')
    span=2 if active or method in ('flips','oracle','alternating') else 1
    scale={'foil':.0015/SHEET,'heavy':.20106/SHEET,'three_internal':1/9}.get(method,1.)
    ledger=worst=edge=energy_stripping=energy_return=hours=0.
    balance=[0.]*13
    slow=fast=0
    first_fail=first_empty=''
    bad=set()
    lower=0.
    for idx,(a,b,k) in enumerate(sequence,1):
        a,b,k=a*scale,b*scale,k*scale
        d=solve(a,k,span)
        energy_stripping+=d.loss()
        balance=[x+y for x,y in zip(balance,d.current_polynomial(),strict=True)]
        lo,hi=maximum(balance)
        if lo*Q>1 and not first_empty:
            first_empty=idx
        lower=max(lower,lo)
        worst=max(worst,hi)
        if idx==len(sequence):
            if method=='feedback' and sum(measured(d,sign))>1.053-20.e-6:
                bad.add('peak')
            break
        if active:
            r=FAST if ledger>=0 else SLOW
        elif method=='oracle':
            r=forecast(a,b/a,k)
        elif method=='alternating':
            r=SLOW if idx%2 else FAST
        else:
            r=1.
        slow+=int(r==SLOW)
        fast+=int(r==FAST)
        hours+=1/r
        p=solve(b,r*k,span)
        energy_return+=p.loss()
        balance=[x-returned*y for x,y in zip(balance,p.current_polynomial(),strict=True)]
        if active:
            dv=measured(d,sign)
            pv=measured(p,-sign)
            next_l,dg,_,_,failed=paired(dv,pv,ledger)
            if method in ('differential','outer'):
                if method=='differential':
                    delta=light_read(d,sign)-light_read(p,sign,-1)
                else:
                    delta=(two_taps(k,d.observations()[1]*(1+.0005*sign))
                           -two_taps(k*r,p.observations()[1]*(1-.0005*sign)))
                next_l=ledger+delta
                failed=['edge'] if abs(delta)>.005 or delta*ledger>0 else []
            if failed and not first_fail:
                first_fail=idx
            bad.update(failed)
            if method=='uncorrected':
                di,do=d.observations()
                pi,po=p.observations()
                # Pure linear ratio proxy, same sign and leading slope.
                ledger+=(16/3)*(pi/po-di/do)
            else:
                ledger=next_l
            edge=max(edge,abs(ledger))
    return dict(method=method,ratio_bias=sign,returned=returned,
                needed_low=lower*Q,needed_high=worst*Q,first_empty=first_empty,
                gate_fail=first_fail,reasons=' '.join(sorted(bad)),slow=slow,fast=fast,
                max_edge_ledger=edge if active else None,
                charge_hours=hours,mean_extra_strip_mV=energy_stripping*1.e3/(N+1),
                mean_extra_return_mV=energy_return*1.e3/N)


def schedules():
    for case,seq in histories():
        for method in ('balanced','flips','heavy','foil','three_internal','alternating',
                       'oracle','uncorrected','feedback','differential','outer'):
            yield dict(case=case,**run(seq,method))
        for sign in (-1.,1.):
            for method in ('feedback','differential','outer'):
                yield dict(case=case,**run(seq,method,sign,returned=.99999))


def grid():
    for r in (SLOW,FAST):
        for x in (.055,.08,.1,.12,.1303,.14):
            raw=[]
            for c,k,h,sign in product((.97,1.,1.03),(.0627,.06328,.0639),
                                      (.0627,.06328,.0639),(-1.,0.,1.)):
                d=measured(solve(x,k),sign)
                p=measured(solve(x*c,h*r),-sign)
                _,a,b,e,fail=paired(d,p,r-1)
                raw.append((a,b,e,len(fail)>0))
            y,z,u,v=zip(*raw)
            yield dict(r=r,x=x,combinations=len(raw),failed=sum(v),
                       min_dg=min(y),max_dg=max(y),max_abs_w4=max(map(abs,z)),
                       max_abs_w6=max(map(abs,u)))


def matched():
    """Stationary passive benchmark with disclosed geometric and electrical transfers."""
    for name,scale in [('57 nm',1.),('118 nm',.20106/SHEET),
                       ('12 µm',.0015/SHEET),('2 interior lines',.25),
                       ('3 interior lines',1/9),('4 interior lines',1/16)]:
        for c in (.97,1.03):
            base=solve(scale*X,scale*K,1)
            dep=solve(scale*X*c,scale*K,1)
            diff=[x+N*(x-y) for x,y in zip(base.current_polynomial(),
                                           dep.current_polynomial(),strict=True)]
            v,w=maximum(diff)
            yield dict(control=name,c=c,X=scale*X,K=scale*K,
                       voltage_mV=base.loss()*1.e3,
                       need_low=Q*v,need_high=Q*w)


def samples():
    for x,c,r in product((.055,.1303,.14),(.97,1.,1.03),(SLOW,1.,FAST)):
        p=solve(c*x,.06328*r)
        a,b=p.observations()
        coef=infer(a,b)
        yield dict(X=x,c=c,r=r,inner_mV=a*1.e3,outer_mV=b*1.e3,
                   paired_peak=p.local(1),estimated_peak=sum(coef),peak_error_ppm=(sum(coef)-p.local(1))*1.e6,
                   instantaneous_peak=p.actual(1),minimum=p.actual(0),
                   extra_voltage_mV=p.loss()*1000)


def encode(data):
    rows=list(data)
    f=io.StringIO()
    w=csv.DictWriter(f,list(rows[0]),lineterminator='\n')
    w.writeheader()
    for row in rows:
        w.writerow({k:round(v,9) if isinstance(v,float) else v for k,v in row.items()})
    return f.getvalue()


def report():
    return {f.__name__+'.csv':encode(f()) for f in (samples,matched,grid,schedules)}


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--write',action='store_true')
    write=p.parse_args().write
    for key,data in report().items():
        if write:
            (HERE/key).write_text(data)
        elif (HERE/key).read_text()!=data:
            raise ValueError('changed '+key)
