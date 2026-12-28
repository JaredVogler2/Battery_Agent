"""Dose, discharge endpoints and pulse-to-continuous transfer."""
from itertools import pairwise
from statistics import mean
import numpy as np

LIIN=0.62


def branches(r,col):
    pts=np.array([(x[col],x[col+1]) for x in r[3:]
                  if isinstance(x[col],(float,int)) and isinstance(x[col+1],(float,int))])
    cuts=np.flatnonzero(np.diff(pts[:,0]) < -1)+1
    if len(cuts)!=1:
        raise ValueError("expected one capacity reset")
    a,b=np.split(pts,cuts)
    if (a[0,0]!=0 or b[0,0]>.01 or min(np.diff(a[:,0]))<0 or min(np.diff(b[:,0]))<0
            or abs(a[-1,1]-4.6)>.01 or abs(b[-1,1]-2.5)>.02):
        raise ValueError("branch geometry")
    if b[0,0]>0:
        b=np.vstack(([0.,b[0,1]],b))
    return a,b


def full(p):
    q,v=p.T
    return float(q[-1]),float(np.trapezoid(v,q))


def above(p,cut):
    """All source increments at or above cut, split linear crossings."""
    q,v=p.T
    a,b=v[:-1],v[1:]
    w=np.diff(q)
    lo,hi=np.minimum(a,b),np.maximum(a,b)
    frac=np.divide(hi-cut,hi-lo,out=(hi>=cut).astype(float),where=(hi!=lo))
    piece=w*np.clip(frac,0,1)
    return float(piece.sum()),float(np.dot(piece,(np.maximum(lo,cut)+hi)/2))


class Discharge:
    """Fast first-stop integration, strictly falling discharge branch only."""
    def __init__(self,p):
        self.q,self.v=p.T
        if self.q[0] or not np.all(np.diff(self.v)<0) or not np.all(np.diff(self.q)>0):
            raise ValueError("requires monotone discharge")
        self.e=np.r_[0,np.cumsum(np.diff(self.q)*(self.v[:-1]+self.v[1:])/2)]

    def output(self,cut,offset=0.):
        if cut>=self.v[0]:
            return 0.,0.
        if cut<=self.v[-1]:
            return float(self.q[-1]),float(self.e[-1]-offset*self.q[-1])
        k=np.searchsorted(-self.v,-cut)-1
        x=(cut-self.v[k])/(self.v[k+1]-self.v[k])
        dq=x*(self.q[k+1]-self.q[k])
        q=self.q[k]+dq
        return float(q),float(self.e[k]+dq*(cut+self.v[k])/2-offset*q)


def roots(a,b,index,offset=0):
    """On any open knot interval ΔQ' is constant and ΔE' = (V-offset)ΔQ'."""
    grid=np.union1d(a.v,b.v)
    if grid[0]<=offset:
        raise ValueError("nonpositive terminal reference")
    def gap(cut):
        return a.output(cut,offset)[index]-b.output(cut,offset)[index]
    out=[]
    for lo,hi in pairwise(grid):
        x,y=gap(lo),gap(hi)
        if x==0.:
            out.append(float(lo))
        if x*y<0:
            for _ in range(45):
                mid=.5*(lo+hi)
                if x*gap(mid) < 0:
                    hi=mid
                else:
                    lo=mid
            out.append(float(.5*(lo+hi)))
    return out


def dataset(t):
    initial={}
    for j,pct in enumerate((0,1,2,3)):
        if t['S18'][2][1+2*j]!=pct/100:
            raise ValueError("precursor label")
        a,b=branches(t['S18'],1+2*j)
        if pct in (0,2):
            z=branches(t['Fig.2'],1+pct)
            if any(not np.array_equal(u,v) for u,v in zip((a,b),z)):
                raise ValueError("duplicate main profiles changed")
        initial['S18',pct,1]=(a,b)
    for j,n in enumerate((4,100,200,300,400,500)):
        initial['S20',2,n]=branches(t['S20'],1+2*j)
    for pct in (0,2):
        initial['S27',pct,1]=branches(t['S27'],1+pct)
    return initial


def metrics(cells):
    for (src,d,n),(a,b) in cells.items():
        c,cin=full(a)
        q,e=full(b)
        hot=above(a,4.4)[0]
        q35,e35=above(b,3.5)
        yield dict(source=src,precursor_pct=d,cycle=n,charge_mAhg=c,
            discharge_mAhg=q,CE_pct=100*q/c,charge_above4p4_mAhg=hot,
            charge_below4p4_mAhg=c-hot,charge_vsLi_Whkg=cin,discharge_vsLi_Whkg=e,
            mean_vsLi_V=e/q,mean_vsLiIn_V=e/q-LIIN,
            discharge_vsLiIn_Whkg=e-LIIN*q,
            loop_vsLi_pct=100*e/cin,loop_vsLiIn_pct=100*(e-LIIN*q)/(cin-LIIN*c),
            q_above3p5_mAhg=q35,above3p5_vsLi_Whkg=e35,above3p5_vsLiIn_Whkg=e35-LIIN*q35)


def windows(cells):
    a,b=[Discharge(cells['S18',d,1][1]) for d in (1,2)]
    for metric,idx,offset in (('capacity',0,0.),('energy_vsLi',1,0.),('energy_vsLiIn',1,LIIN)):
        x,y=roots(a,b,idx,offset)
        if a.output((x+y)/2,offset)[idx] <= b.output((x+y)/2,offset)[idx]:
            raise ValueError("window direction")
        yield dict(metric=metric,lower_stop_vsLi_V=x,upper_stop_vsLi_V=y,
                   lower_stop_vsLiIn_V=x-LIIN,upper_stop_vsLiIn_V=y-LIIN)


def stress(cells):
    a,b=[Discharge(cells['S18',d,1][1]) for d in (1,2)]
    for cut in (2.5,3.,3.25,3.3,3.5,3.65,3.8,4.,4.3):
        for ref in (0.,LIIN):
            e1,e2=[p.output(cut,ref)[1] for p in (a,b)]
            for err in (0.,.005,.010):
                # Independent adverse voltage offsets and ±1% energy scaling.
                # True V = recorded V + offset, hence observed stop at cut-offset.
                low=a.output(cut+err,ref+err)[1]
                high=b.output(cut-err,ref-err)[1]
                hi1=a.output(cut-err,ref-err)[1]
                lo2=b.output(cut+err,ref+err)[1]
                yield dict(stop_vsLi_V=cut,ref_subtract_V=ref,offset_allowance_V=err,
                    dose1_Whkg=e1,dose2_Whkg=e2,gap_1minus2_Whkg=e1-e2,
                    equal_scale_error_pct=100*(e1-e2)/(e1+e2),
                    low_with_scale_Whkg=.99*low-1.01*high,
                    high_with_scale_Whkg=1.01*hi1-.99*lo2)


def cycles(t,cells):
    for n in (4,100,200,300,400,500):
        a,b=cells['S20',2,n]
        fig=t['Fig.2'][2+n]
        ss=t['S19'][2+n]
        if fig[32]!=ss[1] or fig[32]!=n:
            raise ValueError("cycle mismatch")
        yield dict(cycle=n,measured_branch_mAhg=full(b)[0],main_fig_mAhg=fig[33],
                   measured_mean_V=full(b)[1]/full(b)[0],S19_value_V=ss[2],
                   measured_CE_pct=100*full(b)[0]/full(a)[0],main_CE_pct=fig[34])


def rates(t):
    for i,c in enumerate((.1,.2,.5,1.,2.)):
        low=[row[13] for row in t["S18"][3+3*i:6+3*i]]
        high=[row[2] for row in t["S21"][max(2,1+3*i):4+3*i]]
        ql,qh=mean(low),mean(high)
        yield dict(C=c,low_n=len(low),high_n=len(high),low_mAhg=ql,high_mAhg=qh,
            low_mAcm2=.250*c*7.13,high_mAcm2=.250*c*15.28,
            low_mAhcm2=.00713*ql,high_mAhcm2=.01528*qh,
            mean_ratio_for_high_energy=.00713*ql/(.01528*qh),
            low_min_mAhcm2=.00713*min(low),high_max_mAhcm2=.01528*max(high))


def diff(cells,sheet,q):
    def voltage(d):
        p=cells[sheet,d,1][0]
        if not p[0,0]<=q<=p[-1,0]:
            raise ValueError("no matched charge")
        return np.interp(q,*p.T)
    return float(1000*(voltage(0)-voltage(2)))


def pulses(t,cells):
    r=t["S24"][2:]
    for h in (20,22,24):
        if any(x[1]!=x[4] for x in r):
            raise ValueError("mismatched pulse clocks")
        pair=[x for x in r if x[1]==h]
        rest=next(x for x in r if x[1]==h+1)
        if len(pair)!=2:
            raise ValueError("switch time")
        pre,post=pair
        gap=lambda x:1000*(x[2]-x[5])
        for shift in (-1,0,1):
            q=12.5*(h/2+shift)
            model=lambda ratio:gap(rest)+ratio*(gap(pre)-gap(rest))
            measured=diff(cells,'S18',q)
            op=diff(cells,'S27',q) if q<=cells['S27',0,1][0][-1,0] else None
            yield dict(end_h=h,registration_pulses=shift,q_assumed_mAhg=q,
                bare_pulse_V=pre[2],treated_pulse_V=pre[5],
                bare_rest_V=rest[2],treated_rest_V=rest[5],
                pulse_mV=gap(pre),rest_mV=gap(rest),
                jump_diff_mV=gap(pre)-gap(post),
                relaxation_diff_mV=gap(pre)-gap(rest),
                predicted_0p1C_mV=model(2),observed_0p1C_mV=measured,
                predicted_0p15C_mV=model(3),predicted_0p14C_mV=model(2.8),observed_operando_mV=op,
                implied_CC_intercept_mV=(3*measured-2*op if op is not None else None))


def dose_rates(t):
    for panel,first,n,c in [('b',1+3*i,3,c) for i,c in enumerate((.1,.2,.5,1.,2.,.1))]+[
            ('c',1,1,.2),('c',1,100,.2),('c',100,1,.2)]:
        col=10 if panel=='b' else 16
        block=t["S18"][2+first:2+first+n]
        if [r[col] for r in block]!=list(range(first,first+n)):
            raise ValueError("cycle count")
        record=dict(panel=panel,start=first,end=first+n-1,C=c)
        for j in range(4):
            if t['S18'][2][col+1+j]!=j/100:
                raise ValueError("dose order")
            record[f"q{j}_mAhg"]=mean(s[col+1+j] for s in block)
        record["V1_over_V2_for_mean_Q_weighted_energy_tie"]=record["q2_mAhg"]/record["q1_mAhg"]
        yield record


def energy_parts(metrics):
    get=lambda i,j,k: next(r for r in metrics if r['source']==i and
            int(r['precursor_pct'])==j and int(r['cycle'])==k)
    for src,one,two in [('S18',(0,1),(2,1)),('S18',(1,1),(2,1)),
                        ('S27',(0,1),(2,1)),('S20',(2,4),(2,500)),
                        ('S20',(2,100),(2,500))]:
        for region,q,e in [('all','discharge_mAhg','discharge_vsLi_Whkg'),
                           ('above3p5','q_above3p5_mAhg','above3p5_vsLi_Whkg')]:
            p,r=get(src,*one),get(src,*two)
            q0,q1=float(p[q]),float(r[q])
            e0,e1=float(p[e]),float(r[e])
            v0,v1=e0/q0,e1/q1
            yield dict(source=src,from_pct=one[0],to_pct=two[0],from_cycle=one[1],to_cycle=two[1],
                region=region,dQ_mAhg=q1-q0,dV_mV=1000*(v1-v0),dE_Whkg=e1-e0,
                capacity_term_Whkg=(q1-q0)*(v1+v0)/2,voltage_term_Whkg=(v1-v0)*(q1+q0)/2,
                Q_ratio=q1/q0,E_ratio=e1/e0)


def clocks(t):
    """Test S27 capacity against main Fig 4 elapsed time by matching every voltage."""
    for k,j in [(0,1),(2,25)]:
        t_v=np.array([r[j:j+2] for r in t['Fig 4'][3:] if r[j] is not None])
        q_v=np.array([r[1+k:3+k] for r in t['S27'][3:] if r[1+k] is not None])
        if not np.array_equal(t_v[:,1],q_v[:,1]) or min(np.diff(t_v[:,0]))<=0:
            raise ValueError('voltage mismatch')
        p=np.argmax(t_v[:,1])
        for label,idx,start in [('charge',slice(0,p+1),0),('discharge',slice(p+1,None),t_v[p,0])]:
            q=q_v[idx,0]
            h=t_v[idx,0]-start
            slope=float(q@h/(h@h))
            yield dict(precursor_pct=k,branch=label,n=len(q),duration_h=float(h[-1]),
                q_mAhg=float(q[-1]),fit_mAg=slope,C_if_250=slope/250.,
                max_error_at35_mAhg=float(np.max(abs(q-35*h))),
                max_error_at37p5_mAhg=float(np.max(abs(q-37.5*h))))


def ledger(t):
    """Reported CE and capacity imply an interval balance, conditional on their definition."""
    for name,col,last in [('Fig.2',32,600),('S31',1,502)]:
        points=np.array([r[col:col+3] for r in t[name] if isinstance(r[col],(int,float))
            and isinstance(r[col+2],(float,int))])
        if not np.array_equal(points[:,0],1+np.arange(last)) or min(points[:,2])<=0:
            raise ValueError('CE clock')
        q,ce=points[:500,1:].T
        peak=int(np.argmax(np.cumsum(q*(100/ce-1))))+1
        for begin,end in [(1,2),(3,500),(1,500),(1,peak),(peak+1,500),(100,500)]:
            q,e=points[begin-1:end,1:].T
            def residual(drift,rounding=0):
                ratio=100/(e+drift)-1
                return float(np.dot(q+np.sign(ratio)*rounding,ratio))
            low,high=-25.,25.
            for _ in range(70):
                mid=(low+high)/2
                if residual(mid)>0:
                    low=mid
                else:
                    high=mid
            yield dict(source=name,start=begin,end=end,over100=int(sum(e>100)),
                discharge_throughput_mAhg=float(sum(q)),first_q=float(q[0]),last_q=float(q[-1]),
                gap_mAhg=residual(0.),low_round_mAhg=residual(.005,-.005),
                high_round_mAhg=residual(-.005,.005),CE_adjustment_for_zero_pp=(low+high)*.5,
                if_charge_column_gap_mAhg=float(q@(1-e/100)))
