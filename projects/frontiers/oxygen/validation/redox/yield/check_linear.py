"""Optional independent LP verification on the mass boxes. Requires SciPy."""
from itertools import product
from warnings import catch_warnings,filterwarnings
from inventory import F,C,P,M,APT,maximum,feed_limit


def linear(eps=0,rounding=0,Oerr=0,chain=True,recipe=None):
    from scipy.optimize import linprog
    sets=(F,C,P) if chain else (F,P)
    # Scale every component by unknown moles per gram feed. The first vector
    # sums to exactly one gram. Keep every stage variable, even unneeded ones.
    tags=[(i,k) for i in range(len(sets)) for k in ['unit','Li','Mn','Co','Ni','W','O']]
    def vect(coeffs):
        return [coeffs.get(tag,0) for tag in tags]
    def grams(i):
        return vect({(i,k):w for k,w in M.items()})
    A=[]
    for i,d in enumerate(sets):
        for k,x in [*d.items(),('O',2.)]:
            if k=='O':
                err=Oerr
            elif k=='Mn' or x==0:
                err=0.
            else:
                err=x*eps+rounding*(.00005 if k=='W' else .0005)
            A.append(vect({(i,k):1.,(i,'unit'):-x-err}))
            A.append(vect({(i,k):-1.,(i,'unit'):x-err}))
            if i and k!='O' and (k!='W' or i>1):
                A.append(vect({(i,k):1.,(i-1,k):-1.}))
    B=[0.]*len(A)
    E,b=[grams(0)],[1.]
    if recipe is None:
        A.append(vect({(1,'W'):1.}))
        B.append(.06*12/APT)
    else:
        E,b=None,None
        A.append([x-y*.06*12/APT for x,y in zip(vect({(1,'W'):1.}),grams(0))])
        B.append(0.)
        vals=(.54,.13,.13) if recipe=='nominal' else (.8*4/6,.8/6,.8/6)
        for k,z in zip(('Li','Mn','Co','Ni'),(1.26,*vals)):
            A.append(vect({(0,k):1.}))
            B.append(z/85.2839)
    with catch_warnings():
        filterwarnings('ignore',message='Unrecognized options detected.*')
        r=linprog([-x for x in grams(len(sets)-1)],A,B,E,b,method='highs',options={'threads':1})
    if not r.success:
        raise ValueError(str(r.message))
    return -r.fun


def check():
    err=[]
    for args in product((0,.005,.01,.02,.03,.05),(0,1),(0,.05),(True,False)):
        delta=abs(maximum(*args)[0]-linear(*args))
        if delta>1e-8:
            raise AssertionError((args,delta))
        err.append(delta)
    for args in product(('nominal','carbonate'),(0,.005,.01,.02,.05),(0,1),(0,.05)):
        delta=abs(feed_limit(*args)[0]-linear(*args[1:],True,args[0]))
        if delta>1e-8:
            raise AssertionError((args,delta))
        err.append(delta)
    print(len(err),'LP checks passed. Maximum difference',max(err))


if __name__=='__main__':
    check()
