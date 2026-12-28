"""Optional independent SciPy check with explicit amounts and both assay boxes."""
from itertools import product
from warnings import catch_warnings,filterwarnings
from defect import M,F,STAGES,SITES,allowed
from util import read


def linear(p,name,g,eps,rounding,maximize=False):
    from scipy.optimize import linprog
    # Unknowns are absolute Mn, Ni, Co substitutions, retained salt,
    # and absolute Li/Ni/Co initially per final Mn-normalized unit.
    tags=('Mn','Ni','Co','salt','LiF','NiF','CoF')
    def vec(d):
        return [d.get(k,0.) for k in tags]
    bounds=[(0,None) if k not in ['Mn','Ni','Co'] or k in SITES[name] else (0,0)
            for k in tags]
    A,b=[],[]
    def add(d,rhs):
        A.append(vec(d))
        b.append(rhs)
    def interval(d,lo,hi):
        add(d,hi)
        add({k:-v for k,v in d.items()},-lo)
    def error(k,v):
        return v*eps+rounding*(.00005 if k=='W' else .0005)
    for k in ('Li','Ni','Co'):
        low,high=F[k]-error(k,F[k]),F[k]+error(k,F[k])
        add({k+'F':1.,'Mn':-high/M},high)
        add({k+'F':-1.,'Mn':low/M},-low)
    d={'Mn':-2*g,'Ni':-4*g,'Co':-3*g,'salt':2.}
    add(d,0.)
    for k,values in [('Li',dict(d,LiF=1.)),('Ni',{'NiF':1.,'Ni':-1.}),
                     ('Co',{'CoF':1.,'Co':-1.}),('W',dict.fromkeys(tags[:4],1.))]:
        delta=error(k,p[k])
        interval(values,p[k]-delta,p[k]+delta)
    with catch_warnings():
        filterwarnings('ignore',message='Unrecognized options detected.*')
        r=linprog(vec({'Mn':-1 if maximize else 1}),A,b,bounds=bounds,method='highs',
                  options={'threads':1,'primal_feasibility_tolerance':1.e-9})
    if r.status==2:
        return None
    if not r.success:
        raise RuntimeError(r.message)
    return r.x[0]


def validate():
    n=0
    for row in read('thresholds.csv'):
        p=STAGES[row['target']]
        name=row['host_sites']
        g=float(row['vacancy_share'])
        center=float(row['minimum_ratio_error'])
        r=int(row['rounding'])
        for eps,high in product((center-1e-6,center+1e-6,.04),(False,True)):
            result=linear(p,name,g,eps,r,high)
            test=allowed(p,name,g,eps,r)
            if ((result is None)!=(test is None) or
                    (test is not None and abs(test[high]-result)>1.e-7)):
                raise ValueError((row,eps,high,result,test))
            n+=1
    print(n,'LP comparisons passed')


if __name__=='__main__':
    validate()
