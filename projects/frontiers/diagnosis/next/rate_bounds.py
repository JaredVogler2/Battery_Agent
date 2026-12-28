"""F06. Independent rate-ratio result when polarization amplitudes match."""
from certificate import Q, enclose, HERE
import argparse


def extrema(terms, guesses, linear):
    """Enclose extrema by two sign changes in a generalized polynomial."""
    deriv = sorted([(w*t,t) for w,t in terms]+([(Q(1),Q(0))] if linear else []),
                   key=lambda pair: pair[1])
    # Generalized Descartes: sum a_i x**p_i for x>0, p_i strictly increasing.
    signs = [w>0 for w,_ in deriv]
    if (len(set(t for _,t in deriv))!=len(deriv) or any(not w for w,_ in deriv)
            or sum(x!=y for x,y in zip(signs,signs[1:]))!=2 or len(guesses)!=2):
        raise ArithmeticError('invalid sign pattern')
    bounds = []
    for g in guesses:
        a,b = Q(g)-Q('1e-13'),Q(g)+Q('1e-13')
        if a<=0 or (bounds and bounds[-1][1]>=a) or (linear and b>=1):
            raise ArithmeticError('overlap')
        low,high = enclose(deriv,a,a),enclose(deriv,b,b)
        if not (low[1]<0<high[0] or high[1]<0<low[0]):
            raise ArithmeticError('stationary point')
        bounds.append((a,b))
    if linear:
        bounds.append((Q(1),Q(1)))
    elif sum(w for w,_ in terms) or any(t>=0 for _,t in terms):
        raise ArithmeticError('limits must vanish')
    values = [Q(0)]
    for a,b in bounds:
        l,u = enclose(terms,a,b)
        values.extend((a+l,b+u) if linear else (l,u))
    return min(values), max(values)


def limits():
    r = Q('1.00878177')
    a = Q('.18156442232859212185518490485')
    b = 1-Q('.24342833317548669358048792504')
    # Contrast on times 0, a, 1 with weights b-1, -b, 1.
    terms = [(1,-r),(-1,Q(-1)),(-b,-r*a),(b,-a)]
    box = extrema(terms,['.77373772201745817112138487','6.523223838977741193083243'],False)
    if not 0<a<1 or not 0<b<1 or 1-a*b <= Q('.4')+200*max(map(abs,box)):
        raise ArithmeticError('separation failed')
    R = Q('1.0087817710289644475423145784')
    k,l = Q('.77373772162198946904054500'),Q('6.52322383565532709931167818')
    mass = Q('192.28115602552375233889487045')
    tail = 200-mass
    terms = [(mass,-k*R),(-mass,-k),(-tail,-l*R),(tail,-l)]
    lo,hi = extrema(terms,['.05424281322359479956246','.18156442232859212185518'],True)
    if not (1<r<R and 0<k<l and min(mass,tail)>0 and hi-lo<Q('.4')):
        raise ArithmeticError('counterexample failed')
    return r,R


def output():
    lower,upper = limits()
    return ('error_mV,drop_mV,cap_mV,ratio_above,ratio_at_most\n'
            f'0.1,1,200,{float(lower):.8f},{-((-upper*10**10)//1)/1e10:.10f}\n')


if __name__=='__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--write', action='store_true')
    text = output()
    path = HERE/'rates.csv'
    if p.parse_args().write:
        path.write_text(text)
    elif path.read_text()!=text:
        raise ValueError('stale rate results')
    print(text,end='')
