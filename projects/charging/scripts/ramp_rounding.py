"""C53. Uniform powder bounds with rounded volume shares and fixed labels."""
import argparse
import csv
import io
import json
from pathlib import Path

from uptake_horizon import solve
from uptake_ramp import (Q, TRIALS, RESULTS, ZERO, ONE, vector, box, source, rounded,
                         check_pi, digits)

OUTPUT = RESULTS/'ramp_rounding.csv'
TOTAL = 20000


def extremum(values,counts,zeros_fixed,upper):
    """Linear optimization over continuous half-unit rounding boxes."""
    a = [max(c-1,0) for c in counts]
    left = TOTAL-sum(a)
    if left<0 or len(counts)!=len(values):
        raise ValueError('invalid bounds')
    for i in sorted(range(len(counts)),key=values.__getitem__,reverse=upper):
        add = min(left,counts[i]+int(counts[i]>0 or not zeros_fixed)-a[i])
        left -= add
        a[i] += add
    if left:
        raise ValueError('infeasible bounds')
    return sum(x*u for x,u in zip(values,a))/TOTAL


def radius(bounds):
    return max(map(abs,bounds))


def center(bounds):
    return sum(bounds)/2


def robust(case,ds,counts,zeros_fixed):
    h,w = Q(case['h']),Q(case['w'])
    line,right,left = case['five']
    p,x,y,o,g,r,b = vector(line)
    signs = [1,-1,1,-1,1]
    times = [ZERO,p,x,y,ONE]
    rates = [(10/Q(str(d)))**2 for d in ds]
    nominal = [Q(c,sum(counts)) for c in counts]
    if any(abs(a*TOTAL-c)>1 for a,c in zip(nominal,counts)):
        raise ValueError('nominal outside rounding set')

    def bound(values,upper):
        return extremum(values,counts,zeros_fixed,upper)

    def change(values):
        z = sum(a*v for a,v in zip(nominal,values))
        return rounded(bound(values,False)-z,bound(values,True)-z)

    def slope(t,upper):
        return bound([box(t,k,w)[1][int(upper)] for k in rates],upper)

    # Exact affine correction in the five midpoint equations at s=h.
    jac,values,errors,levels = [],[],[],[]
    for t,sign in zip(times,signs):
        raw = [box(t+h,k,w)[0] for k in rates]
        vals = list(map(center,raw))
        values.append(vals)
        fit = box(t+b,r,w)
        G,Gt,Gr = map(center,fit)
        jac.append([ONE,G,g*Gr,g*Gt,Q(sign)])
        levels.append(sign*(sum(a*v for a,v in zip(nominal,vals))-o-g*G))
        errors.append((max(u-l for l,u in raw)/2,[(u-l)/2 for l,u in fit]))
    changes = [solve([row+[v] for row,v in zip(jac,col)]) for col in zip(*values)]
    off,gain,rate,age,level = [change(col) for col in zip(*changes)]
    dg,dr,db = map(radius,(gain,rate,age))
    if min(g-dg,r-dr,b-db,h-b-db)<=0:
        raise ArithmeticError('fit outside allowed set')
    bounds = []
    for t,sign,row,base,(dm,(df,dt,du)) in zip(times,signs,jac,levels,errors):
        # For positive signs the tangent is an upper bound on the fitted
        # sphere. For negative signs pay a uniform curvature penalty.
        Gt,Gr = row[3]/g+dt,row[2]/g+du
        loss = dm+(g+dg)*df+g*(dt*db+du*dr)
        loss += dg*(Gt*db+Gr*dr)+(g+dg)*dr*db*Gt/r
        if sign<0:
            frac = dr/r+(1+dr/r)*db/(t+b)
            if frac>=1:
                raise ArithmeticError('invalid Taylor segment')
            loss += (g+dg)*Q(11,40)*(frac/(1-frac))**2
        bounds.append(base+level[0]-loss)

    # Cover every right segment by the same larger rectangle. At the
    # moving hinge, cover all left segments by a second rectangle.
    def segment(line,gl,gu,rl,ru,bmax,start,end,skip):
        so,sg,sr,sb = vector(line)
        if min(gl,rl)<=0 or max(sg,sr)>=0 or sb<0 or not 0<=start<end<=h:
            raise ValueError('invalid continuation')
        for t,z in list(zip(times,signs))[skip:]:
            (a,_),(_,D),(_,E) = box(t,rl,w)
            (_,A),(d,dhi),(e,_) = box(t+bmax,ru,w)
            low = (slope(t+end,False)-so-sg*a-gu*sb*ru*D/rl
                   -gl*sr*max(0,e-bmax*dhi/ru))
            high = (slope(t+start,True)-so-sg*A-gl*sb*rl*d/ru
                    -gu*sr*(E+bmax*D/rl))
            if (high if z>0 else -low)>=0:
                raise ArithmeticError(('age check',float(t),float(low),float(high)))

    _,sg,sr,sb = vector(right)
    _,lg,lr,lb = vector(left)
    if sb<=0 or lb!=0:
        raise ValueError('missing age hinge')
    delta = (b+db)/sb
    gu,ru = g+dg-sg*delta,r+dr-sr*delta
    segment(right,g-dg,gu,r-dr,ru,b+db,h-delta,h,0)
    segment(left,g-dg,gu-lg*h,r-dr,ru-lr*h,ZERO,ZERO,h,1)
    return min(bounds)/2


def render(path):
    check_pi()
    ds,*cols = source(path)
    cases = json.loads(TRIALS.read_text())
    out = io.StringIO()
    rows = csv.writer(out,lineterminator='\n')
    rows.writerow(['sample','age_limit','ramp_width','zeros','four_upper','five_lower'])
    with (RESULTS/'ramp_powder.csv').open() as stream:
        nominal = list(csv.DictReader(stream))
    for name,counts in zip(('A','B'),cols,strict=True):
        case, = [v for v in cases if v['sample']==name and 'five' in v]
        cap, = [row['four_high'] for row in nominal if row['sample']==name
                and row['age_limit']==case['h'] and row['ramp_width']==case['w']]
        for fixed in (True,False):
            floor = digits(robust(case,ds,counts,fixed))
            if Q(floor)<=Q(cap):
                raise ArithmeticError(('strict gain unproved',name,floor,cap))
            rows.writerow([name,case['h'],case['w'],'fixed' if fixed else 'free',cap,floor])
    return out.getvalue()


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('workbook',type=Path)
    parser.add_argument('--check',action='store_true')
    args = parser.parse_args()
    data = render(args.workbook)
    if args.check:
        if OUTPUT.read_text()!=data:
            raise SystemExit('output differs')
    else:
        OUTPUT.write_text(data)
    print(data,end='')
