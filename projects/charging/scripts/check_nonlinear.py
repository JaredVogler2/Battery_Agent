"""C32–34. Independent flux-to-surface convolution and constant-current bound."""
import csv
from functools import lru_cache
from math import asinh, cos, pi, sin
import sys

import numpy as np
from scipy.optimize import brentq

from check_interface import CASES, RESULTS

ROOTS = np.array([brentq(lambda x: sin(x)-x*cos(x), j*pi, (j+.5)*pi) for j in range(1,401)])


@lru_cache(maxsize=None)
def kernel(name, theta, n):
    # Exact step response at grid points apart from exponentially small tail.
    t = np.arange(1,n+1)/n
    weights = []
    for r in CASES[name][1]:
        z = theta*t/r**2
        if ROOTS[-1]**2*z[0] < 45:
            raise ValueError('insufficient spectral resolution')
        s = 3*z + .2 - 2*np.exp(-np.outer(z,ROOTS**2)) @ (1/ROOTS**2)
        weights.append(np.diff(r*s/(3*theta), prepend=0))
    return weights


def peak(name, theta, kappa, b, n):
    # Endpoint collocation with two coupled signed currents and no radial mesh.
    w,v = CASES[name][0]
    gs,gl = kernel(name, theta, n)
    small, large = np.zeros(n),np.zeros(n)
    a = kappa*b
    maximum = 0
    for j in range(n):
        s = float(gs[1:j+1] @ small[:j][::-1])
        l = float(gl[1:j+1] @ large[:j][::-1])

        def difference(q):
            other = (1-w*q)/v
            return s-l+gs[0]*q-gl[0]*other+a*(asinh(q/b)-asinh(other/b))

        q = brentq(difference, 0, 1/w)
        small[j], large[j] = q, (1-w*q)/v
        maximum = max(maximum, s+gs[0]*q, l+gl[0]*large[j])
    return float(maximum)


def check():
    with (RESULTS/'nonlinear.csv').open() as f:
        for row in csv.DictReader(f):
            name = row['name']
            theta,kappa,b = (float(row[k]) for k in ('theta','kappa','b'))
            if b>10:
                continue
            coarse = peak(name,theta,kappa,b,256)
            fine = peak(name,theta,kappa,b,1024)
            change = abs(fine-coarse)
            discrepancy = abs(fine-float(row['cc_peak']))
            # Class charge flux bounded by 1/area under constant total current.
            areas,radii = CASES[name]
            bound = min((1/r+r/(15*theta))/w+kappa*b*asinh(1/(w*b))
                        for w,r in zip(areas,radii))
            if not (discrepancy<.002 and change<.004 and fine<=bound+1e-8):
                raise ValueError((name, theta,kappa,b,fine,discrepancy,change,bound))
            linear = float(row['linear_floor'])
            yield dict(theta=theta,name=name,kappa=kappa,b=b,spectral_256=coarse,
                       spectral_1024=fine,change=change,difference=discrepancy,
                       cc_upper=bound,below_linear=fine<linear)


if __name__=='__main__':
    rows = list(check())
    path = RESULTS/'nonlinear_check.csv'
    if '--write' in sys.argv:
        with path.open('w',newline='') as f:
            writer = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
            writer.writeheader()
            writer.writerows({k:round(x,10) if isinstance(x,float) else x for k,x in r.items()} for r in rows)
    with path.open() as f:
        for calculated, saved in zip(rows,csv.DictReader(f),strict=True):
            for key, value in calculated.items():
                if isinstance(value,float):
                    if abs(value-float(saved[key]))>2e-9:
                        raise ValueError((key, value, saved[key]))
                elif str(value)!=saved[key]:
                    raise ValueError(key)
    w,r = .99,.9975/.99
    upper = (1/r+r/15)/w+.4*asinh(1/(w*.04))
    lower = 1/(.25+.99/10)
    if not (upper<2.65<2.86<lower and len(rows)==54):
        raise ValueError('constant current witness')
    print('Checked 54 spectral solutions. Largest FV difference',max(r['difference'] for r in rows),
          'and largest spectral refinement',max(r['change'] for r in rows))
    print('Constant-current witness, upper',upper,'versus linear lower',lower)
