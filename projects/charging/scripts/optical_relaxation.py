"""C65. Positive relaxation spectra from optical amplitudes.

The optimizer only proposes the alternating frequencies. Verify lower and
upper discrepancy bounds in rational arithmetic on the exported decimals.
"""
import argparse
from fractions import Fraction as Q
from hashlib import sha256
from itertools import combinations
from math import prod, isqrt
from pathlib import Path

from size_response import table

OUT = Path(__file__).resolve().parents[1]/'results'
NAMES = ['2a','3a','3b','3c','3d','3e','3f']
DIGEST = '65f06b9412c54ffc7e993bdbff192d108916930e77ce82456a140f11ca445e6b'


def load(path):
    import xlrd
    if sha256(path.read_bytes()).hexdigest()!=DIGEST:
        raise ValueError('expected Niu et al. source workbook')
    book = xlrd.open_workbook(str(path))
    out = {}
    for code in NAMES+['2b']:
        s = book.sheet_by_name('Figure'+code)
        n = 21 if code.startswith('2') else 16
        if (s.nrows!=n or s.ncols!=3 or s.cell_value(0,0)!='Figure '+code
                or s.cell_value(0,1).split()[0]!='Frequency'
                or ('Φ' if code=='2b' else 'OTF') not in s.cell_value(0,2)):
            raise ValueError(code)
        data = [(Q(str(f)),Q(str(z))) for f,z in zip(s.col_values(1,1),s.col_values(2,1))]
        if any(f<=0 or z*(1 if code=='2b' else -1)>=0 for f,z in data):
            raise ValueError('unexpected signs')
        if any(v[0]<=u[0] for u,v in zip(data,data[1:])):
            raise ValueError('check frequencies')
        out[code] = data
    if [x for x,y in out['2a']]!=[x for x,y in out['2b']]:
        raise ValueError('need paired amplitude and phase')
    return out


def power_bound(r,upper=False):
    """Outward rounding of r^(1/4) including exact powers."""
    if r<1:
        raise ValueError('factor below unity')
    scale = 10**7
    a = isqrt(isqrt(int(r*scale**4)))
    if upper and a**4<r*scale**4:
        a += 1
    return f'{a//scale}.{a%scale:07}'


def one_pole(x,y):
    """Fourth powers of the pair, all-mixture three-point and one-pole errors."""
    pairs = [(max(y[j]/y[i],x[i]*y[i]/(x[j]*y[j])),(i,j))
             for i,j in combinations(range(len(x)),2)]
    pair,pidx = max(pairs)
    low,high = (pair,pidx),(pair,pidx)
    for i,j,k in combinations(range(len(x)),3):
        line = ((x[k]-x[j])/y[i]+(x[j]-x[i])/y[k])/(x[k]-x[i])
        ratio = y[j]*line
        low = max(low,(ratio,(i,j,k)))
        high = max(high,(1/ratio,(i,j,k)))
    return max(Q(1),pair),max(Q(1),low[0]),max(Q(1),low[0],high[0]),low[1]


def trial_support(x,y,n):
    """Propose alternating extrema with a disposable discrete pole grid."""
    import numpy as np
    from scipy.optimize import linprog
    a = np.r_[0.,np.geomspace(float(x[0])*1e-6,float(x[-1])*1e6,n)]
    u,v = np.array(x,float),np.array(y,float)
    m = np.column_stack((1/(u[:,None]+a),np.ones(len(x))))/v[:,None]
    m /= m.max(axis=0)
    k = len(x)
    b = np.r_[np.zeros(k),-np.ones(k)]
    opt = linprog(np.r_[np.zeros(m.shape[1]),1.],
                  np.r_[np.c_[m,-np.ones(k)],np.c_[-m,np.zeros(k)]],b,
                  options={'dual_feasibility_tolerance':1e-9})
    if not opt.success:
        raise ArithmeticError(opt.message)
    return sorted((int(j%k),1 if j<k else -1)
                  for j in np.flatnonzero(-opt.ineqlin.marginals>1e-10))


def poles(x,y,first,last):
    """Find denominator roots by Lagrange interpolation and a small SVD."""
    import numpy as np
    m = (len(x)-1-first-last)//2
    u,v = np.array(x,float),np.array(y,float)
    d = np.array([v[i]*u[i]**first/abs(prod(z-u[i] for j,z in enumerate(u) if j!=i))
                  for i in range(len(x))])
    pos = list(range(first,len(x),2))
    neg = list(range(1-first,len(x),2))
    if len(pos)!=m+1 or not neg or m<0:
        raise ArithmeticError('invalid alternation')
    basis = []
    for i in pos:
        b = np.polynomial.Polynomial.fromroots([u[j] for j in pos if j!=i]) if m else np.polynomial.Polynomial([1.])
        basis.append(b/(b(u[i])*np.sqrt(d[i])))
    transform = np.array([[b(u[j])*np.sqrt(d[j]) for b in basis] for j in neg])
    p = sum(c*b for c,b in zip(np.linalg.svd(transform,full_matrices=False)[2][0],basis))
    roots = p.roots()
    if any(r.imag or r.real>=0 for r in roots):
        raise ArithmeticError('nonpositive trial rates')
    return [Q(format(-r.real,'.13g')) for r in roots]


def dual(x,y,roots,first):
    """Universal lower bound by a nonnegative rational function of the pole."""
    terms = []
    for i,u in enumerate(x):
        den = prod(z-u for j,z in enumerate(x) if j!=i)
        terms.append(y[i]*(-u)**first*prod((u+r)**2 for r in roots)/den)
    if 2*len(roots)+first>=len(x) or first not in (0,1):
        raise ArithmeticError('improper certificate')
    return -sum(v for v in terms if v<0)/sum(v for v in terms if v>0)


def primal(x,y,roots,first,last,active,r):
    """Explicit positive sum for squared magnitude, evaluated exactly."""
    import numpy as np
    # Replace any integrator or constant in the closure by a finite pole.
    rates = ([Q(1,10**20)] if first else [])+roots+([Q(10**20)] if last else [])
    mat = [[1/(u+a)/v for a in rates] for u,v in zip(x,y,strict=True)]
    m = np.array([mat[i] for i,s in active],float)
    target = np.array([float(r) if s>0 else 1. for i,s in active])
    norm = m.max(axis=0)
    coefs = np.linalg.lstsq(m/norm,target,rcond=None)[0]/norm
    w = [Q(format(c,'.14g')) for c in coefs]
    if min(w)<=0 or min(rates)<=0:
        raise ArithmeticError('nonpositive primal')
    scale = [sum(a*b for a,b in zip(w,row,strict=True)) for row in mat]
    return max(scale)/min(scale)


def solve(data):
    x = [f*f for f,a in data]
    y = [a*a for f,a in data]
    pair,low,single,idx = one_pole(x,y)
    if low==single:
        return pair,low,single,single,single,idx,'single'
    for n in (480,1024,2500):
        active = trial_support(x,y,n)
        start = int(active[0][1]<0)
        end = int(active[-1][1]<0)
        if any(u==v for (_,u),(_,v) in zip(active,active[1:])):
            continue
        idx = tuple(i for i,s in active)
        xx,yy = [tuple(vals[i] for i in idx) for vals in (x,y)]
        try:
            rates = poles(xx,yy,start,end)
            r = max(low,dual(xx,yy,rates,start))
            upper = min(single,primal(x,y,rates,start,end,active,r))
        except ArithmeticError:
            continue
        if r<=upper and upper-r<Q(1,10**8):
            return pair,low,single,r,upper,idx,''.join('+' if s>0 else '-' for i,s in active)
    raise ArithmeticError(('no close certificate',active))


def box_checks(x,a,e):
    """Necessary shape constraints for mixtures, exact for one-pole closure."""
    left = [1/(v+e)**2 for v in a]
    right = [1/(v-e)**2 if v>e else None for v in a]
    for i,j in combinations(range(len(a)),2):
        if ((right[j] is not None and left[i]>right[j]) or
                (right[i] is not None and x[i]*left[j]>x[j]*right[i])):
            return False,False
    line = True
    for i,j,k in combinations(range(len(a)),3):
        h,l,r = x[k]-x[i],x[k]-x[j],x[j]-x[i]
        if right[j] is not None and l*left[i]+r*left[k]>h*right[j]:
            return False,False
        if (line and right[i] is not None and right[k] is not None
                and h*left[j]>l*right[i]+r*right[k]):
            line = False
    return True,line


def floor_trial(data):
    """Use floats to propose bounds. Confirm both sides with fractions."""
    scale = 10**8
    x = [r*r for r,v in data]
    peak = max(v for r,v in data)
    y = [v/peak for r,v in data]
    u,v = list(map(float,x)),list(map(float,y))
    out = []
    for k in (0,1):
        l,h = 0,scale
        while h-l>1:
            m = (l+h)//2
            if box_checks(u,v,m/scale)[k]:
                h=m
            else:
                l=m
        if (l and box_checks(x,y,Q(l,scale))[k]) or not box_checks(x,y,Q(h,scale))[k]:
            raise ArithmeticError('uncertified additive bracket')
        out.extend([f'{z/scale:.8f}' for z in (l,h)])
    return dict(mixture_floor=out[0],shape_pass=out[1],one_low=out[2],one_high=out[3])


def comparisons(src):
    rows,drops,absolute = [],[],[]
    for code in NAMES:
        data = src[code]
        absolute.append(dict(panel=code,**floor_trial(data)))
        samples = {'full':data,'to_2p5':[p for p in data if p[0]<=Q(5,2)],
                   'from_0p04':[p for p in data if p[0]>=Q(1,25)],
                   'common':[p for p in data if p[0]<=Q('10.00021429')]}
        for label,sample in samples.items():
            pair,triple,single,low,upper,idx,pattern = solve(sample)
            rows.append(dict(panel=code,subset=label,n=len(sample),
                             pair_floor=power_bound(pair),triple_floor=power_bound(triple),
                             one_low=power_bound(single),one_high=power_bound(single,True),
                             mix_low=power_bound(low),mix_high=power_bound(upper,True),
                             binding_Hz=' '.join(str(float(sample[i][0])) for i in idx),
                             certificate=pattern))
        tests = [solve(data[:i]+data[i+1:]) for i in range(len(data))]
        drops.append(dict(panel=code,deletions=len(data),
                     no_gain=sum(s[2]==s[3] for s in tests),
                     strict_gain=sum(s[4]<s[2] for s in tests),
                     min_one=power_bound(min(s[2] for s in tests)),
                     min_mix=power_bound(min(s[3] for s in tests)),
                     min_mix_upper=power_bound(min(s[4] for s in tests),True),
                     removed_Hz=str(float(data[min(range(len(data)),key=lambda i:tests[i][4])][0]))))
    return {OUT/'optical_relaxation_absolute.csv':table(absolute),
            OUT/'optical_relaxation_amplitudes.csv':table(rows),
            OUT/'optical_relaxation_deletions.csv':table(drops)}


def verify(files,write=False):
    for name,data in files.items():
        if write:
            name.write_text(data)
        elif name.read_text()!=data:
            raise SystemExit('stale '+name.name)
        print(name.name,len(data.splitlines())-1,'rows')


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('workbook',type=Path)
    parser.add_argument('--write',action='store_true')
    args = parser.parse_args()
    verify(comparisons(load(args.workbook)),args.write)
