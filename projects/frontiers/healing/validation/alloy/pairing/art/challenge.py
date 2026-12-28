"""Can one nondecreasing return-vs-total-input map with slope <=1 explain Wang?"""
from itertools import product
from pathlib import Path
import csv
import io
import argparse

HERE=Path(__file__).resolve().parent
F=96485.33212
DENSE=.002*.534*F/(3.6*6.94)  # 20 um Li, cm* g/cm³ * mAh/g
K=F/(3.6*6.94)


def evaluate(px):
    """Enumerate corners for the first lithiation and delithiation endpoints.

    Both endpoints of S6b share one calibration. The last return in 1g is
    taken from text (6.65 +/- .005), rather than inferred from the image.
    All ratios are linear-fractional separately in each coordinate.
    """
    for z,w,a,b,x,y,t in product((-px,px),repeat=7):
        base=675+z
        top=1079+w
        inp=10*(975+a-base)/(top-base)
        out=10*(903+b-base)/(top-base)
        pre=8*(431+t-338-x)/(533+y-338-x)
        for after in (6.645,6.655) if px else (6.65,):
            yield dict(plain_in=inp,plain_out=out,pre_electrical=pre,pre_out=after,
                       rise=after-out, equal_input_L=inp-pre,
                       required_L=inp-out+after-pre)


def metrics():
    for px in [0,1,2,3,4,5]:
        vals=list(evaluate(px))
        stats={}
        for key in vals[0]:
            stats[key+'_min']=min(r[key] for r in vals)
            stats[key+'_max']=max(r[key] for r in vals)
        for name,dose in [('published',4.), ('dense',DENSE)]:
            yield dict(pixel_allowance=px,Li_basis=name,dose=dose,**stats,
                       residual_min=stats['required_L_min']-dose,
                       min_extra_Li_um=stats['required_L_min']*20/DENSE-20)


def breakdown():
    """Scale the sorter margins under one factor changing at a time.

    Each row is an algebraic test of the original worst corner, holding
    everything else fixed. No correlation or instrument error model fitted.
    """
    # Reconstruct DERATED in sorter.py independently from the positive.
    per_Li=F/(3.6*(.7*6.94+.5*54.938044+.2*58.6934+.3*58.933194+2*15.999))
    high_input=.9*.95*.7*per_Li
    low_input=high_input-20
    output=low_input+.95*.25*per_Li
    with (HERE.parent.parent/'trial_bins.csv').open() as stream:
        for row in csv.DictReader(stream):
            r=.160
            f=float(row['f'])
            low=float(row['worst_p_low'])
            high=float(row['worst_p_high'])
            a=float(row['stock_slack_mAh_g'])
            b=float(row['room_slack_mAh_g'])
            # stock = 0.50 * K * r * low * (f−.0005).
            stock=.5*K*r*low*(f-.0005)
            if abs(stock+low_input*.90-output-a)>1e-5:
                raise ValueError('Reconcile with sorter')
            yield dict(blend=f,worst_stock_p=low,worst_room_p=high,
                       stock_margin=a,room_margin=b,
                       stock_utilization_loss_pp=50*a/stock,
                       input_return_loss_pp=100*a/low_input,
                       room_utilization_loss_pp=75*b/(high_input+b))


def interaction():
    """US12671073 B2, Table 1, mAh after activation. No replication assumed."""
    # Example 1, Comparative Examples 1, 2, 3. Compare at 15% precharge vs none.
    yes,no=(1501,1410),(1464,1465)
    gains=[]
    for label,u,v in zip(('immediate','extra_charge'),yes,no):
        gains.append(u-v)
        yield dict(case=label,pre_mAh=u,plain_mAh=v,effect_mAh=u-v,
                   display_low=u-v-1,display_high=u-v+1)
    delta=gains[0]-gains[1]
    yield dict(case='difference',pre_mAh=yes[0]-yes[1],plain_mAh=no[0]-no[1],
               effect_mAh=delta,display_low=delta-2,display_high=delta+2)


def render(rows):
    f=io.StringIO()
    w=csv.writer(f,lineterminator='\n')
    for i,r in enumerate(rows):
        if not i:
            w.writerow(r)
        w.writerow([f'{v:.8f}' if isinstance(v,float) else v for v in r.values()])
    return f.getvalue()


def check(write=False):
    for name,rows in [('challenge',metrics()),('margin',breakdown()),('activation',interaction())]:
        p=HERE/(name+'.csv')
        text=render(rows)
        if write:
            p.write_text(text)
        elif p.read_text()!=text:
            raise ValueError('Unexpected table '+name)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--write',action='store_true')
    check(p.parse_args().write)
