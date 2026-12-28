"""C73–74. Exact matching at specified optical frequencies by positive networks."""
import argparse
from decimal import Decimal, localcontext
from math import prod, isqrt
from contact_storage import Q,Path,OUT,impedance,check_fit,contact,table,verify

# X, smaller ratio, free positive gains, rates. Enforcing interpolation
# analytically avoids relying on the fitting accuracy of numerical searches.
CASES = {
    'one': ('8.09936','5','1.015669','1.066363','.378135 1.005954'),
    'two': ('7.21410','5','1.044390','1.050494','.093188 .245529 .591043 2.19771'),
    'all': ('15','3.6','1.08707','1.22705',
            '.001 .001637 .003468 .006377 .0104 .01574 .02273 .03177 .04341 .05841 '
            '.0778 .103 .1359 .1788 .2347 .3075 .4019 .5247 .6851 .8965 1.178 1.556 '
            '2.07 2.774 3.752 5.138 7.175 10.36 15.88 27.22 58.68 100000')}


def matching(freq,rates,delta):
    """Two positive spectra with a signed difference constant on i*freq."""
    if (not freq or len(rates)!=2*len(freq) or sorted(set(rates))!=list(rates)
            or len(set(freq))!=len(freq) or min(*freq,*rates,delta)<=0):
        raise ValueError('need distinct positive nodes and twice as many rates')
    v = [delta*prod(t*t+f*f for f in freq)/prod(t-u for u in rates if u!=t)
         for t in rates]
    if sum(v)!=delta*sum(rates):
        raise ArithmeticError('partial fractions')
    return ([(t,-w) for t,w in zip(rates,v) if w<0],
            [(t,w) for t,w in zip(rates,v) if w>0])


def cost(freq,start=Q(0)):
    """Sharp normalized cost for exact interpolation, rounded for display."""
    if len(set(freq))!=len(freq) or min(freq)<=0 or start<0:
        raise ValueError('rates and lower limit')
    with localcontext() as context:
        context.prec = 48
        def decimal(x):
            return Decimal(x.numerator)/Decimal(x.denominator)
        a = decimal(start)
        v = sum((2*(a+(a*a+decimal(f)**2).sqrt())).sqrt() for f in freq)
        return v*v


# Subsets suggested by floating-point enumeration over S19. Only a
# lower bound on the noisy cost is claimed. Verify each independently.
SUBSETS = {
    '.000001': tuple(range(16)),
    '.0001': (0,1,2,4,5,7,8,10,11,13,14,15),
    '.001': (0,1,2,5,6,8,11,12,14,15),
    '.01': (0,1,3,6,8,11,13,15),
    '.05': (0,2,6,9,12,15),
    '.10': (0,4,7,12,15),
    '.25': (0,5,11,15),
    '.50': (2,8,15),
}


def noisy_floor(freq,rho):
    """Directed lower bound on W_high / shift, impedance error <= rho * shift."""
    if not freq or len(set(freq))!=len(freq) or min(freq)<=0 or not 0<=rho<=1:
        raise ValueError('positive distinct frequencies and fractional tolerance')
    scale = 10**32
    lo = [Q(isqrt((f*scale**2)//1),scale) for f in freq]
    hi = [v+Q(1,scale) for v in lo]
    penalty = 0
    for j,f in enumerate(freq):
        weight = f
        for k in range(len(freq)):
            if j!=k:
                gap = max(lo[j],lo[k])-min(hi[j],hi[k])
                if gap<=0:
                    raise ArithmeticError('unresolved separation')
                weight *= (hi[j]+hi[k])/gap
        penalty += weight
    return max(Q(0),2*(sum(lo)**2-rho*penalty))


def robustness(rows):
    """Lower bounds from subsets vs. single fast pole over the entire band."""
    full = [p[0] for p in rows]
    x,y,gx,gy = map(Q,['15','54','1.012','1.135'])
    delta = x-(y-x)/19
    check_fit(rows,Q('.05'),x,y,gx,gy,[])
    out = []
    for eps,idx in SUBSETS.items():
        e = Q(eps)
        t = max(full)/e
        err,_ = check_fit(rows,Q('.05'),x-delta,y-delta,gx,gy,[(t,t*delta)])
        def floor(freq):
            scaled = (noisy_floor(freq,e)*10**6)//1
            return f'{scaled//10**6}.{scaled%10**6:06d}'
        out.append(dict(error_over_shift=eps,subset=' '.join(map(str,idx)),
                        all_floor=floor(full),subset_floor=floor([full[i] for i in idx]),
                        uniform_example_W_per_shift=str(t),max_error_high=f'{err:.9f}'))
    return {OUT/'contact_matching_noise.csv':table(out)}


def demonstrate(rows):
    full = [p[0] for p in rows]
    answers,checks,sharp = [],[],[]
    for tag,case in CASES.items():
        f = {'one':[Q('.4')],'two':[Q('.2'),Q('.4')],'all':full}[tag]
        x,r,gx,gy = map(Q,case[:4])
        rates = list(map(Q,case[4].split()))
        y = r*x
        X = (y-x)/19
        Y = X*20
        delta = x-X
        low,high = matching(f,rates,delta)
        for k in f:
            for u,v in ((x,X),(y,Y)):
                if impedance(k,u,low)!=impedance(k,v,high):
                    raise ArithmeticError('failed exact equality')
        a,p = check_fit(rows,Q('.05'),x,y,gx,gy,low)
        b,q = check_fit(rows,Q('.05'),X,Y,gx,gy,high)
        answers.append(dict(test=tag,n=len(f),low_r=str(float(r)),high_r=20,
              W_low=f'{float(sum(w for t,w in low)):.9f}',
              W_high=f'{float(sum(w for t,w in high)):.9f}',
              delta_R=f'{float(delta):.9f}',low_error=f'{a:.9f}',high_error=f'{b:.9f}',
              cost_infimum_at_shift=f'{float(cost(f))*float(delta):.9f}'))
        for j in f:
            u,v = p[j]
            checks.append(dict(test=tag,Hz=str(float(j)),enhanced_deg=f'{u:.8f}',
                        weak_deg=f'{v:.8f}',paired_deg=f'{v-u:.8f}',complex_equal=True))
        for start in map(Q,['0','.001','.01','.1','1']):
            sharp.append(dict(test=tag,lower_rate_Hz=str(float(start)),
                        normalized_cost=f'{cost(f,start):.10f}'))
    return {**robustness(rows),OUT/'contact_matching_fits.csv':table(answers),
            OUT/'contact_matching_phase.csv':table(checks),
            OUT/'contact_matching_limits.csv':table(sharp)}


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('workbook',type=Path)
    parser.add_argument('--write',action='store_true')
    args = parser.parse_args()
    verify(demonstrate(contact(args.workbook)),args.write)
