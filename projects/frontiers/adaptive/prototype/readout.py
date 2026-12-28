"""Certify rate-dependent observations using rational bounds, independent of LP."""
import csv
from fractions import Fraction as Q
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent/'next'))
from certify import HOURS, Y, cdf, decay, require


def cases():
    groups = {}
    with (HERE/'inputs.csv').open() as f:
        for r,e,j,kind,i,k,m in list(csv.reader(f))[1:]:
            groups.setdefault((int(r),Q(e),int(j),kind),[]).append((int(i),Q(k),Q(m)))
    return groups


def exclude(rate, tol, weights, margin):
    # Relax both sets of times, allowing even different rates on different cells.
    terms = []
    rhs = Q(0)
    for i,s,m in weights:
        require(s in (-1,1) and m>0, 'bad sign')
        h = HOURS[i]
        q = Y[h] + s*tol
        t = h-1 + q/(rate+s*margin)
        terms.append((s*m,t))
        rhs += s*m*q
    gap = Q({50:10,60:6,75:2,85:1}[rate],100 if rate<85 else 500)
    fee = -(rhs+gap)/100
    base = fee+sum(w for w,_ in terms)
    require(min(fee,base)>0, 'cap or baseline')

    def lower(k):
        return base-sum(w*decay(k*t)[int(w>0)] for w,t in terms)

    end = Q(128)
    require(base >= sum(w*decay(end*t)[1] for w,t in terms if w>0), 'tail')
    stack = [(Q(0),end)]
    steps = 0
    while stack:
        a,b = stack.pop()
        curvature = sum(-w*t*t*decay(a*t)[1] for w,t in terms if w<0)
        if min(lower(a),lower(b)) >= curvature*(b-a)**2/8:
            steps += 1
        else:
            require(b-a>Q(1,10**8), 'unproved support')
            mid = (a+b)/2
            stack.extend([(a,mid),(mid,b)])
    return gap,steps


def check_path(rate,tol,order,path):
    require(0<sum(m for _,_,m in path)<=100, 'mass')
    require(all(k>=0 and m>0 for _,k,m in path), 'path sign')
    require(any(k==0 for _,k,m in path),'positive start')
    residuals = []
    for h,y in Y.items():
        lo,hi = y-tol,y+tol
        if order==5:
            require(4*hi < rate*h or 100*5**5*decay(Q(5))[1] < 24*rate*h, 'gamma elasticity')
        else:
            require(order==1, 'order')
        for q,s in [(lo,1),(hi,-1)]:
            a = h+q/rate-int(order==1)
            v = sum(m*(cdf(order,k*a)[int(s<0)] if k else 1) for _,k,m in path)
            residuals.append(s*(v-q))
    require(min(residuals)>0,'missed band')
    return min(residuals)


def results():
    yield ['rate','tolerance','model','status','rate_half_width','residual_floor_pp','subintervals']
    for (r,e,j,kind),data in cases().items():
        if kind=='dual':
            require(j==1, 'dual order')
            width = Q(1,4) if r<=60 else Q(1,20)
            gap,n = exclude(r,e,data,width)
            yield [r,float(e),'P','excluded',float(width),float(gap),n]
        else:
            slack = check_path(r,e,j,data)
            yield [r,float(e),'P' if j==1 else 'E','feasible',0,int(slack*10**6)/10**6,'']


if __name__=='__main__':
    csv.writer(sys.stdout,lineterminator='\n').writerows(results())
