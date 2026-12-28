"""F05. Exact certificates for recovery curves after thermal switching."""
import argparse
import csv
from fractions import Fraction as Q
from hashlib import sha256
import io
from math import exp,log
from pathlib import Path
from xml.etree import ElementTree
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
HOURS = (1,2,4,6,12,24)
COMMON = (2,6,12,24)
TEXT = (57,88,125,135)
# Hours in each objective, active hours for the lower bound, hourly retention,
# amplitude and initial value for the upper bound. Decimal strings are exact.
MODEL = {
    'graph_all':(HOURS,(1,2,24), '.82203447703963686','105.77931557381854','0'),
    'graph_late':(HOURS[1:],(2,4,12,24),'.85322489020976124','81.13908897949916',
                  '18.85435617068371'),
    'graph_common':(COMMON,COMMON,'.84635865426865301','80.84795474588133',
                    '18.40666582007057'),
    'article_common':(COMMON,COMMON,'.86803977821180521','119.19729205341876',
                      '23.70599759936289'),
}


def extract(root):
    from PIL import Image
    import numpy as np
    from scipy.ndimage import binary_erosion, label, find_objects
    with ZipFile(root/'ADVS-11-2400953-s001.docx') as z:
        data = z.read('word/media/image11.tiff')
    if sha256(data).hexdigest()!='cd8d324033ac76f05198d24030cafec9b3e1b0a678e8e28e3e78dd04cd227dd2':
        raise ValueError('S11')
    xml = (root/'PMC11337062.1.xml').read_bytes()
    if sha256(xml).hexdigest()!='16489fb63cefc235300f85c0981315d3809293e25bdf4b98c232cb173c857664':
        raise ValueError('article version')
    excerpt = ' '.join(''.join(ElementTree.fromstring(xml).find('body').itertext()).split())
    if not all(s in excerpt for s in ('from 12 to 57 mAh/g','88, 125, and 135 mAh/g')):
        raise ValueError('check capacity values')
    r,g,b = np.asarray(Image.open(io.BytesIO(data)).convert('RGB')).transpose(2,0,1)
    red = (r>150)&(g<100)&(b<100)
    blobs,n = label(binary_erosion(red,structure=np.ones((7,7))))
    if n!=6:
        raise ValueError('unexpected marker count')
    centers = sorted(((x.start+x.stop-1)/2,(y.start+y.stop-1)/2)
                     for y,x in find_objects(blobs))
    for t,(x,y) in zip(HOURS,centers,strict=True):
        if abs((x-203.5)*25/491.5-t)>.05:
            raise ValueError('clock mismatch')
        yield dict(hours=t,x=x,y=y)


def observations():
    with (HERE/'markers.csv').open() as f:
        rows = list(csv.DictReader(f))
    if tuple(int(r['hours']) for r in rows)!=HOURS:
        raise ValueError('times')
    return {int(r['hours']):(Q('551.5')-Q(r['y']))*100/432 for r in rows}


def det(mat):
    if not mat:
        return Q(1)
    return sum((-1)**i*c*det([r[:i]+r[i+1:] for r in mat[1:]])
               for i,c in enumerate(mat[0]))


def witness(active,x):
    """A signed functional nonnegative on EVERY allowed recovery."""
    if not 0<x<1 or len(active) not in (3,4) or tuple(sorted(set(active)))!=active:
        raise ValueError('invalid support')
    rows = [[1-x**t for t in active],[t*x**(t-1) for t in active]]
    if len(active)==4:
        rows.append([Q(1)]*4)
    w = [(-1)**i*det([v[:i]+v[i+1:] for v in rows]) for i in range(len(active))]
    w = [i/sum(map(abs,w)) for i in w]
    if sum(w)<0 or (not sum(w) and w[0]>0):
        w = [-i for i in w]
    # P(z)=sum w_i (1-z^t_i). At most 4 nonzero coefficients.
    # A double root at x and a root at 1 exhaust all positive roots.
    coeff = [u for u in [sum(w),*[-p for p in w]] if u]
    if (len(coeff)!=4 or coeff[0]<=0 or sum(w)<0 or
            any(sum(a*b for a,b in zip(w,row)) for row in rows)):
        raise ArithmeticError('sign proof')
    return w


def certify(name,obs):
    ts,active,*pars = MODEL[name]
    x,a,b = map(Q,pars)
    if min(a,b)<0:
        raise ArithmeticError('negative amplitude or baseline')
    vals = dict(zip(COMMON,TEXT)) if name=='article_common' else obs
    w = witness(active,x)
    lo = -sum(p*vals[t] for t,p in zip(active,w))
    hi = max(abs(b+a*(1-x**t)-vals[t]) for t in ts)
    if not 0<lo<=hi<lo+Q('1e-10'):
        raise ArithmeticError('insufficient certificate')
    return lo,hi,w


def fits(obs):
    for name,(ts,active,x,a,b) in MODEL.items():
        lo,hi,w = certify(name,obs)
        yield dict(dataset=name,units='mAh/g' if name.startswith('article') else 'percentage_points',
                   lower=(lo*10**9//1)/1e9,upper=(-((-hi*10**9)//1))/1e9,
                   retention=x,amplitude=a,baseline=b,
                   weights=' '.join(f'{t}h={float(p):.10f}' for t,p in zip(active,w)))


def scales(obs,points,capacity):
    """Ranges of a common reference capacity for the reported percentages."""
    return [(t,100*(v-capacity)/(obs[t]+points),100*(v+capacity)/(obs[t]-points))
            for t,v in zip(COMMON,TEXT)]


def alternative(obs):
    # Delayed common onset followed by two independent exponential modes.
    d=.91
    rate=-log(.85323)
    slow=81.14*exp(-rate*d)
    fast=100-slow
    for t,y in obs.items():
        elapsed=max(0,t-d)
        predicted=100-fast*exp(-5*elapsed)-slow*exp(-rate*elapsed)
        yield dict(hours=t,observed_pct=float(y),delayed_pct=predicted,
                   difference=predicted-float(y))


def check(file,rows,write):
    rows = list(rows)
    f = io.StringIO()
    writer = csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
    writer.writeheader()
    for row in rows:
        writer.writerow({k:format(v,'.9f') if isinstance(v,float) else v for k,v in row.items()})
    if write:
        (HERE/file).write_text(f.getvalue())
    elif f.getvalue()!=(HERE/file).read_text():
        raise ValueError('stale '+file)


def run(source=None,write=False):
    if source is not None:
        check('markers.csv',extract(source),write)
    obs=observations()
    check('certificates.csv',fits(obs),write)
    check('delay.csv',alternative(obs),write)
    check('reference.csv',(
        dict(point_allowance=p,capacity_allowance=c,hours=t,
             min_reference=float(a),max_reference=float(b))
        for p,c in ((0,0),(1,Q('0.5')),(2,1),(4,2))
        for t,a,b in scales(obs,p,c)),write)
    print('Verified four continuous-rate bounds, alternative curve and reference intervals.')


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source',type=Path)
    parser.add_argument('--write',action='store_true')
    args=parser.parse_args()
    run(args.source,args.write)
