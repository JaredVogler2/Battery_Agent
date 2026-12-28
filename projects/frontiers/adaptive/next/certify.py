"""F10. Exact arithmetic for delayed vs serial recovery, no rate grid."""
import csv
import sys
from fractions import Fraction as Q
from functools import lru_cache
from math import factorial
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE.parents[2]/'charging'/'scripts'))
from recovery import HOURS, observations
from rest_certificate import exp_bounds

Y = observations()


def require(condition, msg):
    if not condition:
        raise ArithmeticError(msg)


def read(name):
    with (HERE/name).open() as f:
        return list(csv.DictReader(f))


def outward(interval):
    scale = 10**23
    lo, hi = interval
    return Q(lo*scale//1,scale), Q(-((-hi*scale)//1),scale)


@lru_cache(None)
def decay(x):
    if x > 96:
        return Q(0), Q(1,10**40)
    return outward(exp_bounds(x))


def cdf(j,x):
    a,b = decay(x)
    p = sum(x**i/factorial(i) for i in range(j))
    return outward((1-b*p,1-a*p))


def weighted(terms, constant=0):
    lo = hi = Q(constant)
    for w,(a,b) in terms:
        lo += min(w*a,w*b)
        hi += max(w*a,w*b)
    return lo,hi


def dual(row):
    j = int(row['order'])
    sign = 1 if j==1 else -1
    tol, fee = Q(row['tolerance']),Q(row['fee'])
    w = [Q(row['w'+str(t)]) for t in HOURS]
    times = (*HOURS,Q(row['minute'])/60)
    # Slack is fee plus a weighted sum of response kernels at these times.
    lag = Q(row['deadline'])/60
    require((j!=1 and lag==0) or (j==1 and 1<=lag<2 and w[0]<=0),'onset')
    terms = sorted((Q(t)-lag,a) for t,a in zip(times,[*w,sign])
                   if a and t>lag)
    require(fee>=0 and fee+sum(w)+sign>=0 and
            fee+sum(a for _,a in terms)>=0,'budget, baseline or endpoints')
    count = sum(a*b < 0 for (_,a),(_,b) in zip(terms,terms[1:]))
    roots = list(map(Q,row['roots'].split()))
    require(len(roots)==count,'Descartes root count')

    def derivative(k):
        return weighted((a*t**j,decay(k*t)) for t,a in terms)

    last = Q(0)
    for root in roots:
        left,right = root-Q('1e-11'),root+Q('1e-11')
        dl,dr = derivative(left),derivative(right)
        require(left>last and (dl[1]<0<dr[0] or dr[1]<0<dl[0]),'root coverage')
        box = ((a,(cdf(j,left*t)[0],cdf(j,right*t)[1])) for t,a in terms)
        require(weighted(box,fee)[0]>=0,'negative slack at possible extremum')
        last = right
    return sign*(-100*fee-sum(a*Y[t]+tol*abs(a) for t,a in zip(HOURS,w)))


def path(row):
    j = int(row['order'])
    b = Q(row['baseline_pct'])
    weights = list(map(Q,row['weights_pct'].split()))
    rates = list(map(Q,row['rates_per_hour'].split()))
    require(min(rates)>0 and min(weights+[b])>=0 and sum(weights)+b<=100,'budget')

    def prediction(m):
        t = max(Q(0), Q(m)/60-Q(row['deadline'])/60)
        return weighted(((a,cdf(j,t*k)) for a,k in zip(weights,rates,strict=True)),b)

    for t,y in Y.items():
        require(max(abs(z-y) for z in prediction(60*t))<=Q(row['tolerance']),'bad fit')
    return prediction


def first_hour():
    p = [(Q('9'),Q('.222')),(Q('40.5'),Q('.723')),(Q('50.5'),Q('3.335'))]

    def serial(t):
        return weighted((a,cdf(5,k*t)) for a,k in p)

    b = serial(1)
    carried = weighted((a*k**5/96,decay(k)) for a,k in p)
    slow = Q('69.035')
    fast = 100-b[1]-carried[1]-slow,100-b[0]-carried[0]-slow
    require(fast[0]>0 and all(0<k<4 for _,k in p),'invalid activation mass')
    rows = []
    for t,y in Y.items():
        s = Q(t-1)
        bounds = [b,cdf(1,4*s),cdf(1,Q('.15815')*s),cdf(1,10*s)]
        delayed = [b[i]+carried[i]*bounds[1][i]+slow*bounds[2][i]+fast[i]*bounds[3][i]
                   for i in (0,1)]
        seq = serial(t)
        require(max(abs(z-y) for z in [*delayed,*seq])<1,'coupling fit')
        rows.append([t,float(y),float(delayed[0]),float(seq[0])])
    return rows


def best_minute(p,e):
    def ceiling(a,b):
        return max(p(b)[1]-e(a)[0],e(b)[1]-p(a)[0])
    rivals = [(ceiling(m,m),m) for m in range(60,121) if m!=81]
    require(max(rivals)[0]<Q('4.128'),'competing minute')
    require(p(81)[1]-e(81)[0]<Q('4.134'),'minute 81')
    queue = [(120,2160)]
    while queue:
        a,b = queue.pop()
        if ceiling(a,b)<4:
            continue
        require(b-a>1,'post-hour-two rival')
        c = (a+b)//2
        queue.extend([(a,c),(c,b)])
    require(min(p(2160)[0],e(2160)[0])>96,'long-time tail')
    return max(rivals)[1]


def bounds():
    require(exp_bounds(Q(96))[1]<Q(1,10**40),'tail estimate')
    curves = {(int(r['order']),Q(r['tolerance'])):path(r) for r in read('paths.csv')
              if int(r['deadline'])<=60}
    p,e = curves[1,1],curves[5,1]
    best_minute(p,e)
    # Opposite orderings imply overlap of convex prediction intervals.
    require(curves[1,Q('1.98')](81)[1]<curves[5,Q('1.5')](81)[0] and
            p(81)[0]>e(81)[1],'two-point error overlap')
    vals = {(int(r['order']),Q(r['tolerance']),int(r['minute'])):dual(r)
            for r in read('dual.csv') if int(r['deadline'])<=60}
    rows = []
    for tol,dt in [(Q(1),d) for d in range(5)]+[(Q('1.25'),0),(Q('1.5'),0)]:
        lo,hi = vals[1,tol,81-dt],vals[5,tol,81+dt]
        pw = curves[1,tol](81-dt)[1]
        ew = curves[5,tol](81+dt)[0]
        require(0<=pw-lo<Q('.00003') and 0<=hi-ew<Q('.00003'),'bounds not tight')
        if tol==1 and dt==0:
            require(lo-hi>Q('4.133'),'class separation')
        rows.append([float(tol),dt,float(lo),float(hi),float(lo-hi),float(pw-ew)])
    return rows


def limits():
    # Extend one model family at a time. Nesting and convexity give the
    # overlap thresholds once we exhibit a reversed ordering at minute 81.
    vals = {(int(r['order']),int(r['deadline'])):dual(r) for r in read('dual.csv')
            if Q(r['tolerance'])==1 and int(r['minute'])==81}
    cases = {(int(r['order']),int(r['deadline'])):path(r)(81) for r in read('paths.csv')
             if Q(r['tolerance'])==1}
    rows = []
    for lag,order in ((60,5),(69,5),(70,5),(60,9),(60,10)):
        low = vals[1,lag]-vals[order,0]
        high = cases[1,lag][1]-cases[order,0][0]
        require(0<=high-low<Q('.00003'),'limit bracket')
        require(high<0 if lag==70 or order==10 else low>0,'extension ordering')
        rows.append([lag,order,float(vals[1,lag]),float(vals[order,0]),float(low),float(high)])
    return rows


def run(write=False):
    outputs = [('bounds.csv','old_error_pp,clock_error_min,P_floor,E_ceiling,gap_lower,gap_upper',bounds()),
               ('coincident.csv','hour,graph,P,E',first_hour()),
               ('limits.csv','deadline_min,max_stages,P_floor,E_ceiling,gap_lower,gap_upper',limits())]
    for name,header,rows in outputs:
        text = header+'\n'+''.join(','.join(f'{x:.9f}' for x in row)+'\n' for row in rows)
        if write:
            (HERE/name).write_text(text)
        require((HERE/name).read_text()==text,name)
    print('All-rate separation, first-hour equivalence and sensitivity checks passed.')


if __name__=='__main__':
    run('--write' in sys.argv)
