"""C49. Five times beat every four-time design under an uncertain time origin."""
import csv
import io
import sys
from fractions import Fraction as Q
from uptake_onset import DELAY, across_ages, check_pi, fixed, mixture, sphere, whole

OUTPUT = DELAY.with_name('uptake_five.csv')
LABEL = 'mean_time'
H = Q(2,10000)
TIMES = tuple(map(Q,'0 .00096567508829 .04888441442664 .23789291164006 1'.split()))
EDGES = tuple(map(Q,'0 .0003 .015 .12 .5 1'.split()))
# o, g, r, and fitted age at the instrument zero.
MAIN = tuple(map(Q,'.03247750590032 .95601414352257 1.10159196017770 .0000070870395554'.split()))
OUTSIDE = [
    '.03288340201498282 .955629935975214 1.1010321215397503 0',
    '.03363620193 .95493362002 1.09960124192 .00000550965086',
    '.03244469401 .95612508380 1.10012441689 .00000727062614',
    '.03234150499 .95622807033 1.10198539148 .00000742215098',
    '.03232802767 .95594453348 1.10293465451 .00000744190510']
FOUR = tuple(map(Q,'.00100426125555 .04908087931227 .23807615820640 1'.split()))
FOUR_SLOPES = tuple(map(Q,'15.46050 -15.25724 -6.09261'.split()))
FLOOR = Q('.01107633514')
CAP = Q('.01107633518')
UPPER = Q('.01109796624')
LOWER = Q('.01109796620')
# Trial parameter slopes with respect to mixture age. At the hinge, fitted
# age reaches zero and stays zero. No derivative across the hinge is needed.
RIGHT = tuple(map(Q,'11.92276 -11.61927 -8.26834 .4'.split()))
LEFT = tuple(map(Q,'16.93631 -16.63279 -8.64923'.split()))


def right_derivative(t,sign,l,u,depth=0):
    """Check all reference ages in [l,u] on the right affine piece."""
    if depth>20:
        raise ArithmeticError('could not bound shifted residual derivative')
    _,g,r,b = MAIN
    do,dg,dr,db = RIGHT
    gl,gu = g+dg*(u-H),g+dg*(l-H)
    rl,ru = r+dr*(u-H),r+dr*(l-H)
    vl,vu = t+b+db*(l-H),t+b+db*(u-H)
    if min(gl,rl)<=0 or not 0<=vl<=vu:
        raise ValueError('invalid affine fit')
    (f0,_),D0 = sphere(rl*vl)
    (_,f1),(fp1,_) = sphere(ru*vu)
    # d/ds of r*(t+b), with dr<0, db>0.
    kl,ku = rl*db+dr*vu,ru*db+dr*vl
    mlow = mixture(LABEL,t+u)[1][0]-do-dg*f0
    mhigh = mixture(LABEL,t+l)[1][1]-do-dg*f1
    if D0 is None:
        if sign!=1 or kl<=0:
            raise ArithmeticError('bad singular interval')
        bound = mhigh-gl*kl*fp1
    else:
        bound = max(sign*(m-G*k*fp) for m in (mlow,mhigh) for G in (gl,gu)
                    for k in (kl,ku) for fp in (fp1,D0[1]))
    if bound<0:
        return 1
    mid = (l+u)/2
    return right_derivative(t,sign,l,mid,depth+1)+right_derivative(t,sign,mid,u,depth+1)


def lower():
    o,g,r,b = MAIN
    hinge = H-b/RIGHT[3]
    if not 0<hinge<H:
        raise ArithmeticError('invalid age switch')
    og = g+RIGHT[1]*(hinge-H)
    rate = r+RIGHT[2]*(hinge-H)
    parts = 0
    for i,t in enumerate(TIMES):
        sign = (-1)**i
        interval = fixed(LABEL,t,H,r,g,o,b)[0]
        if min(sign*y for y in interval)<=LOWER:
            raise ArithmeticError(('alternating lower bound',t))
        parts += right_derivative(t,sign,hinge,H)
        if i:
            parts += across_ages(LABEL,t,hinge,rate,og,LEFT,sign)
    return parts


def upper(params,cap,omit=None):
    o,g,r,b = params
    if not (0<=b<=H and r>0 and g>0):
        raise ValueError('invalid parameter')
    return sum(whole(LABEL,H,r,g,o,(u,),cap,b,l)
               for i,(l,u) in enumerate(zip(EDGES,EDGES[1:])) if i!=omit)


def four_lower():
    o,g,r,b = map(Q,OUTSIDE[0].split())
    if b:
        raise ArithmeticError('four-point witness must have zero age')
    count = 0
    for t,sign in zip(FOUR,(-1,1,-1,1)):
        interval = fixed(LABEL,t,H,r,g,o)[0]
        if min(sign*y for y in interval)<=FLOOR:
            raise ArithmeticError('four-point lower bound')
        count += across_ages(LABEL,t,H,r,g,FOUR_SLOPES,sign)
    return count


def run(write=False):
    check_pi()
    if not (len(TIMES)==len(OUTSIDE)==5 and len(EDGES)==6 and len(FOUR)==4
            and EDGES[0]==0 and EDGES[-1]==1
            and all(0<=a<b<=1 for times in (EDGES,TIMES,FOUR) for a,b in zip(times,times[1:]))
            and RIGHT[1]<0 and RIGHT[2]<0 and RIGHT[3]>0):
        raise ValueError('check observation geometry and affine slopes')
    if not 0<FLOOR<CAP<LOWER<UPPER:
        raise ArithmeticError('no strict gap')
    table = io.StringIO()
    writer = csv.writer(table,lineterminator='\n')
    writer.writerow('scope omit_left omit_right offset gain rate age time_parts age_parts '
                    'tolerance_lower tolerance_upper'.split())
    def decimal(x):
        n = x*10**16
        if n.denominator!=1:
            raise ValueError('unexpected precision')
        d,m = divmod(n.numerator,10**16)
        return f'{d}.{m:016d}'.rstrip('0').rstrip('.')
    writer.writerow(['whole','','',*map(decimal,MAIN),upper(MAIN,UPPER),lower(),
                     decimal(LOWER/2),decimal(UPPER/2)])
    writer.writerow(['four','','',*OUTSIDE[0].split(),'',four_lower(),
                     decimal(FLOOR/2),decimal(CAP/2)])
    for i,s in enumerate(OUTSIDE):
        params = tuple(map(Q,s.split()))
        writer.writerow(['outside',*map(decimal,EDGES[i:i+2]),*s.split(),
                         upper(params,CAP,i),'',0,decimal(CAP/2)])
    raw = table.getvalue().encode()
    if write:
        OUTPUT.write_bytes(raw)
    elif OUTPUT.read_bytes()!=raw:
        raise ValueError('five-point certificates changed')
    print('Checked the full window, five observations and all four-observation designs.')


if __name__=='__main__':
    if sys.argv[1:] not in ([],['--write']):
        raise SystemExit('usage: uptake_five.py [--write]')
    run(bool(sys.argv[1:]))
