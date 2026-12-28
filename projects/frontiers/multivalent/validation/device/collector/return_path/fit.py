"""Optional exploratory fitting replay. The exact proof is independent of this fit."""
import numpy as np
from math import comb
from path_model import series,COEF


def fit_sample(a,b):
    q=series(a,b,14)
    h=sum(v/(2*j+2) for j,v in enumerate(q))
    w=[sum((2*j+1)*v*comb(2*j,2*i)*4**-j for j,v in enumerate(q))/sum(q) for i in range(1,10)]
    ratio=sum(v*(.75**(2*j+2)-.25**(2*j+2))/(2*j+2) for j,v in enumerate(q))/h
    return np.array(w),.5-ratio,2*b*h*h


def fit():
    mesh=[(a,b) for a in np.linspace(0,.7,21) for b in np.linspace(0,.06,13)]
    y,mu,p=map(np.array,zip(*(fit_sample(a,b) for a,b in mesh)))
    m=np.stack([mu,p,mu*mu,mu*p,p*p],axis=1)
    c=np.linalg.lstsq(m,y,rcond=None)[0]
    z=np.linspace(0,1,201)
    basis=np.array([z**j-1/(2*j+1) for j in range(1,10)])
    for degree in (2,3,4,5):
        projection=np.linalg.lstsq(basis[:degree].T,basis.T,rcond=None)[0]
        result=np.round(projection@c.T,6)
        err=y@basis-m@result.T@basis[:degree]
        print('degree',degree,'mesh error (ppm)',np.max(abs(err))*1e6)
        if degree==3:
            coefficients=np.rint(result*1e6).astype(int)
            print(coefficients)
            assert np.array_equal(coefficients,COEF)


if __name__=='__main__':
    fit()
