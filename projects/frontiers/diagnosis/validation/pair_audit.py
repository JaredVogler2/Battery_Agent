"""F16 supplementary retrospective check. Can matching a normal reference
remove unknown common capacity scaling across the two legs?
No partial-window claim. Entire observed legs, no use of labels for prediction.
"""
import argparse
from statistics import mean,median
import validation as v
import robust


def limits(r,gain=0.,dv=0.,interpolate=False):
    c=r['charge_mAh']
    d=c-r['net_mAh']
    j=r['volt_hours']
    def leg(x,name):
        dx=r[name] if interpolate else 0.
        return (x-dx)*(1-gain),(x+dx)*(1+gain)
    dj=r['active_h']*dv+(r['exposure_box_Vh'] if interpolate else 0.)
    return leg(c,'charge_box_mAh'),leg(d,'load_box_mAh'),(j-dj,j+dj)


def pair_bounds(r,ref,stress=False):
    """Enclose the common-multiplier estimate and mismatch, across every
    possible split of the recorded total voltage integral between legs.
    The stress case drops correlations for a conservative outer enclosure.
    """
    if (r['cell']!=ref['cell'] or ref['shunt'] or ref['slot']!=1000):
        raise ValueError('reference mismatch')
    e=(.001,.003,True) if stress else (0.,0.,False)
    (a,b),(c,d),(x,y)=limits(r,*e)
    (a0,b0),(c0,d0),_=limits(ref,*e)
    if min(a,c,x,a0,c0)<=0:
        raise ValueError('positive charges and exposure required')
    low,high=a/b0-d/c0,b/a0-c/d0
    u,w=x/max(b0,d0),y/min(a0,c0)
    estimate=[k/j for k in (low,high) for j in (u,w)]
    g=r['truth']
    residual=(low-w*g/(.95 if stress else 1.),high-u*g/(1.05 if stress else 1.))
    return (min(estimate),max(estimate)),residual


def distance(interval,target=0.):
    a,b=interval
    return max(0.,a-target,target-b)


def rows():
    data=v.records()+v.records('random_')
    details=robust.clocks()
    for r in data:
        if r['end_ok'] is not None:
            r.update(details[r['cell'],r['slot'],r['shunt']])
    ref={r['cell']:r for r in data if not r['shunt'] and r['slot']==1000}
    for group in v.GROUPS+['RT811']:
        for dose in ('strong','normal','weak'):
            b=[r for r in v.sample(group,data) if r['dose']==dose
               and r['slot']<1000 and r['end_ok'] is not None]
            if not b:
                continue
            estimates=[pair_bounds(r,ref[r['cell']])[0] for r in b]
            lo=mean(distance(est,r['truth']) for r,est in zip(b,estimates))
            hi=mean(max(abs(x-r['truth']) for x in est) for r,est in zip(b,estimates))
            mismatch=[100*distance(pair_bounds(r,ref[r['cell']],True)[1]) for r in b]
            yield dict(group=group,dose=dose,n=len(b),n_in_gate=sum(int(r['end_ok']) for r in b),
                       ordinary_meter_mae=mean(abs(r['balance']-r['truth']) for r in b),
                       scaled_mae_low=lo,scaled_mae_high=hi,
                       stress_incompatible=sum(m>1e-5 for m in mismatch),
                       stress_above_1pp=sum(m>1.00001 for m in mismatch),
                       stress_median_floor_pp=median(mismatch),stress_max_floor_pp=max(mismatch))


def verify(write=False):
    path=v.HERE/'pair_audit.csv'
    text=v.render(list(rows()))
    if write:
        path.write_text(text)
    elif path.read_text()!=text:
        raise ValueError('stale paired-scaling sensitivity')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write',action='store_true')
    verify(parser.parse_args().write)
