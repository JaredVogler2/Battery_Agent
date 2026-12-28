"""Spatial contrast to falsify invisible inventory changes before the failure point."""
from fractions import Fraction as F
from math import pi
from pathlib import Path
import json,argparse
from differential import GUARD,EDGE,R4,R6,LOSS,UNIT
from path_model import solve,Q
from replay import SLOW,FAST,light_read,maximum
from bench import X0,K0,AMP

HERE=Path(__file__).resolve().parent
MASS=2*96485.33212/(3.6*24.305)   # mAh/g


def moment(i):
    """Positive-zone minus negative-zone average for monomial s^(2i)."""
    n=2*i+1
    return 2*(1+2*(F(1,8)**n-F(3,8)**n+F(5,8)**n-F(7,8)**n))/n


def envelope(draw,error):
    # For i>=10 the ratio is bounded by 1/i. Check lower orders exactly.
    w=max([F(1,10)]+[abs(moment(i))*F(2*i+1,2*i) for i in range(1,10)])
    a=F(3,2)*moment(1)
    b=moment(2)-F(4,5)*a
    c=moment(3)-F(6,7)*a
    d=a+F(11,100)*b+F(6,1000)*c
    n=draw-1
    # Single unmatched draw, cumulative cubic mismatch, single-sided loss.
    upper=w*EDGE+abs(d)*(GUARD+n*F(error,UNIT))
    upper+=n*(R4*abs(b)+R6*abs(c)+F(44,10*UNIT)+F(133,100)*LOSS)
    return float(F(9,10)*upper)


def report(draw=200):
    e=json.loads((HERE/'differential.json').read_text())['bounds_ppm']['combined']
    bound=envelope(draw,e)
    d=solve(X0,K0)
    balance=list(d.current_polynomial())
    ledger=0.
    exposure=1.
    upper=Q*(maximum(balance)[1]+AMP*exposure)
    for j in range(1,draw):
        r=FAST if ledger>=0 else SLOW
        p=solve(X0,K0*r)
        ledger+=light_read(d)-light_read(p)
        exposure+=1+1/r
        balance=[x+y-z for x,y,z in zip(balance,d.current_polynomial(),p.current_polynomial())]
        upper=max(upper,Q*(maximum(balance)[1]+AMP*exposure))
    base=Q*sum(x*float(moment(i)) for i,x in enumerate(balance))
    excess=Q*AMP*exposure*4/pi
    margin=(base+excess-bound)/2
    return dict(draw=draw,max_assumed_stock_used_mAh_cm2=upper,
                nominal_deficit_contrast_mAh_cm2=base,
                certified_abs_null_mAh_cm2=bound,
                hidden_deficit_contrast_mAh_cm2=base+excess,
                midpoint_threshold_mAh_cm2=bound+margin,
                max_total_assay_error_mAh_cm2=margin,
                max_total_assay_error_ug_Mg_cm2=margin/MASS*1e6,
                hidden_extra_ug_Mg_cm2=excess/MASS*1e6,
                hidden_extra_ug_Mg_6cm2=6*excess/MASS*1e6)


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--write',action='store_true')
    dest=HERE/'assay.json'
    data=json.dumps(report(),indent=2)+'\n'
    print(data,end='')
    if p.parse_args().write:
        dest.write_text(data)
    elif data!=dest.read_text():
        raise ValueError('changed contrast')
