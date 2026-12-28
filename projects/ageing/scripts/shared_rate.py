"""Shared-window temperature constraints. Offline LPs for A54–56."""
from itertools import combinations
import sys

import numpy as np
from scipy.optimize import linprog
from scipy.sparse import coo_matrix

from cycling_energy import artifact
from rate_thermal import GUARD, weights
from rate_visits import cohorts, RATES
from shared_extract import BREAKS, GRID
from voltage import table

COHORTS = ('primary','first','compact')
N = len(BREAKS)-1
WINS = tuple(combinations(range(N+1),2))
GRIDS = dict(linked=(),grid=GRID,combined=GRID,coarse=GRID[1::2],later=GRID[5:])
MODES = ('linked','grid','combined','coarse','later')


def source():
    box = {(r['record'],float(r['x_Ah']),float(r['y_Ah'])):r for r in table('shared_windows')}
    # A49's exact prefix extrema are additional valid constraints.
    for r in table('rates_prefix'):
        key = r['record'],0.,float(r['x_Ah'])
        if key not in box:
            continue
        z = box[key]
        for f in ('lo_V','lo_C','hi_V','hi_C'):
            fn = max if f.startswith('lo') else min
            z[f] = fn(float(r[f]),float(z[f]))
    return box


def prepare(v,box):
    keys = [v[k]['record'] for k in RATES]
    a,b = weights([v[k] for k in RATES])
    rows = [('low_one',(1,-1,0)),('one_high',(0,1,-1)),('low_high',(1,0,-1)),
            ('above',(1-a,-1,a)),('below',(b-1,1,-b))]
    def entry(x,y):
        out = []
        for k in keys:
            z = box[k,x,y]
            lv,hv,lt,ht = (float(z[f]) for f in ('lo_V','hi_V','lo_C','hi_C'))
            if lv>hv or lt>ht:
                raise ValueError('inverted bounds')
            out.append((lv-3.6-GUARD,hv-3.6+GUARD,lt-25-GUARD,ht-25+GUARD))
        return out
    windows = {(i,j):entry(BREAKS[i],BREAKS[j]) for i,j in WINS}
    points = {x:entry(x,x) for x in GRID}
    return v['one']['cycle'],rows,windows,points


def local(rows,group,sign):
    """Support for w.Y >= 0. Bias variables are added separately."""
    for tag,w in rows:
        c = m = 0.
        for k,(a,b,l,h) in zip(w,group):
            c += k*(b if k>0 else a)
            m += -k*sign*(h if -k*sign>0 else l)
        yield tag,w,c,m


class Model:
    def __init__(self):
        self.variables = [(0,None),(0,None)]  # y=1/|gamma|, temperature error or drift
        self.rhs,self.labels,self.entries = [],[],[]

    def add(self,pairs,val,label):
        self.entries.extend((len(self.rhs),k,v) for k,v in pairs if v)
        self.rhs.append(val)
        self.labels.append(label)

    def variables_for(self,n):
        first = len(self.variables)
        self.variables.extend([(None,None)]*n)
        return list(range(first,first+n))

    def extreme(self,direction=0):
        i,j,data = zip(*self.entries)
        matrix = coo_matrix((data,(i,j)),shape=(len(self.rhs),len(self.variables))).tocsr()
        obj = np.zeros(len(self.variables))
        obj[0 if direction else 1] = direction or 1.
        return linprog(obj,A_ub=matrix,b_ub=self.rhs,bounds=self.variables,method='highs',
                      options={'primal_feasibility_tolerance':1e-9,'dual_feasibility_tolerance':1e-9})

    def solve(self):
        fit = self.extreme()
        if not fit.success or min(fit.slack)<-1e-7 or not np.isfinite(fit.fun):
            raise ValueError(fit.message)
        return fit


def program(batch,sign,mode,drift=False,cap=.5):
    """Relaxation with shared segment integrals and optional error ranges per trace."""
    lp = Model()
    for cycle,rows,windows,points in batch:
        if drift:
            # Signed mean error b = sign * thermometer error is constrained to
            # one interval [L,H] per trace. A constant offset is its midpoint.
            low,high = lp.variables_for(3),lp.variables_for(3)
            for r,(l,h) in enumerate(zip(low,high)):
                label = f'{cycle}/bias{r}'
                lp.add([(l,1),(h,-1)],0,label)
                if cap is None:  # constant bias, optimize its magnitude
                    lp.add([(l,-1),(1,-1)],0,label)
                    lp.add([(h,1),(1,-1)],0,label)
                    lp.add([(h,1),(l,-1)],0,label)
                else:
                    lp.add([(l,-1)],cap,label)
                    lp.add([(h,1)],cap,label)
                    lp.add([(h,1),(l,-1),(1,-2)],0,label)
        if mode!='grid':
            # z is corrected response in K and b the signed added sensor error.
            z = [lp.variables_for(3) for _ in range(N)]
            b = [lp.variables_for(3) for _ in range(N)]
            for k in range(N):
                label = f'{cycle}/segment{k}'
                for tag,w in rows:
                    lp.add([(u,-v) for u,v in zip(z[k],w)],0,label+'/'+tag)
                for r,t in enumerate(b[k]):
                    if drift:
                        lp.add([(t,1),(high[r],-1)],0,label)
                        lp.add([(t,-1),(low[r],1)],0,label)
                    else:
                        lp.add([(t,1),(1,-1)],0,label)
                        lp.add([(t,-1),(1,-1)],0,label)
            for (i,j),group in windows.items():
                for r,(lv,hv,lt,ht) in enumerate(group):
                    t,u = sorted((-sign*lt,-sign*ht))
                    # Sum corrected means plus signed errors before applying
                    # the voltage and temperature box of the entire union.
                    coeff = []
                    for k in range(i,j):
                        ratio = (BREAKS[k+1]-BREAKS[k])/(BREAKS[j]-BREAKS[i])
                        coeff.extend(((z[k][r],ratio),(b[k][r],ratio)))
                    label = f'{cycle}/{BREAKS[i]}-{BREAKS[j]}/rate{r}'
                    lp.add(coeff+[(0,-hv)],u,label)
                    lp.add([(k,-w) for k,w in coeff]+[(0,lv)],-t,label)
        for x in GRIDS[mode]:
            for tag,w,c,m in local(rows,points[x],sign):
                pairs = [(0,-c)]
                if drift:
                    pairs.extend((low[r] if k>0 else high[r],k) for r,k in enumerate(w))
                else:
                    pairs.append((1,-2.))
                lp.add(pairs,m,f'{cycle}/{x}/{tag}')
    return lp


def result(batch,sign,mode,drift=False,cap=.5):
    model = program(batch,sign,mode,drift,cap)
    fit = model.solve()
    # Check the LP dual objective and complementarity independently of the
    # stopping code. Values are numerical, not exact rational certificates.
    dual = np.asarray(fit.ineqlin.marginals)
    if max(dual)>1e-8 or abs(float(dual@model.rhs)-fit.fun)>1e-7:
        raise ValueError('duality check')
    if np.max(abs(dual*fit.slack))>1e-7:
        raise ValueError('complementarity check')
    return round(float(fit.fun),7),float(fit.x[0])


def batches():
    box = source()
    for name,cell,group in cohorts(table('rates_audit')):
        if name in COHORTS:
            yield name,cell,[prepare(v,box) for _,v in group if
                             not any(int(v[k]['bad_temp']) for k in RATES)]


def assessments(batch,sign,mode):
    t,y = result(batch,sign,mode)
    if abs(t-.5)<1e-6:
        raise ValueError('review threshold tie')
    bias = drift = ''
    verdict = 'over cap' if t>.5 else 'within cap'
    if mode in ('linked','combined'):
        bias,by = result(batch,sign,mode,True,None)
        if t>bias+1e-6:
            raise ArithmeticError('constant-bias bound')
        if t<.5:
            drift,dy = result(batch,sign,mode,True)
            if min(dy,by)<=1e-8 and bias<.5:
                # A finite coefficient must exist when calling a bias sufficient.
                for cap in (None,.5):
                    lp = program(batch,sign,mode,True,cap)
                    lp.variables[0] = (1e-4,None)
                    if lp.solve().fun>(.5 if cap is None else drift)+1e-6:
                        raise ValueError('limiting offset')
            verdict = 'fixed offset possible' if bias<.5 else 'drift needed'
    return dict(required_C=t,constant_C=bias,drift_C=drift,decision=verdict)

def run(write=False):
    reference = {(r['cohort'],r['cell']):r for r in table('rates_threshold') if r['visit']=='all'}
    rows = []
    for cohort,cell,batch in batches():
        baseline = reference[cohort,cell]
        for label,s in (('positive',1),('negative',-1)):
            base = float(baseline[label+'_min_C'])
            outcomes = {k:assessments(batch,s,k) for k in MODES}
            combined = outcomes['combined']['required_C']
            for mode,fields in outcomes.items():
                number = fields['required_C']
                if (combined+1e-6<number or (mode!='grid' and number+1e-6<base)):
                    raise ValueError('constraint inclusion')
                rows.append(dict(cohort=cohort,cell=cell,visits=len(batch),sign=label,mode=mode,
                                 baseline_C=base,**fields))
    artifact('models',rows,write,'shared')
    print('Verified',len(rows),'temperature bounds, including offset and drift tests.')


if __name__=='__main__':
    run('--write' in sys.argv)
