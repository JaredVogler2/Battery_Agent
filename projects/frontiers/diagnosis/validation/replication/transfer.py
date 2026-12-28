"""Exploratory transfer test across matched nominal resistor changes."""
from itertools import product
from statistics import mean, median
import argparse
from compare import read
from extract import jumps, report


def z(row, method, change=(0.,)*4):
    vals = [row[k]+u/1000 for k,u in zip(
            ('outer_before','inner_before','inner_after','outer_after'), change)]
    score = jumps(*vals,10)[method=='joint']
    return row['ohm']*row['sign']*1000*score/((vals[1]+vals[2])/2)


def interval(rows, method, u):
    """Extreme response over ±2 sample shifts and four independent median errors."""
    values = [z(r,method,c) for r in rows for c in product((-u,u), repeat=4)]
    return min(values), max(values)


def matching():
    for method, ohm, sign in product(('pair','joint'), (3,10), (1,-1)):
        step_rows = [r for r in read('known') if r['ohm']==ohm and not r['spacing_s'] and
                     r['sign']==sign and r['eligible'] and r['run']!='B4']
        rest = [r for r in step_rows if r['run']=='B2']
        moving = [r for r in step_rows if r['run'].startswith('B3')]
        if not (len(rest)==len(moving)==5):
            raise ValueError('time support')
        def gap(u):
            return interval(rest,method,u)[0]-interval(moving,method,u)[1]
        lower, upper = 0., 2.
        for _ in range(35):
            mid = (lower+upper)/2
            if gap(mid) > 0:
                lower = mid
            else:
                upper = mid
        for tol in (0.,.05,.1,.3):
            a,b = interval(rest,method,tol)
            c,d = interval(moving,method,tol)
            yield dict(method=method, ohm=ohm, sign=sign, median_error_mV=tol,
                       rest_mOhm=z(rest[2],method), dynamic_mOhm=z(moving[2],method),
                       rest_min=a, rest_max=b, dyn_min=c, dyn_max=d,
                       min_ratio=a/d, separation_mOhm=a-d, loss_mV=lower)


def ablation():
    rows = [r for r in read('estimates') if not r['spacing_s'] and r['run'].startswith('B3')
            and r['calibration']=='B4' and r['shift']==0]
    for method in ('pair','joint'):
        for band in ('all','up','down','first','second','last'):
            def included(row):
                return dict(all=True, up=row['change_A']<0, down=row['change_A']>0,
                            first=row['seconds']<1799, second=1799<=row['seconds']<3598,
                            last=row['seconds']>=3598)[band]
            r = [a['z_mOhm'] for a in read('impedance') if a['method']==method and included(a)]
            scale = median(r)
            delta = [abs(x['mV']*1000/x['voltage_V']/scale-x['nominal_mS']) for x in rows
                     if x['method']==method]
            yield dict(method=method, selection=band, n=len(r), z_mOhm=scale, min_mOhm=min(r),
                       max_mOhm=max(r), mae_mS=mean(delta), worst_mS=max(delta))


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args()
    report('matched', list(matching()),args.write)
    report('ablation', list(ablation()),args.write)
